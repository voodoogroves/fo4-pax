#!/usr/bin/env python3
"""Merge parts into the base game's T-45 arms: the Super T45 arms. Standard library.

  python3 -I writesuper.py MESHES OUT.nif SHIELD.nif          the left arm: the placed gauntlet shield
  python3 -I writesuper.py MESHES OUT.nif --piece right       the right arm: bladed helmet and wrist wrap
  python3 -I writesuper.py MESHES OUT_1st.nif --first [--piece right]    the first-person arm: green only
  python3 -I writesuper.py MESHES OUT.nif --piece lleg        the left leg: Cage Helmet knee guard, cloth wraps
  python3 -I writesuper.py MESHES OUT.nif --piece rleg        the right leg: a chain-link band round the shin, cloth wrap

MESHES is the extracted game meshes (it holds actors/powerarmor/characterassets/ and
actors/supermutant/characterassets/). SHIELD.nif is what `placeshield.py --mounts --write` makes
for the T-45 left arm (the super mutant Heavy Gauntlet's plate, two mount blocks, all weighted to
LArm_ForeArm1 in that bone's coordinates). The right arm's two parts are placed as the mockup
(`mock_t45.py`, owner's pick of 2026-12-01) has them: the Super Mutant Bladed Helmet on the shoulder,
leaning outward so its blade runs along the upper arm, and a ragged cloth wrap near the wrist.
The vanilla arm's blocks are kept byte for byte; new blocks are added after them and the root node
gains their children, as writeleg.py does for junk. The arm's material name becomes our green one
(makegreen.py). The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import random
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
place = runpy.run_path(os.path.join(HERE, "placeshield.py"))
Nif, NODES, ints, block_of = claw["Nif"], claw["NODES"], claw["ints"], claw["block_of"]
NODE_HEAD, ROOT_MATERIAL, SKINNED_FLAG = claw["NODE_HEAD"], claw["ROOT_MATERIAL"], claw["SKINNED_FLAG"]
shape_data, carried, sphere = claw["shape_data"], claw["carried"], claw["sphere"]
SKINNED = claw["SKINNED_LAYOUT"]
header_parts, shape_block = shield["header_parts"], leg["shape_block"]
VERTEX_COLOURS = leg["VERTEX_COLOURS"]
MODS = "actors/powerarmor/characterassets/mods/"
ARMS = {"left": "pa_t45_larm", "right": "pa_t45_rarm", "lleg": "pa_t45_lleg", "rleg": "pa_t45_rleg", "torso": "pa_t45_body", "helm": "pa_t45_helmet"}
LEFT_FOREARM = "LArm_ForeArm1"
GREENS = {"materials\\actors\\powerarmor\\t45arm01.bgsm": "materials\\PAX\\PA_T45_Super.bgsm",       # from makegreen.py
          "materials\\actors\\powerarmor\\t45leg01.bgsm": "materials\\PAX\\PA_T45_SuperLeg.bgsm",
          "materials\\actors\\powerarmor\\t45body01.bgsm": "materials\\PAX\\PA_T45_SuperBody.bgsm",
          "materials\\actors\\powerarmor\\t45helmet01.bgsm": "materials\\PAX\\PA_T45_SuperHelmet.bgsm"}
SHAPE_REFS = NODE_HEAD + 16          # skin, shader, alpha references in a shape block
HELMET = "actors/supermutant/characterassets/smhat2.nif"
CLOTH_SPLIT = 2                      # times each triangle of borrowed cloth is cut in four before it is fitted
N = 48                               # angular steps when measuring an outline
SINK = 3.0                           # how far the helmet is slid into the shoulder (the mockup had 0.5)
CHOP_MARGIN = 0.5                    # arm triangles this close under the helmet's inner surface go too
GRIND_AT = "inner"                   # where the helmet is ground off: "inner" the pauldron's end by the head, "x" its outer end,
                                     # "z" its lower end, None not at all
GRIND = 0.0                          # the helmet is cut this far past the pauldron's end
DISC = (18.0, 6.0, 126.0)            # the pauldron's bolted disc by the neck, which stays
SHOULDER = "R_Pauldron"              # the bone the helmet rides: it moves with the shoulder pad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("shield", nargs="?")
    ap.add_argument("--piece", choices=("left", "right", "lleg", "rleg", "torso", "helm"), default="left")
    ap.add_argument("--first", action="store_true", help="the first-person arm: only the green look")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    if args.piece in ("lleg", "rleg", "torso", "helm") and args.first:
        raise SystemExit("the legs and the torso have no first-person model")
    if not args.first and bool(args.shield) != (args.piece == "left"):
        raise SystemExit("give a shield model with --piece left (and only then)")
    arm = Nif(os.path.join(meshes, MODS + ARMS[args.piece] + ("_1st" if args.first else "") + ".nif"))
    donor = Nif(args.shield) if args.shield and not args.first else None
    blocks = [bytes(block_of(arm, i)) for i in range(len(arm.blocks))]
    names = [b[0] for b in arm.blocks]
    strings = list(arm.strings)
    same = [i for i, s in enumerate(strings) if s.lower() in GREENS]    # the case differs by file
    if not same:
        raise SystemExit("FAIL: the piece's material name is not as expected: %s" % strings)
    for i in same:                                # a piece may use two (the helmet does); only the names move
        strings[i] = GREENS[strings[i].lower()]
    kept = len(blocks)
    chopped = {}                           # block number -> (triangles kept, triangles before), for the vanilla shapes we cut
    node_of = {arm.av_object(i)[0]: i for i in range(kept) if names[i] in NODES}
    children, expected, added = [], [], []

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    if donor:                                      # the left arm's shield, as written by placeshield
        kinds = [b[0] for b in donor.blocks]
        if kinds[2:] != ["BSSubIndexTriShape", "BSSkin::Instance", "BSSkin::BoneData",
                         "BSLightingShaderProperty", "BSShaderTextureSet"]:
            raise SystemExit("FAIL: unexpected blocks in the shield model: %s" % kinds)
        first = len(blocks)
        shape, _, data, shader, textures = (bytearray(block_of(donor, i)) for i in range(2, 7))
        struct.pack_into("<i", shape, 0, string("PAXSuperShield:0"))
        struct.pack_into("<3i", shape, SHAPE_REFS, first + 1, first + 3, -1)
        skin = ints(0, first + 2) + struct.pack("<I", 1) + ints(node_of[LEFT_FOREARM]) + struct.pack("<I", 0)
        refs = []
        for at in (4, ROOT_MATERIAL):          # the shader's two string references
            old = struct.unpack_from("<i", shader, at)[0]
            text = donor.string(old) if old >= 0 else None
            struct.pack_into("<i", shader, at, -1 if text is None else string(text))
            refs.append(text)
        expected.append(tuple(refs))
        struct.pack_into("<i", shader, 40, first + 4)
        for kind, body in zip(kinds[2:], (shape, skin, data, shader, textures)):
            names.append(kind)
            blocks.append(bytes(body))
        children.append(first)

    def add(label, bone, vertices, tris, source, shader_at, alpha_at, clear=0):
        """Append one skinned shape on `bone`, with a copy of another model's shader."""
        node = node_of[bone]
        shader = block_of(source, shader_at)
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and source.blocks[textures][0] != "BSShaderTextureSet") or \
                struct.unpack_from("<Ii", shader, 8) != (0, -1):
            raise SystemExit("unexpected shader layout")
        refs = []
        for at in (4, ROOT_MATERIAL):          # every string reference must point into the new table
            old = struct.unpack_from("<i", shader, at)[0]
            text = source.string(old) if old >= 0 else None
            if text is not None and text.lower() in GREENS:
                text = GREENS[text.lower()]            # the piece's own shader: ours is the green one
            struct.pack_into("<i", shader, at, -1 if text is None else string(text))
            refs.append(text)
        expected.append(tuple(refs))
        struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
        struct.pack_into("<I", shader, 20, struct.unpack_from("<I", shader, 20)[0] & ~clear)
        first = len(blocks)
        struct.pack_into("<i", shader, 40, first + 4 if textures >= 0 else -1)
        if len(vertices) > 65535:
            raise SystemExit("too many vertices")
        centre = sphere([v[0] for v in vertices])
        alpha_block = first + (5 if textures >= 0 else 4) if alpha_at >= 0 else -1
        vanilla_shape = next(i for i, n in enumerate(names) if n.endswith("TriShape"))
        flags = struct.unpack_from("<I", blocks[vanilla_shape], 12)[0]
        new = [("BSTriShape", shape_block(string("PAXSuper%s:%d" % (label, len(added))), flags, vertices, tris,
                                          first + 1, first + 3, alpha_block)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSLightingShaderProperty", bytes(shader))]
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(source, textures))))
        if alpha_at >= 0:
            alpha = block_of(source, alpha_at)
            name, extra, controller = struct.unpack_from("<iIi", alpha)
            if source.blocks[alpha_at][0] != "NiAlphaProperty" or (extra, controller) != (0, -1):
                raise SystemExit("unexpected alpha settings")
            struct.pack_into("<i", alpha, 0, -1 if name < 0 else string(source.string(name)))
            new.append(("NiAlphaProperty", bytes(alpha)))
        for kind, body in new:
            names.append(kind)
            blocks.append(body)
        children.append(first)
        added.append((first, bone, len(vertices), len(tris)))
        print("%s on %s: %d vertices, %d triangles, %s" % (label, bone, len(vertices), len(tris), refs[0]))

    if args.piece == "right" and not args.first:
        skeleton = place["skeleton"](os.path.join(meshes, "actors/powerarmor/characterassets/skeleton.nif"))
        arm_shapes = place["posed"](os.path.join(meshes, MODS + "pa_t45_rarm.nif"), skeleton)
        info = {}
        helmet(meshes, skeleton, arm_shapes, add, info=info)
        borrow(meshes, skeleton, "RArm_ForeArm1", [place["to_bone"](skeleton["RArm_ForeArm1"], p) for p in surface_points(arm_shapes)],
               "smrags2_arms.nif", lambda m, l: m[0] > 20, "RArm_ForeArm1", (0.5, 1.0), 27.0, add, "Wraps")
        liner(meshes, skeleton, arm, arm_shapes, info, add)
        plug(arm, arm_shapes, info, add)
        cut = covered(arm_shapes[0], info)
        loose = shards(arm_shapes[0], cut)
        print("%d more shoulder triangles are loose pieces the chop left; the disc stays" % len(loose))
        cut |= loose
        at, kept_tris = chop(blocks, names, arm_shapes[0], cut)
        chopped[at] = (kept_tris, len(arm_shapes[0]["tris"]))
        print("chopped %d of %d shoulder armor triangles the helmet sits in" % (len(cut), len(arm_shapes[0]["tris"])))

    if args.piece in ("lleg", "rleg"):
        skeleton = place["skeleton"](os.path.join(meshes, "actors/powerarmor/characterassets/skeleton.nif"))
        leg_shapes = place["posed"](os.path.join(meshes, MODS + ARMS[args.piece] + ".nif"), skeleton)
        points = leg_points(leg_shapes[0])
        calf = ("L" if args.piece == "lleg" else "R") + "Leg_Calf"
        if args.piece == "lleg":
            knee_guard(meshes, skeleton, points, calf, add)
            borrow(meshes, skeleton, calf, [place["to_bone"](skeleton[calf], p) for p in points],
                   "smrags1_lower.nif", lambda m, l: m[0] < 0 and m[2] < 46, calf, (0.12, 0.85), 42.0, add, "Boot")
        else:
            chain_band(meshes, skeleton, calf, points, add)
            borrow(meshes, skeleton, calf, [place["to_bone"](skeleton[calf], p) for p in points],
                   "smrags1_lower.nif", lambda m, l: m[0] > 0 and m[2] < 46, calf, (0.0, 0.85), 42.0, add, "Boot")

    if args.piece == "helm":
        skeleton = place["skeleton"](os.path.join(meshes, "actors/powerarmor/characterassets/skeleton.nif"))
        helm_shapes = place["posed"](os.path.join(meshes, MODS + ARMS["helm"] + ".nif"), skeleton)
        source, shape, data, where = cowl_load(meshes)
        if HELM_CLEANUP:
            snip, drop = helm_cleanup(meshes, skeleton, helm_shapes, where, [tuple(t) for t in shape["tris"]])
        else:
            snip, drop = {}, set()
        for si, remove in snip.items():                 # helmet bits that stick out of the fur
            at, kept_tris = chop(blocks, names, helm_shapes[si], remove, si)
            chopped[at] = (kept_tris, len(helm_shapes[si]["tris"]))
        cowl(meshes, skeleton, add, source, shape, data, where, drop)
    if args.piece == "torso":
        skeleton = place["skeleton"](os.path.join(meshes, "actors/powerarmor/characterassets/skeleton.nif"))
        body_shapes = place["posed"](os.path.join(meshes, MODS + ARMS["torso"] + ".nif"), skeleton)
        chest_plate(meshes, skeleton, body_shapes, add)
        waistcloth(meshes, skeleton, add)

    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    if children:
        blocks[0] = root[:at] + struct.pack("<I", count + len(children)) + root[at + 4:] + ints(*children)

    (before, after), _ = header_parts(arm.d)
    types = list(dict.fromkeys(names))
    out = bytearray(before + struct.pack("<I", len(blocks)) + after)
    out += struct.pack("<H", len(types))
    for t in types:
        out += struct.pack("<I", len(t)) + t.encode()
    out += struct.pack("<%dH" % len(names), *(types.index(t) for t in names))
    out += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    out += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        out += struct.pack("<I", len(s)) + s.encode("latin1")
    out += struct.pack("<I", 0)                           # no groups
    for b in blocks:
        out += b
    end = arm.blocks[-1][1] + arm.blocks[-1][2]
    out += arm.d[end:]                                    # the vanilla footer
    with open(args.out, "xb") as f:
        f.write(out)

    # Read it back: vanilla blocks untouched, every string reference inside the table.
    check = Nif(args.out)
    for i in range(1, kept):
        if i in chopped:                                 # only its triangle list may shrink
            keep_tris, before = chopped[i]
            was, now = bytes(block_of(arm, i)), bytes(block_of(check, i))
            nverts, = struct.unpack_from("<H", was, NODE_HEAD + 40)
            stride = (struct.unpack_from("<Q", was, NODE_HEAD + 28)[0] & 0xF) * 4
            first = NODE_HEAD + 46
            vb = nverts * stride
            tris_was = {struct.unpack_from("<3H", was, first + vb + 6 * j) for j in range(before)}
            tris_now = [struct.unpack_from("<3H", now, first + vb + 6 * j) for j in range(len(keep_tris))]
            if now[first:first + vb] != was[first:first + vb] or tris_now != keep_tris or not set(tris_now) <= tris_was:
                raise SystemExit("FAIL: block %d is not the vanilla shape with triangles removed" % i)
        elif bytes(block_of(check, i)) != bytes(block_of(arm, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    if check.strings[:len(arm.strings)] != strings[:len(arm.strings)]:
        raise SystemExit("FAIL: vanilla strings moved")
    found = []
    for i, (kind, offset, _) in enumerate(check.blocks):
        if kind == "BSLightingShaderProperty" and i >= kept:
            refs = [struct.unpack_from("<i", check.d, offset + a)[0] for a in (4, ROOT_MATERIAL)]
            if any(not -1 <= r < len(check.strings) for r in refs):
                raise SystemExit("FAIL: shader %d has a string reference outside the table" % i)
            found.append(tuple(check.strings[r] if r >= 0 else None for r in refs))
    if found != expected:
        raise SystemExit("FAIL: shader names read back wrong: %s" % found)
    print("wrote %s, %d bytes; vanilla arm intact, %d part(s) added; strings %s"
          % (args.out, len(out), len(children), expected))


def helmet(meshes, skeleton, arm_shapes, add, scale=1.6, lean=48.0, sink=SINK, info=None, grind_at=GRIND_AT):
    """The Super Mutant Bladed Helmet, seated on the shoulder and leaning out so its blade runs along
    the upper arm: the mockup's pauldron(), whose numbers the owner picked."""
    a = math.radians(lean)
    up, side, fwd = (math.sin(a), 0.0, math.cos(a)), (math.cos(a), 0.0, -math.sin(a)), (0.0, 1.0, 0.0)
    at = (28.0, -6.0, 130.0)
    far = 0.0
    for q in arm_shapes:
        for v in q["verts"]:
            d = [v[k] - at[k] for k in range(3)]
            if abs(sum(d[k] * side[k] for k in range(3))) < 5 and abs(d[1]) < 6:
                far = max(far, sum(d[k] * up[k] for k in range(3)))
    seat = [at[k] + up[k] * (far - sink) for k in range(3)]
    suit = lambda v: tuple(seat[k] + scale * (side[k] * v[1] - fwd[k] * v[0] + up[k] * (v[2] + 2.0)) for k in range(3))
    source = Nif(os.path.join(meshes, HELMET))
    shape = next(iter(source.shapes()))
    data = shape_data(source, shape["name"])
    if data["desc"] != SKINNED or tuple(data["local"][1]) != (1, 0, 0, 0, 1, 0, 0, 0, 1):
        raise SystemExit("FAIL: the helmet's layout is not as expected")
    part = {"used": list(range(len(shape["verts"]))), "source": shape,
            "fn": lambda v: place["to_bone"](skeleton[SHOULDER], suit(v))}
    vertices = carried(part, data, lambda p: p)
    tris = [tuple(t) for t in shape["tris"]]
    # Ground flat where the T-45 pauldron ends: GRIND_AT "inner" at its end by the head.
    positions = [suit(v) for v in shape["verts"]]
    before = len(tris)
    pad = [v for q in arm_shapes for t in q["tris"] for i in t for v in (q["verts"][i],)
           if place["dominant"](q, i) == SHOULDER]
    if grind_at == "x":
        vertices, positions, tris = clip(vertices, positions, tris, max(v[0] for v in pad) + GRIND, 0, True)
    elif grind_at == "inner":
        vertices, positions, tris = clip(vertices, positions, tris, min(v[0] for v in pad) - GRIND, 0, False)
    elif grind_at == "z":
        vertices, positions, tris = clip(vertices, positions, tris, min(v[2] for v in pad) - GRIND, 2, False)
    print("helmet ground off at the pauldron's %s end: %d of %d triangles remain" % (grind_at, len(tris), before))
    check_facing(vertices, tris, "helmet")
    if info is not None:                           # for the cut the helmet makes in the arm
        info.update(verts=positions, tris=tris, up=up, side=side, fwd=fwd, vertices=vertices)
    shape_at = next(i for i, b in enumerate(source.blocks)
                    if b[0].endswith("TriShape") and source.av_object(i)[0] == shape["name"])
    alpha_at = struct.unpack_from("<i", source.d, source.av_object(shape_at)[2] + 24)[0]
    add("Helmet", SHOULDER, vertices, tris, source, data["shader"], alpha_at)


def clip(vertices, positions, tris, limit, axis=0, below=True):
    """Cut the helmet flat at suit coordinate `axis` = limit and keep the lower side (`below`) or the upper one. Triangles that cross the plane are
    cut along it (new points blend position, texture and directions), so the edge is straight and closed."""
    out_v, out_p, mapped, cache, out_t = [], [], {}, {}, []

    def take(i):
        if i not in mapped:
            mapped[i] = len(out_v)
            out_v.append(vertices[i])
            out_p.append(positions[i])
        return mapped[i]

    def cross(i, j):
        key = (min(i, j), max(i, j))
        if key not in cache:
            a, b = positions[i][axis] - limit, positions[j][axis] - limit
            f = a / (a - b)
            mix = lambda u, v: tuple(u[k] + (v[k] - u[k]) * f for k in range(3))
            unit = lambda v: tuple(c / (math.sqrt(sum(x * x for x in v)) or 1.0) for c in v)
            (pa, ua, na, ta, ba), (pb, ub, nb, tb, bb) = vertices[i], vertices[j]
            uv = struct.pack("<2e", *(x + (y - x) * f for x, y in zip(struct.unpack("<2e", ua), struct.unpack("<2e", ub))))
            cache[key] = len(out_v)
            out_v.append((mix(pa, pb), uv, unit(mix(na, nb)), unit(mix(ta, tb)), unit(mix(ba, bb))))
            out_p.append(mix(positions[i], positions[j]))
        return cache[key]

    for t in tris:
        inside = [(positions[i][axis] <= limit) == below for i in t]
        if all(inside):
            out_t.append(tuple(take(i) for i in t))
        elif any(inside):
            ring = []                                  # the polygon left of the plane, in order
            for n in range(3):
                i, j = t[n], t[(n + 1) % 3]
                if inside[n]:
                    ring.append(take(i))
                if inside[n] != inside[(n + 1) % 3]:
                    ring.append(cross(i, j))
            out_t += [(ring[0], ring[k], ring[k + 1]) for k in range(1, len(ring) - 1)]
    return out_v, out_p, out_t


def covered(shape, info, margin=CHOP_MARGIN):
    """Numbers of the arm's triangles the helmet swallows: under its footprint (looking along its up)
    and above its inner surface there, within `margin`."""
    up, side, fwd = info["up"], info["side"], info["fwd"]
    flat = lambda p: (sum(p[k] * side[k] for k in range(3)), sum(p[k] * fwd[k] for k in range(3)))
    height = lambda p: sum(p[k] * up[k] for k in range(3))
    cover = [(tuple(flat(info["verts"][i]) for i in t), tuple(height(info["verts"][i]) for i in t)) for t in info["tris"]]
    boxes = [(min(p[0] for p in t), max(p[0] for p in t), min(p[1] for p in t), max(p[1] for p in t)) for t, _ in cover]

    def lowest(pt):
        low = None
        for b, (t, hs) in zip(boxes, cover):
            if not (b[0] <= pt[0] <= b[1] and b[2] <= pt[1] <= b[3]):
                continue
            (ax, ay), (bx, by), (cx, cy) = t
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-12:
                continue
            l1 = ((by - cy) * (pt[0] - cx) + (cx - bx) * (pt[1] - cy)) / d
            l2 = ((cy - ay) * (pt[0] - cx) + (ax - cx) * (pt[1] - cy)) / d
            if l1 >= 0 and l2 >= 0 and l1 + l2 <= 1:
                h = l1 * hs[0] + l2 * hs[1] + (1 - l1 - l2) * hs[2]
                low = h if low is None else min(low, h)
        return low
    out = set()
    for n, t in enumerate(shape["tris"]):
        c = tuple(sum(shape["verts"][i][k] for i in t) / 3 for k in range(3))
        low = lowest(flat(c))
        if low is not None and height(c) > low - margin:
            out.add(n)
    return out


PLUG_DENSITY = 0.004
LINER_DENSITY = 0.004               # texture distance per model unit, as the metal on the Scrappy pieces
LINER_FILL = 6                       # cells the liner reaches into a gap in the helmet
LINER_GAP = 1.0                      # how far under the helmet's inner surface the liner lies
LINER_STEPS = (64, 30)               # grid round the helmet's axis, and from its top down to the rim
LINER_SPREAD = 160.0                 # degrees down from the top the liner reaches


def liner(meshes, skeleton, arm, arm_shapes, info, add):
    """A smooth dome of the arm's own green metal just under the helmet, so the helmet's slots and open
    underside show metal and not the sky. Rays from inside the bowl find its inner surface; the dome is
    that surface pulled in by LINER_GAP, with the slots filled from their neighbours."""
    up, side, fwd = info["up"], info["side"], info["fwd"]
    pts = info["verts"]
    ctr = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
    ctr = [ctr[k] - 3.0 * up[k] for k in range(3)]
    tris = [tuple(pts[i] for i in t) for t in info["tris"]]
    mounts = runpy.run_path(os.path.join(HERE, "mounts.py"))
    n_round, n_down = LINER_STEPS
    radius = {}
    for a in range(n_round):
        theta = 2 * math.pi * a / n_round
        for b in range(n_down + 1):
            phi = math.radians(LINER_SPREAD) * b / n_down
            d = tuple(math.sin(phi) * (math.cos(theta) * side[k] + math.sin(theta) * fwd[k]) + math.cos(phi) * up[k]
                      for k in range(3))
            hits = mounts["hits"](ctr, d, tris)
            radius[a, b] = min(h[0] for h in hits) if hits else None
    # Fill gaps (the slots) from their neighbours, but only two cells out from the helmet: the dome must not
    # grow past its rim. Then each point keeps the smallest radius near it, so the dome stays under the helmet.
    for _ in range(LINER_FILL):
        fill = {}
        for (a, b), r in radius.items():
            if r is None:
                near = [radius[(a + da) % n_round, b + db] for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))
                        if 0 <= b + db <= n_down and radius[(a + da) % n_round, b + db] is not None]
                if near:
                    fill[a, b] = sum(near) / len(near)
        radius.update(fill)
    low = {}
    for (a, b), r in radius.items():
        if r is not None:
            around = [radius[(a + da) % n_round, b + db] for da in (-1, 0, 1) for db in (-1, 0, 1)
                      if 0 <= b + db <= n_down and radius[(a + da) % n_round, b + db] is not None]
            low[a, b] = min(around) - LINER_GAP

    def at(a, b):
        theta = 2 * math.pi * a / n_round
        phi = math.radians(LINER_SPREAD) * b / n_down
        d = tuple(math.sin(phi) * (math.cos(theta) * side[k] + math.sin(theta) * fwd[k]) + math.cos(phi) * up[k]
                  for k in range(3))
        r = low[a % n_round, b]
        return tuple(ctr[k] + d[k] * r for k in range(3)), d
    # The texture: a flat projection round one spot of the arm's own metal, near the helmet.
    shape = next(iter(arm.shapes()))
    data = shape_data(arm, shape["name"])
    near = min(range(len(arm_shapes[0]["verts"])), key=lambda i: math.dist(arm_shapes[0]["verts"][i], ctr))
    anchor = info["anchor"] = struct.unpack_from("<2e", data["vertices"][near], 8)
    vertices, tris_out = [], []
    for a in range(n_round):
        for b in range(n_down):
            corner = [(a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)]
            if any(((ca % n_round), cb) not in low for ca, cb in corner):
                continue                                  # beyond where the helmet reaches
            quad = []
            for ca, cb in corner:
                p, d = at(ca, cb)
                local = place["to_bone"](skeleton[SHOULDER], p)
                u = (p[0] * side[0] + p[1] * side[1] + p[2] * side[2]) * LINER_DENSITY
                v = (p[0] * fwd[0] + p[1] * fwd[1] + p[2] * fwd[2]) * LINER_DENSITY
                normal = place["to_bone"](skeleton[SHOULDER], tuple(p[k] + d[k] for k in range(3)))
                normal = tuple(normal[k] - local[k] for k in range(3))
                quad.append((local, struct.pack("<2e", anchor[0] + u, anchor[1] + v), claw["unit"](normal)))
            base = len(vertices)
            for local, uv, normal in quad:
                tangent = claw["unit"](claw["cross"](normal, (0.0, 0.0, 1.0)) if abs(normal[2]) < 0.9
                                       else claw["cross"](normal, (0.0, 1.0, 0.0)))
                vertices.append((local, uv, normal, tangent, claw["cross"](normal, tangent)))
            tris_out += [(base, base + 2, base + 1), (base, base + 3, base + 2)]
    base = len(vertices)           # both faces: the same dome again, facing inward
    vertices += [(p, uv, tuple(-c for c in n), t, b) for p, uv, n, t, b in vertices]
    tris_out += [(base + a, base + c, base + b) for a, b, c in tris_out[:len(tris_out)]]
    check_facing(vertices[:base], tris_out[:len(tris_out) // 2], "liner")
    shader_at = next(i for i, b in enumerate(arm.blocks) if b[0] == "BSLightingShaderProperty")
    add("Liner", SHOULDER, vertices, tris_out, arm, shader_at, -1)


PLUG_MAX = 24                        # holes in the helmet with at most this many edges get a plug
PLUG_DEPTH = 1.0                     # how far behind the plate a plug sits


def plug(arm, arm_shapes, info, add):
    """Close the helmet's small holes (its windows and rivet holes) with patches of the arm's own metal, set a
    little behind the plate. The big opening, where the helmet was ground off, stays open."""
    vertices, tris = info["vertices"], info["tris"]
    weld, canon = [], {}
    for p in vertices:
        weld.append(canon.setdefault(tuple(round(c, 3) for c in p[0]), len(canon)))
    edges = {}
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            a, b = weld[a], weld[b]
            edges.setdefault((min(a, b), max(a, b)), []).append(1)
    ring = {}
    for (a, b), uses in edges.items():
        if len(uses) == 1:
            ring.setdefault(a, []).append(b)
            ring.setdefault(b, []).append(a)
    where, normal_of = {}, {}
    for v, p in zip(weld, vertices):
        where[v] = p[0]
        normal_of.setdefault(v, []).append(p[2])
    shape = next(iter(arm.shapes()))
    data = shape_data(arm, shape["name"])
    seen, out_v, out_t, count = set(), [], [], 0
    for start in ring:
        if start in seen:
            continue
        loop, prev, at = [start], None, start
        seen.add(start)
        while True:                                   # walk round the hole
            nxt = [n for n in ring[at] if n != prev]
            if not nxt or nxt[0] == start or nxt[0] in seen:
                break
            prev, at = at, nxt[0]
            loop.append(at)
            seen.add(at)
        if len(loop) < 3 or len(loop) > PLUG_MAX or any(len(ring[v]) != 2 for v in loop):
            continue
        pts = [where[v] for v in loop]
        centre = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
        out = claw["unit"](tuple(sum(n[k] for v in loop for n in normal_of[v]) for k in range(3)))
        centre = tuple(centre[k] - out[k] * PLUG_DEPTH for k in range(3))
        # a flat texture round the hole: any two directions square to the way out
        t1 = claw["unit"](claw["cross"](out, (0.0, 0.0, 1.0)) if abs(out[2]) < 0.9 else claw["cross"](out, (0.0, 1.0, 0.0)))
        t2 = claw["cross"](out, t1)
        anchor = info["anchor"]                       # the liner's spot of the arm's own metal
        for n in range(len(loop)):
            tri = [centre, pts[n], pts[(n + 1) % len(loop)]]
            facing = claw["dot"](claw["cross"](claw["sub"](tri[1], tri[0]), claw["sub"](tri[2], tri[0])), out)
            if facing < 0:
                tri = [tri[0], tri[2], tri[1]]
            base = len(out_v)
            for p in tri:
                uv = struct.pack("<2e", anchor[0] + PLUG_DENSITY * sum(p[k] * t1[k] for k in range(3)),
                                 anchor[1] + PLUG_DENSITY * sum(p[k] * t2[k] for k in range(3)))
                out_v.append((p, uv, out, t1, t2))
            out_t.append((base, base + 1, base + 2))
        count += 1
    if not out_t:
        raise SystemExit("FAIL: no holes found to plug")
    base = len(out_v)                                 # both faces
    out_v += [(p, uv, tuple(-c for c in n), t, b) for p, uv, n, t, b in out_v]
    out_t += [(base + a, base + c, base + b) for a, b, c in out_t]
    print("plugged %d holes in the helmet" % count)
    shader_at = next(i for i, b in enumerate(arm.blocks) if b[0] == "BSLightingShaderProperty")
    add("Plug", SHOULDER, out_v, out_t, arm, shader_at, -1)


# ---- The legs ----

CAGE_LOW, CAGE_HIGH, CAGE_TORN = 22.0, 39.5, 2.5     # the chain-link band's heights, and how far its top is torn down
CHAIN_SOURCE, CHAIN_SHAPE = leg["CHAIN_SOURCE"], leg["CHAIN_SHAPE"]
COLUMNS, ROWS, DENSITY = leg["COLUMNS"], leg["ROWS"], leg["DENSITY"]
KNEE_SCALE = 1.1                     # the Cage Helmet, as a knee guard
KNEE_OUT = 0.35                      # how much of its depth stands out in front of the knee


def leg_points(shape):
    """Points spread over the leg's surface, in suit coordinates."""
    out = []
    for t in shape["tris"]:
        a, b, c = (shape["verts"][i] for i in t)
        out += [tuple(a[k] + (b[k] - a[k]) * i / 4 + (c[k] - a[k]) * j / 4 for k in range(3))
                for i in range(5) for j in range(5 - i)]
    return out






def knee_guard(meshes, skeleton, points, bone, add):
    """The Super Mutant Cage Helmet on the knee: its dome stands out in front, its open end against the leg."""
    source = Nif(os.path.join(meshes, "actors/supermutant/characterassets/smhat4.nif"))
    shape = next(iter(source.shapes()))
    data = shape_data(source, shape["name"])
    if data["desc"] != SKINNED or tuple(data["local"][1]) != (1, 0, 0, 0, 1, 0, 0, 0, 1):
        raise SystemExit("FAIL: the cage helmet's layout is not as expected")
    low = [min(v[k] for v in shape["verts"]) for k in range(3)]
    high = [max(v[k] for v in shape["verts"]) for k in range(3)]
    mid = [(low[k] + high[k]) / 2 for k in range(3)]
    knee_z = place["to_model"](skeleton[bone], (0, 0, 0))[2]
    near = [v for v in points if abs(v[2] - knee_z) < 3]
    front = max(v[1] for v in near)
    cx = (min(v[0] for v in near) + max(v[0] for v in near)) / 2
    depth = (high[2] - low[2]) * KNEE_SCALE
    centre = (cx, front - depth / 2 + KNEE_OUT * depth, knee_z)

    def suit(v):                              # the helmet's up goes forward, its open end toward the leg
        u = [(v[k] - mid[k]) * KNEE_SCALE for k in range(3)]
        return (centre[0] + u[0], centre[1] + u[2], centre[2] - u[1])
    part = {"used": list(range(len(shape["verts"]))), "source": shape,
            "fn": lambda v: place["to_bone"](skeleton[bone], suit(v))}
    vertices = carried(part, data, lambda p: p)
    tris = [tuple(t) for t in shape["tris"]]
    check_facing(vertices, tris, "knee guard")
    shape_at = next(i for i, b in enumerate(source.blocks)
                    if b[0].endswith("TriShape") and source.av_object(i)[0] == shape["name"])
    alpha_at = struct.unpack_from("<i", source.d, source.av_object(shape_at)[2] + 24)[0]
    add("Knee", bone, vertices, tris, source, data["shader"], alpha_at)


def chain_band(meshes, skeleton, bone, points, add):
    """A band of chain links round the shin, torn along its top: the Overboss leg's chain-link look."""
    harness = leg["harness"]
    flat = [(p[0], p[1]) for p in points if CAGE_LOW - 1.6 < p[2] < CAGE_HIGH + 1.6]
    middle = ((min(x for x, _ in flat) + max(x for x, _ in flat)) / 2,
              (min(y for _, y in flat) + max(y for _, y in flat)) / 2)

    def reach(z, angle):                      # how far the taut line round the leg is, that way
        line = harness["loop"]([(p[0], p[1]) for p in points if abs(p[2] - z) < 1.8])
        dx, dy = math.cos(angle), math.sin(angle)
        for (x0, y0), (x1, y1) in zip(line, line[1:] + line[:1]):
            ex, ey = x1 - x0, y1 - y0
            det = ex * dy - ey * dx
            if abs(det) < 1e-9:
                continue
            t = (ex * (y0 - middle[1]) - ey * (x0 - middle[0])) / det
            s = (dx * (y0 - middle[1]) - dy * (x0 - middle[0])) / det
            if t > 0 and -1e-6 <= s <= 1 + 1e-6:
                return t + 0.55
        raise SystemExit("FAIL: the chain band found no leg that way")
    to_bone = lambda p: place["to_bone"](skeleton[bone], p)
    grid = []
    for i in range(ROWS):
        row = []
        for k in range(COLUMNS + 1):          # the last column repeats the first, for the texture seam
            angle = 2 * math.pi * (k % COLUMNS) / COLUMNS
            torn = CAGE_HIGH - CAGE_TORN * (0.5 + 0.5 * math.sin((k % COLUMNS) * 2 * math.pi * 3 / COLUMNS))     # three gentle tears
            z = CAGE_LOW + (torn - CAGE_LOW) * i / (ROWS - 1)
            r = reach(z, angle)
            row.append((middle[0] + r * math.cos(angle), middle[1] + r * math.sin(angle), z))
        grid.append(row)
    vertices, tris = [], []
    for i, row in enumerate(grid):
        run = 0.0
        for k, p in enumerate(row):
            if k:
                run += math.dist(p, row[k - 1])
            along = claw["unit"](claw["sub"](row[(k + 1) % COLUMNS], row[(k - 1) % COLUMNS]))
            down = claw["unit"](claw["sub"](grid[max(i - 1, 0)][k], grid[min(i + 1, ROWS - 1)][k]))
            out = claw["unit"](claw["cross"](along, claw["sub"]((0.0, 0.0, 0.0), down)))
            if claw["dot"](out, (p[0] - middle[0], p[1] - middle[1], 0.0)) < 0:
                out = tuple(-c for c in out)
            origin = to_bone(p)
            dirs = [claw["unit"](claw["sub"](to_bone(tuple(p[k2] + d[k2] for k2 in range(3))), origin))
                    for d in (out, along, down)]
            vertices.append((origin, struct.pack("<2e", run * DENSITY, (CAGE_HIGH - p[2]) * DENSITY), *dirs))
    wide = COLUMNS + 1
    for i in range(ROWS - 1):
        for k in range(COLUMNS):
            a = i * wide + k
            tris += [(a, a + 1, a + wide + 1), (a, a + wide + 1, a + wide)]
    chain = Nif(os.path.join(meshes, CHAIN_SOURCE))
    chain_at = next(i for i, b in enumerate(chain.blocks)
                    if b[0].endswith("TriShape") and chain.av_object(i)[0] == CHAIN_SHAPE)
    chain_shader, chain_alpha = struct.unpack_from("<2i", chain.d, chain.av_object(chain_at)[2] + 20)
    add("Chains", bone, vertices, tris, chain, chain_shader, chain_alpha, VERTEX_COLOURS)


def surface_points(shapes):
    """Points spread over the shapes' surfaces, in suit coordinates."""
    out = []
    for s in shapes:
        for t in s["tris"]:
            a, b, c = (s["verts"][i] for i in t)
            out += [tuple(a[k] + (b[k] - a[k]) * i / 4 + (c[k] - a[k]) * j / 4 for k in range(3))
                    for i in range(5) for j in range(5 - i)]
    return out


def bone_outline(points, x):
    """The outline of points (in a bone's coordinates, x along the bone) round x: the middle, and the radius at N angles."""
    near = [q for q in points if abs(q[0] - x) < 1.6]
    cy = (min(q[1] for q in near) + max(q[1] for q in near)) / 2
    cz = (min(q[2] for q in near) + max(q[2] for q in near)) / 2
    r = [0.0] * N
    for q in near:
        n = int((math.atan2(q[2] - cz, q[1] - cy) % (2 * math.pi)) / (2 * math.pi) * N) % N
        r[n] = max(r[n], math.hypot(q[1] - cy, q[2] - cz))
    for n in range(N):
        if not r[n]:
            r[n] = max(r[(n - 1) % N], r[(n + 1) % N], 3.0)
    return cy, cz, r


def borrow(meshes, skeleton, pa_bone, points, source_name, pick, sm_bone, span, pa_length, add, label, grow=1.5):
    """Wear part of a super mutant model on a power armor bone: the part's triangles `pick` chooses, fitted
    bone to bone (stretched to the bone's length and girth, then pushed out of the armor), in the model's own
    cloth. `points` are the armor's surface in that bone's coordinates; `span` keeps only that part of the
    super mutant bone's length (as fractions), `pa_length` is the armor bone's matching length."""
    sm = place["skeleton"](os.path.join(meshes, "actors/supermutant/characterassets/skeleton.nif"))
    path = os.path.join(meshes, "actors/supermutant/characterassets/" + source_name)
    source = Nif(path)
    shape = place["posed"](path, sm)[0]
    data = shape_data(source, shape["name"])
    if data["desc"] != SKINNED or tuple(data["local"][1]) != (1, 0, 0, 0, 1, 0, 0, 0, 1):
        raise SystemExit("FAIL: %s is not laid out as expected" % source_name)
    ends = {"RArm_ForeArm1": "RArm_Hand", "LLeg_Calf": "LLeg_Foot", "RLeg_Calf": "RLeg_Foot"}
    length = place["to_bone"](sm[sm_bone], place["to_model"](sm[ends[sm_bone]], (0, 0, 0)))[0]
    local = [place["to_bone"](sm[sm_bone], v) for v in shape["verts"]]
    chosen = []
    for t in shape["tris"]:
        m = tuple(sum(shape["verts"][i][k] for i in t) / 3 for k in range(3))
        l = tuple(sum(local[i][k] for i in t) / 3 for k in range(3))
        if pick(m, l) and (span is None or span[0] * length <= l[0] <= span[1] * length):
            chosen.append(tuple(t))
    if not chosen:
        raise SystemExit("FAIL: nothing of %s was picked" % source_name)
    used = sorted({i for t in chosen for i in t})
    kx = pa_length / length
    src_r = sum(math.hypot(local[i][1], local[i][2]) for i in used) / len(used)
    xs = [local[i][0] * kx for i in used]
    out_r = sum(sum(bone_outline(points, min(max(x, 1.0), pa_length - 1.0))[2]) / N
                for x in (min(xs), (min(xs) + max(xs)) / 2, max(xs))) / 3
    kr = max(0.8, min(3.0, out_r / src_r * 1.05))
    print("%s: %d triangles of %s, stretched x%.2f along and x%.2f round" % (label, len(chosen), source_name, kx, kr))

    seen = {}

    def outline(x):                           # measured once for each quarter unit along the bone
        key = round(x * 4)
        if key not in seen:
            seen[key] = bone_outline(points, key / 4)
        return seen[key]

    def fit(v):
        x, y, z = place["to_bone"](sm[sm_bone], v)
        x *= kx
        at = min(max(x, 2.0), pa_length - 2.0)
        cy, cz, r = outline(at)
        y, z = cy + kr * y, cz + kr * z
        d = math.hypot(y - cy, z - cz)
        f = (math.atan2(z - cz, y - cy) % (2 * math.pi)) / (2 * math.pi) * N
        i = int(f) % N
        # The largest the armor reaches in this direction, a little around it and a little above and below.
        need = max(max(rows[(i + k) % N] for k in range(-2, 3)) for rows in (r, outline(at - 2.0)[2],
                                                                           outline(at + 2.0)[2])) + grow
        if d < need:                              # never inside the armor
            y, z = cy + (y - cy) * need / max(d, 1e-6), cz + (z - cz) * need / max(d, 1e-6)
        return (x, y, z)
    # Cut the triangles finer first: a big triangle can sag inside the armor between its pushed-out corners.
    index = {old: n for n, old in enumerate(used)}
    positions, raw, tris = leg["split"]([shape["verts"][i] for i in used], [data["vertices"][i] for i in used],
                                        [tuple(index[i] for i in t) for t in chosen], CLOTH_SPLIT)
    part = {"used": list(range(len(positions))), "source": {"verts": positions}, "fn": fit}
    vertices = carried(part, {"local": data["local"], "vertices": raw}, lambda p: p)
    check_facing(vertices, tris, label, 0.6)             # cloth with rope bands: some faces look the other way; a flipped part would be far lower
    shape_at = next(i for i, b in enumerate(source.blocks)
                    if b[0].endswith("TriShape") and source.av_object(i)[0] == shape["name"])
    alpha_at = struct.unpack_from("<i", source.d, source.av_object(shape_at)[2] + 24)[0]
    add(label, pa_bone, vertices, tris, source, data["shader"], alpha_at)



PLATE_SCALE, PLATE_ROLL, PLATE_MID = 0.82, 7.0, 114.0     # the mockup's chest plate: scale, roll in degrees, height (raised 4 from the mockup's 110)
PLATE_FIT = 0.95                     # how much of the chest's raised parts the plate clears (1 = all of it; the mockup's 0.76 lets the highest bits poke through)
WAIST_BACK, WAIST_FRONT, WAIST_SIDES = 62.0, 76.0, 84.0   # how low the cloth hangs at the back, at the front (short, to clear the thighs) and at the sides
WAIST_SIDE = 11.0                    # how far from the middle the front and back flaps reach before the sides start
WAIST_WIDEN, WAIST_GROW, WAIST_SPLIT = 1.04, 1.0, 1   # the mockup's waistcloth fit; times each triangle is cut in four


COWL_SCALE, COWL_LIFT = 1.08, -1.5   # the mockup's bearskin cowl: scale about the head, and how far it is raised (the mockup's 6 sat too high)
CHEST_FRONT = 5.0                    # the cowl's fur is only cut in front of this (suit y): the chest, not the back of the neck
# The helmet cleanup (snip the helmet bit at the top right; cut the fur over the hoses and under the left pauldron) is off:
# in game the cowl looked best without it (the owner's call, 2026-12-01). helm_cleanup() stays for when it is wanted again.
HELM_CLEANUP = False
SNIP_X, SNIP_Z, SNIP_PAST = 5.0, 143.0, 0.3   # helmet triangles this far right and high, and this far past the fur, are cut away
FUR_CLEAR = 1.4                      # fur this close to a hose (over it) or the pauldron (under it) is cut away
HOSE_X, HOSE_Z = 8.0, 141.0          # the vent hoses: this far to either side, and this low
COWL_TUCK = 0.0                      # fur this close to the chest plate's edges, in front, is cut away so it hangs behind and beside the plate
COWL_ABOUT = (0.0, -1.5, 142.0)


def cowl_load(meshes):
    """The bear head cowl's shape in the Far Harbor Bearskin Outfit's model, and where each of its points lies on the suit."""
    path = os.path.join(meshes, "dlc03/armor/erikson/erikson.nif")
    source = Nif(path)
    shape = next(q for q in source.shapes() if "hat" in q["name"].lower())
    data = shape_data(source, shape["name"])
    if data["desc"] != SKINNED or tuple(data["local"][1]) != (1, 0, 0, 0, 1, 0, 0, 0, 1):
        raise SystemExit("FAIL: the cowl's layout is not as expected")
    where = [tuple(COWL_ABOUT[k] + (v[k] - COWL_ABOUT[k]) * COWL_SCALE + (COWL_LIFT if k == 2 else 0.0) for k in range(3))
             for v in shape["verts"]]
    return source, shape, data, where


def near_side(samples, centres, d, outside):
    """Numbers of the `centres` within d of a sample ((point, outward direction) pairs) and on the chosen side of it:
    outside (over the surface) or inside (under it). A grid of d-sized cells keeps it quick."""
    cells = {}
    for p, n in samples:
        cells.setdefault(tuple(int(c // d) for c in p), []).append((p, n))
    out = set()
    for k, c in enumerate(centres):
        base = tuple(int(x // d) for x in c)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for p, n in cells.get((base[0] + dx, base[1] + dy, base[2] + dz), ()):
                        if math.dist(c, p) <= d:
                            side = sum((c[i] - p[i]) * n[i] for i in range(3))
                            if (side >= -0.3) if outside else (side <= 0.2):
                                out.add(k)
    return out


def helm_cleanup(meshes, skeleton, helm_shapes, where, ctris):
    """Where the T-45 helmet and the cowl cut into each other. A helmet bit at the top right that really sticks out of the
    fur is snipped. The fur that covers a vent hose is cut away, so the hose shows in front of the fur. The fur that
    comes through the left pauldron (under its surface) is cut away. Fur that merely lies on something stays."""
    mounts = runpy.run_path(os.path.join(HERE, "mounts.py"))
    fur = [tuple(where[i] for i in t) for t in ctris]
    centre = (0.0, -1.5, 141.0)
    unit = lambda v: tuple(c / (math.sqrt(sum(x * x for x in v)) or 1.0) for c in v)
    snip, hoses = {}, []
    for si, s in enumerate(helm_shapes):
        for n, t in enumerate(s["tris"]):
            a, b, c = (s["verts"][i] for i in t)
            h = tuple((a[k] + b[k] + c[k]) / 3 for k in range(3))
            d = tuple(h[k] - centre[k] for k in range(3))
            r = math.sqrt(sum(x * x for x in d))
            hits = mounts["hits"](centre, tuple(x / r for x in d), fur)
            if not hits or r <= max(x[0] for x in hits) - 0.2:
                continue                                   # inside the fur, or in the opening the face shows through
            past = r - max(x[0] for x in hits)
            if h[0] >= SNIP_X and h[2] >= SNIP_Z and past > SNIP_PAST:
                snip.setdefault(si, set()).add(n)          # the bit at the top of the helmet, on its right, that really sticks out
            elif abs(h[0]) >= HOSE_X and h[2] <= HOSE_Z and h[1] >= 2.0:
                normal = unit(claw["cross"](claw["sub"](b, a), claw["sub"](c, a)))
                if sum(normal[k] * d[k] for k in range(3)) < 0:
                    normal = tuple(-x for x in normal)     # away from the head
                hoses += [(p, normal) for p in (a, b, c, h)]
    # The left pauldron: the vanilla T-45 left arm's pad, with each sample's direction away from the pad's middle.
    arm_path = os.path.join(meshes, MODS + "pa_t45_larm.nif")
    raw = []
    for s in place["posed"](arm_path, skeleton):
        for t in s["tris"]:
            if all(place["dominant"](s, i) == "L_Pauldron" for i in t):
                a, b, c = (s["verts"][i] for i in t)
                raw += [tuple(a[k] + (b[k] - a[k]) * i / 3 + (c[k] - a[k]) * j / 3 for k in range(3))
                        for i in range(4) for j in range(4 - i)]
    mid = tuple(sum(p[k] for p in raw) / len(raw) for k in range(3))
    pad = [(p, unit(tuple(p[k] - mid[k] for k in range(3)))) for p in raw]
    centres = [tuple(sum(where[i][k] for i in t) / 3 for k in range(3)) for t in ctris]
    by_hose = near_side(hoses, centres, FUR_CLEAR, True)
    by_pad = near_side(pad, centres, FUR_CLEAR, False)
    print("helmet cleanup: %s snipped; fur cut: %d over the hoses, %d through the left pauldron"
          % ({si: len(v) for si, v in snip.items()}, len(by_hose), len(by_pad)))
    return snip, by_hose | by_pad


def cowl(meshes, skeleton, add, source, shape, data, where, drop=()):
    """The Far Harbor Super Mutant Bearskin Outfit's bear head cowl, over the T-45 helmet: the mockup's cowl(), set lower
    than the mockup had it, with the fur that would hang across the chest plate cut away so it tucks behind and hangs
    beside the plate, and with `drop` (fur that meets the helmet's hoses or the pauldron) cut away too. Only the model is
    used, so the player need not have the outfit; it keeps the outfit's own look."""
    _, plate_q, _, _, plate_used, put = plate_setup(meshes)
    plate = [put(plate_q["verts"][i]) for i in plate_used]
    x0, x1, top = min(p[0] for p in plate) - COWL_TUCK, max(p[0] for p in plate) + COWL_TUCK, max(p[2] for p in plate) + COWL_TUCK
    kept = []
    for n, t in enumerate(shape["tris"]):
        x, y, z = (sum(where[i][k] for i in t) / 3 for k in range(3))
        if n in drop or (x0 <= x <= x1 and z <= top and y > CHEST_FRONT):    # across the plate, or meeting a hose
            continue
        kept.append(tuple(t))
    used = sorted({i for t in kept for i in t})
    index = {old: n for n, old in enumerate(used)}
    print("cowl: %d of %d triangles kept" % (len(kept), len(shape["tris"])))
    suit = lambda v: tuple(COWL_ABOUT[k] + (v[k] - COWL_ABOUT[k]) * COWL_SCALE + (COWL_LIFT if k == 2 else 0.0) for k in range(3))
    part = {"used": used, "source": shape, "fn": lambda v: place["to_bone"](skeleton["HEAD"], suit(v))}
    vertices = carried(part, data, lambda p: p)
    tris = [tuple(index[i] for i in t) for t in kept]
    check_facing(vertices, tris, "cowl", 0.6)
    shape_at = next(i for i, b in enumerate(source.blocks)
                    if b[0].endswith("TriShape") and source.av_object(i)[0] == shape["name"])
    alpha_at = struct.unpack_from("<i", source.d, source.av_object(shape_at)[2] + 24)[0]
    add("Cowl", "HEAD", vertices, tris, source, data["shader"], alpha_at)


def plate_setup(meshes):
    """The Heavy Armor's front plate: its source, the super mutant shape, the triangles that make it, their vertices, and
    how the mockup places a point of it (scale, roll, height)."""
    sm = place["skeleton"](os.path.join(meshes, "actors/supermutant/characterassets/skeleton.nif"))
    path = os.path.join(meshes, "actors/supermutant/characterassets/smarmor2_torso.nif")
    source = Nif(path)
    q = place["posed"](path, sm)[0]
    data = shape_data(source, q["name"])
    if data["desc"] != SKINNED or tuple(data["local"][1]) != (1, 0, 0, 0, 1, 0, 0, 0, 1):
        raise SystemExit("FAIL: the heavy armor's layout is not as expected")
    groups = sorted(place["nifpreview"]["loose_parts"](q), key=len, reverse=True)
    main = groups[5]
    box = lambda g: [(min(q["verts"][i][k] for t in g for i in t), max(q["verts"][i][k] for t in g for i in t)) for k in range(3)]
    lo, hi = zip(*box(main))
    keep = list(main)
    for g in groups:                       # the bolts and edges that sit inside the plate's own bounds
        if g is not main and all(lo[k] - 1.5 <= b[0] and b[1] <= hi[k] + 1.5 for k, b in enumerate(box(g))):
            keep += g
    mid = [(lo[k] + hi[k]) / 2 for k in range(3)]
    c, sn = math.cos(math.radians(PLATE_ROLL)), math.sin(math.radians(PLATE_ROLL))

    def put(u):
        x, y, z = ((u[k] - mid[k]) * PLATE_SCALE for k in range(3))
        return (x * c + z * sn, y, -x * sn + z * c + PLATE_MID)
    return source, q, data, keep, sorted({i for t in keep for i in t}), put


def chest_plate(meshes, skeleton, body_shapes, add):
    """The Super Mutant Heavy Armor's front plate, on the chest: the mockup's chest(), seated on the T-45's front."""
    source, q, data, keep, used, put = plate_setup(meshes)
    # How far forward to move it so it rests on the T-45's chest: the front of the body against the plate's back.
    front, inner = {}, {}
    for s in body_shapes:
        for t in s["tris"]:
            a, b, d = (s["verts"][i] for i in t)
            for i in range(7):
                for j in range(7 - i):
                    pt = tuple(a[k] + (b[k] - a[k]) * i / 6 + (d[k] - a[k]) * j / 6 for k in range(3))
                    key = (int(pt[0] // 2.5), int(pt[2] // 2.5))
                    front[key] = max(front.get(key, -99), pt[1])
    for i in used:
        x, y, z = put(q["verts"][i])
        key = (int(x // 2.5), int(z // 2.5))
        inner[key] = min(inner.get(key, 99), y)
    # How far forward each height needs the plate so it rests on the body there: the plate bends to follow the
    # body's profile from the chest to the belly, instead of standing off at one fixed distance.
    rows = {}
    for k in inner:
        if k in front:
            rows.setdefault(k[1], []).append(front[k] - inner[k])
    need = {z: sorted(g)[min(int(len(g) * PLATE_FIT), len(g) - 1)] for z, g in rows.items()}
    zs = sorted(need)
    smooth = {z: sum(need[w] for w in zs if abs(w - z) <= 1) / sum(1 for w in zs if abs(w - z) <= 1) for z in zs}

    def forward(z):                        # linear between the rows' heights (2.5 each), flat beyond the ends
        f = z / 2.5 - 0.5
        lo = min(max(int(math.floor(f)), zs[0]), zs[-1])
        hi = min(lo + 1, zs[-1])
        t = min(max(f - lo, 0.0), 1.0)
        return smooth[lo] * (1 - t) + smooth[hi] * t
    print("chest plate: %d triangles, forward from %.1f (belly) to %.1f (chest)"
          % (len(keep), min(smooth.values()), max(smooth.values())))
    part = {"used": used, "source": q,
            "fn": lambda v: place["to_bone"](skeleton["Chest"], (lambda p: (p[0], p[1] + forward(p[2]), p[2]))(put(v)))}
    vertices = carried(part, data, lambda p: p)
    index = {old: n for n, old in enumerate(used)}
    tris = [tuple(index[i] for i in t) for t in keep]
    check_facing(vertices, tris, "chest plate", 0.6)
    shape_at = next(i for i, b in enumerate(source.blocks)
                    if b[0].endswith("TriShape") and source.av_object(i)[0] == q["name"])
    alpha_at = struct.unpack_from("<i", source.d, source.av_object(shape_at)[2] + 24)[0]
    add("Plate", "Chest", vertices, tris, source, data["shader"], alpha_at)


def waistcloth(meshes, skeleton, add):
    """The Super Mutant Waistcloth, hanging from the hips: a long back, a shorter front and short sides: the mockup's waistcloth(), its cloth
    pushed out round the body and legs so nothing sinks in, with the triangles cut finer first."""
    sm = place["skeleton"](os.path.join(meshes, "actors/supermutant/characterassets/skeleton.nif"))
    path = os.path.join(meshes, "actors/supermutant/characterassets/smrags1_lower.nif")
    source = Nif(path)
    q = place["posed"](path, sm)[0]
    data = shape_data(source, q["name"])
    if data["desc"] != SKINNED or tuple(data["local"][1]) != (1, 0, 0, 0, 1, 0, 0, 0, 1):
        raise SystemExit("FAIL: the waistcloth's layout is not as expected")
    def low(t):                           # the lowest this part of the skirt is allowed to hang
        x, y = (sum(q["verts"][i][k] for i in t) / 3 for k in (0, 1))
        if abs(x) >= WAIST_SIDE:
            return WAIST_SIDES
        return WAIST_FRONT if y > 0 else WAIST_BACK
    # Only the skirt itself: the rope loops, vine and skulls hung on it are thin, separate pieces that the body fit
    # would twist (a rope was left poking out behind), so they stay off.
    groups = place["nifpreview"]["loose_parts"](q)
    height = lambda g: max(q["verts"][i][2] for t in g for i in t) - min(q["verts"][i][2] for t in g for i in t)
    skirt = {tuple(t) for t in max(groups, key=height)}
    chosen = [tuple(t) for t in q["tris"] if tuple(t) in skirt and sum(q["verts"][i][2] for i in t) / 3 >= low(t)]
    # The body the cloth must clear: torso, legs and frame, without the arms, in the pose it will be worn in.
    solid = []
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    for name in ("mods/pa_t45_body.nif", "mods/pa_t45_lleg.nif", "mods/pa_t45_rleg.nif", "frame.nif"):
        for s in place["posed"](os.path.join(pa, name), skeleton):
            for t in s["tris"]:
                if any(place["dominant"](s, i).startswith(("LArm", "RArm")) for i in t):
                    continue
                a, b, d = (s["verts"][i] for i in t)
                solid += [tuple(a[k] + (b[k] - a[k]) * i / 5 + (d[k] - a[k]) * j / 5 for k in range(3))
                          for i in range(6) for j in range(6 - i)]
    M, H = 40, 3.0
    hull = {}
    for v in solid:
        key = (int((math.atan2(v[1], v[0]) % (2 * math.pi)) / (2 * math.pi) * M) % M, int(v[2] // H))
        hull[key] = max(hull.get(key, 0.0), math.hypot(v[0], v[1]))

    def fit(v):
        x, y, z = v[0] * WAIST_WIDEN, v[1] * WAIST_WIDEN, v[2]
        n = int((math.atan2(y, x) % (2 * math.pi)) / (2 * math.pi) * M) % M
        need = max(hull.get(((n + a) % M, int(z // H) + b), 0.0) for a in (-1, 0, 1) for b in (-1, 0, 1)) + WAIST_GROW
        r = math.hypot(x, y)
        if r < need and r > 1e-6:                      # the cloth goes out round the body, and flares a little
            extra = need + 0.06 * r - r
            x, y = x * (r + extra) / r, y * (r + extra) / r
        return place["to_bone"](skeleton["Pelvis"], (x, y, z))
    used = sorted({i for t in chosen for i in t})
    index = {old: n for n, old in enumerate(used)}
    positions, raw, tris = leg["split"]([q["verts"][i] for i in used], [data["vertices"][i] for i in used],
                                        [tuple(index[i] for i in t) for t in chosen], WAIST_SPLIT)
    print("waistcloth: %d triangles of the skirt, cut to %d" % (len(chosen), len(tris)))
    part = {"used": list(range(len(positions))), "source": {"verts": positions}, "fn": fit}
    vertices = carried(part, {"local": data["local"], "vertices": raw}, lambda p: p)
    check_facing(vertices, tris, "waistcloth", 0.6)
    shape_at = next(i for i, b in enumerate(source.blocks)
                    if b[0].endswith("TriShape") and source.av_object(i)[0] == q["name"])
    alpha_at = struct.unpack_from("<i", source.d, source.av_object(shape_at)[2] + 24)[0]
    add("Waistcloth", "Pelvis", vertices, tris, source, data["shader"], alpha_at)


def shards(shape, cut, near=8.0):
    """Pieces of the pauldron left loose by the chop: whole connected groups of the shoulder pad that are
    not the bolted disc. Thin torn sheets read badly, so they go too."""
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    left = [n for n in range(len(shape["tris"])) if n not in cut]
    for n in left:
        t = shape["tris"][n]
        for v in t[1:]:
            parent[find(v)] = find(t[0])
    groups = {}
    for n in left:
        groups.setdefault(find(shape["tris"][n][0]), []).append(n)
    gone = set()
    for group in groups.values():
        if place["dominant"](shape, shape["tris"][group[0]][0]) != SHOULDER:
            continue
        centre = [sum(shape["verts"][i][k] for n in group for i in shape["tris"][n]) / (3 * len(group)) for k in range(3)]
        if math.dist(centre, DISC) > near:
            gone.update(group)
    return gone


def chop(blocks, names, shape, remove, which=0):
    """Take the triangles `remove` out of the vanilla arm's shape block, as if the armor had been hacked
    away to fit the helmet. Vertices stay as they are; the triangle list and segments are rewritten."""
    at = [i for i, n in enumerate(names) if n == "BSSubIndexTriShape"][which]
    b = blocks[at]
    ntris, = struct.unpack_from("<I", b, NODE_HEAD + 36)
    nverts, size = struct.unpack_from("<HI", b, NODE_HEAD + 40)
    desc, = struct.unpack_from("<Q", b, NODE_HEAD + 28)
    first = NODE_HEAD + 46
    faces = first + nverts * (desc & 0xF) * 4
    if faces + ntris * 6 != first + size:
        raise SystemExit("FAIL: the arm's shape block is not laid out as expected")
    old = [struct.unpack_from("<3H", b, faces + 6 * i) for i in range(ntris)]
    if old != [tuple(t) for t in shape["tris"]]:
        raise SystemExit("FAIL: the arm's triangles are not the ones the preview reads")
    segments = lambda total, k: struct.pack("<3I", total, k, k) + b"".join(
        struct.pack("<IIiI", 0, total if j == k - 1 else 0, -1, 0) for j in range(k))
    k = struct.unpack_from("<I", b, first + size + 4)[0]       # all the triangles sit in the last segment
    if b[first + size:] != segments(ntris, k):
        raise SystemExit("FAIL: the arm's segments are not the all-in-the-last pattern: %s" % b[first + size:].hex())
    keep = [t for i, t in enumerate(old) if i not in remove]
    n = len(keep)
    new = bytearray(b[:faces]) + b"".join(struct.pack("<3H", *t) for t in keep) + segments(n, k)
    struct.pack_into("<I", new, NODE_HEAD + 36, n)
    struct.pack_into("<I", new, NODE_HEAD + 42, size - 6 * len(remove))
    blocks[at] = bytes(new)
    return at, keep


def check_facing(vertices, tris, label, least=0.9):
    facing = sum(claw["dot"](claw["cross"](claw["sub"](vertices[b][0], vertices[a][0]),
                                           claw["sub"](vertices[c][0], vertices[a][0])),
                             tuple(sum(vertices[i][2][k] for i in (a, b, c)) for k in range(3))) > 0
                 for a, b, c in tris)
    print("%s: triangles facing with their normals: %d of %d" % (label, facing, len(tris)))
    if facing < least * len(tris):
        raise SystemExit("winding disagrees with the normals")




if __name__ == "__main__":
    main()
