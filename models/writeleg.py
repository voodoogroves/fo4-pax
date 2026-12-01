#!/usr/bin/env python3
"""Write a Scrappy leg, torso or bladed arm: the base game's Raider piece with junk merged in. Standard library.

  python3 -I writeleg.py MESHES OUT.nif

MESHES holds what placeharness.py asks for, extracted from "Fallout4 - Meshes.ba2", and from
"DLCNukaWorld - Main.ba2" actors/dlc04/overbosspowerarmor/overboss_lleg.nif, whose chain-link
shader the cage copies (the texture it names is the base game's). --piece bladed (what
placeblade.py asks for) writes the right arm: heavy raider armor's bladed plate, one ritual blade,
two bolts and a turn of chain; --piece bladed1st the first-person arm, with a smaller blade and
lower fins, to sit beside it as <name>_1st.nif; its blade rides the hand bone, which it reads from
actors/powerarmor/characterassets/1stpersonpowerarmor.nif. --piece brick writes the left arm from what
placeram.py mocks up: the brick, rebar, chain and Power Fist cuff with a bolted band;
--piece brick1st the first-person arm, smaller and without the band, its brick and bars riding
the hand bone. Step 1: the street sign on the
thigh. (A second round of junk from placeextras.py goes on both legs and both arms: it replaces
the left thigh's street sign, which now straps down the brick arm's cuff.) The vanilla leg's blocks are kept byte for byte and new blocks are added
after them: for each piece of junk a skinned shape wholly weighted to one leg bone (stored in that
bone's coordinates, identity skin transform), its skin, bone data, shader, textures and, where the
source has one, alpha settings. Step 2 adds the teddy bear on the calf; step 3 a ragged
chain-link cage round the calf and the bear, and bolt heads on the sign. --leg right writes the
right leg instead: the frying pan on the thigh and the hubcap chained to the calf. --piece torso
writes the chest: the "Employees Only" sign beaten to the front, the lawn flamingo chained on the back
and placerack.py's four shotguns with their clamps, struts and side straps (it also needs what that
script asks for, the handmade shotgun from its Creation Club archive included).
--piece helmet writes the helmet: the ONE WAY road sign bent over the crown (placehelm.py) and bolted. The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
harness = runpy.run_path(os.path.join(HERE, "placeharness.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
Nif, NODES, ints = claw["Nif"], claw["NODES"], claw["ints"]
carried, shape_data, sphere, block_of = (claw[n] for n in ("carried", "shape_data", "sphere", "block_of"))
header_parts, place = shield["header_parts"], harness["place"]
SKINNED, STATIC, SKINNED_FLAG, ROOT_MATERIAL, NODE_HEAD = (
    claw["SKINNED_LAYOUT"], claw["STATIC_LAYOUT"], claw["SKINNED_FLAG"], claw["ROOT_MATERIAL"], claw["NODE_HEAD"])
ARMOR = {"left": "actors/powerarmor/characterassets/mods/pa_raider_lleg.nif",
         "right": "actors/powerarmor/characterassets/mods/pa_raider_rleg.nif",
         "torso": "actors/powerarmor/characterassets/mods/pa_raider_body.nif",
         "bladed": "actors/powerarmor/characterassets/mods/pa_raider_rarm.nif",
         "bladed1st": "actors/powerarmor/characterassets/mods/pa_raider_rarm_1st.nif",
         "brick": "actors/powerarmor/characterassets/mods/pa_raider_larm.nif",
         "brick1st": "actors/powerarmor/characterassets/mods/pa_raider_larm_1st.nif",
         "helmet": "actors/powerarmor/characterassets/mods/pa_raider_helmet.nif"}
# The ram's source shapes, by the shape name the mockup's parts carry.
RAM_SOURCES = {"RebarFist:0": "weapons/powerfist/rebarfist", "DeathclawGauntlet:1": "weapons/powerfist/powerfist"}
HEAVY_ARM, HEAVY_SHAPE = "armor/raiderheavy02/heavyarmsr_2", "ArmsHeavy_R_2:0"
HEAVY_BONE = "RArm_ForeArm3_skin"      # the plate moves as one with this bone's rest position
FLAMINGO = "setdressing/flamingo/lawnflamingo02static"
CHAIN_SOURCE = "actors/dlc04/overbosspowerarmor/overboss_lleg.nif"
FIRST_FRAME = "1stpersonpowerarmor.nif"     # beside the third-person skeleton
CHAIN_SHAPE = "ChainLleg:0"
DENSITY = 0.0176                       # texture distance per model unit, as on the Overboss leg
VERTEX_COLOURS = 0x20                  # in the shader's second flag word; our vertices have none
COLOURED = 0x3b00005430206             # a static layout with a colour on the end of each vertex
WAIST = 115.0                          # torso guns and straps below this height ride the pelvis
CAGE_LOW, CAGE_HIGH, CAGE_TORN = 22.0, 39.5, 5.0     # heights, and how far the top is torn down
COLUMNS, ROWS = 36, 6
SPLITS = {"STREET": 3, "SIGN": 4, "ROADSIGN": 4, "DEADEND": 4, "STRAP": 3}   # as placeextras.CUTS
# Pieces whose second round of junk comes from placeextras.py.
EXTRAS = ("left", "right", "bladed", "brick")                      # times each triangle is cut in four, so a flat board can bend
# The junk: the harness piece's colour name, and the leg bone it rides on.
JUNK = {"left": (("BEAR", "LLeg_Calf"),),    # the street sign moved to the brick arm
        "right": (("PAN", "RLeg_Thigh"), ("CAP", "RLeg_Calf")),
        "torso": (("SIGN", "Chest"), ("FLAMINGO", "Tank_Armor")),
        "bladed": (("PLATE", "RArm_ForeArm1"), ("TOOTH", "RArm_ForeArm1")),
        # In first person the long blade bobs with the forearm while the hand stays fairly still,
        # so there it rides the hand.
        "bladed1st": (("PLATE", "RArm_ForeArm1"), ("TOOTH", "RArm_Hand")),
        "brick": (), "brick1st": (),       # built from the arm mockup's parts, below
        "helmet": (("ROADSIGN", "HEAD"),)}


def split(positions, raw, tris, times):
    """Cut every triangle in four, blending texture coordinates and directions at the new points."""
    positions, raw, tris = list(positions), list(raw), list(tris)
    for _ in range(times):
        mids, cut = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in mids:
                mids[key] = len(positions)
                positions.append(tuple((positions[a][k] + positions[b][k]) / 2 for k in range(3)))
                va, vb = raw[a], raw[b]
                half = lambda at: struct.pack("<e", (struct.unpack_from("<e", va, at)[0]
                                                     + struct.unpack_from("<e", vb, at)[0]) / 2)
                bytes_ = lambda i, n: bytes((va[k] + vb[k] + 1) // 2 for k in range(i, i + n))
                # position (unused here), bitangent x, u, v, normal + bitangent y, tangent + bitangent z
                raw.append(va[:6] + half(6) + half(8) + half(10) + bytes_(12, 4) + bytes_(16, 4))
            return mids[key]
        for a, b, c in tris:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            cut += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        tris = cut
    return positions, raw, tris


def shape_block(name, flags, vertices, tris, skin, shader, alpha):
    """A skinned BSTriShape, the kind the vanilla leg uses."""
    def packed(v):
        return bytes(max(0, min(255, round((x + 1) * 127.5))) for x in v)
    body = bytearray()
    for point, uv, normal, tangent, bit in vertices:
        body += (struct.pack("<4e", *point, bit[0]) + uv
                 + packed(normal) + packed(bit[1:2]) + packed(tangent) + packed(bit[2:3])
                 + struct.pack("<4e4B", 1, 0, 0, 0, 0, 0, 0, 0))
    faces = b"".join(struct.pack("<3H", *t) for t in tris)
    head = struct.pack("<iIiI13fi", name, 0, -1, flags, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, -1)
    return (head + struct.pack("<4f3iQIHI", *sphere([v[0] for v in vertices]), skin, shader, alpha,
                               SKINNED, len(tris), len(vertices), len(body) + len(faces))
            + body + faces)


def cage(meshes, surface, junk_parts, bones, in_bone, add):
    """The left calf's chain-link band, round the calf and the bear, torn along the top."""
    solid = [p for p in surface if p[0] < 0]
    for colour, q in junk_parts:
        if colour == harness["BEAR"]:
            for t in q["tris"]:
                a, b, c = (q["verts"][i] for i in t)
                solid += [tuple(a[k] + (b[k] - a[k]) * i / 4 + (c[k] - a[k]) * j / 4 for k in range(3))
                          for i in range(5) for j in range(5 - i)]
    flat = [(p[0], p[1]) for p in solid if CAGE_LOW - 1.6 < p[2] < CAGE_HIGH + 1.6]
    middle = ((min(x for x, _ in flat) + max(x for x, _ in flat)) / 2,
              (min(y for _, y in flat) + max(y for _, y in flat)) / 2)

    def reach(z, angle):                    # how far the taut line round the leg is, that way
        line = harness["loop"]([(p[0], p[1]) for p in solid if abs(p[2] - z) < 1.8])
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
        raise SystemExit("FAIL: the cage found no leg that way")
    grid = []
    for i in range(ROWS):
        row = []
        for k in range(COLUMNS + 1):        # the last column repeats the first, for the texture seam
            angle = 2 * math.pi * (k % COLUMNS) / COLUMNS
            torn = CAGE_HIGH - CAGE_TORN * abs(math.sin((k % COLUMNS) * 1.7) * math.cos((k % COLUMNS) * 0.45))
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
            along_ = claw["unit"](claw["sub"](row[(k + 1) % COLUMNS], row[(k - 1) % COLUMNS]))
            down = claw["unit"](claw["sub"](grid[max(i - 1, 0)][k], grid[min(i + 1, ROWS - 1)][k]))
            out = claw["unit"](claw["cross"](along_, claw["sub"]((0.0, 0.0, 0.0), down)))
            if claw["dot"](out, (p[0] - middle[0], p[1] - middle[1], 0.0)) < 0:
                out = tuple(-c for c in out)
            point, normal, tangent, bit = in_bone("LLeg_Calf", p, out, along_, down)
            uv = struct.pack("<2e", run * DENSITY, (CAGE_HIGH - p[2]) * DENSITY)
            vertices.append((point, uv, normal, tangent, bit))
    wide = COLUMNS + 1
    for i in range(ROWS - 1):
        for k in range(COLUMNS):
            a = i * wide + k
            tris += [(a, a + 1, a + wide + 1), (a, a + wide + 1, a + wide)]
    chain = Nif(os.path.join(meshes, CHAIN_SOURCE))
    chain_at = next(i for i, b in enumerate(chain.blocks)
                    if b[0].endswith("TriShape") and chain.av_object(i)[0] == CHAIN_SHAPE)
    chain_shader, chain_alpha = struct.unpack_from("<2i", chain.d, chain.av_object(chain_at)[2] + 20)
    add("CAGE", "LLeg_Calf", vertices, tris, chain, chain_shader, chain_alpha, VERTEX_COLOURS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--piece", "--leg", dest="leg", default="left", choices=("left", "right", "torso", "bladed", "bladed1st", "brick", "brick1st", "helmet"))
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    # The same surface the mockup rests the junk on.
    surface = []
    for name in ("frame.nif",) + tuple("mods/pa_raider_%s.nif" % n for n in ("body", "helmet", "lleg", "rleg")):
        for q in place["posed"](os.path.join(pa, name), bones):
            for t in q["tris"]:
                if any(place["dominant"](q, i).startswith(("LArm", "RArm", "L_", "R_")) for i in t):
                    continue
                a, b, c = (q["verts"][i] for i in t)
                surface += [tuple(a[k] + (b[k] - a[k]) * i / 3 + (c[k] - a[k]) * j / 3 for k in range(3))
                            for i in range(4) for j in range(4 - i)]

    leg_path = ARMOR[args.leg]
    leg = Nif(os.path.join(meshes, leg_path))
    blocks = [bytes(block_of(leg, i)) for i in range(len(leg.blocks))]
    names = [b[0] for b in leg.blocks]
    strings = list(leg.strings)
    kept = len(blocks)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    vanilla_shape = next(i for i, n in enumerate(names) if n.endswith("TriShape"))
    shape_flags = struct.unpack_from("<I", blocks[vanilla_shape], 12)[0]
    added, expected = [], []
    junk_parts = []                        # the mockup's own parts, in model coordinates

    def add(label, bone, vertices, tris, shader_from, shader_at, alpha_at, clear=0):
        """Append one skinned shape on `bone`, with a copy of another model's shader."""
        node = own_nodes.get(bone)
        if node is None:
            node = next(i for i in range(len(leg.blocks)) if names[i] in NODES and leg.av_object(i)[0] == bone)
        shader = block_of(shader_from, shader_at)
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and shader_from.blocks[textures][0] != "BSShaderTextureSet") or \
                struct.unpack_from("<Ii", shader, 8) != (0, -1):
            raise SystemExit("unexpected shader layout")
        # A shader starts with its type; the material name is at 4, the root material at 60.
        # Every string reference must point into the new table: the game crashes otherwise.
        refs = []
        for at in (4, ROOT_MATERIAL):
            old = struct.unpack_from("<i", shader, at)[0]
            text = shader_from.string(old) if old >= 0 else None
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
        new = [("BSTriShape", shape_block(string("PAXScrappy%d:0" % len(added)), shape_flags, vertices, tris,
                                          first + 1, first + 3, alpha_block)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSLightingShaderProperty", bytes(shader))]
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(shader_from, textures))))
        if alpha_at >= 0:
            alpha = block_of(shader_from, alpha_at)
            name, extra, controller = struct.unpack_from("<iIi", alpha)
            if shader_from.blocks[alpha_at][0] != "NiAlphaProperty" or (extra, controller) != (0, -1):
                raise SystemExit("unexpected alpha settings")
            struct.pack_into("<i", alpha, 0, -1 if name < 0 else string(shader_from.string(name)))
            new.append(("NiAlphaProperty", bytes(alpha)))
        for kind, body in new:
            names.append(kind)
            blocks.append(body)
        added.append((first, bone, len(vertices), len(tris)))
        print("%s on %s: %d vertices, %d triangles, %s" % (label, bone, len(vertices), len(tris),
                                                          refs[0] or "textures in the model"))


    jobs, bird_parts, mount, rack_metal = [], [], {}, {}
    own_nodes, own_frames = {}, {}         # bones the vanilla model does not name, added as nodes
    forearm = ("L" if args.leg.startswith("brick") else "R") + "Arm_ForeArm1"

    def own_node(bone):
        """Add the first-person suit's `bone`, which the arm model lacks, as a node."""
        if bone in own_nodes or any(names[i] in NODES and leg.av_object(i)[0] == bone for i in range(len(leg.blocks))):
            return
        # The first-person suit's own skeleton pose: its forearm is shorter than in third person.
        frame = Nif(os.path.join(pa, FIRST_FRAME))
        pose = {frame.av_object(i)[0]: frame.av_object(i)[1]
                for i, b in enumerate(frame.blocks) if b[0] in NODES}
        (ta, ra, _), (tb, rb, _) = pose[forearm], pose[bone]
        apart = [tb[k] - ta[k] for k in range(3)]
        own_frames[bone] = (                  # where the bone sits as the forearm sees it
            [sum(ra[3 * k + i] * apart[k] for k in range(3)) for i in range(3)],
            [[sum(ra[3 * k + i] * rb[3 * k + j] for k in range(3)) for j in range(3)] for i in range(3)])
        own_nodes[bone] = len(blocks)
        names.append("NiNode")
        # Name, no extra data, no controller, usual flags, the bone's place, no collision, no
        # children.
        blocks.append(struct.pack("<iIiI13fiI", string(bone), 0, -1, 14, *tb, *rb, 1.0, -1, 0))
        print("%s from the forearm: %s" % (bone, [round(x, 2) for x in own_frames[bone][0]]))

    for _, bone in JUNK[args.leg]:
        own_node(bone)

    def stored_at(bone, p):
        """A suit point in the coordinates the model stores for `bone`."""
        if bone not in own_frames:
            return place["to_bone"](bones[bone], p)
        at, turn = own_frames[bone]
        local = place["to_bone"](bones[forearm], p)
        return tuple(sum(turn[k][i] * (local[k] - at[k]) for k in range(3)) for i in range(3))
    if args.leg.startswith("bladed"):
        blade = runpy.run_path(os.path.join(HERE, "placeblade.py"))
        mount["first"] = args.leg == "bladed1st"
        blade["build"](meshes, mount)
    for colour, bone in JUNK[args.leg]:
        if colour in ("PLATE", "TOOTH"):
            tris, fit_ = mount[colour.lower()]
            # The mockup's coordinates are the forearm's, whichever bone the part then rides.
            on_arm = lambda p, f=fit_: place["to_model"](bones["RArm_ForeArm1"], mount["roll"](f(p)))
            if colour == "TOOTH":
                path, name = "weapons/machete/sacrificalblade", "SacrificalBlade:0"
                shape = blade["claws"]["shape_of"](os.path.join(meshes, path + ".nif"), name)
                jobs.append((colour, bone, path, [dict(shape, tris=tris)], on_arm))
            else:
                # The plate is skinned human armor: its stored points go to the human rest pose
                # through one bone, then onto the power armor arm.
                shapes = list(Nif(os.path.join(meshes, HEAVY_ARM + ".nif")).shapes())
                shape = next(q for q in shapes if q["name"] == HEAVY_SHAPE)
                human = place["skeleton"](os.path.join(meshes, "actors/character/characterassets/skeleton.nif"))
                rest = place["skin_to_bone"](Nif(os.path.join(meshes, HEAVY_ARM + ".nif")))
                index = [q["name"] for q in shapes if q["weights"]].index(HEAVY_SHAPE)
                turn = rest[index][shape["bones"].index(HEAVY_BONE)]
                posed = lambda v, t=turn, h=human: place["to_model"](h[HEAVY_BONE], place["apply"](t, v))
                jobs.append((colour, bone, HEAVY_ARM, [dict(shape, tris=tris)],
                             lambda v, f=on_arm, g=posed: f(g(v))))
        elif colour == "ROADSIGN":
            helm = runpy.run_path(os.path.join(HERE, "placehelm.py"))
            mapping = []
            fitted = helm["sign"](meshes, helm["shell_of"](meshes, bones), mapping)
            for number, (shade, (q, _)) in enumerate(fitted):
                if shade == helm["BOLT"]:
                    junk_parts.append((harness["BOLT"], q))
            path = helm["SIGN"]["path"]
            jobs.append((colour, bone, path, harness["model"](meshes, path), mapping[0]))
        elif colour == "FLAMINGO":
            mapping = []
            bird_parts = harness["flamingo"](meshes, surface, mapping)
            shape, body, world = mapping[0]
            jobs.append((colour, bone, FLAMINGO, [dict(shape, tris=body)], world))
        else:
            piece = next(p for p in harness["PIECES"] if p[0] == harness[colour])
            mapping = []
            junk_parts += harness["fit"](piece, meshes, surface, mapping)
            # The same shapes and triangles the mockup keeps (for the street sign, one board).
            jobs.append((colour, bone, piece[1], harness["model"](meshes, piece[1]), mapping[0]))
    guns = []                              # the torso's shotguns, clamps, struts and straps
    if args.leg == "torso":
        rack = runpy.run_path(os.path.join(HERE, "placerack.py"))
        mapping = []
        placed = rack["build"](meshes, bones, mapping)
        for shape, tris, fn, height in mapping:
            guns.append(("GUN " + shape["name"], "Pelvis" if height < WAIST else "Chest", shape["path"],
                         [dict(shape, tris=tris)], fn))
        for colour, q in placed:
            if colour in (rack["BAND"], rack["BOLT"]):
                low = sum(v[2] for v in q["verts"]) / len(q["verts"]) < WAIST
                rack_metal.setdefault("Pelvis" if low else "Chest", []).append(q)
    # The harness sources pass through two node transforms (see below); the guns through one.
    extras = {"jobs": [], "metal": {}}
    if args.leg in EXTRAS:
        extra = runpy.run_path(os.path.join(HERE, "placeextras.py"))
        extras = extra["build"](meshes, bones)[args.leg]
        jobs += extras["jobs"]
    for colour, bone, path, kept_shapes, to_suit, passes in [j + (2,) for j in jobs] + [g + (1,) for g in guns]:
        source = Nif(os.path.join(meshes, path + ".nif"))
        for kept_shape in kept_shapes:
            data = shape_data(source, kept_shape["name"])
            clear = 0
            if data["desc"] == COLOURED:       # drop the colours, and tell the shader
                data = dict(data, desc=STATIC, vertices=[v[:20] for v in data["vertices"]])
                clear = VERTEX_COLOURS
            if data["desc"] not in (STATIC, SKINNED):
                raise SystemExit("%s: unexpected vertex layout %x" % (kept_shape["name"], data["desc"]))
            used = sorted({i for t in kept_shape["tris"] for i in t})
            index = {old: n for n, old in enumerate(used)}
            # Positions with the source's node transforms applied, as the mockup placed them; the
            # stored directions are turned by the same nodes' rotations.
            node_at = next(i for i, b in enumerate(source.blocks)
                           if b[0].endswith("TriShape") and source.av_object(i)[0] == kept_shape["name"])
            parents, turns = source.parents(), []
            while True:
                turns.append(source.av_object(node_at)[1][1])
                if node_at not in parents:
                    break
                node_at = parents[node_at]

            def turned(v):
                # Twice: nifpreview's shapes already carry the node transforms and the harness's
                # model() applies them again, so the positions have them twice.
                for r in turns * passes:
                    v = tuple(sum(r[3 * a + b] * v[b] for b in range(3)) for a in range(3))
                return v
            packed = lambda v: bytes(max(0, min(255, round((x + 1) * 127.5))) for x in v)
            stored = []
            for vertex in data["vertices"]:
                value = lambda b: tuple(x / 127.5 - 1 for x in b)
                normal, tangent = turned(value(vertex[12:15])), turned(value(vertex[16:19]))
                bit = turned((struct.unpack_from("<e", vertex, 6)[0], vertex[15] / 127.5 - 1,
                              vertex[19] / 127.5 - 1))
                stored.append(vertex[:6] + struct.pack("<e", bit[0]) + vertex[8:12] + packed(normal)
                              + packed(bit[1:2]) + packed(tangent) + packed(bit[2:3]))
            positions, raw, tris = split([kept_shape["verts"][i] for i in used], [stored[i] for i in used],
                                         [tuple(index[i] for i in t) for t in kept_shape["tris"]],
                                         SPLITS.get(colour, 0))
            data["local"] = (data["local"][0], (1, 0, 0, 0, 1, 0, 0, 0, 1))
            part = {"used": list(range(len(positions))), "source": {"verts": positions},
                    "fn": lambda v, f=to_suit, b=bone: stored_at(b, f(v))}
            vertices = carried(part, {"local": data["local"], "vertices": raw}, lambda p: p)
            facing = sum(claw["dot"](claw["cross"](claw["sub"](vertices[b][0], vertices[a][0]),
                                                   claw["sub"](vertices[c][0], vertices[a][0])),
                                     tuple(sum(vertices[i][2][k] for i in (a, b, c)) for k in range(3))) > 0
                         for a, b, c in tris)
            print("%s: triangles facing with their normals: %d of %d" % (colour, facing, len(tris)))
            if facing < 0.9 * len(tris):
                raise SystemExit("winding disagrees with the normals")
            shape_at = next(i for i, b in enumerate(source.blocks)
                            if b[0].endswith("TriShape") and source.av_object(i)[0] == kept_shape["name"])
            alpha_at = struct.unpack_from("<i", source.d, source.av_object(shape_at)[2] + 24)[0]
            add(colour, bone, vertices, tris, source, data["shader"], alpha_at, clear)

    def in_bone(bone, p, *directions):
        origin = place["to_bone"](bones[bone], p)
        return (origin, *(claw["unit"](claw["sub"](place["to_bone"](bones[bone], tuple(p[k] + d[k] for k in range(3))),
                                                    origin)) for d in directions))

    if args.leg == "left":
        cage(meshes, surface, junk_parts, bones, in_bone, add)
    metal = {}                             # bone -> the mockup's bolts, straps and chain links
    if args.leg.startswith("brick"):
        arms = runpy.run_path(os.path.join(HERE, "placeram.py"))
        if args.leg == "brick1st":              # fit to the first-person arm, with its own sizes
            arms["ram"].__globals__.update(arms["FIRST"])
            points = []
            for q in place["posed"](os.path.join(meshes, leg_path), bones):
                local = [place["to_bone"](bones["LArm_ForeArm1"], v) for v in q["verts"]]
                for t in q["tris"]:
                    a, b, c = (local[i] for i in t)
                    points += [tuple(a[n] + (b[n] - a[n]) * j / 4 + (c[n] - a[n]) * k / 4 for n in range(3))
                               for j in range(5) for k in range(5 - j)]
        else:
            points = arms["arm"](meshes, bones, "L")[1]
        parts = arms["ram"](meshes, points)                              # in forearm bone coordinates
        if args.leg == "brick1st":
            parts = [(c, q) for c, q in parts if c != arms["STRAP"]]
        # Parts cut from a game model keep its look: one shape for each source shape.
        taken = {}
        for _, q in parts:
            if "name" in q.get("source", {}):
                taken.setdefault(q["source"]["name"], []).append(q)
        if set(taken) != set(RAM_SOURCES):
            raise SystemExit("FAIL: the mockup's source shapes are %s" % sorted(taken))
        for name, group in taken.items():
            source = Nif(os.path.join(meshes, RAM_SOURCES[name] + ".nif"))
            data = shape_data(source, name)
            if data["desc"] != STATIC or any(abs(a - b) > 1e-4 for a, b in
                                             zip(data["local"][1], (1, 0, 0, 0, 1, 0, 0, 0, 1))):
                raise SystemExit("%s: unexpected layout or a turned shape" % name)
            vertices, tris = claw["joined"]([(carried(q, data, lambda p: p), q["tris"]) for q in group])
            facing = sum(claw["dot"](claw["cross"](claw["sub"](vertices[b][0], vertices[a][0]),
                                                   claw["sub"](vertices[c][0], vertices[a][0])),
                                     tuple(sum(vertices[i][2][k] for i in (a, b, c)) for k in range(3))) > 0
                         for a, b, c in tris)
            print("%s: triangles facing with their normals: %d of %d" % (name, facing, len(tris)))
            if facing < 0.9 * len(tris):
                raise SystemExit("winding disagrees with the normals")
            at = next(i for i, b in enumerate(source.blocks)
                      if b[0].endswith("TriShape") and source.av_object(i)[0] == name)
            alpha_at = struct.unpack_from("<i", source.d, source.av_object(at)[2] + 24)[0]
            bone = "LArm_ForeArm1"
            # In first person the brick and its bars bob with the forearm while the hand stays
            # fairly still, so they ride the hand, as the long blade does on the other arm.
            if args.leg == "brick1st" and name == "RebarFist:0":
                bone = "LArm_Hand"
                own_node(bone)
                at_, turn_ = own_frames[bone]
                into = lambda d: tuple(sum(turn_[k][i] * d[k] for k in range(3)) for i in range(3))
                vertices = [(into([p[k] - at_[k] for k in range(3)]), uv, into(n), into(t), into(b))
                            for p, uv, n, t, b in vertices]
            add(name, bone, vertices, tris, source, data["shader"], alpha_at)
        # The generated foot and band are in the same coordinates; the metal step wants suit ones.
        metal["LArm_ForeArm1"] = [
            dict(q, verts=[place["to_model"](bones["LArm_ForeArm1"], v) for v in q["verts"]])
            for _, q in parts if "name" not in q.get("source", {})]
    if args.leg.startswith("brick"):
        pass
    elif args.leg == "left":
        pass                                   # its bolts and chain come with the extras
    elif args.leg.startswith("bladed"):
        # Generated solids are in the forearm bone's own coordinates before the roll.
        metal["RArm_ForeArm1"] = [
            dict(q, verts=[place["to_model"](bones["RArm_ForeArm1"], mount["roll"](v)) for v in q["verts"]])
            for q in mount["bolts"] + mount["chain"]]
    elif args.leg == "helmet":
        metal["HEAD"] = [q for c, q in junk_parts if c == harness["BOLT"]]
    elif args.leg == "torso":
        metal["Chest"] = [q for c, q in junk_parts if c == harness["BOLT"]]
        metal["Tank_Armor"] = [q for c, q in bird_parts if c == harness["CHAIN"]]
        for bone, solids in rack_metal.items():
            metal[bone] = metal.get(bone, []) + solids
    else:
        for colour, bone in JUNK["right"]:
            piece = next(p for p in harness["PIECES"] if p[0] == harness[colour])
            fitted = harness["fit"](piece, meshes, surface)
            metal[bone] = [q for c, q in fitted if c in (harness["BOLT"], harness["BAND"])]
            if piece[11] == "chain":
                own = [p for p in fitted if p[0] == piece[0]]
                over = surface + extras.get("over", [])       # round any extra piece in its way
                metal[bone] += [q for c, q in harness["wrap"](piece, own, over) if c == harness["CHAIN"]]
    for bone, solids in extras["metal"].items():
        metal[bone] = metal.get(bone, []) + solids
    # Bolt heads, straps and chain where the mockup has them, in the leg's own metal.
    leg_data = shape_data(leg, leg.av_object(vanilla_shape)[0])
    originals = place["posed"](os.path.join(meshes, leg_path), bones)
    posed = next(q for q in originals if q["name"] == leg.av_object(vanilla_shape)[0])
    leg_shader = struct.unpack_from("<i", leg.d, leg.av_object(vanilla_shape)[2] + 20)[0]
    for bone, solids in metal.items():
        vertices, tris = [], []
        for q in solids:
            centre = tuple(sum(v[k] for v in q["verts"]) / len(q["verts"]) for k in range(3))
            near = min(range(len(posed["verts"])), key=lambda i: math.dist(posed["verts"][i], centre))
            anchor = struct.unpack_from("<2e", leg_data["vertices"][near], 8)
            local = [place["to_bone"](bones[bone], v) for v in q["verts"]]
            # flat_faced spreads the texture round the part's own coordinates: centre them first.
            mid = tuple(sum(v[k] for v in local) / len(local) for k in range(3))
            shifted = {"verts": [(v[0] - mid[0] + 14, v[1] - mid[1], v[2] - mid[2]) for v in local],
                       "tris": q["tris"]}
            faces, faced = claw["flat_faced"](shifted, None, anchor)
            base = len(vertices)
            vertices += [((p[0] + mid[0] - 14, p[1] + mid[1], p[2] + mid[2]), *rest) for p, *rest in faces]
            tris += [tuple(base + i for i in t) for t in faced]
        if not solids:
            raise SystemExit("FAIL: the mockup gave no metal for " + bone)
        add("METAL", bone, vertices, tris, leg, leg_shader, -1)

    root = blocks[0]
    # Name, extra data list, controller, flags, transform, collision, then the children.
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = (struct.unpack_from("<%di" % count, root, at + 4) + tuple(own_nodes.values())
                + tuple(a[0] for a in added))
    blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

    (before, after), _ = header_parts(leg.d)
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
    # The footer is the vanilla one.
    end = leg.blocks[-1][1] + leg.blocks[-1][2]
    out += leg.d[end:]
    with open(args.out, "xb") as f:
        f.write(out)

    # Read it back: the vanilla blocks untouched, every reference inside its table.
    check = Nif(args.out)
    for i in range(1, kept):
        if bytes(block_of(check, i)) != bytes(block_of(leg, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    if check.strings[:len(leg.strings)] != leg.strings:
        raise SystemExit("FAIL: vanilla strings moved")
    found = []
    for i, (kind, offset, _) in enumerate(check.blocks):
        if kind == "BSLightingShaderProperty" and i >= kept:
            refs = [struct.unpack_from("<i", check.d, offset + at)[0] for at in (4, ROOT_MATERIAL)]
            if any(not -1 <= r < len(check.strings) for r in refs):
                raise SystemExit("FAIL: shader %d has a string reference outside the table" % i)
            found.append(tuple(check.strings[r] if r >= 0 else None for r in refs))
    if found != expected:
        raise SystemExit("FAIL: shader names read back wrong: %s" % found)
    shapes = place["posed"](args.out, bones)
    if len(shapes) != len(originals) + len(added):
        raise SystemExit("FAIL: expected %d shapes" % (len(originals) + len(added)))
    for shape, (_, bone, nv, nt) in zip(shapes[len(originals):], added):
        if shape["bones"] != [bone] or len(shape["tris"]) != nt or len(shape["verts"]) != nv:
            raise SystemExit("FAIL: a junk shape does not read back")
        print("on the skeleton: %s to %s" % ([round(min(v[k] for v in shape["verts"]), 1) for k in range(3)],
                                             [round(max(v[k] for v in shape["verts"]), 1) for k in range(3)]))
    print("wrote %s, %d bytes; reads back" % (args.out, len(out)))


if __name__ == "__main__":
    main()
