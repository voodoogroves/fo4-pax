#!/usr/bin/env python3
"""Write the arm blades (PAX-Weapons) as held fist weapon models. Standard library only.

  python3 -I writeblades.py MESHES OUTDIR [assaultron|shishkebab ...]

MESHES holds, extracted from "Fallout4 - Meshes.ba2":
  weapons/deathclawgauntlet/deathclawgauntlet.nif      the container: WEAPON node, collision
  actors/robot/parts/handrightassaultronblade.nif      the Assaultron's own blade hand
  weapons/shishkebab/shishkebab.nif

A model hangs on the WEAPON bone and lies in its space, as the vanilla gauntlet does: fingers
toward -X, wrist near X 7, elbow +X, thumb +Y, back of the hand -Z, palm +Z. The suit's arm
reaches Z -10 there and a bare arm Z -4, so the shell sits on the suit and an inner cuff, hidden
inside the suit, holds it on a bare arm. The Shishkebab has no flames yet. The output is derived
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
MIDDLE = (0.3, -1.0)                            # the suit wrist's axis, in Y and Z
# The Shishkebab's jaws: size, where they start (toward the elbow), half their spacing there, and how far each opens out.
JAW_SIZE, JAW_BACK, JAW_APART, JAW_OPEN = 0.68, 19.0, 5.6, -6.0


def turn(m, v):
    return tuple(sum(m[3 * i + j] * v[j] for j in range(3)) for i in range(3))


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
    def __init__(self):
        self.verts, self.tris, self.groups = [], [], []

    def add(self, verts, tris):
        base = len(self.verts)
        self.verts += verts
        self.tris += [tuple(base + i for i in t) for t in tris]
        self.groups.append(len(self.tris))

    def carry(self, verts, tris, matrix, scale, shift):
        """Source triangles, turned (matrix is a rotation), scaled and moved."""
        used = sorted({i for t in tris for i in t})
        index = {old: n for n, old in enumerate(used)}
        self.add([(tuple(scale * c + s for c, s in zip(turn(matrix, verts[i][0]), shift)), verts[i][1],
                   *(turn(matrix, d) for d in verts[i][2:])) for i in used],
                 [tuple(index[i] for i in t) for t in tris])

    def arc(self, x0, x1, inner, outer, a0, a1, uv, steps=14, texel=0.004, taper=1.0):
        """A curved plate around the wrist's axis. Angles in degrees from the back of the hand,
        positive toward the thumb. taper scales the radii at x1. Every face has its own corners."""
        def at(x, r, a):
            r *= 1 + (taper - 1) * (x - x0) / (x1 - x0)
            a = math.radians(a)
            return (x, MIDDLE[0] + r * math.sin(a), MIDDLE[1] - r * math.cos(a))

        def quad(points, out):
            a, b, c = points[:3]
            n = unit(cross([b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]))
            order = (0, 1, 2, 3)
            if sum(n[k] * out[k] for k in range(3)) < 0:
                n, order = tuple(-c for c in n), (3, 2, 1, 0)
            points = [points[i] for i in order]
            t = unit([points[1][k] - points[0][k] for k in range(3)])
            b = cross(n, t)
            side = [[sum((p[k] - points[0][k]) * d[k] for k in range(3)) for d in (t, b)] for p in points]
            self.add([(p, (uv[0] + texel * s, uv[1] + texel * r), n, t, b) for p, (s, r) in zip(points, side)],
                     [(0, 1, 2), (0, 2, 3)])
        full = a1 - a0 >= 360
        for k in range(steps):
            p, q = a0 + (a1 - a0) * k / steps, a0 + (a1 - a0) * (k + 1) / steps
            m = math.radians((p + q) / 2)
            away = (0, math.sin(m), -math.cos(m))
            quad([at(x0, outer, p), at(x1, outer, p), at(x1, outer, q), at(x0, outer, q)], away)
            quad([at(x0, inner, p), at(x1, inner, p), at(x1, inner, q), at(x0, inner, q)], [-c for c in away])
            for x, s in ((x0, -1), (x1, 1)):
                quad([at(x, inner, p), at(x, outer, p), at(x, outer, q), at(x, inner, q)], (s, 0, 0))
        if not full:
            for a, s in ((a0, -1), (a1, 1)):
                m = math.radians(a)
                quad([at(x0, inner, a), at(x1, inner, a), at(x1, outer, a), at(x0, outer, a)],
                     (0, s * math.cos(m), s * math.sin(m)))


def assaultron(meshes):
    """Three of the robot's own blade hands, pistons and all, on a smooth steel forearm shell."""
    path = os.path.join(meshes, "actors/robot/parts/handrightassaultronblade.nif")
    verts, parts = source(path, "HandRightMeshBlade:0")
    everything = [t for p in parts for t in p]
    steel = verts[parts[4][0][0]][1]             # a spot on the collar
    mesh = Mesh()
    onto = (0, 0, 1, 1, 0, 0, 0, 1, 0)          # the robot hand's down becomes the fingers' way, teeth to the palm
    for y, z, back in ((-4.4, -12.6, 17.6), (0.3, -13.6, 16.4), (5.0, -12.6, 17.6)):
        mesh.carry(verts, everything, onto, 0.62, (back, y, z))
    mesh.arc(9.5, 23.0, 10.0, 10.9, -78, 78, steel, taper=1.04)
    for x in (9.0, 21.6):                        # raised rims
        mesh.arc(x, x + 1.7, 10.0, 11.5, -80, 80, steel, taper=1.0)
    mesh.arc(10.0, 13.0, 4.6, 5.6, 0, 360, steel, steps=18)
    for a in (-60, 0, 60):                       # struts from the cuff to the shell
        mesh.arc(10.6, 12.4, 5.4, 10.2, a - 7, a + 7, steel, steps=1)
    return mesh, material(path, "HandRightMeshBlade:0")


def shishkebab(meshes):
    """Two Shishkebabs turned to face each other, like mandibles: the tips close in and each tank and
    its pipes lie between the blades. On bands. No flames."""
    path, name = os.path.join(meshes, "weapons/shishkebab/shishkebab.nif"), "Shishkebab_02:0"
    verts, parts = source(path, name)
    span = lambda p, k: (min(verts[i][0][k] for t in p for i in t), max(verts[i][0][k] for t in p for i in t))
    # Left behind: the hand grip and the long trigger lever beside it.
    kept = [t for p in parts if span(p, 1)[1] > 2 and span(p, 1)[0] > -3.0 for t in p]
    tank = max((p for p in parts if span(p, 1)[0] > 1), key=len)
    steel = verts[tank[0][0]][1]
    mesh = Mesh()
    for side in (-1, 1):                        # blade toward the fingers, laid flat, tank to the middle
        a = math.radians(side * JAW_OPEN)
        c, s = math.cos(a), math.sin(a)
        flat = (0, -1, 0, -side, 0, 0, 0, 0, -side)
        onto = tuple(sum(m * flat[3 * k + j] for k, m in enumerate(row)) for row in ((c, -s, 0), (s, c, 0), (0, 0, 1))
                     for j in range(3))
        mesh.carry(verts, kept, onto, JAW_SIZE, (JAW_BACK, MIDDLE[0] + side * JAW_APART, -13.4))
    for x in (9.0, 17.5):
        mesh.arc(x, x + 2.6, 10.0, 10.8, -100, 100, steel, steps=16, texel=0.002)
    mesh.arc(9.0, 20.1, 9.9, 11.2, -38, 38, steel, steps=6, texel=0.002)
    mesh.arc(10.0, 12.2, 4.6, 5.4, 0, 360, steel, steps=18, texel=0.002)
    for a in (-50, 50):
        mesh.arc(10.3, 11.9, 5.2, 10.2, a - 6, a + 6, steel, steps=1, texel=0.002)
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
