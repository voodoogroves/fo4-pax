#!/usr/bin/env python3
"""Write Juggernaut's six pieces: the T-51 models with the parts of the approved mockup C9 (juggernaut_scratch/full.py) added as skinned shapes. Standard library.

  python3 -I writejuggernaut.py MODS OUTDIR [--only torso,larm,...]

MODS holds the vanilla pa_t51_*.nif. The mockup runs once, without drawing, and every part it placed goes to the piece and bone it belongs to (`home`); a change
there changes the real suit. Each part keeps its own shader, in the suit's paint (makejuggernaut.py `swap`). A part placed in one straight move carries its normals along;
a part that was bent (the belly's sides, the leg shells' flat insides, the notched neck bar) gets new ones from its own faces, smooth where the game's were.
Parts the mockup made up (bolts, the neck bar's end discs) wear the texture of the part they sit on ("like"). The T-51's shin is tucked in behind the leg shell.
The headlamp is the game's own T-51 lamp, as on Cherry Bomb: only its point moves, from the helmet's crown to the chest, where it does not turn with the head.
The vanilla blocks stay byte for byte, except the helmet's triangles (all out), its lamp point, the tucked shin points and what turns gold.
The gold accents: GOLD_BANDS and PATCHES pick the triangles, which become shapes of their own in the gold copy of their material.
The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C9 = ("twin=1 inner=4.5 trim=1.6 ry=-8 rx=27 barw=.75 ramp=2 fix=1 leg=1.0 rear=.62 rz=42 snug=.75 short=.65 arm=1.1 drum=1 rack=2 rk=.24 arms=1 vent=1 flip=1 psink=1 sh=.31 shw=.82 vk=.74 vx=26 vy=-25 vz=124 low=2 lin=-30 lup=-15 ly=-21 lx=12.5").split()      # docs/juggernaut/notes.md, "Files"
ws = runpy.run_path(os.path.join(HERE, "writesentry.py"))
bowl = runpy.run_path(os.path.join(HERE, "writebowl.py"))
save = bowl["save"]
swap, gilded = (runpy.run_path(os.path.join(HERE, "makejuggernaut.py"))[k] for k in ("swap", "gilded"))
Nif, block_of, shape_data, shape_block, sphere, ints, unit, cross, chop, place = (ws[k] for k in (
    "Nif", "block_of", "shape_data", "shape_block", "sphere", "ints", "unit", "cross", "chop", "place"))
NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL = (ws[k] for k in ("NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL"))
VERTEX_COLOURS = 0x20                                      # shader flags 2
LAMP = (0.0, 20.0, 124.5)                                 # the middle of the headlamp: on the flat front of the cowl, on the chest
FOOT = (9.9, 11.5, 7.8), 17.4                              # the foot's inner line, and the X it is mirrored at: outside, no sharp edge ends it
# the mockup's part: directions (mirrored on the left) and the stretches along them that are gold
GOLD_BANDS = {11: ((0.72, 0.01, -0.694), ((-57.7, -54.4),)),                      # the strap around the upper arm
              8: ((-0.02, 0.43, 0.90), ((93.2, 100.8), (105.5, 114.0)))}             # the launchers' two collars
# patches the game's own edges set off: how sharp an edge ends one (degrees), and each one's middle (on the right side)
PATCHES = {"arm": (20, ((30.8, -6.2, 125.8), (31.4, -7.8, 127.0))),                   # the T-51's: the shoulder's lower lip and its edge
           "leg": (20, ((15.6, 4.6, 90.5), (17.1, -7.5, 91.6),                         # the lip of the hip plate, front and back
                        (12.8, 11.2, 61.6), (15.2, -11.0, 35.9),                       # the arc over the kneecap; the line across the back of the shin
                        (17.4, 14.4, 8.2), (9.9, 11.5, 7.8))),                         # the lines over the toes and along the foot's inner side (FOOT)
           ("leg", 7): (18, ((13.8, 16.0, 59.8),)),                                   # the mockup's leg shell: the lip around the knee
           ("leg", 10): (20, ((16.5, -5.8, -10.0),))}                                   # its calf piece: the arch at the back, from the piece's own middle
PIECES = {"body": "Torso", "larm": "LeftArm", "rarm": "RightArm", "lleg": "LeftLeg", "rleg": "RightLeg", "helmet": "Helmet"}
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
take = lambda a, b: tuple(x - y for x, y in zip(a, b))
size = lambda v: math.sqrt(dot(v, v))


def home(part, m):
    """The piece and bone a placed part belongs to, by its mockup colour and where it is."""
    colour, (shape, tris) = part
    pts = [shape["verts"][i] for t in tris for i in t]
    x, z = ((min(p[k] for p in pts) + max(p[k] for p in pts)) / 2 for k in (0, 2))
    side, word = ("l", "L") if x < 0 else ("r", "R")
    if colour in (m["HOOD"], m["BELLY"]):
        return "body", "Chest"
    if colour in (m["BAR"], m["HOUSE"], m["TUBE"], m["VENT"]):
        return "body", "Tank_Armor"                        # the T-51's own back plate, as Cherry Bomb's launchers
    if colour == m["HELM"]:
        return "helmet", "HEAD"
    if colour == m["UPPER"]:
        return side + "arm", word + "Arm_UpperArm"
    if colour in (m["LIMB"], m["REAR"]) and z < 70:
        return side + "leg", word + "Leg_Calf"
    if colour == m["TANK"] and abs(x) < 5:
        return "body", "Pelvis_Armor"                      # the fuel drums across the lower back
    if colour == m["TANK"] and z > 115:
        return side + "arm", word + "_Pauldron"            # the launcher racks
    if colour in (m["LIMB"], m["TANK"], m["RIV"]) and 70 < z < 115:
        return side + "arm", word + "Arm_ForeArm1"
    raise SystemExit("FAIL: no home for a part of colour %d at x %.0f z %.0f" % (colour, x, z))


def split(part, piece):
    """A mockup part as itself and its gold strips."""
    colour, (shape, tris) = part[0], part[1]
    if (piece[1:], colour) in PATCHES:
        gold = {tris[n] for found in patches(shape.get("plain", shape["verts"]), tris, *PATCHES[piece[1:], colour]) for n in found}
    elif colour in GOLD_BANDS:
        way, bands = GOLD_BANDS[colour]
        along = [dot(way, (abs(v[0]) if colour == 11 else v[0] * (1 if sum(q[0] for q in shape["verts"]) > 0 else -1), v[1], v[2])) for v in shape["verts"]]
        gold = {t for t in tris if any(all(lo <= along[i] <= hi for i in t) for lo, hi in bands)}
    else:
        return [part]
    if not gold:
        raise SystemExit("FAIL: no gold on a part of colour %d" % colour)
    return [(colour, (shape, [t for t in tris if t not in gold])), (colour, (dict(shape, gold=True), [t for t in tris if t in gold]))]


def patches(v, tris, sharp, middles):
    """For each middle, the triangles (indices) of the smoothly joined patches around it. A plate the game draws from both sides has two."""
    spot = {}
    weld = [spot.setdefault(tuple(round(c, 2) for c in p), n) for n, p in enumerate(v)]
    tris = {n: t for n, t in enumerate(tris) if len({weld[i] for i in t}) == 3}
    normal = {n: unit(cross(take(v[t[1]], v[t[0]]), take(v[t[2]], v[t[0]]))) for n, t in tris.items()}
    edges = {}
    for n, t in tris.items():
        for k in range(3):
            edges.setdefault(frozenset((weld[t[k]], weld[t[k - 1]])), []).append(n)
    todo, found = set(tris), [[] for _ in middles]
    while todo:
        patch, front = set(), [todo.pop()]
        while front:
            n = front.pop()
            patch.add(n)
            near = {m for k in range(3) for m in edges[frozenset((weld[tris[n][k]], weld[tris[n][k - 1]]))] if m in todo and dot(normal[n], normal[m]) > math.cos(math.radians(sharp))}
            todo -= near
            front += near
        points = [v[i] for n in patch for i in tris[n]]
        middle = [sum(p[k] for p in points) / len(points) for k in range(3)]
        for at, mine in zip(middles, found):
            if math.dist((abs(middle[0]), middle[1], middle[2]), at) < 0.5:
                mine += sorted(patch)
    if not all(found):
        raise SystemExit("FAIL: a gold patch is not where expected: %s" % [at for at, mine in zip(middles, found) if not mine])
    return found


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


def fitted(raw, placed):
    """The 3 x 3 matrix (rows) that best turns and scales the source points into the placed ones, and how far off its worst point is."""
    n = len(raw)
    mean = lambda ps: tuple(sum(p[k] for p in ps) / n for k in range(3))
    c, d = mean(raw), mean(placed)
    a, b = [take(p, c) for p in raw], [take(p, d) for p in placed]
    i = max(range(n), key=lambda j: size(a[j]))
    j = max(range(n), key=lambda j: size(cross(a[i], a[j])))
    na, nb = cross(a[i], a[j]), cross(b[i], b[j])
    if max(abs(dot(p, na)) for p in a) < 0.02 * size(a[i]) * size(na):      # flat: give it a thickness, at the scale of its face
        k = math.sqrt(size(nb) / size(na))
        a, b = a + [unit(na)], b + [tuple(k * x for x in unit(nb))]
    left = [[sum(p[r] * p[q] for p in a) for q in range(3)] for r in range(3)]
    right = [[sum(p[r] * t[q] for p, t in zip(a, b)) for q in range(3)] for r in range(3)]
    sol = solve(left, right)
    m = [tuple(sol[r][q] for r in range(3)) for q in range(3)]
    return m, max(size(take(tuple(dot(m[q], p) for q in range(3)), t)) for p, t in zip(a, b))


def in_bone(chain, p, *ways):
    """A suit point and directions there, in the bone's frame."""
    p0 = place["to_bone"](chain, p)
    return (p0,) + tuple(unit(take(place["to_bone"](chain, tuple(x + y for x, y in zip(p, w))), p0)) for w in ways)


def square(t, n):
    """Direction t made square to n."""
    t = take(t, tuple(dot(t, n) * x for x in n))
    return unit(t) if size(t) > 1e-6 else unit(cross(n, (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)))


def carry(shape, tris, chain):
    """One placed game part in its bone's frame: (vertices as shape_block takes them, triangles, was it bent)."""
    nif, name = shape["of"]
    data = shape_data(nif, name)
    if (data["desc"] >> 44) & 0x400:
        raise SystemExit("FAIL: %s has full-size vertices; not handled" % name)
    ids, mids = shape.get("ids"), shape.get("mids", ())
    first = len(shape["verts"]) - len(mids)                # points from here on were added by the mockup, each halfway between two others
    val = lambda b: tuple(x / 127.5 - 1 for x in b)
    known = {}

    def source(i):
        """A point's place, texture place, normal, tangent and bitangent in the game's own shape."""
        if i not in known:
            if i >= first:
                known[i] = tuple(tuple((x + y) / 2 for x, y in zip(p, q)) for p, q in zip(*map(source, mids[i - first])))
            else:
                r = data["vertices"][ids[i] if ids else i]
                known[i] = (struct.unpack_from("<3e", r), struct.unpack_from("<2e", r, 8), val(r[12:15]), val(r[16:19]),
                            (struct.unpack_from("<e", r, 6)[0], r[15] / 127.5 - 1, r[19] / 127.5 - 1))
        return known[i]
    used = sorted({i for t in tris for i in t})
    m, off = fitted([source(i)[0] for i in used], [shape["verts"][i] for i in used])
    cof = [cross(m[1], m[2]), cross(m[2], m[0]), cross(m[0], m[1])]      # carries normals through an uneven scale
    sign = 1 if dot(m[0], cof[0]) > 0 else -1
    turn = lambda rows, v, s=1: tuple(s * dot(r, v) for r in rows)
    normal = {i: unit(turn(cof, source(i)[2], sign)) for i in used}
    faces = []
    for t in tris:                                         # wound to face the way the normals do
        v = [shape["verts"][i] for i in t]
        f = cross(take(v[1], v[0]), take(v[2], v[0]))
        if size(f) < 1e-7:
            continue
        flip = dot(f, tuple(sum(normal[i][k] for i in t) for k in range(3))) < 0
        faces.append(((t[0], t[2], t[1]) if flip else tuple(t), tuple(-x for x in f) if flip else f))
    bent = off > 0.1
    if bent:                                               # points that were one smooth corner in the game stay one
        key = lambda i: tuple(round(x, 2) for x in shape["verts"][i]) + tuple(round(x, 1) for x in source(i)[2])
        total = {}
        for t, f in faces:
            for i in t:
                old = total.setdefault(key(i), [0.0, 0.0, 0.0])
                total[key(i)] = [a + b for a, b in zip(old, f)]
        for i in used:
            f = total.get(key(i), (0, 0, 0))
            if size(f) > 1e-7 and dot(f, normal[i]) > 0:
                normal[i] = unit(f)
    out = []
    for i in used:
        _, uv, _, tan, bit = source(i)
        n = normal[i]
        t, b = square(turn(m, tan), n), square(turn(m, bit), n)
        p, n, t, b = in_bone(chain, shape["verts"][i], n, t, b)
        out.append((p, struct.pack("<2e", *uv), n, t, b))
    at = {i: k for k, i in enumerate(used)}
    return out, [tuple(at[i] for i in t) for t, _ in faces], bent


def made_up(shape, tris, chain):
    """A bolt or disc the mockup made: flat faces, and at each point the texture of the nearest point of the part it sits on."""
    like, like_tris = shape["like"][1]
    nif, name = like["of"]
    data = shape_data(nif, name)
    near = [(like["verts"][i], data["vertices"][i][8:12]) for i in sorted({i for t in like_tris for i in t}) if i < len(data["vertices"])]
    pts = [shape["verts"][i] for t in tris for i in t]
    middle = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
    uv = min(near, key=lambda q: size(take(q[0], middle)))[1]
    flat = max(abs(p[0] - middle[0]) for p in pts) < 0.01  # an end disc: it faces away from the suit's middle
    centre = (0.0, middle[1], middle[2]) if flat else middle
    out, faces = [], []
    for t in tris:
        v = [shape["verts"][i] for i in t]
        f = cross(take(v[1], v[0]), take(v[2], v[0]))
        if size(f) < 1e-7:
            continue
        if dot(f, take(tuple(sum(p[k] for p in v) / 3 for k in range(3)), centre)) < 0:
            v, f = [v[0], v[2], v[1]], tuple(-x for x in f)
        n = unit(f)
        a = square((0.0, 0.0, 1.0), n)
        start = len(out)
        for p in v:
            q = in_bone(chain, p, n, a, cross(n, a))
            out.append((q[0], uv) + q[1:])
        faces.append((start, start + 1, start + 2))
    return out, faces


def tuck(blocks, names, vanilla, wanted):
    """Move the leg's shin points where the mockup put them. wanted: the mockup's shapes of this leg, in file order. Returns the changed blocks and how many points."""
    at, changed, count = [i for i, n in enumerate(names) if n.endswith("TriShape")], set(), 0
    for n, (old, new) in enumerate(zip(vanilla, wanted)):
        moved = [i for i, (a, b) in enumerate(zip(old["verts"], new["verts"])) if size(take(a, b)) > 0.01]
        if not moved:
            continue
        b = bytearray(blocks[at[n]])
        desc = struct.unpack_from("<Q", b, NODE_HEAD + 28)[0]
        full, stride, first = (desc >> 44) & 0x400, (desc & 0xF) * 4, NODE_HEAD + 46
        kind = "<3f" if full else "<3e"
        raw = lambda i: struct.unpack_from(kind, b, first + i * stride)
        bone = lambda i: max(old["weights"][i], key=lambda w: w[1])[0]
        for group in {bone(i) for i in moved}:             # how this bone's points went from the file to the suit, turned round
            same = [i for i in range(len(old["verts"])) if bone(i) == group and old["weights"][i][0][1] > 0.99]
            m, off = fitted([old["verts"][i] for i in same], [raw(i) for i in same])
            if off > 0.1:
                raise SystemExit("FAIL: the shin's points do not follow one bone: off by %.2f" % off)
            for i in moved:
                if bone(i) == group:
                    step = take(new["verts"][i], old["verts"][i])
                    struct.pack_into(kind, b, first + i * stride, *(p + dot(r, step) for p, r in zip(raw(i), m)))
                    count += 1
        blocks[at[n]] = bytes(b)
        changed.add(at[n])
    return changed, count


def write(piece, model, out, parts, shins, bones):
    base = Nif(model)
    blocks = [bytes(block_of(base, i)) for i in range(len(base.blocks))]
    names, strings, kept = [b[0] for b in base.blocks], list(base.strings), len(base.blocks)
    vanilla = place["posed"](model, bones)
    changed = set()
    if piece == "helmet":
        changed = {chop(blocks, names, s, range(len(s["tris"])), which=n) for n, s in enumerate(vanilla)}
        point = next(i for i, b in enumerate(blocks) if b"p-Headlamp" in b)
        bowl["move_lamp"].__globals__["BONE"] = "Chest"
        blocks[point] = bowl["move_lamp"](blocks[point], place["to_bone"](bones["Chest"], LAMP))
        changed.add(point)
    if piece in ("lleg", "rleg"):
        changed, count = tuck(blocks, names, vanilla, shins)
        print("   %d shin points tucked in" % count)
    if piece[1:] in PATCHES:                               # the T-51's own strips: out of its shape, back in as one of ours
        which, own = max(enumerate(vanilla), key=lambda q: len(q[1]["tris"]))
        found = patches(own["verts"], own["tris"], *PATCHES[piece[1:]])
        for at, mine in zip(PATCHES[piece[1:]][1], found):
            if at == FOOT[0]:
                v, across = own["verts"], 2 * math.copysign(FOOT[1], own["verts"][own["tris"][mine[0]][0]][0])
                twin = [(across - v[i][0], v[i][1], v[i][2]) for n in mine for i in own["tris"][n]]
                outer = [n for n, t in enumerate(own["tris"]) if len(set(t)) == 3 and all(min(math.dist(v[i], q) for q in twin) < 0.3 for i in t)]
                if len(outer) != len(mine):
                    raise SystemExit("FAIL: the foot's outer line does not match its inner one")
                mine += outer
        changed = changed | {chop(blocks, names, own, sorted({n for mine in found for n in mine}), which=which)}
        for mine in found:
            held = {tuple(own["weights"][i]) for n in mine for i in own["tris"][n]}
            if len(held) != 1 or len(next(iter(held))) != 1:
                raise SystemExit("FAIL: a gold patch hangs on more than one bone")
            bone = own["bones"][next(iter(held))[0][0]]
            parts = parts + [((0, (dict(own, of=(base, own["name"]), gold=True), [own["tris"][n] for n in mine])), bone)]
            print("   %d of the T-51's triangles on %s in gold" % (len(mine), bone))
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    groups = {}                                            # one new shape per game material and bone
    for (_, (shape, tris)), bone in parts:
        if "of" in shape:
            src, name = shape["of"]
            v, t, bent = carry(shape, tris, bones[bone])
        else:
            src, name = shape["like"][1][0]["of"]
            v, t = made_up(shape, tris, bones[bone])
        shader = shape_data(src, name)["shader"]
        look = src.string(struct.unpack_from("<i", block_of(src, shader), 4)[0]).lower()
        if shape.get("gold"):
            look = gilded(look)
        g = groups.setdefault((look, bone), [src, name, shader, [], []])
        start = len(g[3])
        g[3] += v
        g[4] += [tuple(start + i for i in tri) for tri in t]
    added = []
    for number, ((look, bone), (src, name, shader_at, verts, tris)) in enumerate(groups.items()):
        shader = bytearray(block_of(src, shader_at))
        if src.blocks[shader_at][0] != "BSLightingShaderProperty" or struct.unpack_from("<I", shader, 8)[0] != 0 or len(verts) > 65535:
            raise SystemExit("FAIL: %s is not a plain textured shape" % name)
        first, textures = len(blocks), struct.unpack_from("<i", shader, 40)[0]
        if src.blocks[textures][0] != "BSShaderTextureSet":
            raise SystemExit("FAIL: %s has an unexpected shader layout" % name)
        struct.pack_into("<i", shader, 12, -1)
        struct.pack_into("<i", shader, 40, first + 4)
        for spot in (4, ROOT_MATERIAL):
            old = struct.unpack_from("<i", shader, spot)[0]
            struct.pack_into("<i", shader, spot, -1 if old < 0 else string(look if spot == 4 and look.endswith("_gold.bgsm") else src.string(old)))
        f1, f2 = struct.unpack_from("<2I", shader, 16)
        struct.pack_into("<2I", shader, 16, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
        node = next(i for i in range(kept) if names[i] in NODES and base.av_object(i)[0] == bone)
        for kind, block in (("BSTriShape", shape_block(string("PAXJuggernaut:%d" % number), flags, verts, tris, first + 1, first + 3, -1)),
                            ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                            ("BSSkin::BoneData", struct.pack("<I17f", 1, *sphere([v[0] for v in verts]), 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
                            ("BSLightingShaderProperty", bytes(shader)), ("BSShaderTextureSet", bytes(block_of(src, textures)))):
            names.append(kind)
            blocks.append(block)
        added.append(first)
        print("   %-28s on %-14s %5d vertices %5d triangles" % (os.path.basename(look.replace("\\", "/")), bone, len(verts), len(tris)))
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:at] + struct.pack("<I", count + len(added)) + root[at + 4:] + ints(*added)
    save(base, blocks, names, swap(strings), out)
    check = Nif(out)
    if any(i not in changed and bytes(block_of(check, i)) != bytes(block_of(base, i)) for i in range(1, kept)):
        raise SystemExit("FAIL: a vanilla block changed")
    back = place["posed"](out, bones)
    if [q["bones"] for q in back[len(vanilla):]] != [[b] for _, b in groups]:
        raise SystemExit("FAIL: the added shapes do not read back")
    print("%s: wrote %s, %d bytes; reads back" % (piece, out, os.path.getsize(out)))


def first_person(model, out):
    """The plain T-51's first-person arm, in the suit's paint."""
    nif = Nif(model)
    painted = swap(list(nif.strings))
    if painted == list(nif.strings):
        raise SystemExit("FAIL: %s has no material to paint" % model)
    save(nif, [bytes(block_of(nif, i)) for i in range(len(nif.blocks))], [b[0] for b in nif.blocks], painted, out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mods")
    ap.add_argument("outdir")
    ap.add_argument("--only", default=",".join(PIECES))
    args = ap.parse_args()
    sys.argv = ["full.py", "dry", "dry=1"] + C9
    m = runpy.run_path(os.path.join(HERE, "juggernaut_scratch", "full.py"))
    m["VENT"], m["RIV"] = 13, 14
    bones = place["skeleton"](ws["mock"]["PA"] + "skeleton.nif")
    parts = {p: [] for p in PIECES}
    for part in m["kit"]:
        piece, bone = home(part, m)
        parts[piece] += [(q, bone) for q in split(part, piece)]
    for piece in args.only.split(","):
        shins = [p[1][0] for p in m["suit"] if p[0] == m["SUIT"] and {"lleg": "LLeg", "rleg": "RLeg"}.get(piece, "-") in p[1][0]["name"]]
        write(piece, os.path.join(args.mods, "pa_t51_%s.nif" % piece), os.path.join(args.outdir, "Juggernaut%s.nif" % PIECES[piece]), parts[piece], shins, bones)
        if piece in ("larm", "rarm"):
            first_person(os.path.join(args.mods, "pa_t51_%s_1st.nif" % piece), os.path.join(args.outdir, "Juggernaut%s_1st.nif" % PIECES[piece]))


if __name__ == "__main__":
    main()
