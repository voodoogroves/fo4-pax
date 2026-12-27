#!/usr/bin/env python3
"""Write the arm blades (PAX-Weapons) as held fist weapon models. Standard library only.

  python3 -I writeblades.py MESHES OUTDIR [assaultron|shishkebab ...]

MESHES holds, extracted from "Fallout4 - Meshes.ba2":
  weapons/deathclawgauntlet/deathclawgauntlet.nif      the container: WEAPON node, collision
  actors/robot/parts/handrightassaultronblade.nif      the Assaultron's own blade hand
  weapons/shishkebab/shishkebab.nif

A model hangs on the WEAPON bone and lies in its space, as the vanilla gauntlet does: fingers
toward -X, wrist near X 7, elbow +X, thumb +Y, back of the hand -Z, palm +Z.

The mount fits the human arm, not the suit: a bracer close around the forearm, hidden inside any
suit, and a solid block that comes out through the armor to a bed under the blades. The backs of
the suits' arms differ (Z -8.3 on the T-51 to -10.7 on the Raider), so a ring that clears one
floats on another; the block has no gap on any. The Shishkebab has no flames yet. The output is derived
from game files: keep it out of every repo.
"""
import math
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
np = runpy.run_path(os.path.join(HERE, "nifpreview.py"))
Nif, loose_parts = np["Nif"], np["loose_parts"]
LAYOUT = 0x0001B00000430205                     # position, uv, normal, tangent as halves and bytes: 20 bytes
MIDDLE = 0.0                                    # the middle of the bed, in Y
# The bare forearm the bracer closes around: (X, middle Y, middle Z, bracer's outer radius). Slim and short on purpose:
# the model follows the hand, so a bent wrist swings the far end of a long bracer out through the suit's arm.
ARM = ((8.4, -0.2, -2.0, 2.9), (11.5, -0.25, -1.4, 3.0), (14.6, -0.4, -0.7, 3.2))
# The bed under the blades, its under and upper face in Z, and the degrees blades and bed lean down to the hand.
# The Shishkebab rides on top of the armor, so its tanks show. The Assaultron's pistons sink into the suit's arm and
# the blades come out of it, which also brings them close to a bare arm; more lean would cut into the suit's hand.
SHISH_BED, SHISH_LEAN = (-9.2, -10.4), 7.5
ASLT_BED, ASLT_LEAN = (-6.0, -7.2), 5.0
HINGE = 10.0                                    # the lean turns about this X, at the bed's under face
# The Shishkebab's jaws: size, where they start (toward the elbow), half their spacing there, and how far each opens out.
JAW_SIZE, JAW_BACK, JAW_APART, JAW_OPEN = 0.68, 19.0, 5.6, -6.0


def turn(m, v):
    return tuple(sum(m[3 * i + j] * v[j] for j in range(3)) for i in range(3))


def lean(v, degrees, at=(0.0, 0.0)):
    """Turn a direction, or a point about at (X, Z), so that the tips come down toward the hand."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    x, z = v[0] - at[0], v[2] - at[1]
    return (at[0] + c * x + s * z, v[1], at[1] + c * z - s * x)


def unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def source(path, name):
    """One shape: placed vertices as (position, uv, normal, tangent, bitangent), and its loose parts."""
    nif = Nif(path)
    shape = next(s for s in nif.shapes() if s["name"] == name)
    parents = nif.parents()
    block = next(i for i, (k, _, _) in enumerate(nif.blocks) if k in np["SHAPES"] and nif.av_object(i)[0] == name)
    chain, node = [nif.av_object(block)[1][1]], block
    p = nif.av_object(block)[2]
    while node in parents:
        node = parents[node]
        chain.append(nif.av_object(node)[1][1])
    desc, = struct.unpack_from("<Q", nif.d, p + 28)
    stride, out = (desc & 0xF) * 4, []
    byte = lambda b: b / 127.5 - 1
    for i, at in enumerate(shape["verts"]):
        raw = nif.d[p + 46 + i * stride:p + 46 + (i + 1) * stride]
        dirs = [tuple(map(byte, raw[12:15])), tuple(map(byte, raw[16:19])),
                (struct.unpack_from("<e", raw, 6)[0], byte(raw[15]), byte(raw[19]))]
        for r in chain:
            dirs = [turn(r, d) for d in dirs]
        out.append((at, struct.unpack_from("<2e", raw, 8), *map(unit, dirs)))
    return out, loose_parts(shape)


def material(path, name):
    """The shape's material path and its texture set block."""
    nif = Nif(path)
    block = next(i for i, (k, _, _) in enumerate(nif.blocks) if k in np["SHAPES"] and nif.av_object(i)[0] == name)
    shader = struct.unpack_from("<i", nif.d, nif.av_object(block)[2] + 20)[0]
    at = nif.blocks[shader][1]
    name_at, textures = struct.unpack_from("<i", nif.d, at + 4)[0], struct.unpack_from("<i", nif.d, at + 40)[0]
    _, o, size = nif.blocks[textures]
    return nif.string(name_at), nif.d[o:o + size]


class Mesh:
    def __init__(self, bed, degrees):
        self.bed, self.degrees, self.hinge = bed, degrees, (HINGE, bed[0])
        self.verts, self.tris, self.groups = [], [], []

    def add(self, verts, tris):
        base = len(self.verts)
        self.verts += verts
        self.tris += [tuple(base + i for i in t) for t in tris]
        self.groups.append(len(self.tris))

    def carry(self, verts, tris, matrix, scale, shift):
        """Source triangles, turned (matrix is a rotation), scaled, moved and leaned with the bed."""
        used = sorted({i for t in tris for i in t})
        index = {old: n for n, old in enumerate(used)}
        self.add([(lean(tuple(scale * c + s for c, s in zip(turn(matrix, verts[i][0]), shift)), self.degrees, self.hinge), verts[i][1],
                   *(lean(turn(matrix, d), self.degrees) for d in verts[i][2:])) for i in used],
                 [tuple(index[i] for i in t) for t in tris])

    def face(self, points, out, uv, texel=0.002):
        """A flat convex face with its own corners, turned to look along out."""
        a, b, c = points[:3]
        n = unit(cross([b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]))
        if sum(n[k] * out[k] for k in range(3)) < 0:
            n, points = tuple(-c for c in n), points[::-1]
        t = unit([points[1][k] - points[0][k] for k in range(3)])
        b = cross(n, t)
        side = [[sum((p[k] - points[0][k]) * d[k] for k in range(3)) for d in (t, b)] for p in points]
        self.add([(p, (uv[0] + texel * s, uv[1] + texel * r), n, t, b) for p, (s, r) in zip(points, side)],
                 [(0, i, i + 1) for i in range(1, len(points) - 1)])

    def loft(self, rings, uv):
        """A closed solid through convex rings of equal point counts. Whatever is at the bed or above leans."""
        rings = [[lean(p, self.degrees, self.hinge) if p[2] <= self.bed[0] else p for p in r] for r in rings]
        whole = [p for r in rings for p in r]
        middle = [sum(p[k] for p in whole) / len(whole) for k in range(3)]
        away = lambda q: [sum(p[k] for p in q) / len(q) - middle[k] for k in range(3)]
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                q = [a[i], a[j], b[j], b[i]]
                self.face(q, away(q), uv)
        for r in (rings[0], rings[-1]):
            self.face(list(r), away(r), uv)

    def bracer(self, uv, sections=ARM, wall=0.7, grow=0.0, steps=18):
        """A closed sleeve around the bare forearm."""
        def ring(s, less):
            x, y, z, r = s
            return [(x, y + (r + grow - less) * math.sin(math.tau * k / steps),
                     z - (r + grow - less) * math.cos(math.tau * k / steps)) for k in range(steps)]
        outer, inner = [ring(s, 0) for s in sections], [ring(s, wall + grow) for s in sections]
        for k in range(steps):
            j, m = (k + 1) % steps, math.tau * (k + 0.5) / steps
            out = (0, math.sin(m), -math.cos(m))
            for a, b in zip(outer, outer[1:]):
                self.face([a[k], b[k], b[j], a[j]], out, uv)
            for a, b in zip(inner, inner[1:]):
                self.face([a[k], b[k], b[j], a[j]], [-c for c in out], uv)
            for o, i, s in ((outer[0], inner[0], -1), (outer[-1], inner[-1], 1)):
                self.face([i[k], o[k], o[j], i[j]], (s, 0, 0), uv)

    def slab(self, uv, levels, cut):
        """A block standing on the back of the arm: levels of (Z, X from, X to, half width), its corners cut."""
        rings = []
        for z, x0, x1, w in levels:
            c = min(cut, w * 0.6)
            rings.append([(x0 + c, MIDDLE - w, z), (x1 - c, MIDDLE - w, z), (x1, MIDDLE - w + c, z), (x1, MIDDLE + w - c, z),
                          (x1 - c, MIDDLE + w, z), (x0 + c, MIDDLE + w, z), (x0, MIDDLE + w - c, z), (x0, MIDDLE - w + c, z)])
        self.loft(rings, uv)


def blend(x):
    """Weights of the ARM sections at this X."""
    out = [0.0] * len(ARM)
    for i, (a, b) in enumerate(zip(ARM, ARM[1:])):
        if a[0] <= x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0])
            out[i], out[i + 1] = 1 - f, f
            break
    return out


def assaultron(meshes):
    """Three of the robot's own blade hands, pistons and all, on a smooth steel pedestal and bracer."""
    path = os.path.join(meshes, "actors/robot/parts/handrightassaultronblade.nif")
    verts, parts = source(path, "HandRightMeshBlade:0")
    everything = [t for p in parts for t in p]
    steel = verts[parts[4][0][0]][1]             # a spot on the collar
    mesh = Mesh(ASLT_BED, ASLT_LEAN)
    onto = (0, 0, 1, 1, 0, 0, 0, 1, 0)          # the robot hand's down becomes the fingers' way, teeth to the palm
    for y, z, back in ((-4.4, -9.0, 17.6), (0.0, -9.3, 16.4), (4.4, -9.0, 17.6)):
        mesh.carry(verts, everything, onto, 0.62, (back, y, z))
    mesh.bracer(steel)
    for k, d in ((0, 1.0), (-1, -1.0)):          # raised rims
        x, y, z, r = ARM[k]
        mesh.bracer(steel, tuple(sorted(((x - 0.1 * d, y, z, r), (x + d, y, z, r)))), grow=0.3)
    low, high = mesh.bed
    mesh.slab(steel, ((-2.6, 8.8, 14.4, 2.2), (low, 8.8, 19.0, 4.6)), 1.4)
    mesh.slab(steel, ((low, 8.2, 21.2, 6.3), (high, 8.6, 20.8, 5.9)), 2.2)
    return mesh, material(path, "HandRightMeshBlade:0")


def shishkebab(meshes):
    """Two Shishkebabs turned to face each other, like mandibles: the tips close in and each tank and
    its pipes lie between the blades. On a clamped
    bracer and a bolted block. No flames."""
    path, name = os.path.join(meshes, "weapons/shishkebab/shishkebab.nif"), "Shishkebab_02:0"
    verts, parts = source(path, name)
    span = lambda p, k: (min(verts[i][0][k] for t in p for i in t), max(verts[i][0][k] for t in p for i in t))
    # Left behind: the hand grip and the long trigger lever beside it.
    kept = [t for p in parts if span(p, 1)[1] > 2 and span(p, 1)[0] > -3.0 for t in p]
    tank = max((p for p in parts if span(p, 1)[0] > 1), key=len)
    steel = verts[tank[0][0]][1]
    mesh = Mesh(SHISH_BED, SHISH_LEAN)
    for side in (-1, 1):                        # blade toward the fingers, laid flat, tank to the middle
        a = math.radians(side * JAW_OPEN)
        c, s = math.cos(a), math.sin(a)
        flat = (0, -1, 0, -side, 0, 0, 0, 0, -side)
        onto = tuple(sum(m * flat[3 * k + j] for k, m in enumerate(row)) for row in ((c, -s, 0), (s, c, 0), (0, 0, 1))
                     for j in range(3))
        mesh.carry(verts, kept, onto, JAW_SIZE, (JAW_BACK, MIDDLE + side * JAW_APART, -12.7))
    mesh.bracer(steel)
    for x in (8.9, 12.6):                        # two clamp bands
        y, z, q = (sum(f * s[k] for f, s in zip(blend(x + 0.7), ARM)) for k in (1, 2, 3))
        mesh.bracer(steel, ((x, y, z, q), (x + 1.4, y, z, q)), grow=0.35)
    mesh.slab(steel, ((-2.6, 9.0, 14.4, 2.2), (mesh.bed[0], 9.2, 19.0, 4.2)), 0.5)
    mesh.slab(steel, ((mesh.bed[0], 8.4, 21.0, 6.9), (mesh.bed[1], 8.4, 21.0, 6.9)), 0.8)
    for x in (9.8, 19.6):                        # bolts at the bed's corners
        for y in (-5.7, 5.7):
            mesh.loft([[(x + 0.65 * math.cos(math.tau * k / 6), y + 0.65 * math.sin(math.tau * k / 6), z)
                        for k in range(6)] for z in (mesh.bed[1] + 0.1, mesh.bed[1] - 0.6)], steel)
    return mesh, material(path, name)


BLADES = {"assaultron": assaultron, "shishkebab": shishkebab}


def write(mesh, look, container, out):
    """Put the mesh in the gauntlet's file: both its shapes (the metal and the blood layer), the
    material and the textures are replaced; node, collision and shaders stay."""
    nif = Nif(container)
    if len(mesh.verts) > 65535:
        raise SystemExit("too many vertices")
    half = lambda v: struct.pack("<e", v)
    byte = lambda v: max(0, min(255, round((v + 1) * 127.5)))
    data = bytearray()
    for p, uv, n, t, b in mesh.verts:
        data += struct.pack("<4e2e", *p, b[0], *uv)
        data += bytes([*map(byte, n), byte(b[1]), *map(byte, t), byte(b[2])])
    data += b"".join(struct.pack("<3H", *t) for t in mesh.tris)
    low, high = ([f(v[0][k] for v in mesh.verts) for k in range(3)] for f in (min, max))
    centre = tuple((a + b) / 2 for a, b in zip(low, high))
    sphere = struct.pack("<4f", *centre, max(math.dist(centre, v[0]) for v in mesh.verts))
    strings, blocks = list(nif.strings), []
    for i, (kind, o, size) in enumerate(nif.blocks):
        raw = nif.d[o:o + size]
        if kind == "BSTriShape":
            head = nif.av_object(i)[2] - o
            raw = (raw[:head] + sphere + raw[head + 16:head + 28]
                   + struct.pack("<QIHI", LAYOUT, len(mesh.tris), len(mesh.verts), len(data)) + bytes(data))
            shader = struct.unpack_from("<i", nif.d, o + head + 20)[0]
            at = nif.blocks[shader][1]
            slot = struct.unpack_from("<i", nif.d, at + 4)[0]
            if "Blood" not in strings[slot]:
                strings[slot], textures = look[0], struct.unpack_from("<i", nif.d, at + 40)[0]
        blocks.append(raw)
    blocks[textures] = look[1]
    out_bytes = nif.d[:nif.sizes_at] + struct.pack("<%dI" % len(blocks), *map(len, blocks))
    out_bytes += struct.pack("<2I", len(strings), max(map(len, strings)))
    out_bytes += b"".join(struct.pack("<I", len(s)) + s.encode("latin1") for s in strings)
    old = nif.sizes_at + 4 * len(blocks) + 8 + sum(4 + len(s) for s in nif.strings)
    first, last = nif.blocks[0][1], nif.blocks[-1]
    out_bytes += nif.d[old:first] + b"".join(blocks) + nif.d[last[1] + last[2]:]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(out_bytes)
    check = list(Nif(out).shapes())
    if [len(s["tris"]) for s in check] != [len(mesh.tris)] * 2:
        raise SystemExit("the written model does not read back")
    print("%s: %d vertices, %d triangles, X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f, %s"
          % (out, len(mesh.verts), len(mesh.tris), low[0], high[0], low[1], high[1], low[2], high[2], look[0]))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    for blade in sys.argv[3:] or BLADES:
        made, look = BLADES[blade](sys.argv[1])
        write(made, look, os.path.join(sys.argv[1], "weapons/deathclawgauntlet/deathclawgauntlet.nif"),
              os.path.join(sys.argv[2], blade + "armblade.nif"))
