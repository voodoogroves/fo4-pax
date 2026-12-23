#!/usr/bin/env python3
"""Write the Pharos T-51 torso test: the T-51 body with the two sentry launcher tubes and the Far Harbor Fog Condenser
pole standing between them (placements as in mockup_pharos.py), and an always-on light node at the pole's top.
Standard library.

  python3 -I writepharos.py MESHES POLE.nif OUT.nif INDEX [--scale 0.35] [--foot 112] [--light-z 208]

MESHES is a folder holding actors/powerarmor/characterassets (the T-51 body and skeleton) and actors/robot/parts (the
launchers); POLE is dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif. Copied from writesapper.py: the vanilla
body's blocks are kept byte for byte and skinned shapes are added after them, wholly on the Tank_Armor bone, each with
its own source shader and textures. The light is a BSValueNode `AddOnNode<INDEX>` under the Tank_Armor bone node (an ADDN record with
that number and our light makes the game spawn it; build/test/build_beacon.py). The output is derived from game files:
keep it out of every repo.
"""
import argparse
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
sap = runpy.run_path(os.path.join(HERE, "writesapper.py"))
mp = runpy.run_path(os.path.join(HERE, "mockup_pharos.py"))
Nif, block_of, shape_data, header_parts = sap["Nif"], sap["block_of"], sap["shape_data"], sap["header_parts"]
place, unit, sub = sap["place"], sap["unit"], sap["sub"]
BODY, BODY_BONE, NODES, NODE_HEAD = sap["BODY"], sap["BODY_BONE"], sap["NODES"], sap["NODE_HEAD"]
SKINNED_FLAG, ROOT_MATERIAL, sphere, ints = sap["SKINNED_FLAG"], sap["ROOT_MATERIAL"], sap["sphere"], sap["ints"]
shape_block, mock, launcher_shape = sap["shape_block"], sap["mock"], sap["launcher_shape"]
mock["shoulder_launchers"] = mp["cb"]["shoulder_launchers"]
FLAME = (1.0, 0.68, 0.22)                                  # the flame's unlit colour
LIT = ("FogCondensorMesh:0", "FogCondensorMesh:1")


def pole_shapes(pole, bones, scale, foot, y):
    """The pole's two lit shapes placed as the mockup places them (scaled about the foot, the foot at (0, y, foot)),
    in the Tank_Armor bone's frame: a list of (tag, vertices, triangles, source nif, shader block)."""
    src = Nif(pole)
    parts = {}
    for n, (shape, tris) in enumerate(mp["all_parts"](src), 1):
        if n not in mp["SKIP"] and shape["name"] in LIT:
            parts.setdefault(shape["name"], []).append((shape, tris))
    val = lambda b_: tuple(x / 127.5 - 1 for x in b_)
    out = []
    for name in LIT:
        data = shape_data(src, name)
        where, order, tris_out = {}, [], []
        for shape, tris in parts[name]:
            for t in tris:
                for i in t:
                    if i not in where:
                        where[i] = len(order)
                        order.append((i, shape["verts"][i]))
            tris_out += [tuple(where[i] for i in t) for t in tris]
        verts = []
        for i, p in order:
            raw = data["vertices"][i]
            v = (p[0] * scale, p[1] * scale + y, p[2] * scale + foot)
            p0 = place["to_bone"](bones[BODY_BONE], v)
            dj = lambda d, v=v, p0=p0: unit(sub(place["to_bone"](bones[BODY_BONE], tuple(v[a] + d[a] for a in range(3))), p0))
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            verts.append((p0, raw[8:12], dj(val(raw[12:15])), dj(val(raw[16:19])), dj(bit)))
        out.append(("PAXPharos%s" % name.replace(":", ""), verts, tris_out, src, data["shader"]))
    return out


def flame_shape(bones, y, z, rx=4.5, rz=10.0):
    """A teardrop flame (an ellipsoid pulled to a point at the top) centred at (0, y, z) in suit space, in the Tank_Armor
    bone's frame: (vertices, triangles)."""
    shape, tris = mp["cb"]["ellipsoid"]((0.0, y, z), (rx, rx, rz), 0, 8, 16)[1]
    verts = []
    for v in shape["verts"]:
        up = (v[2] - z) / rz
        k = 1.0 - 0.75 * max(0.0, up)
        v = (v[0] * k + (1 - k) * 0.0, y + (v[1] - y) * k, v[2])
        nrm = unit((v[0], (v[1] - y), (v[2] - z) / 2.0))
        p0 = place["to_bone"](bones[BODY_BONE], v)
        dj = lambda d, v=v, p0=p0: unit(sub(place["to_bone"](bones[BODY_BONE], tuple(v[a] + d[a] for a in range(3))), p0))
        tan = unit((nrm[1], -nrm[0], 0.0)) if abs(nrm[2]) < 0.99 else (1.0, 0.0, 0.0)
        verts.append((p0, struct.pack("<2e", 0.5, 0.5), dj(nrm), dj(tan), (0.0, 0.0, 0.0)))
    return verts, tris


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("pole")
    ap.add_argument("out")
    ap.add_argument("index", type=int)
    ap.add_argument("--scale", type=float, default=0.35)
    ap.add_argument("--foot", type=float, default=112.0)
    ap.add_argument("--light-z", type=float, default=208.0)
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    mock["PA"] = pa + "/"
    y = mp["TANK_Y"] + 5.0                                   # the launchers' own forward shift, as the mockup
    tube_v, tube_t, tube_src, tube_shader = launcher_shape(meshes, bones)
    shapes_ = [("PAXPharosTubes", tube_v, tube_t, tube_src, tube_shader)] + pole_shapes(args.pole, bones, args.scale, args.foot, y)
    body = Nif(os.path.join(meshes, BODY))
    blocks = [bytes(block_of(body, i)) for i in range(len(body.blocks))]
    names = [b[0] for b in body.blocks]
    strings = list(body.strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    node = next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == BODY_BONE)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    added = []

    def add_lit(tag, verts_, tris_, src, at_):
        shader = bytearray(block_of(src, at_))
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and src.blocks[textures][0] != "BSShaderTextureSet") or struct.unpack_from("<I", shader, 8)[0] != 0:
            raise SystemExit("unexpected shader layout")
        struct.pack_into("<i", shader, 12, -1)           # the pole's animation controller is not carried
        for at2 in (4, ROOT_MATERIAL):
            old = struct.unpack_from("<i", shader, at2)[0]
            struct.pack_into("<i", shader, at2, -1 if old < 0 else string(src.string(old)))
        struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
        first = len(blocks)
        struct.pack_into("<i", shader, 40, first + 4 if textures >= 0 else -1)
        centre = sphere([v[0] for v in verts_])
        new = [("BSTriShape", shape_block(string(tag), shape_flags, verts_, tris_, first + 1, first + 3, -1)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSLightingShaderProperty", bytes(shader))]
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(src, textures))))
        for kind, b_ in new:
            names.append(kind)
            blocks.append(b_)
        added.append(first)

    for tag, vs_, ts_, src_, at2_ in shapes_:
        add_lit(tag, vs_, ts_, src_, at2_)

    hat = sap["hat"]
    hat["glow_shader"].__globals__["GLOW"] = FLAME
    hat["glow_shader"].__globals__["GLOW_STRENGTH"] = 2.5
    fv, ft = flame_shape(bones, y, args.light_z - 2.0)
    eff = bytearray(hat["glow_shader"](string("")))
    f1, f2 = struct.unpack_from("<2I", eff, 12)
    struct.pack_into("<2I", eff, 12, f1 | SKINNED_FLAG, f2 & ~hat["VERTEX_COLOURS"])
    first = len(blocks)
    centre = sphere([v[0] for v in fv])
    for kind, b_ in (("BSTriShape", shape_block(string("PAXPharosFlame"), shape_flags, fv, ft, first + 1, first + 3, -1)),
                     ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                     ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
                     ("BSEffectShaderProperty", bytes(eff))):
        names.append(kind)
        blocks.append(b_)
    added.append(first)
    shapes_.append(("PAXPharosFlame", fv, ft, None, None))

    # the light: a value node on the Tank_Armor bone node at the pole's top (INDEX 0: none)
    lit_at = place["to_bone"](bones[BODY_BONE], (0.0, y, args.light_z))        # the node hangs on the Tank_Armor bone node: its own frame
    value = struct.pack("<iIiI", string("AddOnNode%d" % args.index), 0, -1, 14) + struct.pack("<3f", *lit_at) \
        + struct.pack("<9f", 1, 0, 0, 0, 1, 0, 0, 0, 1) + struct.pack("<fiI", 1.0, -1, 0) + struct.pack("<IB", args.index, 0)
    if args.index > 0:
        names.append("BSValueNode")
        blocks.append(value)
        bone_node = blocks[node]
        bat = NODE_HEAD + 4 * struct.unpack_from("<I", bone_node, 4)[0]
        kids = struct.unpack_from("<I", bone_node, bat)[0]
        if len(bone_node) != bat + 4 + 4 * kids:
            raise SystemExit("the bone node is not laid out as expected")
        blocks[node] = bone_node[:bat] + struct.pack("<I", kids + 1) + bone_node[bat + 4:] + struct.pack("<i", len(blocks) - 1)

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
    out += body.d[body.blocks[-1][1] + body.blocks[-1][2]:]
    with open(args.out, "xb") as fh:
        fh.write(out)

    check = Nif(args.out)
    for i in range(1, kept):
        if i != node and bytes(block_of(check, i)) != bytes(block_of(body, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    originals = place["posed"](os.path.join(meshes, BODY), bones)
    shapes = place["posed"](args.out, bones)
    if len(shapes) != len(originals) + len(shapes_):
        raise SystemExit("FAIL: %d shapes read back, expected %d" % (len(shapes), len(originals) + len(shapes_)))
    found = [check.string(struct.unpack_from("<i", check.d, o)[0]) for (t, o, s) in check.blocks if t == "BSValueNode"]
    if found != (["AddOnNode%d" % args.index] if args.index > 0 else []):
        raise SystemExit("FAIL: value nodes read back as %r" % found)
    print("wrote %s, %d bytes; %s; %d added shapes, light node %s; reads back" % (
        args.out, len(out), ", ".join("%s %d vertices" % (s[0], len(s[1])) for s in shapes_), len(shapes_), ("at (0, %.1f, %.1f)" % (y, args.light_z)) if args.index > 0 else "none"))


if __name__ == "__main__":
    main()
