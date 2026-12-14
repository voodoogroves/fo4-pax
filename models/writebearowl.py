#!/usr/bin/env python3
"""Write the Pack Bear-Boar-Bird right arm: the X-01's right arm with the mockup's fur and flat feathers merged in. Standard library.

  python3 -I writebearowl.py MESHES OUT.nif [--density N] [--seed N]

MESHES is the build's extracted folder (it holds actors/powerarmor/characterassets, from
"Fallout4 - Meshes.ba2"); the Pack meshes come from MESHES/meshes/dlc04/armor/pack (Nuka-World; build.sh extracts them).
The vanilla arm's blocks are kept byte for byte and new ones added after them, as writeleg.py does:
the cards the mockup (mockup_bearowl.py) lays on the red forearm, the blue dome and the purple
elbow piece become fur shapes, and the cards it hangs over the orange band and the green piece
become feather shapes, each shape wholly weighted to one arm bone, with the Pack's own shader,
textures and alpha test copied from the source shape. All cards sharing a bone are one shape.
The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import random
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PACK = os.path.expanduser("~/Games/pax-build/extracted/meshes/dlc04/armor/pack/")     # build.sh extracts it from Nuka-World
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
mock = runpy.run_path(os.path.join(HERE, "mockup_bearowl.py"))
Nif, NODES, ints, block_of, sphere = (claw[n] for n in ("Nif", "NODES", "ints", "block_of", "sphere"))
shape_data, SKINNED_FLAG, ROOT_MATERIAL, NODE_HEAD = (
    claw["shape_data"], claw["SKINNED_FLAG"], claw["ROOT_MATERIAL"], claw["NODE_HEAD"])
shape_block, header_parts, place = leg["shape_block"], shield["header_parts"], leg["place"]
loose_parts = mock["loose_parts"]
# Each arm part (mockup numbering) rides the bone that moves it.
BONE = {0: "RArm_ForeArm1", 1: "R_Pauldron", 2: "RArm_UpperArm", 3: "R_Pauldron", 4: "RArm_UpperArm_Armor"}
PIECES = {   # model, the mockup's piece name, bone for each part, parts that get fur, part that hangs feathers
    "rarm": ("actors/powerarmor/characterassets/mods/pa_x1_rarm.nif", "rarm", None, (0, 4, 1), 3, BONE),
    "larm": ("actors/powerarmor/characterassets/mods/pa_x1_larm.nif", "larm", None, (0, 4, 1), 3,
             {k: v.replace("RArm", "LArm").replace("R_P", "L_P") for k, v in BONE.items()}),
    # The back: fur over the neck cowl (part 2), feathers hanging from the top of the back plate (part 1).
    "body": ("actors/powerarmor/characterassets/mods/pa_x1_body.nif", "body", ((0.0, -8.0, 90.0), (0.0, -8.0, 150.0)),
             (2,), 1, None),
    # The legs: fur on the red shell (part 0), each card on the bone of the nearest shell vertex, so
    # the thigh and calf fur bend with the knee. No feathers; the feet get claws later.
    "lleg": ("actors/powerarmor/characterassets/mods/pa_x1_lleg.nif", "lleg", None, (0,), None, None),
    "rleg": ("actors/powerarmor/characterassets/mods/pa_x1_rleg.nif", "rleg", None, (0,), None, None),
    # The helmet: the Pack bird mask (and its feather crest) set on the face, wholly on the head bone.
    "helmet": ("actors/powerarmor/characterassets/mods/pa_x1_helmet.nif", "helmet", None, (), None, None)}
BODY_BONE = "Tank_Armor"
FRINGE_LIFT = 1.9               # how far the feathers and the fur over their tops stand off the armor
# tilt (degrees off the armor), lift, size, density for each layer of feathers, innermost first
FEATHER_LAYERS = ((3.0, 1.3, 2.0, 24.0), (14.0, 1.9, 1.9, 20.0), (27.0, 2.5, 1.7, 16.0))
# The back hangs its feathers closer to the plate: gentler angles, and none from surfaces that face up
# (those have no "down along the surface", so their feathers point straight out).
BODY_LAYERS = ((2.0, 1.3, 2.0, 24.0), (7.0, 1.7, 1.9, 20.0), (12.0, 2.1, 1.7, 16.0))
# Feathers laid back over the helmet's crown (heading: backward and a little down), in three layers.
HEAD_LAYERS = ((-9.0, 0.2, 2.0, 7.0), (-5.0, 0.4, 1.9, 6.0), (0.0, 0.7, 1.7, 5.0))   # the crown curves away, so the first layer presses in
MASK_TILT = 14.0                    # degrees the mask's top leans back
# The front collar line is an ellipse round the neck opening (centre y, radii), the angle it spans each side
# of the front, the height of its front, and the crest feathers hung from it.
COLLAR_CY, COLLAR_RX, COLLAR_RY, COLLAR_Z, COLLAR_SPAN = -4.0, 17.0, 24.0, 123.0, 80.0
COLLAR_COUNT, COLLAR_SCALE, COLLAR_LIFT = 15, 2.2, 1.8
# Arm claws: the three long blades of the Bladed Knuckles mod, laid over the back of the hand from the wrist
# (owner, 2026-12-11): the forearm bone's X runs to the hand, Z out of the back of the hand. Scale, where the
# blades start along the forearm, and their height off the bone.
BLADE_SCALE, BLADE_X, BLADE_Z = 2.2, 22.0, 6.0
BLADE_ROWS = (-4.5, 0.0, 4.5)        # across the hand (the bone's Y), one per blade
FOOT_LIFT = 1.5                 # the foot claws ride this far above where the cones were, clear of the floor
JET_OUT, JET_IN, JET_DOWN = 7.0, 9.0, 12.0   # nozzles beside the back wheel: out, in against the frame, and down (suit space)
FOOT_BLADE = (0.9, 1.0, 1.2)      # length, thickness, width scale of a foot claw's blade
LIMIT = 60000                       # vertices in one shape (the format allows 65535)


class Recorder(random.Random):
    """A random generator that remembers the card `choice` picked last."""
    last = None

    def choice(self, seq):
        pick = super().choice(seq)
        if isinstance(pick, tuple) and len(pick) == 6:      # a card, not a colour
            self.last = pick
        return pick


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--piece", choices=sorted(PIECES), default="rarm")
    ap.add_argument("--density", type=float, default=25.0)     # the "light" fur, owner 2026-12-11
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    global PACK
    PACK = os.path.join(meshes, "dlc04/armor/pack/")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    mock["PA"] = pa + "/"
    pieces = mock["suit_pieces"](bones)

    # Source models, and which of their vertices each card (as the mockup lists them) uses.
    sources = {}
    for key, file_, match, skip in (("fur", "pack_underarmor_04_m.nif", "_Fur", False),
                                    ("feather", "dlc04_zoogang_ultralightchest_02_m.nif", "UltraLightChest", True)):
        nif = Nif(PACK + file_)
        mock_cards = mock["cards_of"](PACK + file_, match, skip)
        ids = []
        for q in nif.shapes():
            if match in q["name"]:
                name = q["name"]
                for g in loose_parts(q)[1 if skip else 0:]:
                    ids.append(sorted({i for t in g for i in t}))
        # cards_of drops a card with no area; keep the two lists in step.
        if len(ids) != len(mock_cards):
            raise SystemExit("FAIL: card lists differ for " + key)
        data = shape_data(nif, name)
        at = next(i for i, b in enumerate(nif.blocks) if b[0].endswith("TriShape") and nif.av_object(i)[0] == name)
        alpha = struct.unpack_from("<i", nif.d, nif.av_object(at)[2] + 24)[0]
        sources[key] = (nif, data, alpha, mock_cards, ids)

    # Lay the cards, as the mockup does, remembering which card each copy is.
    rnd = Recorder(args.seed)
    placed = {"fur": {}, "feather": {}}            # kind -> bone -> [(card number, verts, tris)]
    current = {"rnd": rnd}

    def object_of(colour, verts, tris):
        kind = current["kind"]
        number = sources[kind][3].index(current["rnd"].last)
        centre = mock["mean"](verts)
        bone = current["bone_at"](centre) if current.get("bone_at") else current["bone"]
        out = mock["sub"](centre, mock["nearest_on"](current["axis"], centre))
        placed[kind].setdefault(bone, []).append((number, verts, tris, out))
        return None
    for fn in (mock["scatter"],):
        fn.__globals__["object_of"] = object_of
    ARM, side, fixed_axis, fur_parts, feather_part, bone_of = PIECES[args.piece]
    back_only = args.piece == "body"           # the back's cards face away from the wearer

    legs = args.piece.endswith("leg")

    def facing(m, n):
        if legs:                               # not on the inner side, where the legs meet
            return n[0] * (1 if m[0] > 0 else -1) > -0.3
        return n[1] < -0.2 if back_only else True
    for part in fur_parts:
        tris = mock["part_surface"](pieces, side, part)
        axis = fixed_axis or mock["axis_of"](tris)
        bone = BODY_BONE if back_only else None if legs else bone_of[part]
        current.update(kind="fur", bone=bone, axis=axis, bone_at=None)
        if legs:
            q, loose = pieces[side][-1]
            shell = [(q["verts"][i], place["dominant"](q, i)) for i in {i for t in loose[part] for i in t}]
            current["bone_at"] = lambda c: min(shell, key=lambda vb: sum((vb[0][k] - c[k]) ** 2 for k in range(3)))[1]
        mock["scatter"](sources["fur"][3], tris, axis, args.density * (1.3 if back_only else 1.0), 1.35, 0.5, rnd,
                        keep=facing)
    if feather_part is None:
        tris = None
    else:
        tris = mock["part_surface"](pieces, side, feather_part)
    if tris is not None:
        zs = [v[2] for t in tris for v in t]
        top = max(zs)
        span = top - min(zs)
        axis = fixed_axis or mock["axis_of"](tris)
        bone = BODY_BONE if back_only else bone_of[feather_part]
        # Feathers hang from the top 36% of the part in three layers at different angles and distances,
        # so they fan out and overlap; their own random stream keeps both arms alike. A fringe of fur
        # over the top 40% hides where they meet the armor.
        lay_rnd = Recorder(args.seed + 1)
        current.update(kind="feather", bone=bone, axis=axis, rnd=lay_rnd)
        for tilt, lift, size, density in (BODY_LAYERS if back_only else FEATHER_LAYERS):
            density *= 0.6 if back_only else 1.0
            mock["scatter"](sources["feather"][3], tris, axis, density, size, lift, lay_rnd, tilt=tilt, spin=0.55,
                            hang=True, colour=mock["FEATHERS"],
                            keep=lambda m, n, t=top, w=span: m[2] > t - 0.36 * w and facing(m, n) and (not back_only or n[2] < 0.5))
        current.update(kind="fur", rnd=rnd)
        mock["scatter"](sources["fur"][3], tris, axis, args.density * 1.6, 1.5, FRINGE_LIFT, rnd,
                        keep=lambda m, n, t=top, w=span: m[2] > t - 0.40 * w and facing(m, n))

    if args.piece == "helmet":
        q = pieces["helmet"][-1][0]
        tris = [tuple(q["verts"][i] for i in t) for t in q["tris"]]
        axis = ((0.0, 0.0, 130.0), (0.0, 0.0, 150.0))
        lay_rnd = Recorder(args.seed + 1)
        current.update(kind="feather", bone="HEAD", axis=axis, rnd=lay_rnd)
        for tilt, lift, size, density in HEAD_LAYERS:
            mock["scatter"](sources["feather"][3], tris, axis, density, size, lift, lay_rnd, tilt=tilt, spin=0.55,
                            hang=True, colour=mock["FEATHERS"], heading=(0.0, -1.0, -0.35),
                            keep=lambda m, n: m[2] > 139.0 and n[2] > 0.15 and m[1] < 6.0)
        current.update(kind="fur", rnd=rnd)          # a fringe of fur over the roots, as on the arms
        mock["scatter"](sources["fur"][3], tris, axis, args.density * 1.4, 1.4, 1.2, rnd,
                        keep=lambda m, n: m[2] > 139.0 and n[2] > 0.15 and m[1] < 6.0)

    if args.piece == "body":
        # A small fur scarf where they are rooted: fur over the front of the chest's top and the collar's sides.
        scarf = mock["part_surface"](pieces, side, 0)
        current.update(kind="fur", bone=BODY_BONE, axis=((0.0, -4.0, 100.0), (0.0, -4.0, 101.0)), bone_at=None, rnd=rnd)
        mock["scatter"](sources["fur"][3], scarf, current["axis"], args.density * 1.2, 1.5, 1.0, rnd,
                        keep=lambda m, n: m[2] > 125.0 and m[1] > -4.0 and n[2] > -0.2)

    arm = Nif(os.path.join(meshes, ARM))
    blocks = [bytes(block_of(arm, i)) for i in range(len(arm.blocks))]
    names = [b[0] for b in arm.blocks]
    strings = list(arm.strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    added, expected = [], []

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    def add(label, bone, vertices, tris, source, shader_at, alpha_at):
        """Append one skinned shape on `bone`, with a copy of the source's shader."""
        node = next(i for i in range(len(arm.blocks)) if names[i] in NODES and arm.av_object(i)[0] == bone)
        shader = block_of(source, shader_at)
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and source.blocks[textures][0] != "BSShaderTextureSet") or \
                struct.unpack_from("<Ii", shader, 8) != (0, -1):
            raise SystemExit("unexpected shader layout")
        refs = []
        for at in (4, ROOT_MATERIAL):
            old = struct.unpack_from("<i", shader, at)[0]
            text = source.string(old) if old >= 0 else None
            struct.pack_into("<i", shader, at, -1 if text is None else string(text))
            refs.append(text)
        expected.append(tuple(refs))
        struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
        first = len(blocks)
        struct.pack_into("<i", shader, 40, first + 4 if textures >= 0 else -1)
        if len(vertices) > 65535:
            raise SystemExit("too many vertices")
        centre = sphere([v[0] for v in vertices])
        alpha_block = first + (5 if textures >= 0 else 4) if alpha_at >= 0 else -1
        new = [("BSTriShape", shape_block(string("PAXBearOwl%d:0" % len(added)), shape_flags, vertices, tris,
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
        added.append((first, bone, len(vertices), len(tris)))
        print("%s on %s: %d vertices, %d triangles" % (label, bone, len(vertices), len(tris)))

    bl_nif = Nif(os.path.join(meshes, "weapons/knuckles/mod_blades.nif"))
    bq = next(q for q in bl_nif.shapes() if q["name"].endswith(":1"))
    bl_data = shape_data(bl_nif, bq["name"])
    blades = [g for g in loose_parts(bq) if len(g) == 52][:3]
    if len(blades) != 3:
        raise SystemExit("FAIL: expected three blades in mod_blades.nif")
    val = lambda b_: tuple(x / 127.5 - 1 for x in b_)
    flip = lambda v: (-v[0], -v[1], v[2])                     # blades point at the hand: turn half way round the up axis

    unit, sub, cross, dot = claw["unit"], claw["sub"], claw["cross"], claw["dot"]
    for kind in ("fur", "feather"):
        nif, data, alpha_at, _, ids = sources[kind]
        for bone, copies in placed[kind].items():
            vertices, tris = [], []
            batches = []

            def flush():
                nonlocal vertices, tris
                if tris:
                    batches.append((vertices, tris))
                vertices, tris = [], []
            for number, verts, ctris, out in copies:
                if len(vertices) + len(verts) > LIMIT:
                    flush()
                # A flat card: one normal, one direction along its first edge.
                area = (0.0, 0.0, 0.0)
                for a, b, c in ctris:
                    cr = cross(sub(verts[b], verts[a]), sub(verts[c], verts[a]))
                    area = tuple(area[k] + cr[k] for k in range(3))
                if dot(area, area) < 1e-12:
                    continue
                if dot(area, out) < 0:             # light the card from the side that faces away from the arm
                    area = tuple(-c for c in area)
                a0, b0, c0 = ctris[0]
                edge = sub(verts[b0], verts[a0])
                world = (unit(edge), unit(area))
                base = len(vertices)
                for local, old in enumerate(ids[number]):
                    raw = data["vertices"][old]
                    p = place["to_bone"](bones[bone], verts[local])
                    d = lambda v: unit(sub(place["to_bone"](bones[bone], tuple(verts[local][k] + v[k] for k in range(3))), p))
                    n, t = d(world[1]), d(world[0])
                    b = unit(cross(n, t))
                    vertices.append((p, raw[8:12], n, t, b))
                tris += [tuple(base + i for i in t) for t in ctris]
            flush()
            for part, (vs, ts) in enumerate(batches):
                add("%s%d" % (kind.upper(), part), bone, vs, ts, nif, data["shader"], alpha_at)

    if legs:
        # Claws along the front of the foot, from the mockup's cones: in the leg's own metal and
        # texture, the way writeleg.py makes its bolts, wholly on the foot bone.
        got = []
        glob = mock["scatter"].__globals__
        hook = glob["object_of"]
        glob["object_of"] = lambda colour, verts, tris: got.append((verts, tris))
        mock["claws"](pieces, side, random.Random(args.seed + 2), inset=0.1)
        glob["object_of"] = hook
        # The mockup lays four; the outermost hangs off the side of the foot (owner, 2026-12-11), so keep the three
        # that sit on it (spread evenly, which is why the middle ones no longer pile up).
        got.remove(max(got, key=lambda g: abs(mock["mean"](g[0])[0])))
        # The claws are short versions of the same Bladed Knuckles blades, in their own unpainted metal,
        # one on each laid cone's line (owner, 2026-12-11: the painted claws looked like they stretched the paint).
        foot = ("L" if side == "lleg" else "R") + "Leg_Foot"
        cv, ct = [], []
        mid = sorted(blades, key=lambda g: abs(mock["mean"]([bq["verts"][i] for t in g for i in t])[1]))[0]   # the straight middle blade
        ids = sorted({i for t in mid for i in t})
        for verts, _ in got:
            tip, ring = verts[0], verts[1:]
            root = mock["mean"](ring)
            root = (root[0], root[1], root[2] + FOOT_LIFT)
            A = (0.0, 1.0, 0.0)                            # level with the ground, pointing forward (owner, 2026-12-11)
            V = unit(cross(A, (0.0, 0.0, 1.0)))            # across the foot: the plate's thin way
            W = cross(A, V)                                # the plate's wide way, up and down
            base = len(cv)
            lay = lambda s: tuple(s[0] * A[j] + s[1] * V[j] + s[2] * W[j] for j in range(3))
            for i in ids:
                raw = bl_data["vertices"][i]
                u = flip(bq["verts"][i])
                world = tuple(root[j] + lay(((u[0] + 2.0) * FOOT_BLADE[0], u[1] * FOOT_BLADE[1], u[2] * FOOT_BLADE[2]))[j]
                              for j in range(3))
                p0 = place["to_bone"](bones[foot], world)
                dd = lambda v, world=world, p0=p0: unit(sub(place["to_bone"](bones[foot], tuple(
                    world[j] + lay(v)[j] for j in range(3))), p0))
                bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
                cv.append((p0, raw[8:12], dd(flip(val(raw[12:15]))), dd(flip(val(raw[16:19]))), dd(flip(bit))))
            ct += [tuple(base + ids.index(i) for i in t) for t in mid]
        add("CLAWS", foot, cv, ct, bl_nif, bl_data["shader"], -1)

    if args.piece in ("rarm", "larm"):
        # Three parallel copies of the straight middle blade, poking out of the end of the forearm along the
        # lower arm bone (owner, 2026-12-11): the knuckles' own blades splay, these do not.
        mid = sorted(blades, key=lambda g: abs(mock["mean"]([bq["verts"][i] for t in g for i in t])[1]))[0]
        ids = sorted({i for t in mid for i in t})
        bv, bt = [], []
        for off in BLADE_ROWS:
            base = len(bv)
            for i in ids:
                raw = bl_data["vertices"][i]
                u = flip(bq["verts"][i])
                p0 = (BLADE_X + BLADE_SCALE * (u[0] + 2.0), off + BLADE_SCALE * u[1], BLADE_Z + BLADE_SCALE * u[2])
                bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
                bv.append((p0, raw[8:12], unit(flip(val(raw[12:15]))), unit(flip(val(raw[16:19]))), unit(flip(bit))))
            bt += [tuple(base + ids.index(i) for i in t) for t in mid]
        add("BLADES", bone_of[0], bv, bt, bl_nif, bl_data["shader"], -1)
        zs = [v[0][2] for v in bv]
        print("blades x %.1f..%.1f z %.1f..%.1f" % (min(v[0][0] for v in bv), max(v[0][0] for v in bv), min(zs), max(zs)))

    if args.piece == "helmet":
        mask_nif = Nif(PACK + "dlc04_zoogang_mask02_m.nif")
        mq = next(iter(mask_nif.shapes()))
        mdata = shape_data(mask_nif, mq["name"])
        alpha_at = next(i for i, b in enumerate(mask_nif.blocks) if b[0] == "NiAlphaProperty")
        base = [mq["verts"][i] for t in loose_parts(mq)[0] for i in t]
        centre = mock["mean"](base)
        at_, scale = mock["MASK_AT"]
        head = "HEAD"
        ca, sa = math.cos(math.radians(MASK_TILT)), math.sin(math.radians(MASK_TILT))
        lean = lambda v: (v[0], v[1] * ca - v[2] * sa, v[1] * sa + v[2] * ca)       # the top leans back
        vs = []
        for i, raw in enumerate(mdata["vertices"]):
            world = lean(tuple(scale * (mq["verts"][i][k] - centre[k]) for k in range(3)))
            world = tuple(at_[k] + world[k] for k in range(3))
            p0 = place["to_bone"](bones[head], world)
            d = lambda v: unit(sub(place["to_bone"](bones[head], tuple(world[k] + lean(v)[k] for k in range(3))), p0))
            val = lambda b: tuple(x / 127.5 - 1 for x in b)
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            vs.append((p0, raw[8:12], d(val(raw[12:15])), d(val(raw[16:19])), d(bit)))
        add("MASK", head, vs, [tuple(t) for t in mq["tris"]], mask_nif, mdata["shader"], alpha_at)

    if args.piece == "body":
        # The collar: the bird mask's curved crest feathers rooted along the front collar line, hanging down
        # and out over the chest and curling in toward it (owner, 2026-12-11). One shape on the chest bone,
        # in the mask's own shader.
        mk_nif = Nif(PACK + "dlc04_zoogang_mask02_m.nif")
        mk_q = next(iter(mk_nif.shapes()))
        mk_data = shape_data(mk_nif, mk_q["name"])
        mk_alpha = next(i for i, b_ in enumerate(mk_nif.blocks) if b_[0] == "NiAlphaProperty")
        crest = loose_parts(mk_q)[1:]
        cr = random.Random(args.seed + 3)
        norm_ = lambda v: unit(v)
        cv, ct = [], []
        for k in range(COLLAR_COUNT):
            phi = math.radians(-COLLAR_SPAN + 2 * COLLAR_SPAN * (k + 0.5) / COLLAR_COUNT)
            radial = (math.sin(phi), math.cos(phi), 0.0)
            root = (COLLAR_RX * radial[0], COLLAR_CY + COLLAR_RY * radial[1], COLLAR_Z + 3.0 * math.sin(phi) ** 2)
            part = cr.choice(crest)
            ids = sorted({i for t in part for i in t})
            pts = [mk_q["verts"][i] for i in ids]
            low = sorted(pts, key=lambda p: p[2])
            r0 = mock["mean"](low[:3])
            tip = mock["mean"](low[-3:])
            a_ = unit(sub(tip, r0))
            n_ = unit(sub((0.0, 1.0, 0.0), tuple(a_[j] * a_[1] for j in range(3))))
            s_ = cross(a_, n_)
            down = unit((radial[0] * 0.5 - 0.15 * math.sin(phi), radial[1] * 0.5, -0.85))      # down, a little out
            out = unit((radial[0] * 0.3, radial[1], 0.35))
            A = down
            N = unit(sub(out, tuple(A[j] * dot(out, A) for j in range(3))))
            S = cross(A, N)
            bend = dot(sub(tip, r0), n_)
            if bend > 0:                                    # bend toward the chest, not away: turn it over its length
                N, S = tuple(-c for c in N), tuple(-c for c in S)
            grown = cr.uniform(0.9, 1.2) * COLLAR_SCALE
            turn = lambda v: tuple(A[j] * dot(v, a_) + N[j] * dot(v, n_) + S[j] * dot(v, s_) for j in range(3))
            base = len(cv)
            at0 = tuple(root[j] + COLLAR_LIFT * out[j] for j in range(3))
            where = {}
            for number, i in enumerate(ids):
                local = tuple(grown * (mk_q["verts"][i][j] - r0[j]) for j in range(3))
                wp = tuple(at0[j] + turn(local)[j] for j in range(3))
                p0 = place["to_bone"](bones[BODY_BONE], wp)
                dd = lambda v, wp=wp, p0=p0: unit(sub(place["to_bone"](bones[BODY_BONE], tuple(wp[j] + turn(v)[j] for j in range(3))), p0))
                raw = mk_data["vertices"][i]
                val = lambda b_: tuple(x / 127.5 - 1 for x in b_)
                bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
                cv.append((p0, raw[8:12], dd(val(raw[12:15])), dd(val(raw[16:19])), dd(bit)))
                where[i] = base + number
            ct += [tuple(where[i] for i in t) for t in part]
        add("COLLAR", BODY_BONE, cv, ct, mk_nif, mk_data["shader"], mk_alpha)

    if args.piece == "body":
        # The jetpack, nozzles only (the owner's set bonus gives the torso a jetpack, 2026-12-11): the two lower
        # thruster cans and their nozzle tips from the vanilla X-01 jetpack, kept where they sit on the back so
        # the fur and feathers hide the rest. The source is already in this bone's own coordinates.
        jn = Nif(os.path.join(meshes, "actors/powerarmor/characterassets/mods/jetpack_x01.nif"))
        jq = next(q for q in jn.shapes() if q["name"].startswith("Jetpack"))
        jd = shape_data(jn, jq["name"])
        jalpha = next((i for i, b_ in enumerate(jn.blocks) if b_[0] == "NiAlphaProperty"), -1)
        keep = []
        for g in loose_parts(jq):
            pts = [jq["verts"][i] for i in sorted({i for t in g for i in t})]
            if len(g) == 218 or (len(g) == 126 and max(p_[2] for p_ in pts) < 116.0):     # cans and tips
                keep.append(g)
        if len(keep) != 4:
            raise SystemExit("FAIL: expected four nozzle parts in the jetpack, found %d" % len(keep))
        jv, jt, where = [], [], {}
        for g in keep:
            side = 1.0 if sum(jq["verts"][i][0] for t in g for i in t) > 0 else -1.0
            for t in g:
                for i in t:
                    if i not in where:
                        where[i] = len(jv)
                        raw = jd["vertices"][i]
                        v_ = jq["verts"][i]                # suit space: moved out and in, then into the chest bone's frame
                        wp = (v_[0] + side * JET_OUT, v_[1] + JET_IN, v_[2] - JET_DOWN)
                        p0 = place["to_bone"](bones[BODY_BONE], wp)
                        dj = lambda v, wp=wp, p0=p0: unit(sub(place["to_bone"](
                            bones[BODY_BONE], tuple(wp[k] + v[k] for k in range(3))), p0))
                        jv.append((p0, raw[8:12], dj(val(raw[12:15])), dj(val(raw[16:19])),
                                   dj((struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1))))
            jt += [tuple(where[i] for i in t) for t in g]
        # The cans were cut from the pipe hub, so their tops are open: lid each one with a flat fan.
        for g in keep:
            if len(g) != 218:
                continue
            side = 1.0 if sum(jq["verts"][i][0] for t in g for i in t) > 0 else -1.0
            ids = sorted({i for t in g for i in t})
            shift = lambda v_: (v_[0] + side * JET_OUT, v_[1] + JET_IN, v_[2] - JET_DOWN)
            # The open end: vertices on edges used by one triangle (seams split by position), high on the can.
            seen = {}
            for t in g:
                for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                    seen.setdefault(frozenset(tuple(round(c, 2) for c in jq["verts"][i]) for i in e), []).append(e)
            lone = {i for es in seen.values() if len(es) == 1 for i in es[0]}
            rim = [i for i in sorted(lone) if jq["verts"][i][2] > 125.0]
            low = [i for i in sorted(lone) if jq["verts"][i][2] < 120.0]
            mean = lambda ii: tuple(sum(shift(jq["verts"][i])[k] for i in ii) / len(ii) for k in range(3))
            ctr, base = mean(rim), mean(low)
            axis = unit(sub(ctr, base))
            ref = unit(cross(axis, (0.0, 1.0, 0.0)))
            ref2 = cross(axis, ref)
            rim.sort(key=lambda i: math.atan2(dot(sub(shift(jq["verts"][i]), ctr), ref2),
                                              dot(sub(shift(jq["verts"][i]), ctr), ref)))
            def vert(wp, i_, up):
                p0 = place["to_bone"](bones[BODY_BONE], wp)
                dj = lambda v, wp=wp, p0=p0: unit(sub(place["to_bone"](
                    bones[BODY_BONE], tuple(wp[k] + v[k] for k in range(3))), p0))
                jv.append((p0, jd["vertices"][i_][8:12], dj(up), dj(ref), dj(ref2)))
                return len(jv) - 1
            centre_i = vert(ctr, rim[0], axis)
            ring = [vert(shift(jq["verts"][i]), i, axis) for i in rim]
            for a_, b_ in zip(ring, ring[1:] + ring[:1]):
                jt.append((centre_i, a_, b_))
        add("JETPACK", BODY_BONE, jv, jt, jn, jd["shader"], jalpha)

    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + tuple(a[0] for a in added)
    blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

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
    out += struct.pack("<I", 0)
    for b in blocks:
        out += b
    end = arm.blocks[-1][1] + arm.blocks[-1][2]
    out += arm.d[end:]
    with open(args.out, "xb") as f:
        f.write(out)

    # Read it back: the vanilla blocks untouched, every reference inside its table.
    check = Nif(args.out)
    for i in range(1, kept):
        if bytes(block_of(check, i)) != bytes(block_of(arm, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    if check.strings[:len(arm.strings)] != arm.strings:
        raise SystemExit("FAIL: vanilla strings moved")
    found = []
    for i, (kind, offset, _) in enumerate(check.blocks):
        if kind == "BSLightingShaderProperty" and i >= kept:
            refs = [struct.unpack_from("<i", check.d, offset + at_)[0] for at_ in (4, ROOT_MATERIAL)]
            if any(not -1 <= r < len(check.strings) for r in refs):
                raise SystemExit("FAIL: shader %d has a string reference outside the table" % i)
            found.append(tuple(check.strings[r] if r >= 0 else None for r in refs))
    if found != expected:
        raise SystemExit("FAIL: shader names read back wrong: %s" % found)
    originals = place["posed"](os.path.join(meshes, ARM), bones)
    shapes = place["posed"](args.out, bones)
    if len(shapes) != len(originals) + len(added):
        raise SystemExit("FAIL: expected %d shapes" % (len(originals) + len(added)))
    for shape, (_, bone, nv, nt) in zip(shapes[len(originals):], added):
        if shape["bones"] != [bone] or len(shape["tris"]) != nt or len(shape["verts"]) != nv:
            raise SystemExit("FAIL: an added shape does not read back")
    print("added %d shapes, %d triangles (vanilla %d); wrote %s, %d bytes; reads back" % (
        len(added), sum(a[3] for a in added), sum(len(q["tris"]) for q in originals), args.out, len(out)))


if __name__ == "__main__":
    main()
