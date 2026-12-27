#!/usr/bin/env python3
"""Write the arm blades (PAX-Weapons) as held fist weapon models. Standard library only.

  python3 -I writeblades.py MESHES OUTDIR [assaultron|shishkebab ...]

MESHES holds, extracted from "Fallout4 - Meshes.ba2":
  weapons/deathclawgauntlet/deathclawgauntlet.nif      the container: WEAPON node, collision
  actors/robot/parts/handrightassaultronblade.nif      the Assaultron's own blade hand
  weapons/shishkebab/shishkebab.nif
  actors/dlc01/robot/parts/handrightshishkebab.nif     flames that burn by themselves (from "DLCRobot - Main.ba2")

A model hangs on the WEAPON bone and lies in its space, as the vanilla gauntlet does: fingers
toward -X, wrist near X 7, elbow +X, thumb +Y, back of the hand -Z, palm +Z.

The mount fits the human arm, not the suit: a bracer close around the forearm, hidden inside any
suit, and a solid block that comes out through the armor to a bed under the blades. The backs of
the suits' arms differ (Z -8.3 on the T-51 to -10.7 on the Raider), so a ring that clears one
floats on another; the block has no gap on any. The output is derived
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
graft = runpy.run_path(os.path.join(HERE, "nifgraft.py"))
LAYOUT = 0x0001B00000430205                     # position, uv, normal, tangent as halves and bytes: 20 bytes
MIDDLE = 0.0                                    # the middle of the bed, in Y
# The bare forearm the bracer closes around: (X, middle Y, middle Z, bracer's outer radius). Slim and short on purpose:
# the model follows the hand, so a bent wrist swings the far end of a long bracer out through the suit's arm.
ARM = ((8.4, -0.2, -2.0, 2.9), (11.5, -0.25, -1.4, 3.0), (14.6, -0.4, -0.7, 3.2))
# The bed under the blades, its under and upper face in Z, and the degrees blades and bed lean down to the hand.
# The Assaultron's pistons sink into the suit's arm and the blades come out of it, which also brings them close to a bare
# arm; more lean would cut into the suit's hand.
ASLT_BED, ASLT_LEAN = (-6.0, -7.2), 5.0
HINGE = 10.0                                    # the lean turns about this X, at the bed's under face
# The Shishkebab's jaws. The gauntlet's claws leave Y -5.6 to 1.5 free and clear the suit's fist in game; the suit's open
# hand is Y -5 to 6 without the thumb. Blades 8 out on the thumb's side and 7.2 on the other clear both.
JAW_SIZE, JAW_BACK, JAW_APART, JAW_Z = 0.68, 8.0, {1: 8.0, -1: 7.2}, -1.5    # scale, where they start (toward the elbow), Y out, height
JAW_SHORT = 0.5                                 # length kept of the blade past the pipes
JAW_CURL, JAW_CURL_FROM = 0.008, -6.0           # the blades' extra curve inward, from this X on
JAW_ROLL = 90.0                                 # engine, tank and pipes: turned to stand on top of the blade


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


def jaw(side, ahead, inward, up):
    """Where a point of a Shishkebab laid along a jaw goes, and how far the blade has turned inward there."""
    long = 32 * JAW_SIZE                        # past the pipes the blade is shortened
    x = JAW_BACK - (ahead if ahead < long else long + JAW_SHORT * (ahead - long))
    past = max(0, JAW_CURL_FROM - x)
    return (x, MIDDLE + side * (JAW_APART[side] - inward - JAW_CURL * past * past), JAW_Z - up), math.atan(2 * JAW_CURL * past)


def shishkebab(meshes):
    """Two Shishkebabs as mandibles, one on each side of the hand like the claws of the Deathclaw Gauntlet, but curving in.
    Each tank and engine stands on its own blade; a rail on each side joins it to the cuff, and nothing crosses the back
    of the hand. The flames come later, see flames()."""
    path, name = os.path.join(meshes, "weapons/shishkebab/shishkebab.nif"), "Shishkebab_02:0"
    verts, parts = source(path, name)
    span = lambda p, k: (min(verts[i][0][k] for t in p for i in t), max(verts[i][0][k] for t in p for i in t))
    # Left behind: the hand grip, the long trigger lever beside it and the lever's linkage.
    kept = [p for p in parts if span(p, 1)[1] > 2 and span(p, 1)[0] > -3.0 and not (span(p, 1)[0] > 10 and span(p, 0)[0] < -2.7)
            and span(p, 0)[1] > -2.3]
    tank = max((p for p in parts if span(p, 1)[0] > 1), key=len)
    steel = verts[tank[0][0]][1]
    blade = max(kept, key=lambda p: span(p, 1)[1])
    # The blade and the two clamps around it stay flat; everything else is engine, tank and pipes.
    flat = [p for p in kept if p is blade or (span(p, 1)[0] > 17 and span(p, 0)[0] < -1)]
    mesh = Mesh((0.0, 0.0), 0.0)
    # The can and its bands carry lettering, so on the mirrored side they are turned instead, about their own middle.
    can = [p for p in kept if span(p, 0)[0] > 2 and span(p, 0)[1] > 7]
    can_middle = sum(span(max(can, key=len), 2)) / 2
    for side in (-1, 1):                        # the little finger's side mirrors the thumb's: valves face away from the hand
        for p in kept:
            used = sorted({i for t in p for i in t})
            index = {old: n for n, old in enumerate(used)}
            roll = math.radians(0 if any(p is f for f in flat) else JAW_ROLL)
            c, r = math.cos(roll), math.sin(roll)

            hand = side if any(p is q for q in can) else 1

            def frame(v):                       # source direction to (along the fingers, inward, up)
                a, b = v[0], hand * v[2]
                return v[1], c * a - r * b, r * a + c * b

            made = []
            for i in used:
                at, uv, *dirs = verts[i]
                if hand < 0:
                    at = (at[0], at[1], at[2] - 2 * can_middle)
                ahead, inward, up = (JAW_SIZE * k for k in frame(at))
                place, bend = jaw(side, ahead, inward, up)
                cb, sb = math.cos(bend), math.sin(bend)
                turned = []
                for d in dirs:
                    f, n, u = frame(d)
                    f, n = cb * f - sb * n, sb * f + cb * n
                    turned.append((-f, -side * n, -u))
                made.append((place, uv, *turned))
            mesh.add(made, [tuple(index[i] for i in (t if side * hand > 0 else t[::-1])) for t in p])
    mesh.bracer(steel)
    for x in (8.9, 12.6):                        # two clamp bands
        y, z, q = (sum(f * s[k] for f, s in zip(blend(x + 0.7), ARM)) for k in (1, 2, 3))
        mesh.bracer(steel, ((x, y, z, q), (x + 1.4, y, z, q)), grow=0.35)
    for side in (-1, 1):                        # a rail from the cuff, out of the sleeve, to the blade's root
        out = JAW_APART[side]
        path_y = ((13.6, 1.6, 3.2), (11.0, 2.0, 4.2), (7.6, out - 2.4, out - 0.6), (5.0, out - 1.1, out + 1.1),
                  (-1.6, out - 1.1, out + 1.1))
        ends = [[(x, MIDDLE + side * y, z) for y, z in ((y0, JAW_Z - 1.0), (y1, JAW_Z - 1.0), (y1, JAW_Z + 0.9), (y0, JAW_Z + 0.9))]
                for x, y0, y1 in path_y]
        for piece in zip(ends, ends[1:]):       # straight pieces: loft tells outside from inside by the middle
            mesh.loft(list(piece), steel)
        for x in (3.6, -0.4):                   # bolts on the rail's outside
            mesh.loft([[(x + 0.6 * math.cos(math.tau * k / 6), MIDDLE + side * y, JAW_Z + 0.6 * math.sin(math.tau * k / 6))
                        for k in range(6)] for y in (out + 1.0, out + 1.6)], steel)
    return mesh, material(path, name)


def flames(meshes, path):
    """Give the written Shishkebab its flames. The vanilla weapon's hang on a behavior file that drives one blade by
    name; the Automatron robot's hand has the same set burning by itself, so each jaw gets a copy of that: flame sheet,
    glow, flame particles and sparks, and one light for both."""
    robot = Nif(os.path.join(meshes, "actors/dlc01/robot/parts/handrightshishkebab.nif"))
    hand = Nif(os.path.join(meshes, "weapons/shishkebab/shishkebab.nif"))
    find = lambda nif, name, kind: next(i for i, (k, _, _) in enumerate(nif.blocks)
                                        if k == kind and nif.av_object(i)[0] == name)
    vanilla = lambda name: hand.av_object(find(hand, name, "NiNode"))[1]
    sheet = find(hand, "FlameMesh:0", "BSTriShape")
    sheet_robot = find(robot, "FlameMesh001:0", "BSSubIndexTriShape")
    out = graft["Target"](Nif(path))
    for kind, raw in out.blocks:                # the vanilla Shishkebab's flags: animated
        if kind == "BSXFlags":
            struct.pack_into("<I", raw, 4, 2243)

    def controlled(block, kind):
        """The number block behind a controller, found from the node or shader it hangs on."""
        return next(i for i, (k, raw) in enumerate(out.blocks) if k == kind and struct.unpack_from("<i", raw, 22)[0] == block)

    def set_keys(controller, value):
        interpolator = struct.unpack_from("<i", out.blocks[controller][1], 26)[0]
        raw = out.blocks[struct.unpack_from("<i", out.blocks[interpolator][1], 4)[0]][1]
        for k in range(struct.unpack_from("<I", raw)[0]):
            struct.pack_into("<3f", raw, 8 + 16 * k + 4, value, 0, 0)

    near, far = (-0.3, 21.0, -0.65), (4.2, 55.0, -0.65)        # the burning part of the vanilla blade's middle line
    ends = {}
    for side in (-1, 1):
        a, b = (jaw(side, *(JAW_SIZE * c for c in (q[1], q[0], q[2])))[0] for q in (near, far))
        ends[side] = a, b
        scale = math.dist(a, b) / math.dist(near, far)
        turn_by = math.atan2(-side * (b[1] - a[1]), a[0] - b[0]) - math.atan2(far[0] - near[0], far[1] - near[1])
        c, n = math.cos(turn_by), math.sin(turn_by)
        frame = (n, -c, 0, -side * c, -side * n, 0, 0, 0, -side)
        at = lambda q: tuple(k + scale * d for k, d in zip(a, turn(frame, [u - v for u, v in zip(q, near)])))
        seen, mine = {}, []
        # Particles: placed one by one, because the box and the particles are given in full size.
        for name, plain, box, size, rate, speed in (
                ("PCloudFlames001", "PCloudFlames-Emitter", (1.0, 35 * scale, 1.0), 1.8, 90.0, 14.0),
                ("PCloudSparks001", "PCloudSparks-Emitter", (0.6, 30 * scale, 0.6), 0.35, 14.0, 25.0)):
            node = out.copy(robot, find(robot, name + "-Emitter", "NiNode"), seen)
            move = vanilla(plain)[0]
            out.place(node, at((far[0] / 2, move[1], near[2])), frame)
            mine.append(node)
            system = seen[find(robot, name, "NiParticleSystem")]
            emitter = next(raw for k, raw in out.blocks if k == "NiPSysBoxEmitter" and struct.unpack_from("<i", raw, 69)[0] == node)
            struct.pack_into("<3f", emitter, 73, *box)
            struct.pack_into("<f", emitter, 13, speed)
            struct.pack_into("<f", emitter, 13 + 40, size)
            birth = struct.unpack_from("<i", out.blocks[controlled(system, "NiPSysEmitterCtlr")][1], 26)[0]
            struct.pack_into("<f", out.blocks[birth][1], 0, rate)
        for name, plain in (("Drag002", "Drag001"), ("DragSparks001", "DragSparks"), ("WindNoiseSparks001", "WindNoiseSparks")):
            node = out.copy(robot, find(robot, name, "NiNode"), seen)
            move, own, _ = vanilla(plain)
            out.place(node, at(move), tuple(sum(frame[3 * i + k] * own[3 * k + j] for k in range(3)) for i in range(3) for j in range(3)))
            mine.append(node)
        # The glow moves by its own keys in the vanilla blade's space, so its parent carries the size.
        glow = out.copy(robot, find(robot, "Plane003", "NiNode"), seen)
        mine.append(out.node("BladeGlow", [glow], at((0, 0, 0)), frame, scale))
        # The flame sheet follows the jaw's own curve, point by point.
        o, size = hand.blocks[sheet][1:]
        raw = bytearray(hand.d[o:o + size])
        end = graft["av_end"](raw)
        stride, tris, count = (raw[end + 28] & 0xF) * 4, *struct.unpack_from("<IH", raw, end + 36)
        spots = []
        for k in range(count):
            q = struct.unpack_from("<3e", raw, end + 46 + k * stride)
            q = [u + v for u, v in zip(q, vanilla("FlameMesh")[0])]
            spots.append(jaw(side, *(JAW_SIZE * c for c in (q[1], q[0], q[2])))[0])
            struct.pack_into("<3e", raw, end + 46 + k * stride, *spots[-1])
        if side < 0:                            # mirrored, so turn the triangles round
            for k in range(tris):
                t = end + 46 + count * stride + 6 * k
                struct.pack_into("<3H", raw, t, *struct.unpack_from("<3H", raw, t)[::-1])
        middle = tuple((min(v[k] for v in spots) + max(v[k] for v in spots)) / 2 for k in range(3))
        struct.pack_into("<4f", raw, end, *middle, max(math.dist(middle, v) for v in spots))
        struct.pack_into("<i", raw, 0, out.string("FlameMesh:0"))
        out.blocks.append(["BSTriShape", raw])
        seen[sheet_robot] = len(out.blocks) - 1
        mine.append(seen[sheet_robot])
        looks = robot.d[robot.blocks[sheet_robot][1]:]
        links = [out.copy(robot, struct.unpack_from("<i", looks, graft["av_end"](looks) + k)[0], seen) for k in (20, 24)]
        struct.pack_into("<3i", raw, end + 16, -1, *links)
        out.adopt(mine)
    # One light, between the jaws, with the vanilla weapon's idle reach and strength.
    seen = {}
    light = out.copy(robot, find(robot, "Omni002", "NiNode"), seen)
    point = seen[find(robot, "", "NiPointLight")]
    set_keys(controlled(point, "NiLightRadiusController"), 100.0)
    set_keys(controlled(point, "NiLightDimmerController"), 1.0)
    a = [sum(ends[s][e][k] for s in ends for e in (0, 1)) / 4 for k in range(3)]
    out.adopt([out.node("BladeLight", [light], (a[0] + 0.46 * 38, a[1], a[2]), (0, -1, 0, -1, 0, 0, 0, 0, -1), 0.46)])
    out.save(path)
    check = Nif(path)
    if len(check.blocks) != len(out.blocks) or sum(k == "NiParticleSystem" for k, _, _ in check.blocks) != 4:
        raise SystemExit("the flames do not read back")
    print("%s: flames added, %d blocks" % (path, len(out.blocks)))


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
        target = os.path.join(sys.argv[2], blade + "armblade.nif")
        write(made, look, os.path.join(sys.argv[1], "weapons/deathclawgauntlet/deathclawgauntlet.nif"), target)
        if blade == "shishkebab":
            flames(sys.argv[1], target)
