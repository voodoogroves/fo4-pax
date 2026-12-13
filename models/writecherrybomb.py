#!/usr/bin/env python3
"""Write the Cherry Bomb T-51 torso: the T-51's body with the sentry bot's two shoulder cluster launchers stood
on the back canisters (the mockup, mockup_cherrybomb.py, decides where). Standard library.

  python3 -I writecherrybomb.py MESHES OUT.nif [--piece body|larm|rarm]   (body: launchers; arms: the sports car fin on the forearm)

MESHES is the build's extracted folder (it holds actors/powerarmor/characterassets and actors/robot/parts).
The vanilla body's blocks are kept byte for byte and one skinned shape is added after them, wholly on the
Tank_Armor bone, with the sentry launcher's own shader and textures (a paint swap comes later). The output is
derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
mock = runpy.run_path(os.path.join(HERE, "mockup_cherrybomb.py"))
hat = runpy.run_path(os.path.join(HERE, "writehat.py"))
cherry = runpy.run_path(os.path.join(HERE, "makecherry.py"))
Nif, NODES, ints, block_of, sphere = (claw[n] for n in ("Nif", "NODES", "ints", "block_of", "sphere"))
shape_data, SKINNED_FLAG, ROOT_MATERIAL, NODE_HEAD = (
    claw["shape_data"], claw["SKINNED_FLAG"], claw["ROOT_MATERIAL"], claw["NODE_HEAD"])
shape_block, header_parts, place = leg["shape_block"], shield["header_parts"], leg["place"]
unit, sub = claw["unit"], claw["sub"]
BODY = "actors/powerarmor/characterassets/mods/pa_t51_body.nif"
BODY_BONE = "Tank_Armor"
LAUNCHER = "actors/robot/parts/sentry%sshouldercluster" "grenadelauncher.nif"
ARMS = {"larm": ("actors/powerarmor/characterassets/mods/pa_t51_larm.nif", "LArm_ForeArm1"),
        "rarm": ("actors/powerarmor/characterassets/mods/pa_t51_rarm.nif", "RArm_ForeArm1")}
LEGS = {"lleg": ("actors/powerarmor/characterassets/mods/pa_t51_lleg.nif", "LLeg_Foot", -1),
        "rleg": ("actors/powerarmor/characterassets/mods/pa_t51_rleg.nif", "RLeg_Foot", 1)}
MARKERS = True                                  # the leg running lights (played, 2026-12-13)
PAULDRON = {"larm": "L_Pauldron", "rarm": "R_Pauldron"}
WHITE = (1.0, 0.96, 0.85)
MARKER_BONES = {-1: "LLeg_Calf", 1: "RLeg_Calf"}
CAR = "vehicles/automotive/sportscar01.nif"
KEEP = (1, 2)                     # the red housing, the blue tube (the mockup's numbering); the connector arm (3) and hex cap (4) showed behind the helmet
TUBE_MATERIAL = "materials\\PAX\\CherryChromeLauncher.bgsm"      # from makechrome.py: the car's chrome with the sentry launcher's own detail


def launcher_shape(meshes, bones, keep=KEEP, chrome=False):
    """The sentry launcher parts `keep` as one shape in the Tank_Armor bone's frame: (vertices, triangles, source nif, its shader block).
    With `chrome` the parts get the car's chrome shader (the caller names the material); the UVs stay the sentry's, so its detail shows."""
    mock["shoulder_launchers"].__globals__["LAUNCHER"] = os.path.join(meshes, LAUNCHER)
    frames = []
    mock["shoulder_launchers"](frames=frames)
    val = lambda b_: tuple(x / 127.5 - 1 for x in b_)
    verts, tris, where = [], [], {}
    source = shader_at = None
    for f in frames:
        word = "left" if f["side"] < 0 else "right"
        src = Nif(os.path.join(meshes, LAUNCHER % word))
        q = next(iter(src.shapes()))
        data = shape_data(src, q["name"])
        source, shader_at = src, data["shader"]      # both sides share one shader: use the last
        bx, by, bz = f["b"]
        s, at, base = f["s"], f["at"], f["base"]
        move = lambda d: tuple(d[0] * bx[a] + d[1] * by[a] + d[2] * bz[a] for a in range(3))
        for n in keep:
            shape, ptris = f["parts"][n]
            for t in ptris:
                for i in t:
                    key = (word, i)
                    if key in where:
                        continue
                    where[key] = len(verts)
                    raw = data["vertices"][i]
                    r_ = shape["verts"][i]                     # the placement the mockup uses: scale about the anchor, turn, move
                    v = tuple(at[a] + move(tuple((r_[k] - base[k]) * s for k in range(3)))[a] for a in range(3))
                    p0 = place["to_bone"](bones[BODY_BONE], v)
                    dj = lambda d, v=v, p0=p0: unit(sub(place["to_bone"](
                        bones[BODY_BONE], tuple(v[a] + move(d)[a] for a in range(3))), p0))
                    bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
                    verts.append((p0, raw[8:12], dj(val(raw[12:15])), dj(val(raw[16:19])), bit))
            tris += [tuple(where[(word, i)] for i in t) for t in ptris]
    if chrome:
        mock["CAR"] = os.path.join(meshes, CAR)
        car = Nif(mock["CAR"])
        source, shader_at = car, shape_data(car, "SportsCar01:2")["shader"]       # the chassis material, chrome in game on the fins
    return verts, tris, source, shader_at



def fin_shape(meshes, bones, piece):
    """The forearm's outer fin as one shape on the forearm bone: the sports car's own tail fin (car part 10), laid on
    the ridge as in the mockup. Returns (vertices, triangles, car nif, the shader block of the shape the fin is in)."""
    model, bone = ARMS[piece]
    posed = place["posed"](os.path.join(meshes, model), bones)
    mock["CAR"] = os.path.join(meshes, CAR)
    mock["car_parts"].__globals__["CAR"] = mock["CAR"]
    car = mock["car_parts"]()
    frames = []
    side = -1 if piece == "larm" else 1
    mock["car_fins"](posed, car, lines=[mock["outer_line"](posed, side)], frames=frames, part=11 if piece == "larm" else 10)
    f = frames[0]
    shape, ptris = f["part"]
    nif = Nif(mock["CAR"])
    name = next(q["name"] for q in nif.shapes() if q["verts"][ptris[0][0]] == shape["verts"][ptris[0][0]]
                and len(q["verts"]) == len(shape["verts"]))
    data = shape_data(nif, name)
    (bx, by, bz), (sx, sy, sz), at, base = f["b"], f["s"], f["at"], f["base"]
    scale = (sx, sy, sz)
    cols = (bx, by, bz)
    direction = lambda d, k: tuple(sum(d[i] * k[i] * cols[i][a] for i in range(3)) for a in range(3))
    flip = sum(sx * sy * sz * c for c in [sum(bx[i] * (by[(i + 1) % 3] * bz[(i + 2) % 3] - by[(i + 2) % 3] * bz[(i + 1) % 3])
                                              for i in range(3))]) < 0
    val = lambda b_: tuple(x / 127.5 - 1 for x in b_)
    verts, tris, where = [], [], {}
    for t in ptris:
        for i in t:
            if i in where:
                continue
            where[i] = len(verts)
            raw = data["vertices"][i]
            r_ = f["verts"][i]
            v = tuple(at[a] + sum((r_[k] - base[k]) * scale[k] * cols[k][a] for k in range(3)) for a in range(3))
            p0 = place["to_bone"](bones[bone], v)
            dj = lambda d, v=v, p0=p0: unit(sub(place["to_bone"](bones[bone], tuple(v[a] + d[a] for a in range(3))), p0))
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            verts.append((p0, raw[8:12], dj(direction(val(raw[12:15]), tuple(1 / x for x in scale))),
                          dj(direction(val(raw[16:19]), scale)), (bit[0], bit[1], bit[2])))
    tris = [tuple(where[i] for i in (t[::-1] if flip else t)) for t in ptris]
    return verts, tris, nif, data["shader"]



def brake_shapes(meshes, bones, bone=BODY_BONE, size=0.30, flat=0.55, x=4.5, y=-20.0, z=91.4, sides=(-1, 1),
                 cols=((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0))):
    """The two waist brake lights, one on each of the torso's lower plate bolts: the car's tail light (parts 17, 18) cut
    into a chrome collar and a dome flattened to `flat` of its depth, the dome facing back. Returns (collars, domes),
    each (vertices, triangles, source nif, shader block)."""
    mock["CAR"] = os.path.join(meshes, CAR)
    mock["car_parts"].__globals__["CAR"] = mock["CAR"]
    car = mock["car_parts"]()
    nif = Nif(mock["CAR"])
    val = lambda b_: tuple(q / 127.5 - 1 for q in b_)
    out = {"collar": ([], []), "dome": ([], [])}
    shader_at = None
    for side, n in ((-1, 17), (1, 18)):
        if side not in sides:
            continue
        shape, ptris = car[n]
        name = next(q["name"] for q in nif.shapes() if len(q["verts"]) == len(shape["verts"])
                    and q["verts"][ptris[0][0]] == shape["verts"][ptris[0][0]])
        data = shape_data(nif, name)
        shader_at = data["shader"]
        ids = {i for t in ptris for i in t}
        xs = [shape["verts"][i][0] for i in ids]
        collar_x = min(xs) + 1.5 if max(xs) > min(xs) + 2 else min(xs)
        cy = sum(shape["verts"][i][1] for i in ids) / len(ids)
        cz = sum(shape["verts"][i][2] for i in ids) / len(ids)
        base = (min(xs), cy, cz)
        at = (x if len(sides) == 1 else side * x, y, z)
        for kind in ("collar", "dome"):
            tris_ = [t for t in ptris if (max(shape["verts"][i][0] for i in t) <= collar_x) == (kind == "collar")]
            where = {}
            hv, ht = out[kind]
            for t in tris_:
                for i in t:
                    if i in where:
                        continue
                    where[i] = len(hv)
                    raw = data["vertices"][i]
                    r_ = list(shape["verts"][i])
                    if r_[0] > collar_x:
                        r_[0] = collar_x + (r_[0] - collar_x) * flat
                    k = (size, size, size)
                    v = tuple(at[a] + sum((r_[q] - base[q]) * k[q] * cols[q][a] for q in range(3)) for a in range(3))
                    p0 = place["to_bone"](bones[bone], v)
                    dj = lambda d, v=v, p0=p0: unit(sub(place["to_bone"](bones[bone], tuple(v[a] + d[a] for a in range(3))), p0))
                    dirn = lambda d: tuple(sum(d[q] * cols[q][a] for q in range(3)) for a in range(3))
                    bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
                    hv.append((p0, raw[8:12], dj(dirn(val(raw[12:15]))), dj(dirn(val(raw[16:19]))), bit))
            ht += [tuple(where[i] for i in t) for t in tris_]
    return (out["collar"][0], out["collar"][1], nif, shader_at), (out["dome"][0], out["dome"][1], nif, shader_at)


def marker_shapes(bones, bone, side, uv, outer=22.5, y=3.0, z=51.0, lean=12.0):
    """The leg's fender marker, a look-alike of the Cherry Bomb's (a chrome oval pod with a white lens underneath, which
    is part of the car body and can't be lifted), on the outside of the leg below the knee, turned square to the leg
    bone (it leans forward at the top by `lean` degrees). Returns (pod, lens), each (vertices, triangles)."""
    cs, sn = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    pieces = ((side * (outer + 0.3), y, z), (1.3, 2.75, 1.5)), \
             ((side * (outer + 0.5), y + 0.15 - 1.1 * sn, z - 1.1 * cs), (0.9, 2.0, 0.75))   # the lens on the underside, facing the road
    out = []
    for c, r in pieces:
        shape, tris = mock["ellipsoid"](c, r, 0, 8, 16, lean)[1]
        verts = []
        for v in shape["verts"]:
            nrm = unit(sub(v, c))
            p0 = place["to_bone"](bones[bone], v)
            dj = lambda d, v=v, p0=p0: unit(sub(place["to_bone"](bones[bone], tuple(v[a] + d[a] for a in range(3))), p0))
            tan = unit((nrm[1], -nrm[0], 0.0)) if abs(nrm[2]) < 0.99 else (1.0, 0.0, 0.0)
            verts.append((p0, uv, dj(nrm), dj(tan), (0.0, 0.0, 0.0)))
        out.append((verts, tris))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--piece", choices=("body", "larm", "rarm", "lleg", "rleg"), default="body")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    mock["PA"] = pa + "/"
    if args.piece == "body":
        model, bone, label = BODY, BODY_BONE, "LAUNCHERS"
        verts, tris, source, shader_at = launcher_shape(meshes, bones, keep=(1,))
        tube = launcher_shape(meshes, bones, keep=(2,), chrome=True)
    elif args.piece in LEGS:
        model, bone, side = LEGS[args.piece]
        label, verts, tris, source, shader_at = "HEEL LIGHT", [], [], None, None
    else:
        model, bone = ARMS[args.piece]
        side = -1 if args.piece == "larm" else 1
        label = "FINS"
        verts, tris, source, shader_at = fin_shape(meshes, bones, args.piece)
    if len(verts) > 65535:
        raise SystemExit("too many vertices")
    body = Nif(os.path.join(meshes, model))
    blocks = [bytes(block_of(body, i)) for i in range(len(body.blocks))]
    names = [b[0] for b in body.blocks]
    strings = cherry["swap"](body.strings)   # the car's red
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    node = next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == bone)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    first_new = len(blocks)
    added = []

    def add_lit(tag, verts_, tris_, src, at_, material=None, alpha_at=None):
        shader = bytearray(block_of(src, at_))
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and src.blocks[textures][0] != "BSShaderTextureSet") or \
                struct.unpack_from("<Ii", shader, 8) != (0, -1):
            raise SystemExit("unexpected shader layout")
        for at2 in (4, ROOT_MATERIAL):
            old = struct.unpack_from("<i", shader, at2)[0]
            text = src.string(old) if old >= 0 else None
            if material:                                 # both references name the material file
                text = material
            struct.pack_into("<i", shader, at2, -1 if text is None else string(text))
        struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
        first = len(blocks)
        struct.pack_into("<i", shader, 40, first + 4 if textures >= 0 else -1)
        centre = sphere([v[0] for v in verts_])
        new = [("BSTriShape", shape_block(string(tag), shape_flags, verts_, tris_, first + 1, first + 3,
                                          first + 5 if alpha_at is not None else -1)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSLightingShaderProperty", bytes(shader))]
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(src, textures))))
        if alpha_at is not None:
            new.append(("NiAlphaProperty", bytes(block_of(src, alpha_at))))
        for kind, b_ in new:
            names.append(kind)
            blocks.append(b_)
        added.append(first)

    def add_glow(tag, verts_, tris_):
        """A solid unlit red, the shader the training hat's bulb uses (played: glows with a halo)."""
        eff = bytearray(hat["glow_shader"](string("")))
        f1, f2 = struct.unpack_from("<2I", eff, 12)
        struct.pack_into("<2I", eff, 12, f1 | SKINNED_FLAG, f2 & ~hat["VERTEX_COLOURS"])
        first = len(blocks)
        centre = sphere([v[0] for v in verts_])
        new = [("BSTriShape", shape_block(string(tag), shape_flags, verts_, tris_, first + 1, first + 3, -1)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSEffectShaderProperty", bytes(eff))]
        for kind, b_ in new:
            names.append(kind)
            blocks.append(b_)
        added.append(first)

    if verts:
        add_lit("PAXCherryBomb:0", verts, tris, source, shader_at)
    if args.piece == "body":
        add_lit("PAXLauncherTube:0", *tube, material=TUBE_MATERIAL)
    if args.piece in LEGS:
        collars, domes = brake_shapes(meshes, bones, bone, x=side * 18.4, y=-17.6, z=13.5, sides=(side,))
        add_lit("PAXHeel:0", collars[0], collars[1], collars[2], collars[3])
        add_glow("PAXHeelLens:0", domes[0], domes[1])
        if MARKERS:
            pod, lens_ = marker_shapes(bones, MARKER_BONES[side], side, collars[0][0][1])
            marker_node = next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == MARKER_BONES[side])
            node = marker_node
            add_lit("PAXMarker:0", pod[0], pod[1], collars[2], collars[3])
            hat["glow_shader"].__globals__["GLOW"] = WHITE
            add_glow("PAXMarkerLens:0", lens_[0], lens_[1])
    if args.piece in ARMS:                  # the white running light on the front of the shoulder hinge bolt
        pauldron = PAULDRON[args.piece]
        node = next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == pauldron)
        front = ((0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0))      # car X (the dome) to the front
        collars, domes = brake_shapes(meshes, bones, pauldron, size=0.60, x=side * 18.15, y=6.6, z=123.9, sides=(side,), cols=front)
        add_lit("PAXShoulder:0", collars[0], collars[1], collars[2], collars[3])
        hat["glow_shader"].__globals__["GLOW"] = WHITE
        add_glow("PAXShoulderLens:0", domes[0], domes[1])
    if args.piece == "body":
        collars, domes = brake_shapes(meshes, bones)
        add_lit("PAXBrake:0", collars[0], collars[1], collars[2], collars[3])
        add_glow("PAXBrakeLens:0", domes[0], domes[1])

    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + tuple(added)
    blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

    (before, after), _ = header_parts(body.d)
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
    end = body.blocks[-1][1] + body.blocks[-1][2]
    out += body.d[end:]
    with open(args.out, "xb") as fh:
        fh.write(out)

    check = Nif(args.out)
    for i in range(1, kept):
        if bytes(block_of(check, i)) != bytes(block_of(body, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    originals = place["posed"](os.path.join(meshes, model), bones)
    shapes = place["posed"](args.out, bones)
    if shapes[-len(added)]["bones"] != [bone] or len(shapes) != len(originals) + len(added):
        raise SystemExit("FAIL: the added shape does not read back")
    print("%s on %s: %d vertices, %d triangles; wrote %s, %d bytes; reads back" % (
        label, bone, len(verts), len(tris), args.out, len(out)))


if __name__ == "__main__":
    main()
