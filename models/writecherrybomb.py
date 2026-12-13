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
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
mock = runpy.run_path(os.path.join(HERE, "mockup_cherrybomb.py"))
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
CAR = "vehicles/automotive/sportscar01.nif"
KEEP = (1, 2, 3, 4)               # the red housing, the blue tube, the arm, the nub (the mockup's numbering)


def launcher_shape(meshes, bones):
    """The sentry launchers as one shape in the Tank_Armor bone's frame: (vertices, triangles, source nif, its shader block)."""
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
        for n in KEEP:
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--piece", choices=("body", "larm", "rarm"), default="body")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    mock["PA"] = pa + "/"
    if args.piece == "body":
        model, bone, label = BODY, BODY_BONE, "LAUNCHERS"
        verts, tris, source, shader_at = launcher_shape(meshes, bones)
    else:
        model, bone = ARMS[args.piece]
        label = "FINS"
        verts, tris, source, shader_at = fin_shape(meshes, bones, args.piece)
    if len(verts) > 65535:
        raise SystemExit("too many vertices")
    body = Nif(os.path.join(meshes, model))
    blocks = [bytes(block_of(body, i)) for i in range(len(body.blocks))]
    names = [b[0] for b in body.blocks]
    strings = list(body.strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    node = next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == bone)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    shader = block_of(source, shader_at)
    textures = struct.unpack_from("<i", shader, 40)[0]
    if (textures >= 0 and source.blocks[textures][0] != "BSShaderTextureSet") or \
            struct.unpack_from("<Ii", shader, 8) != (0, -1):
        raise SystemExit("unexpected shader layout")
    shader = bytearray(shader)
    expected = []
    for at_ in (4, ROOT_MATERIAL):
        old = struct.unpack_from("<i", shader, at_)[0]
        text = source.string(old) if old >= 0 else None
        struct.pack_into("<i", shader, at_, -1 if text is None else string(text))
        expected.append(text)
    struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
    first = len(blocks)
    struct.pack_into("<i", shader, 40, first + 4 if textures >= 0 else -1)
    centre = sphere([v[0] for v in verts])
    new = [("BSTriShape", shape_block(string("PAXCherryBomb:0"), shape_flags, verts, tris, first + 1, first + 3, -1)),
           ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
           ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
           ("BSLightingShaderProperty", bytes(shader))]
    if textures >= 0:
        new.append(("BSShaderTextureSet", bytes(block_of(source, textures))))
    for kind, b in new:
        names.append(kind)
        blocks.append(b)

    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + (first,)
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
    if len(shapes) != len(originals) + 1 or shapes[-1]["bones"] != [bone] or len(shapes[-1]["tris"]) != len(tris):
        raise SystemExit("FAIL: the added shape does not read back")
    print("%s on %s: %d vertices, %d triangles; wrote %s, %d bytes; reads back" % (
        label, bone, len(verts), len(tris), args.out, len(out)))


if __name__ == "__main__":
    main()
