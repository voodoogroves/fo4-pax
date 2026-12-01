#!/usr/bin/env python3
"""Write the PAX training helmet as a worn model: the base game's T-45 power armor helmet, worn by
a person. Standard library only.

  python3 -I writehat.py MESHES OUT.nif [--female]

MESHES holds, extracted from "Fallout4 - Meshes.ba2":
actors/powerarmor/characterassets/mods/pa_t45_helmet.nif and
actors/character/characterassets/basemalehead.nif, basefemalehead.nif and
faceparts/maleheadrear.nif, femaleheadrear.nif, and the bolt-ons in BOLTS. The helmet keeps its
size and textures; its vertices are moved down onto the wearer's head (one shift, the same for
either sex) and weighted wholly to Head_skin, in the head model's coordinates. The suit's own neck
insert is replaced by a black cover under the helmet: the base head's two shapes (face and back
of the skull), pushed out a little, keeping their weights so it bends with the neck.
The bolt-ons are base game props, placed as mockup_hat.py's "lopsided" set, each with shapes of its own
and its own textures. Round 1: the coil over one ear and the capacitor on the other. Round 2: two
vacuum tubes on the crown, glass and all. Round 3: the Protectron head's insides, upright on
the centre line. Round 4: the sign on the back. Round 5:
the light on its stalk, glowing red, and wires in the hose's rubber. The output is derived from game files: keep
it out of every repo.
"""
import argparse
import math
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
claw, harness, split = leg["claw"], leg["harness"], leg["split"]
mock = runpy.run_path(os.path.join(HERE, "mockup_hat.py"))
Nif = leg["claw"]["Nif"]
sphere, block_of, header_parts = (leg[n] for n in ("sphere", "block_of", "header_parts"))
NODE_HEAD, SKINNED, ROOT_MATERIAL = leg["NODE_HEAD"], leg["SKINNED"], leg["ROOT_MATERIAL"]
STATIC, SKINNED_FLAG = leg["STATIC"], leg["SKINNED_FLAG"]
COLOURED, VERTEX_COLOURS = leg["COLOURED"], leg["VERTEX_COLOURS"]
SHIFT = (0.0, 3.67, -139.25)        # from the suit helmet's stored place to the head model's
BONE, WAS = "Head_skin", "HEAD"     # the node the vertices follow, and its name in the suit model
COVER = "HelmetNeck001:0"           # the suit's neck insert, whose place the neck cover takes
OUTSIDE = 0.4                       # how far the cover stands off the base head
SHINE = 76                          # offset of the smoothness value in a lighting shader


# The Protectron head's insides. The model lies on its side (X up, Y forward), so it is stood up
# first, and its flat effect cards (LightPlane, and groups of four triangles or fewer) are left out.
INSIDES = "actors/robot/parts/headprotectron"
STAND = ((0, 0, -1), (0, 1, 0), (1, 0, 0))
# Each prop: model, where its middle goes on the head model, its largest side, turns about X, Y, Z.
BOLTS = (("props/ms11powerrelaycoil", (-13.0, -2.0, 6.0), 6.5, (0, 0, -90)),
         ("props/bosreflexcapacitor/bosreflexcapacitor", (13.0, -3.0, 6.0), 7.25, (0, 0, 90)),
         ("props/vacuumtube01", (-8.2, 0.0, 17.2), 9.0, (0, -40, 0)),      # the tall tube
         ("props/vacuumtube01", (5.8, -4.0, 16.4), 5.5, (14, 22, 0)),      # the short one
         (INSIDES, (0.0, -3.0, 18.5), 9.5, (0, 0, 0)))


def turn(v, angles):
    """Rotate about X, then Y, then Z (degrees), as the mockup does."""
    v = list(v)
    for axis, degrees in enumerate(angles):
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        a, b = (axis + 1) % 3, (axis + 2) % 3
        v[a], v[b] = v[a] * c - v[b] * s, v[a] * s + v[b] * c
    return v


def prop(meshes, path, at, size, angles):
    """A prop, placed. Its shapes are joined by the kind of shader they wear (a tube's
    metal, then its see-through glass, which wear one shader each). For each kind: the points,
    32-byte skinned vertices, triangle bytes, the source model, and that shader's and its alpha
    settings' block numbers."""
    nif = Nif(os.path.join(meshes, path + ".nif"))
    shapes = list(nif.shapes())             # node transforms applied to the points
    blocks = [i for i, b in enumerate(nif.blocks) if b[0].endswith("TriShape")]
    if len(shapes) != len(blocks):
        raise SystemExit("FAIL: %s holds an empty shape" % path)
    pairs = list(zip(blocks, shapes))
    stand = path == INSIDES
    if stand:
        loose = mock["nifpreview"]["loose_parts"]
        pairs = [(b, dict(q, tris=[t for g in loose(q) if len(g) > 4 for t in g],
                          verts=[tuple(sum(STAND[a][k] * v[k] for k in range(3)) for a in range(3))
                                 for v in q["verts"]]))
                 for b, q in pairs if not q["name"].startswith("LightPlane")]
    used = [q["verts"][i] for _, q in pairs for t in q["tris"] for i in t]
    low = [min(v[k] for v in used) for k in range(3)]
    high = [max(v[k] for v in used) for k in range(3)]
    scale = size / max(h - l for h, l in zip(high, low))
    parents = nif.parents()
    groups = {}
    for block, shape in pairs:
        turns, node = [nif.av_object(block)[1][1]], block
        while node in parents:
            node = parents[node]
            turns.append(nif.av_object(node)[1][1])
        _, _, p = nif.av_object(block)
        shader, alpha = struct.unpack_from("<2i", nif.d, p + 20)
        desc, ntris, count, _ = struct.unpack_from("<QIHI", nif.d, p + 28)
        if desc not in (STATIC, COLOURED, SKINNED):      # a skinned prop loses its own bones
            raise SystemExit("FAIL: %s: unexpected layout %x" % (path, desc))
        stride = (desc & 0xF) * 4

        def turned(v):                      # a direction through the model's turns and ours
            for r in turns:
                v = [sum(r[3 * a + k] * v[k] for k in range(3)) for a in range(3)]
            if stand:
                v = [sum(STAND[a][k] * v[k] for k in range(3)) for a in range(3)]
            return turn(v, angles)

        def packed(c):
            return max(0, min(255, round((c + 1) * 127.5)))
        group = groups.setdefault(nif.blocks[shader][0], {"points": [], "body": bytearray(), "faces": [],
                                                          "nif": nif, "shader": shader, "alpha": alpha})
        base = len(group["points"])
        kept = sorted({i for t in shape["tris"] for i in t})
        place = {old: base + new for new, old in enumerate(kept)}
        for n in kept:
            raw = nif.d[p + 46 + stride * n:p + 66 + stride * n]    # any vertex colour is dropped
            v = turn([(shape["verts"][n][k] - (low[k] + high[k]) / 2) * scale for k in range(3)], angles)
            point = tuple(v[k] + at[k] for k in range(3))
            along = turned([struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1])
            normal = [packed(c) for c in turned([b / 127.5 - 1 for b in raw[12:15]])]
            tangent = [packed(c) for c in turned([b / 127.5 - 1 for b in raw[16:19]])]
            group["points"].append(point)
            group["body"] += (struct.pack("<3e", *point) + struct.pack("<e", along[0]) + raw[8:12]
                              + bytes(normal) + bytes((packed(along[1]),)) + bytes(tangent)
                              + bytes((packed(along[2]),)) + struct.pack("<4e4B", 1, 0, 0, 0, 0, 0, 0, 0))
        group["faces"] += [tuple(place[i] for i in t) for t in shape["tris"]]
    return list(groups.values())


# The sign on the back: the base game's "Caution: Hazardous Material" board, which faces back as
# stored. It is bent to the helmet's back (mockup_hat.py's profile) and held by two bolt heads.
SIGN = "setdressing/signage/signbiohazard02"
SIGN_WIDE, SIGN_BOTTOM, BOLT_IN, BOLT_RADIUS = 11.0, 3.5, 0.45, 0.35
CUTS = 3                            # times each triangle is cut in four, so the board can bend
SUNK = 0.15                         # how far the board's rear edge reaches into the helmet
CABLE_AT = (15.0, 3.0, 0.0)         # a spot on the helmet's rubber hose: the wires' texture
GLOW, GLOW_STRENGTH = (1.0, 0.08, 0.04), 2.0      # the bulb's colour and brightness


def packed(c):
    return max(0, min(255, round((c + 1) * 127.5)))


def bent_back(x, z):
    """The y of the sign's rear face at (x, z)."""
    return mock["behind"](z) - mock["STANDOFF"] + mock["WRAP"] * (x / 6.0) ** 2


def rear_of(shape):
    """A function giving the helmet's rearmost y near (x, z), or None where there is none."""
    verts = [tuple(v[k] + SHIFT[k] for k in range(3)) for v in shape["verts"]]
    cells = {}
    for t in shape["tris"]:
        a, b, c = (verts[i] for i in t)
        if min(a[1], b[1], c[1]) > 0:
            continue
        for i in range(9):
            for j in range(9 - i):
                q = [a[k] + (b[k] - a[k]) * i / 8 + (c[k] - a[k]) * j / 8 for k in range(3)]
                cell = (round(q[0] * 2), round(q[2] * 2))
                cells[cell] = min(q[1], cells.get(cell, q[1]))

    def rear(x, z):
        near = [cells[k] for k in ((round(x * 2) + i, round(z * 2) + j) for i in (-1, 0, 1) for j in (-1, 0, 1))
                if k in cells]
        return min(near) if near else None
    return rear


def sign(meshes, rear):
    """The sign as a group like prop() makes, and the points its bolts go at. Its face keeps a
    smooth bend; the rear of its edges reaches back to the helmet (`rear`), so no gap shows."""
    nif = Nif(os.path.join(meshes, SIGN + ".nif"))
    block = first(nif, "TriShape")
    _, _, p = nif.av_object(block)
    shader, alpha = struct.unpack_from("<2i", nif.d, p + 20)
    desc, _, count, _ = struct.unpack_from("<QIHI", nif.d, p + 28)
    shape = next(iter(nif.shapes()))
    if desc != STATIC or alpha != -1:
        raise SystemExit("FAIL: the sign is not as expected")
    raws = [nif.d[p + 46 + 20 * n:p + 66 + 20 * n] for n in range(count)]
    points, raws, tris = split(shape["verts"], raws, shape["tris"], CUTS)
    low = [min(v[k] for v in points) for k in range(3)]
    high = [max(v[k] for v in points) for k in range(3)]
    scale = SIGN_WIDE / (high[0] - low[0])
    group = {"points": [], "body": bytearray(), "faces": tris, "nif": nif, "shader": shader, "alpha": -1}
    gaps = []
    for v, raw in zip(points, raws):
        x = (v[0] - (low[0] + high[0]) / 2) * scale
        z = SIGN_BOTTOM + (v[2] - low[2]) * scale
        point = (x, bent_back(x, z) + (v[1] - high[1]) * scale, z)
        if v[1] > high[1] - 0.01 and rear(x, z) is not None:        # on the board's rear
            point = (x, max(point[1], rear(x, z) + SUNK), z)
            gaps.append(rear(x, z) - bent_back(x, z))
        slope_x = (bent_back(x + 0.01, z) - bent_back(x - 0.01, z)) / 0.02
        slope_z = (bent_back(x, z + 0.4) - bent_back(x, z - 0.4)) / 0.8

        def unit(a):
            n = math.sqrt(sum(c * c for c in a)) or 1.0
            return [c / n for c in a]
        was_normal = [b / 127.5 - 1 for b in raw[12:15]]
        was_tangent = [b / 127.5 - 1 for b in raw[16:19]]
        was_bit = [struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1]
        normal = unit([was_normal[0] - slope_x * was_normal[1], was_normal[1],
                       was_normal[2] - slope_z * was_normal[1]])
        lean = lambda t: unit([t[0], t[1] + slope_x * t[0] + slope_z * t[2], t[2]])
        tangent, bit = lean(was_tangent), lean(was_bit)
        group["points"].append(point)
        group["body"] += (struct.pack("<3e", *point) + struct.pack("<e", bit[0]) + raw[8:12]
                          + bytes([packed(c) for c in normal]) + bytes((packed(bit[1]),))
                          + bytes([packed(c) for c in tangent]) + bytes((packed(bit[2]),))
                          + struct.pack("<4e4B", 1, 0, 0, 0, 0, 0, 0, 0))
    print("sign: the helmet is %.2f to %.2f behind the board's bend" % (min(gaps), max(gaps)))
    height = (high[2] - low[2]) * scale
    spots = []
    for x in (-SIGN_WIDE / 2 + BOLT_IN, SIGN_WIDE / 2 - BOLT_IN):
        z = SIGN_BOTTOM + height - BOLT_IN
        spots.append((x, bent_back(x, z) - (high[1] - low[1]) * scale, z))
    return group, spots


def metal(solids, spot, helmet, points, raws):
    """Plain solids in the helmet's own material: its shader, all textured from the helmet vertex
    nearest to `spot`."""
    group = {"points": [], "body": bytearray(), "faces": [], "nif": helmet[0], "shader": helmet[1],
             "alpha": -1}
    near = min(range(len(points)), key=lambda i: math.dist(points[i], spot))
    anchor = struct.unpack_from("<2e", raws[near], 8)
    for solid in solids:
        # flat_faced spreads the texture round the part's own coordinates: centre them first.
        mid = tuple(sum(v[k] for v in solid["verts"]) / len(solid["verts"]) for k in range(3))
        shifted = {"verts": [(v[0] - mid[0] + 14, v[1] - mid[1], v[2] - mid[2]) for v in solid["verts"]],
                   "tris": solid["tris"]}
        vertices, tris = claw["flat_faced"](shifted, None, anchor)
        base = len(group["points"])
        for at, uv, normal, tangent, bit in vertices:
            add(group, (at[0] + mid[0] - 14, at[1] + mid[1], at[2] + mid[2]), uv, normal, tangent, bit)
        group["faces"] += [tuple(base + i for i in t) for t in tris]
    return group


def add(group, point, uv, normal, tangent, bit):
    group["points"].append(point)
    group["body"] += (struct.pack("<3e", *point) + struct.pack("<e", bit[0]) + uv
                      + bytes([packed(c) for c in normal]) + bytes((packed(bit[1]),))
                      + bytes([packed(c) for c in tangent]) + bytes((packed(bit[2]),))
                      + struct.pack("<4e4B", 1, 0, 0, 0, 0, 0, 0, 0))


def glow_shader(name):
    """An effect shader that ignores the lighting: one solid colour, so the bulb looks lit. `name`
    is the string number of an empty name."""
    def sized(text):
        return struct.pack("<I", len(text)) + text
    # Skinned and depth tested; depth written.
    return (struct.pack("<iIiII4f", name, 0, -1, 0x80000002, 0x00000001, 0, 0, 1, 1)
            + sized(b"textures\\Effects\\ColorWhiteUtility.dds") + bytes((3, 255, 0, 0))
            + struct.pack("<4f4f2f", 1, 1, 1, 1, *GLOW, 1.0, GLOW_STRENGTH, 100.0)
            + sized(b"") * 4 + struct.pack("<f", 1.0))




def first(nif, kind):
    return next(i for i, b in enumerate(nif.blocks) if b[0].endswith(kind))


def skinning(nif):
    """A one-shape model's bone names and, for each, its 68 bytes of bone data."""
    names = nif.bones(first(nif, "BSSkin::Instance"))
    data = bytes(block_of(nif, first(nif, "BSSkin::BoneData")))
    return {name: data[4 + 68 * n:72 + 68 * n] for n, name in enumerate(names)}


def matte(blocks, at):
    """Make the shader at block `at` flat, dull black: its material file (which shines pale under
    the sky) is dropped, so the model's own settings and black textures apply, with no smoothness
    and no specular light."""
    shader = bytearray(blocks[at])
    name, root = struct.unpack_from("<i", shader, 4)[0], struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
    if len(shader) != 140 or struct.unpack_from("<5f", shader, SHINE) != (1.0,) * 5 or root == name:
        raise SystemExit("FAIL: the neck insert's shader is not as expected")
    struct.pack_into("<i", shader, 4, root)             # the empty name the root material uses
    struct.pack_into("<5f", shader, SHINE, 0, 0, 0, 0, 0)   # smoothness, specular colour, strength
    blocks[at] = bytes(shader)


def cover(sources, order, blocks, at, refs):
    """Replace shape `at` with the base head's own shapes, a little larger, wearing that shape's
    black textures, made dull, and keeping their weights. `order` gives each bone's data; the vertices'
    bone numbers are rewritten to it. Returns the points and bone names."""
    names = list(order)
    body, faces, points, total = bytearray(), [], [], 0
    for source in sources:
        _, _, p = source.av_object(first(source, "TriShape"))
        desc, ntris, count, _ = struct.unpack_from("<QIHI", source.d, p + 28)
        if desc != SKINNED:
            raise SystemExit("FAIL: unexpected vertex layout in the head")
        theirs = source.bones(first(source, "BSSkin::Instance"))
        for v in range(count):
            raw = bytearray(source.d[p + 46 + 32 * v:p + 78 + 32 * v])
            point = struct.unpack_from("<3e", raw)
            normal = [b / 127.5 - 1 for b in raw[12:15]]
            points.append(tuple(point[k] + OUTSIDE * normal[k] for k in range(3)))
            struct.pack_into("<3e", raw, 0, *points[-1])
            weights = struct.unpack_from("<4e", raw, 20)
            raw[28:32] = bytes(names.index(theirs[b]) if w > 0 else 0 for b, w in zip(raw[28:32], weights))
            body += raw
        start = p + 46 + 32 * count
        faces += [tuple(total + i for i in struct.unpack_from("<3H", source.d, start + 6 * t))
                  for t in range(ntris)]
        total += count
    packed = b"".join(struct.pack("<3H", *t) for t in faces)
    old = blocks[at]
    skin = struct.unpack_from("<i", old, NODE_HEAD + 16)[0]
    shader, alpha = struct.unpack_from("<2i", old, NODE_HEAD + 20)
    # Dismemberment segments as the helmet's: the first empty, the second holding every triangle.
    n = len(faces)
    segments = struct.pack("<3I", n, 2, 2) + struct.pack("<IIiI", 0, 0, -1, 0) \
        + struct.pack("<IIiI", 0, n, -1, 0)
    blocks[at] = (old[:NODE_HEAD] + struct.pack("<4f3iQIHI", *sphere(points), skin, shader, alpha, SKINNED,
                  n, total, len(body) + len(packed)) + bytes(body) + packed + segments)
    matte(blocks, shader)
    data = struct.unpack_from("<i", blocks[skin], 4)[0]
    blocks[data] = struct.pack("<I", len(names)) + b"".join(order[name] for name in names)
    blocks[skin] = struct.pack("<iiI%diI" % len(names), 0, data, len(names), *(refs[n] for n in names), 0)
    return points, names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--female", action="store_true", help="cover the female neck")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    base = Nif(os.path.join(meshes, "actors/powerarmor/characterassets/mods/pa_t45_helmet.nif"))
    head = Nif(os.path.join(meshes, "actors/character/characterassets/base%smalehead.nif" % ("fe" if args.female else "")))
    rear = Nif(os.path.join(meshes, "actors/character/characterassets/faceparts/%smaleheadrear.nif"
                            % ("fe" if args.female else "")))
    order = {**skinning(rear), **skinning(head)}      # every bone either shape is weighted to
    nif_of = {name: nif for nif in (rear, head) for name in skinning(nif)}
    blocks = [bytes(block_of(base, i)) for i in range(len(base.blocks))]
    names = [b[0] for b in base.blocks]
    strings = list(base.strings)
    bone = next(i for i, n in enumerate(names) if n == "NiNode" and base.av_object(i)[0] == WAS)
    if BONE in strings or strings.count(WAS) != 1:
        raise SystemExit("FAIL: the helmet's bone names are not as expected")
    strings[strings.index(WAS)] = BONE      # the node keeps its place in the table, renamed

    # The head model's own transform for the bone, so our vertices share its coordinates.
    find = lambda nif, kind: next(i for i, b in enumerate(nif.blocks) if b[0] == kind)
    in_head = head.bones(find(head, "BSSkin::Instance"))
    transform = bytes(block_of(head, find(head, "BSSkin::BoneData")))[4 + 68 * in_head.index(BONE) + 16:][:52]
    numbers = struct.unpack("<13f", transform)
    rows = numbers[:9]
    if max(abs(c) for c in numbers[9:12]) > 1e-3 or abs(numbers[12] - 1) > 1e-6:
        raise SystemExit("FAIL: the head's bone transform is not a pure rotation")

    # Nodes for every bone the head is weighted to: the game finds the bones by name.
    nodes = {(BONE if base.av_object(i)[0] == WAS else base.av_object(i)[0]): i
             for i, n in enumerate(names) if n == "NiNode"}
    new_nodes = []
    for name in order:
        if name not in nodes:
            model = nif_of[name]
            source = next(i for i, b in enumerate(model.blocks)
                          if b[0] == "NiNode" and model.av_object(i)[0] == name)
            t, r, scale = model.av_object(source)[1]
            if name not in strings:
                strings.append(name)
            nodes[name] = len(blocks)
            new_nodes.append(len(blocks))
            names.append("NiNode")
            blocks.append(struct.pack("<iIiI13fiI", strings.index(name), 0, -1, 14, *t, *r, scale, -1, 0))

    done = []
    for at, kind in enumerate(names):
        if not kind.endswith("TriShape"):
            continue
        if base.av_object(at)[0] == COVER:
            done.append(cover((head, rear), order, blocks, at, nodes))
            continue
        _, local, p = base.av_object(at)
        skin = struct.unpack_from("<i", base.d, p + 16)[0]
        desc, _, count = struct.unpack_from("<QIH", base.d, p + 28)
        if desc != SKINNED or local != ((0, 0, 0), (1, 0, 0, 0, 1, 0, 0, 0, 1), 1):
            raise SystemExit("FAIL: unexpected shape in the suit helmet")
        shape = bytearray(blocks[at])
        points = []
        for v in range(count):
            o = NODE_HEAD + 46 + 32 * v
            old = struct.unpack_from("<3e", shape, o)
            new = tuple(old[k] + SHIFT[k] for k in range(3))
            points.append(new)
            struct.pack_into("<3e", shape, o, *new)
            struct.pack_into("<4e4B", shape, o + 20, 1, 0, 0, 0, 0, 0, 0, 0)
        struct.pack_into("<4f", shape, NODE_HEAD, *sphere(points))
        blocks[at] = bytes(shape)
        data = struct.unpack_from("<i", blocks[skin], 4)[0]
        turned = [tuple(sum(rows[3 * a + k] * q[k] for k in range(3)) for a in range(3)) for q in points]
        blocks[data] = struct.pack("<I4f", 1, *sphere(turned)) + transform
        blocks[skin] = struct.pack("<iiIiI", 0, data, 1, bone, 0)
        done.append((points, [BONE]))

    # The bolt-ons: new blocks after the helmet's own.
    like = next(i for i, n in enumerate(names) if n.endswith("TriShape")
                and base.av_object(i)[0] == "PA_T45_Helmet:3")

    def string(text):
        if text not in strings:
            strings.append(text)
        return strings.index(text)
    looks = []
    placed = [group for spec in BOLTS for group in prop(meshes, *spec)]
    board, spots = sign(meshes, rear_of(next(q for q in base.shapes() if q["name"] == "PA_T45_Helmet:3")))
    # The helmet's main shape, for the bolts' metal: its vertices as moved, and its shader.
    _, _, p = base.av_object(like)
    count = struct.unpack_from("<H", base.d, p + 40)[0]
    moved_raws = [blocks[like][NODE_HEAD + 46 + 32 * v:NODE_HEAD + 78 + 32 * v] for v in range(count)]
    helmet = (base, struct.unpack_from("<i", base.d, p + 20)[0])
    where = [struct.unpack_from("<3e", r) for r in moved_raws]
    heads = [harness["prism"](spot, (0.0, -1.0, 0.0), BOLT_RADIUS, 0.5, 6) for spot in spots]
    # The mockup's stalk (two pieces), its bulb and the wires.
    wires = [piece[1][0] for piece in mock["wiring"]()]
    bulb = wires.pop(2)
    if len(bulb["verts"]) > 60:
        raise SystemExit("FAIL: the mockup's third piece is not the bulb")
    lamp = {"points": [], "body": bytearray(), "faces": list(bulb["tris"]), "raw": glow_shader(string("")),
            "alpha": -1, "nif": None}
    for v in bulb["verts"]:
        add(lamp, v, struct.pack("<2e", 0.5, 0.5), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    placed += [board, metal(heads, spots[0], helmet, where, moved_raws),
               metal(wires, CABLE_AT, helmet, where, moved_raws), lamp]
    for number, group in enumerate(placed):
        points, body, nif = group["points"], bytes(group["body"]), group["nif"]
        faces = b"".join(struct.pack("<3H", *t) for t in group["faces"])
        kind = "BSEffectShaderProperty" if "raw" in group else nif.blocks[group["shader"]][0]
        shader = bytearray(group["raw"]) if "raw" in group else block_of(nif, group["shader"])
        # Where each kind of shader keeps its string references and flag words.
        if kind == "BSLightingShaderProperty":
            names_at, flags_at = (4, ROOT_MATERIAL), 16
            textures = struct.unpack_from("<i", shader, 40)[0]
            if nif.blocks[textures][0] != "BSShaderTextureSet" or struct.unpack_from("<Ii", shader, 8) != (0, -1):
                raise SystemExit("FAIL: unexpected shader layout")
        elif kind == "BSEffectShaderProperty":
            names_at, flags_at, textures = (0,), 12, None
            if struct.unpack_from("<Ii", shader, 4) != (0, -1):
                raise SystemExit("FAIL: unexpected effect shader layout")
        else:
            raise SystemExit("FAIL: a shader of kind " + kind)
        said = []
        if "raw" in group:                  # our own shader: its name is already ours
            names_at, said = (), []
        for offset in names_at:             # every string reference must point into our table
            old = struct.unpack_from("<i", shader, offset)[0]
            struct.pack_into("<i", shader, offset, -1 if old < 0 else string(nif.string(old)))
            said.append(None if old < 0 else nif.string(old))
        first_word, second_word = struct.unpack_from("<2I", shader, flags_at)
        struct.pack_into("<2I", shader, flags_at, first_word | SKINNED_FLAG, second_word & ~VERTEX_COLOURS)
        new = len(blocks)
        extra, extra_names = [], []
        if textures is not None:
            struct.pack_into("<i", shader, 40, new + 4)
            extra, extra_names = [bytes(block_of(nif, textures))], ["BSShaderTextureSet"]
        alpha_block = -1
        if group["alpha"] >= 0:
            alpha = block_of(nif, group["alpha"])
            name, count_, controller = struct.unpack_from("<iIi", alpha)
            if nif.blocks[group["alpha"]][0] != "NiAlphaProperty" or (count_, controller) != (0, -1):
                raise SystemExit("FAIL: unexpected alpha settings")
            struct.pack_into("<i", alpha, 0, -1 if name < 0 else string(nif.string(name)))
            alpha_block = new + 4 + len(extra)
            extra, extra_names = extra + [bytes(alpha)], extra_names + ["NiAlphaProperty"]
        looks.append((new + 3, names_at, tuple(said)))
        ntris, count = len(faces) // 6, len(points)
        if count > 65535:
            raise SystemExit("FAIL: too many vertices")
        segments = struct.pack("<3I", ntris, 2, 2) + struct.pack("<IIiI", 0, 0, -1, 0) \
            + struct.pack("<IIiI", 0, ntris, -1, 0)
        head_bytes = struct.pack("<i", string("PAXHelmet%d:0" % number)) + blocks[like][4:NODE_HEAD]
        blocks += [head_bytes + struct.pack("<4f3iQIHI", *sphere(points), new + 1, new + 3, alpha_block, SKINNED,
                                            ntris, count, len(body) + len(faces)) + body + faces + segments,
                   struct.pack("<iiIiI", 0, new + 2, 1, bone, 0),
                   struct.pack("<I4f", 1, *sphere([tuple(sum(rows[3 * a + k] * q[k] for k in range(3))
                                                         for a in range(3)) for q in points])) + transform,
                   bytes(shader)] + extra
        names += ["BSSubIndexTriShape", "BSSkin::Instance", "BSSkin::BoneData", kind] + extra_names
        new_nodes.append(new)               # a child of the root, like the added bone nodes
        done.append((points, [BONE]))

    # The root node takes the new nodes and shapes as children.
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + tuple(new_nodes)
    blocks[0] = root[:at] + struct.pack("<I%di" % len(children), len(children), *children)

    (before, after), _ = header_parts(base.d)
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
    out += base.d[base.blocks[-1][1] + base.blocks[-1][2]:]
    with open(args.out, "xb") as f:
        f.write(out)

    check = Nif(args.out)                   # the old strings keep their places, so references hold
    for at, names_at, said in looks:
        offset = check.blocks[at][1]
        found = [struct.unpack_from("<i", check.d, offset + k)[0] for k in names_at]
        if any(not -1 <= r < len(check.strings) for r in found) or \
                tuple(check.strings[r] if r >= 0 else None for r in found) != said:
            raise SystemExit("FAIL: a bolt-on's shader names read back wrong")
    shapes = list(check.shapes())
    if len(shapes) != len(done) or check.strings != strings:
        raise SystemExit("FAIL: the model does not read back")
    for s, (points, follows) in zip(shapes, done):
        if s["bones"] != follows or len(s["verts"]) != len(points):
            raise SystemExit("FAIL: a shape does not read back")
        print("%s: %d vertices, %s to %s" % (s["name"], len(points),
              [round(min(v[k] for v in s["verts"]), 1) for k in range(3)],
              [round(max(v[k] for v in s["verts"]), 1) for k in range(3)]))
    print("wrote %s, %d bytes; reads back" % (args.out, len(out)))


if __name__ == "__main__":
    main()
