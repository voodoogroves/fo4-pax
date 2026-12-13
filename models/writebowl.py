#!/usr/bin/env python3
"""Write the Cherry Bomb bowl helmet: the T-51 helmet's model with every vanilla triangle taken out (one tiny one stays
in each shape) and the Nuka-Girl rocket suit's glass bowl and collar added, all weighted to the suit's HEAD bone.
Standard library.

  python3 -I writebowl.py MESHES GLASS.nif OUT.nif [--cowl SUIT_BODY.nif] [--scale 1.25] [--dz 0] [--dy 0]

MESHES is the build's extracted folder (actors/powerarmor/characterassets); GLASS.nif is the game's
`DLC04/Clothes/NukaSpaceSuit/NukaSpaceSuitF_HelmetGlass.nif` (or the male one); --cowl is the suit's body file, whose
neck cup (the largest loose part of `NukaSpaceGirl_HelmetBase:2`) is added under the bowl. The source is in head-model
coordinates (Z up, Y forward); the suit's head is the same head shifted by (0, -3.67, 139.25) (the training hat's
measurement, `fo4-nif-models`), so each vertex is scaled about the bowl's centre, shifted, and written in the HEAD
bone's frame. The vanilla blocks stay byte for byte, except the triangle lists. Derived from game files: keep the
output out of every repo.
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
hat = runpy.run_path(os.path.join(HERE, "writehat.py"))
sup = runpy.run_path(os.path.join(HERE, "writesuper.py"))
Nif, NODES, ints, block_of, sphere = (claw[n] for n in ("Nif", "NODES", "ints", "block_of", "sphere"))
shape_data, SKINNED_FLAG, ROOT_MATERIAL, NODE_HEAD = (
    claw["shape_data"], claw["SKINNED_FLAG"], claw["ROOT_MATERIAL"], claw["NODE_HEAD"])
shape_block, header_parts, place = leg["shape_block"], shield["header_parts"], leg["place"]
unit, sub = claw["unit"], claw["sub"]
chop = sup["chop"]
HELMET = "actors/powerarmor/characterassets/mods/pa_t51_helmet.nif"
BONE = "HEAD"
SHIFT = (0.0, -3.67, 139.25)              # head-model coordinates -> suit coordinates
VERTEX_COLOURS = hat["VERTEX_COLOURS"]
SHAPES = ("NukaSpaceGirl_HelmetGlassBase:0", "NukaSpaceGirl_HelmetGlass:1")
COWL_SHAPE = "NukaSpaceGirl_HelmetBase:2"


def save(body, blocks, names, strings, path):
    """Write a nif made of `blocks` with the header, string table and footer of `body`."""
    (before, after), _ = header_parts(body.d)
    types = list(dict.fromkeys(names))
    out = bytearray(before + struct.pack("<I", len(blocks)) + after)
    out += struct.pack("<H", len(types))
    for t in types:
        out += struct.pack("<I", len(t)) + t.encode()
    out += struct.pack("<%dH" % len(names), *(types.index(t) for t in names))
    out += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    out += struct.pack("<II", len(strings), max(len(t) for t in strings))
    for t in strings:
        out += struct.pack("<I", len(t)) + t.encode("latin1")
    out += struct.pack("<I", 0)
    for b in blocks:
        out += b
    end = body.blocks[-1][1] + body.blocks[-1][2]
    out += body.d[end:]
    with open(path, "xb") as fh:
        fh.write(out)
    return bytes(out)


def two_lamps(meshes, bones, quat, side, spot, path, turn=0.0):
    """The vanilla headlamp model with a second lamp: one each side (+-side along suit X) of the connect point.
    The light itself is the model's AddOnNode, so each lamp carries its own."""
    lamp = Nif(os.path.join(meshes, "actors/powerarmor/characterassets/mods/pa_t51_headlamp.nif"))
    blocks = [bytes(block_of(lamp, i)) for i in range(len(lamp.blocks))]
    names = [b[0] for b in lamp.blocks]
    if names != ["NiNode", "BSXFlags", "BSConnectPoint::Children", "NiNode", "BSValueNode", "BSSubIndexTriShape",
                 "BSLightingShaderProperty", "BSShaderTextureSet"]:
        raise SystemExit("FAIL: the headlamp model is not laid out as expected")
    # the offset in the lamp's own axes: suit X -> bone axes -> the connect point's rotation
    base, moved = place["to_bone"](bones[BONE], spot), place["to_bone"](bones[BONE], (spot[0] + side, spot[1], spot[2]))
    d = [moved[k] - base[k] for k in range(3)]
    w, x, y, z = quat
    r = (1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
         2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
         2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y))
    local = tuple(sum(r[3 * a + b] * d[a] for a in range(3)) for b in range(3))           # r transposed
    print("lamp offset in the lamp's axes: %.2f %.2f %.2f" % local)

    def moved_by(block, o):
        b = bytearray(block)
        struct.pack_into("<3f", b, 16, *o)
        return bytes(b)
    minus = tuple(-c for c in local)
    helper2 = bytearray(moved_by(blocks[3], minus))
    if turn:                                                      # test: aim the second light another way
        c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        struct.pack_into("<9f", helper2, 28, c, -n, 0, n, c, 0, 0, 0, 1)
    struct.pack_into("<I", helper2, len(helper2) - 4, 9)                       # its child: the second value node
    blocks[3], blocks[5] = moved_by(blocks[3], local), moved_by(blocks[5], local)
    blocks += [bytes(helper2), blocks[4], moved_by(blocks[5], minus)]
    names += ["NiNode", "BSValueNode", "BSSubIndexTriShape"]
    root = blocks[0]
    if root[-12:] != struct.pack("<3I", 2, 3, 5):
        raise SystemExit("FAIL: the lamp root is not laid out as expected")
    blocks[0] = root[:-12] + struct.pack("<5I", 4, 3, 5, 8, 10)
    save(lamp, blocks, names, list(lamp.strings), path)
    print("wrote %s: two lamps, each with its own AddOnNode" % path)


def move_lamp(block, at, rotation=None):
    """The helmet's connect points, with the headlamp one hung on BONE at `at` (bone coordinates)."""
    out = [block[:8]]
    count, pos = struct.unpack_from("<I", block, 4)[0], 8
    for _ in range(count):
        start = pos
        n = struct.unpack_from("<I", block, pos)[0]
        parent = block[pos + 4:pos + 4 + n]
        pos += 4 + n
        n = struct.unpack_from("<I", block, pos)[0]
        name = block[pos + 4:pos + 4 + n]
        pos += 4 + n
        quat, move, scale = block[pos:pos + 16], block[pos + 16:pos + 28], block[pos + 28:pos + 32]
        pos += 32
        if name == b"p-Headlamp":
            if rotation is not None:
                rotation += struct.unpack("<4f", quat)
            parent = BONE.encode()
            move = struct.pack("<3f", *at)
        out.append(struct.pack("<I", len(parent)) + parent + struct.pack("<I", len(name)) + name + quat + move + scale)
    out.append(block[pos:])
    return b"".join(out)


def biggest(tris, verts):
    """The triangle indices of the largest loose part. Vertices at the same spot count as one, so a texture
    seam (which splits a vertex in two) does not cut a ring into halves."""
    spot = {}
    weld = [spot.setdefault(tuple(round(c, 3) for c in v), n) for n, v in enumerate(verts)]
    tris = [tuple(weld[i] for i in t) for t in tris]
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in tris:
        for i in t[1:]:
            parent[find(i)] = find(t[0])
    groups = {}
    for n, t in enumerate(tris):
        groups.setdefault(find(t[0]), []).append(n)
    return max(groups.values(), key=len)


def smallest(shape):
    """The index of the shape's smallest triangle: the one we leave so no shape is empty."""
    area = lambda t: sum(c * c for c in claw["cross"](claw["sub"](shape["verts"][t[1]], shape["verts"][t[0]]),
                                                       claw["sub"](shape["verts"][t[2]], shape["verts"][t[0]])))
    return min(range(len(shape["tris"])), key=lambda i: area(shape["tris"][i]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("glass")
    ap.add_argument("out")
    ap.add_argument("--cowl")
    ap.add_argument("--chrome", action="store_true", help="the base ring in the car's chrome")
    ap.add_argument("--bone", default="Chest")     # HEAD turns with the head; Chest stays with the torso
    ap.add_argument("--scale", type=float, default=1.25)
    ap.add_argument("--dz", type=float, default=0.0)
    ap.add_argument("--dy", type=float, default=0.0)
    ap.add_argument("--lamp", default="0,11,131.5")      # the headlamp, in suit coordinates (with --lamps: the right one, x mirrored)
    ap.add_argument("--turn", type=float, default=0.0, help="test: turn the second lamp's light this many degrees")
    ap.add_argument("--lamps", help="also write the two-lamp model here (needs the vanilla lamp model beside the meshes)")
    args = ap.parse_args()
    global BONE
    BONE = args.bone
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    src = Nif(args.glass)
    got = {q["name"]: q for q in src.shapes()}
    low = [v for n in SHAPES for v in got[n]["verts"]]
    centre = tuple((min(v[k] for v in low) + max(v[k] for v in low)) / 2 for k in range(3))
    shift = (SHIFT[0], SHIFT[1] + args.dy, SHIFT[2] + args.dz)
    s = args.scale
    world = lambda v: tuple(centre[k] + (v[k] - centre[k]) * s + shift[k] for k in range(3))
    val = lambda b_: tuple(x / 127.5 - 1 for x in b_)

    def convert(name, src=src, got=got, loose=False):
        data = shape_data(src, name)
        q = got[name]
        if data["local"][1] != (1, 0, 0, 0, 1, 0, 0, 0, 1) or len(data["vertices"][0]) != 32:
            raise SystemExit("FAIL: %s is not an unrotated 32-byte-vertex shape" % name)
        tris = [tuple(t) for t in q["tris"]]
        if loose:                                   # only the largest loose part, its vertices renumbered
            tris = [tris[n] for n in biggest(tris, q["verts"])]
        used = sorted({i for t in tris for i in t})
        number = {old: new for new, old in enumerate(used)}
        tris = [tuple(number[i] for i in t) for t in tris]
        verts = []
        for old in used:
            raw, v = data["vertices"][old], q["verts"][old]
            w = world(v)
            p0 = place["to_bone"](bones[BONE], w)
            dj = lambda d, w=w, p0=p0: unit(sub(place["to_bone"](bones[BONE], tuple(w[a] + d[a] for a in range(3))), p0))
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            verts.append((p0, raw[8:12], dj(val(raw[12:15])), dj(val(raw[16:19])), bit))
        for i in range(len(src.blocks)):
            if src.blocks[i][0].endswith("TriShape") and src.av_object(i)[0] == name:
                _, _, p = src.av_object(i)
                alpha = struct.unpack_from("<i", src.d, p + 24)[0]
        return verts, tris, data["shader"], alpha

    body = Nif(os.path.join(meshes, HELMET))
    blocks = [bytes(block_of(body, i)) for i in range(len(body.blocks))]
    lamp = tuple(float(c) for c in args.lamp.split(","))
    spot = (0.0, lamp[1], lamp[2]) if args.lamps else lamp          # two lamps hang either side of a centre point
    point, quat = next(i for i, b in enumerate(body.blocks) if b[0] == "BSConnectPoint::Parents"), []
    blocks[point] = move_lamp(blocks[point], place["to_bone"](bones[BONE], spot), quat)
    names = [b[0] for b in body.blocks]
    strings = list(body.strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    node = next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == BONE)

    # Take the vanilla helmet out: every triangle but the smallest one of each shape.
    vanilla = place["posed"](os.path.join(meshes, HELMET), bones)
    for number, shape in enumerate(vanilla):
        keep = smallest(shape)
        chop(blocks, names, shape, set(range(len(shape["tris"]))) - {keep}, which=number)
    print("%d vanilla helmet shapes emptied to one triangle each" % len(vanilla))

    def string(text):
        if text not in strings:
            strings.append(text)
        return strings.index(text)

    added = []

    def add(tag, verts, tris, shader_at, alpha_at, src=src, material=None):
        shader = bytearray(block_of(src, shader_at))
        kind = src.blocks[shader_at][0]
        if kind == "BSLightingShaderProperty":
            names_at, flags_at = (4, ROOT_MATERIAL), 16
            textures = struct.unpack_from("<i", shader, 40)[0]
            if (textures >= 0 and src.blocks[textures][0] != "BSShaderTextureSet") or \
                    struct.unpack_from("<Ii", shader, 8) != (0, -1):
                raise SystemExit("FAIL: unexpected shader layout")
        elif kind == "BSEffectShaderProperty":
            names_at, flags_at, textures = (0,), 12, -1
            if struct.unpack_from("<Ii", shader, 4) != (0, -1):
                raise SystemExit("FAIL: unexpected effect shader layout")
        else:
            raise SystemExit("FAIL: a shader of kind " + kind)
        for at2 in names_at:
            old = struct.unpack_from("<i", shader, at2)[0]
            struct.pack_into("<i", shader, at2, -1 if old < 0 else string(material or src.string(old)))
        a, b_ = struct.unpack_from("<2I", shader, flags_at)
        struct.pack_into("<2I", shader, flags_at, a | SKINNED_FLAG, b_ & ~VERTEX_COLOURS)
        first = len(blocks)
        if textures >= 0:
            struct.pack_into("<i", shader, 40, first + 4)
        alpha_block = -1
        extra = []
        if textures >= 0:
            extra.append(("BSShaderTextureSet", bytes(block_of(src, textures))))
        if alpha_at >= 0:
            alpha = bytearray(block_of(src, alpha_at))
            name, count_, controller = struct.unpack_from("<iIi", alpha)
            if src.blocks[alpha_at][0] != "NiAlphaProperty" or (count_, controller) != (0, -1):
                raise SystemExit("FAIL: unexpected alpha settings")
            struct.pack_into("<i", alpha, 0, -1 if name < 0 else string(src.string(name)))
            alpha_block = first + 4 + len(extra)
            extra.append(("NiAlphaProperty", bytes(alpha)))
        centre_ = sphere([v[0] for v in verts])
        new = [("BSTriShape", shape_block(string(tag), shape_flags, verts, tris, first + 1, first + 3, alpha_block)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre_, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               (kind, bytes(shader))] + extra
        for k, b2 in new:
            names.append(k)
            blocks.append(b2)
        added.append(first)
        print("%s: %d vertices, %d triangles, %s" % (tag, len(verts), len(tris), kind))

    for tag, name in (("PAXBowlBase:0", SHAPES[0]), ("PAXBowlGlass:1", SHAPES[1])):
        verts, tris, shader_at, alpha_at = convert(name)
        if name == SHAPES[0] and args.chrome:          # the ring: the car's chrome (its chassis shader, one flat glossy UV point), like a headlight bezel
            car = Nif(os.path.join(meshes, "vehicles/automotive/sportscar01.nif"))
            add(tag, verts, tris, shape_data(car, "SportsCar01:2")["shader"], -1, src=car, material="materials\\PAX\\CherryChromeRing.bgsm")
            continue
        add(tag, verts, tris, shader_at, alpha_at)
    if args.cowl:
        suit = Nif(args.cowl)
        cowl_got = {q["name"]: q for q in suit.shapes()}
        verts, tris, shader_at, alpha_at = convert(COWL_SHAPE, suit, cowl_got, True)
        add("PAXBowlCowl:2", verts, tris, shader_at, alpha_at, suit)

    if args.lamps:
        two_lamps(meshes, bones, quat, lamp[0], spot, args.lamps, args.turn)
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + tuple(added)
    blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

    out = save(body, blocks, names, strings, args.out)

    check = Nif(args.out)
    shapes = place["posed"](args.out, bones)
    if len(shapes) != len(vanilla) + len(added) or any(sh["bones"] != [BONE] for sh in shapes[-len(added):]):
        raise SystemExit("FAIL: the added shapes do not read back")
    lo = [min(v[k] for sh in shapes[-len(added):] for v in sh["verts"]) for k in range(3)]
    hi = [max(v[k] for sh in shapes[-len(added):] for v in sh["verts"]) for k in range(3)]
    print("wrote %s, %d bytes; reads back; bowl in suit coordinates x %.1f..%.1f, y %.1f..%.1f, z %.1f..%.1f" % (
        args.out, len(out), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))


if __name__ == "__main__":
    main()
