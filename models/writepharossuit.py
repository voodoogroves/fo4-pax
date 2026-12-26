#!/usr/bin/env python3
"""Write Pharos's six pieces: the T-51 models with the parts of the approved mockup (mockup_pharosfull.py) added, in Pharos's paint. Standard library.

  python3 -I writepharossuit.py MODEL.nif OUT.nif larm|rarm|lleg|rleg|helmet|body|plain

MODEL is the vanilla T-51 piece (for body: the torso writepharos.py wrote, with the launchers and the beacon). plain: only the paint, for the
first-person arms. The placements are the mockup's own functions, so a change there changes the real piece. Every placed part remembers its game shape
("of"); the part's move, turn and scale are measured from the two sets of points, and carry the normals. Each part hangs wholly on one bone and keeps its
own shader and textures. The rope and pipes are generated here with the mockup's paths. Paint: makepharos.py `swap`.
The vanilla blocks stay byte for byte, except the triangles taken out (the helmet's all, the small nub on each forearm).
The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
full = runpy.run_path(os.path.join(HERE, "mockup_pharosfull.py"))
ws = runpy.run_path(os.path.join(HERE, "writesentry.py"))
bowl = runpy.run_path(os.path.join(HERE, "writebowl.py"))
wp = runpy.run_path(os.path.join(HERE, "writepharos.py"))
swap = runpy.run_path(os.path.join(HERE, "makepharos.py"))["swap"]
N, PA, place, legs, sights, ph = (full[k] for k in ("N", "PA", "place", "legs", "sights", "ph"))
Nif, block_of, shape_data, shape_block, sphere, ints, unit, cross, loose_parts, chop = (ws[k] for k in (
    "Nif", "block_of", "shape_data", "shape_block", "sphere", "ints", "unit", "cross", "loose_parts", "chop"))
NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL = (ws[k] for k in ("NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL"))
VERTEX_COLOURS, save = bowl["VERTEX_COLOURS"], bowl["save"]
LIGHTING, EFFECT = "BSLightingShaderProperty", "BSEffectShaderProperty"
ROPE_NIF = os.path.join(full["REPO"], "work/pharos/real/meshes/setdressing/habitat/raidercampropeknotlg.nif")
BULB = {-1: (1.0, 0.06, 0.04), 1: (0.05, 1.0, 0.18)}      # the running lights: red on the left (port), green on the right (starboard)
BULB_GLOW = 0.5            # times the flame's own; 2.0 was far too bright in game (owner, 2026-12-25)
LANTERN = (0.0, -27.0, 184.0)      # the middle of the beacon's flame, in suit space: the helmet lamp, whose light is the beacon's, hangs here
# What each generated tube wears: the source model, its shape, how often the texture repeats per unit along the tube, and where it lies: along u or v, from and to
# (rope: measured on the game's own knot; pipes: the rust and verdigris strip down the right side of the pole's texture)
WRAP = {"rope": (ROPE_NIF, None, 0.052, "u", (0.0, 1.0)), "pipe": (ph["POLE"], "FogCondensorMesh:0", 0.035, "v", (0.825, 0.985))}


def remember(cls):
    """Make every shape this reader gives say which file and shape it is."""
    if getattr(cls, "remembers", False):
        return
    plain = cls.shapes

    def shapes(self):
        for s in plain(self):
            yield dict(s, of=(self, s["name"]))
    cls.shapes, cls.remembers = shapes, True


for mock in (full["cb"], legs["cb"]):
    remember(mock["Nif"])
    remember(mock["place"]["Nif"])
remember(place["Nif"])


def solve(rows, rhs):
    """Gauss elimination, 3 x 3, several right sides."""
    m = [list(r) + list(q) for r, q in zip(rows, rhs)]
    for i in range(3):
        p = max(range(i, 3), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(3):
            if r != i:
                k = m[r][i] / m[i][i]
                m[r] = [a - k * b for a, b in zip(m[r], m[i])]
    return [[x / m[i][i] for x in m[i][3:]] for i in range(3)]


def measured(raw, placed, what):
    """The 3 x 3 matrix (rows) that turns and scales the source points into the placed ones; stops if they are not one straight move."""
    n = len(raw)
    mean = lambda ps: tuple(sum(p[k] for p in ps) / n for k in range(3))
    c, d = mean(raw), mean(placed)
    a, b = [tuple(p[k] - c[k] for k in range(3)) for p in raw], [tuple(p[k] - d[k] for k in range(3)) for p in placed]
    size = lambda v: math.sqrt(sum(x * x for x in v))
    i = max(range(n), key=lambda j: size(a[j]))
    j = max(range(n), key=lambda j: size(cross(a[i], a[j])))
    na, nb = cross(a[i], a[j]), cross(b[i], b[j])
    k = math.sqrt(size(nb) / size(na))                     # a flat part has no thickness to measure: take the scale of its face
    na, nb = tuple(x / size(na) for x in na), tuple(x / size(nb) * k for x in nb)
    flat = max(abs(sum(p[q] * na[q] for q in range(3))) for p in a) < 0.02 * size(a[i])
    if flat:
        a, b = a + [na], b + [nb]
    left = [[sum(p[r] * p[q] for p in a) for q in range(3)] for r in range(3)]
    right = [[sum(p[r] * t[q] for p, t in zip(a, b)) for q in range(3)] for r in range(3)]
    sol = solve(left, right)                               # its columns are the rows we want
    m = [tuple(sol[r][q] for r in range(3)) for q in range(3)]
    off = max(size(tuple(sum(m[q][r] * p[r] for r in range(3)) - t[q] for q in range(3))) for p, t in zip(a, b))
    if off > 0.1:
        raise SystemExit("FAIL: %s is not placed by one move: off by %.2f" % (what, off))
    return m


def carry(part, bone_chain):
    """One placed part in its bone's frame: (vertices as shape_block takes them, triangles)."""
    shape, tris = part
    nif, name = shape["of"]
    data = shape_data(nif, name)
    used = sorted({i for t in tris for i in t})
    raw = [struct.unpack_from("<3e", data["vertices"][i], 0) for i in used]
    m = measured(raw, [shape["verts"][i] for i in used], name)
    cof = [cross(m[1], m[2]), cross(m[2], m[0]), cross(m[0], m[1])]      # carries normals through an uneven scale
    det = sum(m[0][k] * cof[0][k] for k in range(3))
    sign = 1 if det > 0 else -1
    turn = lambda rows, v, s=1: tuple(s * sum(r[k] * v[k] for k in range(3)) for r in rows)
    val = lambda b: tuple(x / 127.5 - 1 for x in b)
    out = []
    for i in used:
        v, r = shape["verts"][i], data["vertices"][i]
        p0 = place["to_bone"](bone_chain, v)
        aim = lambda d: unit(tuple(x - y for x, y in zip(place["to_bone"](bone_chain, tuple(v[k] + d[k] for k in range(3))), p0)))
        bit = aim(unit(turn(m, (struct.unpack_from("<e", r, 6)[0], r[15] / 127.5 - 1, r[19] / 127.5 - 1))))
        out.append((p0, r[8:12], aim(unit(turn(cof, val(r[12:15]), sign))), aim(unit(turn(m, val(r[16:19])))), bit))
    at = {i: n for n, i in enumerate(used)}
    return out, [tuple(at[i] for i in (t if det > 0 else (t[0], t[2], t[1]))) for t in tris]


def generated(part, bone_chain):
    """A part the mockup made up itself, with the texture places and normals it was given."""
    shape, tris = part
    _, uvs, normals = shape["made"]
    out = []
    for p, uv, n in zip(shape["verts"], uvs, normals):
        p0 = place["to_bone"](bone_chain, p)
        aim = lambda d: unit(tuple(x - y for x, y in zip(place["to_bone"](bone_chain, tuple(p[k] + d[k] for k in range(3))), p0)))
        t = unit(cross((0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0), n))
        out.append((p0, struct.pack("<2e", *uv), aim(n), aim(t), aim(cross(n, t))))
    return out, outward(out, tris)


def outward(points, tris):
    """The triangles, each wound to face the way its points' normals do."""
    keep = []
    for t in tris:
        v = [points[i][0] for i in t]
        face = cross(tuple(x - y for x, y in zip(v[1], v[0])), tuple(x - y for x, y in zip(v[2], v[0])))
        keep.append(t if sum(face[k] * sum(points[i][2][k] for i in t) for k in range(3)) > 0 else (t[0], t[2], t[1]))
    return keep


def tube(path, radius, sides, wear, bone_chain):
    """A rope or pipe with smooth sides and a texture that runs along it (one more column of points, for the seam)."""
    _, _, per_unit, along, (lo, hi) = WRAP[wear]
    norm = full["cb"]["norm"]
    out, tris, run = [], [], 0.0
    for i, p in enumerate(path):
        if i:
            run += math.dist(p, path[i - 1])
        t = norm(tuple(x - y for x, y in zip(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)])))
        u = norm(cross(t, (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0.0, 0.0)))
        w = cross(t, u)
        p0 = place["to_bone"](bone_chain, p)
        aim = lambda d: unit(tuple(x - y for x, y in zip(place["to_bone"](bone_chain, tuple(p[k] + d[k] for k in range(3))), p0)))
        for s in range(sides + 1):
            a = 2 * math.pi * s / sides
            n = tuple(math.cos(a) * u[k] + math.sin(a) * w[k] for k in range(3))
            r = tuple(-math.sin(a) * u[k] + math.cos(a) * w[k] for k in range(3))
            q = place["to_bone"](bone_chain, tuple(p[k] + radius * n[k] for k in range(3)))
            far, across = run * per_unit, lo + (hi - lo) * s / sides
            uv, tan, bit = ((far, across), t, r) if along == "u" else ((across, far), r, t)
            out.append((q, struct.pack("<2e", *uv), aim(n), aim(tan), aim(bit)))
        if i:
            for s in range(sides):
                a, b, k = (i - 1) * (sides + 1) + s, (i - 1) * (sides + 1) + s + 1, sides + 1
                tris += [(a, b, a + k), (b, b + k, a + k)]
    return out, outward(out, tris)


def items(piece, bones):
    """What the piece gets: (part, bone, side of a glowing bulb or None)."""
    side = -1 if piece[0] == "l" else 1
    word = "L" if side < 0 else "R"
    if piece in ("larm", "rarm"):
        _, mounted = full["arm_parts"](side, bones)
        lamp = full["one_lamp"](side, bones, full["LAMP_SIZE"])
        return ([(p, word + "Arm_ForeArm1", None) for _, p in mounted]
                + [(p, word + "_Pauldron", None if c == N["iron"] else side) for c, p in lamp])
    if piece in ("lleg", "rleg"):
        tris = [tuple(q["verts"][i] for i in t) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % piece, bones) for t in q["tris"]]
        return [(p, word + "Leg_Calf", None) for _, p in legs["gear"](side, tris)]
    if piece == "helmet":
        return [(p, "HEAD", None) for _, p in full["diver_head"](bones)[0]]
    if piece == "body":
        return [(full["diver_tank"](bones)[1], "Pelvis_Armor", None)]
    return []


def taken_out(piece, shapes):
    """Vanilla triangles to drop: shape number -> triangle numbers."""
    if piece == "helmet":
        return {n: range(len(s["tris"])) for n, s in enumerate(shapes)}
    out = {}
    if piece in ("larm", "rarm"):                          # the nub the mockup leaves out, under the sights
        for n, s in enumerate(shapes):
            nubs = [g for g in loose_parts(s) if len(g) == 28]
            if nubs:
                number = {tuple(t): i for i, t in enumerate(s["tris"])}
                out[n] = [number[tuple(t)] for g in nubs for t in g]
        if not out:
            raise SystemExit("FAIL: the forearm nub is gone")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model")
    ap.add_argument("out")
    ap.add_argument("piece", choices=("larm", "rarm", "lleg", "rleg", "helmet", "body", "plain"))
    args = ap.parse_args()
    bones = place["skeleton"](PA + "skeleton.nif")
    base = Nif(args.model)
    blocks = [bytes(block_of(base, i)) for i in range(len(base.blocks))]
    names, strings, kept = [b[0] for b in base.blocks], list(base.strings), len(base.blocks)
    vanilla = place["posed"](args.model, bones) if args.piece != "plain" else []
    changed = {chop(blocks, names, vanilla[n], gone, which=n) for n, gone in taken_out(args.piece, vanilla).items()}
    if args.piece == "helmet":                             # the lamp's point leaves the head for the chest, so the light and its flare stay in the lantern whatever the head does
        point = next(i for i, b in enumerate(blocks) if b"p-Headlamp" in b)
        bowl["move_lamp"].__globals__["BONE"] = "Chest"
        blocks[point] = bowl["move_lamp"](blocks[point], place["to_bone"](bones["Chest"], LANTERN))
        changed.add(point)
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    # one new shape per game shape, bone and kind of light
    groups = {}
    for part, bone, bulb in items(args.piece, bones):
        if "tube" in part[0]:
            wear = "pipe" if args.piece == "lleg" else "rope"
            v, t = tube(*part[0]["tube"], wear, bones[bone])
            path, name = WRAP[wear][:2]
            src = Nif(path)
            key, name = (path, bone, None), name or next(iter(src.shapes()))["name"]
        elif "made" in part[0]:
            v, t = generated(part, bones[bone])
            path, name = part[0]["made"][0]
            src, key = Nif(path), (path, bone, bulb)
        else:
            v, t = carry(part, bones[bone])
            src, name = part[0]["of"]
            key = (id(src.d) if bulb else (len(src.d), name), bone, bulb)
        g = groups.setdefault(key, [src, name, [], []])
        start = len(g[2])
        g[2] += v
        g[3] += [tuple(start + i for i in tri) for tri in t]

    added = []
    pole = Nif(ph["POLE"])
    for number, ((_, bone, bulb), (src, name, verts, tris)) in enumerate(groups.items()):
        if bulb:                                          # a running light shines by itself: the beacon flame's shader in the light's color, one point of its texture
            src, name = pole, "BrightFilament:0"
            data = shape_data(src, name)
            middle = sorted(struct.unpack_from("<2e", r, 8) for r in data["vertices"])[len(data["vertices"]) // 2]
            verts = [(v[0], struct.pack("<2e", *middle)) + tuple(v[2:]) for v in verts]
        data = shape_data(src, name)
        at = next(i for i, b in enumerate(src.blocks) if b[0].endswith("TriShape") and src.av_object(i)[0] == name)
        alpha_at = struct.unpack_from("<i", src.d, src.av_object(at)[2] + 24)[0]
        kind, shader = src.blocks[data["shader"]][0], bytearray(block_of(src, data["shader"]))
        textures = -1
        first = len(blocks)
        if kind == LIGHTING:
            where = 16
            struct.pack_into("<i", shader, 12, -1)
            textures = struct.unpack_from("<i", shader, 40)[0]
            for spot in (4, ROOT_MATERIAL):
                old = struct.unpack_from("<i", shader, spot)[0]
                struct.pack_into("<i", shader, spot, -1 if old < 0 else string(src.string(old)))
            if textures >= 0:
                if src.blocks[textures][0] != "BSShaderTextureSet":
                    raise SystemExit("FAIL: %s has an unexpected shader layout" % name)
                struct.pack_into("<i", shader, 40, first + 4)
        elif kind == EFFECT:
            where = 12
            old = struct.unpack_from("<i", shader, 0)[0]
            struct.pack_into("<i", shader, 0, string(src.string(old) if old >= 0 else ""))
            struct.pack_into("<i", shader, 8, -1)
            if bulb:
                ln = struct.unpack_from("<I", shader, 36)[0]
                struct.pack_into("<4f", shader, 44 + ln + 16, *BULB[bulb], 1.0)
                struct.pack_into("<f", shader, 44 + ln + 32, struct.unpack_from("<f", shader, 44 + ln + 32)[0] * BULB_GLOW)
        else:
            raise SystemExit("FAIL: %s has a shader of kind %s" % (name, kind))
        if struct.unpack_from("<I", shader, 8 if kind == LIGHTING else 4)[0] != 0:
            raise SystemExit("FAIL: %s has extra data" % name)
        f1, f2 = struct.unpack_from("<2I", shader, where)
        struct.pack_into("<2I", shader, where, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
        extra = [("BSShaderTextureSet", bytes(block_of(src, textures)))] if textures >= 0 else []
        alpha = -1
        if alpha_at >= 0:
            block = block_of(src, alpha_at)
            struct.pack_into("<i", block, 0, -1)          # its name is a string number in the source's own table; left in, the game crashes
            alpha = first + 4 + len(extra)
            extra.append(("NiAlphaProperty", bytes(block)))
        node = next(i for i in range(kept) if names[i] in NODES and base.av_object(i)[0] == bone)
        tag = "PAXPharos:%d" % number
        new = [("BSTriShape", shape_block(string(tag), flags, verts, tris, first + 1, first + 3, alpha)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *sphere([v[0] for v in verts]), 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               (kind, bytes(shader))] + extra
        for k, b in new:
            names.append(k)
            blocks.append(b)
        added.append(first)
        print("   %s  %s on %s, %d vertices, %d triangles" % (tag, name, bone, len(verts), len(tris)))

    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:at] + struct.pack("<I", count + len(added)) + root[at + 4:] + ints(*added)
    painted = swap(strings)
    save(base, blocks, names, painted, args.out)

    check = Nif(args.out)
    for i in range(1, kept):
        if i not in changed and bytes(block_of(check, i)) != bytes(block_of(base, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    if args.piece != "plain":
        back = place["posed"](args.out, bones)
        want = [k[1] for k in groups]
        if len(back) != len(vanilla) + len(want) or [q["bones"] for q in back[len(back) - len(want):]] != [[b] for b in want]:
            raise SystemExit("FAIL: the added shapes do not read back")
    print("%s: wrote %s, %d bytes, %d materials painted; reads back" % (args.piece, args.out, os.path.getsize(args.out), sum(a != b for a, b in zip(strings, painted))))


if __name__ == "__main__":
    main()
