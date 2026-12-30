#!/usr/bin/env python3
"""Write the Pharos T-51 torso test: the T-51 body with the two sentry launcher tubes and the Far Harbor Fog Condenser
pole standing between them (placements as in mockup_pharos.py), and an always-on light node (root, Helper node, value node) at the pole's top.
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
import math
import os
import random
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
FLICKER_TIME, FLICKER_LOW = 5.0, 0.6                       # the flame's flicker: seconds before it repeats, and how dim its deepest dip is (1 = no flicker)


def flicker(level):
    """A candle's brightness over FLICKER_TIME, around `level`: (time, brightness), quick and uneven, with a deeper dip now and then; ends as it starts."""
    r = random.Random(3520)                                # always the same one, so a rebuild gives the same file
    keys, t = [(0.0, level)], 0.0
    while True:
        t += r.uniform(0.07, 0.2)
        if t > FLICKER_TIME - 0.1:
            break
        dip = r.random() < 0.13
        keys.append((t, level * (r.uniform(FLICKER_LOW, FLICKER_LOW + 0.12) if dip else r.uniform(0.82, 1.12))))
    return keys + [(FLICKER_TIME, level)]


FLAME = (1.0, 0.68, 0.22)                                  # the flame's unlit colour
LIT = ("FogCondensorMesh:0", "FogCondensorMesh:1")


HOUSING_PARTS = (0, 1, 5)      # lighthouse01.nif: lantern room, roof, inner column (all in "LighthouseGeometry:2 - ...")
CUT = [None]                   # --cut: nothing of the pole below this height
ALPHA = {}                     # shape tag -> (source nif, alpha block): copied with the shader


def shorter_tubes(meshes, share):
    """Launchers whose tubes keep this share of the length that shows above their housings: squeezed along the tube, so they stay round."""
    whole = mock["shoulder_launchers"]
    whole.__globals__["LAUNCHER"] = os.path.join(meshes, sap["LAUNCHER"])      # launcher_shape sets it on the function it calls, which is ours now

    def launchers(*args, frames=None, **more):
        found = []
        out = whole(*args, frames=found, **more)
        for f in found:
            axis, base = tuple(b[2] for b in f["b"]), f["base"]
            along = lambda v: sum((v[k] - base[k]) * axis[k] for k in range(3))
            housing, (tube, tris) = f["parts"][1], f["parts"][2]
            top = max(along(housing[0]["verts"][i]) for t in housing[1] for i in t)
            cut = lambda v: tuple(v[k] - axis[k] * max(0.0, along(v) - top) * (1 - share) for k in range(3))
            f["parts"][2] = (dict(tube, verts=[cut(v) for v in tube["verts"]]), tris)
        if frames is not None:
            frames += found
        return out
    return launchers


def static_block(name, flags, vertices, tris, shader, alpha):
    """A BSTriShape in the lamp model's own frame (no skin), same layout as writeclaw.shape_block's but with the static vertex."""
    pk = lambda v: bytes(max(0, min(255, round((x + 1) * 127.5))) for x in v)
    body = bytearray()
    for point, uv, normal, tangent, bit in vertices:
        body += struct.pack("<4e", *point, bit[0]) + uv + pk(normal) + pk(bit[1:2]) + pk(tangent) + pk(bit[2:3])
    faces = b"".join(struct.pack("<3H", *t) for t in tris)
    n = len(tris)
    segments = struct.pack("<3I", n, 3, 3)
    for k in range(3):
        segments += struct.pack("<IIiI", 0, n if k == 2 else 0, -1, 0)
    head = struct.pack("<iIiI13fi", name, 0, -1, flags, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, -1)
    return (head + struct.pack("<4f3iQIHI", *sphere([v[0] for v in vertices]), -1, shader, alpha,
                               0x0001B00000430205, n, len(vertices), len(body) + len(faces)) + body + faces + segments)


def pole_shapes(pole, bones, scale, foot, y, names=LIT, only=None, tag_as=None):
    """The pole's two lit shapes placed as the mockup places them (scaled about the foot, the foot at (0, y, foot)),
    in the Tank_Armor bone's frame: a list of (tag, vertices, triangles, source nif, shader block)."""
    src = Nif(pole)
    parts = {}
    for n, (shape, tris) in enumerate(mp["all_parts"](src), 1):
        if (n not in mp["SKIP"] if only is None else n - 1 in only) and shape["name"] in names:
            parts.setdefault(shape["name"], []).append((shape, tris))
    val = lambda b_: tuple(x / 127.5 - 1 for x in b_)
    out = []
    for name in names:
        data = shape_data(src, name)
        where, order, tris_out = {}, [], []
        for shape, tris in parts[name]:
            if CUT[0] is not None:
                tris = [t for t in tris if max(shape["verts"][i][2] for i in t) * scale + foot > CUT[0]]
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
            if CUT[0] is not None:
                pull = min(1.0, 2.2 / (math.hypot(v[0], v[1] - y) or 1.0)) if v[2] < CUT[0] else 1.0      # what is pulled up to the cut stays within the pole, or its wide base sticks out
                v = (v[0] * pull, y + (v[1] - y) * pull, max(v[2], CUT[0]))
            p0 = place["to_bone"](bones[BODY_BONE], v)
            dj = lambda d, v=v, p0=p0: unit(sub(place["to_bone"](bones[BODY_BONE], tuple(v[a] + d[a] for a in range(3))), p0))
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            verts.append((p0, raw[8:12], dj(val(raw[12:15])), dj(val(raw[16:19])), dj(bit)))
        tag = tag_as or "PAXPharos%s" % name.replace(":", "")
        if only is not None:
            at = next(i for i, bl in enumerate(src.blocks) if bl[0].endswith("TriShape") and src.av_object(i)[0] == name)
            ref = struct.unpack_from("<i", src.d, src.av_object(at)[2] + 24)[0]
            if ref >= 0:
                ALPHA[tag] = (src, ref)
        out.append((tag, verts, tris_out, src, data["shader"]))
    return out


def _vertex(bones, v, nrm, uv):
    p0 = place["to_bone"](bones[BODY_BONE], v)
    dj = lambda d: unit(sub(place["to_bone"](bones[BODY_BONE], tuple(v[a] + d[a] for a in range(3))), p0))
    tan = unit((nrm[1], -nrm[0], 0.0)) if abs(nrm[2]) < 0.99 else (1.0, 0.0, 0.0)
    return (p0, uv, dj(nrm), dj(tan), (0.0, 0.0, 0.0))


def filament_shape(src, bones, scale, foot, y, grow):
    """The pole's BrightFilament shape in the bone's frame, scaled by `grow` about its foot: (vertices, triangles)."""
    parts = [(sh, t) for sh, t in mp["all_parts"](src) if sh["name"] == "BrightFilament:0"]
    data = shape_data(src, "BrightFilament:0")
    base = (0.0, 0.0, min(sh["verts"][i][2] for sh, t in parts for tri in t for i in tri))
    where, order, tris_out = {}, [], []
    for shape, tris in parts:
        for t in tris:
            for i in t:
                if i not in where:
                    where[i] = len(order)
                    order.append((i, shape["verts"][i]))
        tris_out += [tuple(where[i] for i in t) for t in tris]
    verts = []
    for i, p in order:
        q = tuple(base[k] + (p[k] - base[k]) * grow for k in range(3))
        v = (q[0] * scale, q[1] * scale + y, q[2] * scale + foot)
        c = (0.0, y, v[2])
        verts.append(_vertex(bones, v, unit((v[0], v[1] - y, 0.0001)), data["vertices"][i][8:12]))
    return verts, tris_out


def halo_shape(src, bones, scale, foot, y, radius):
    """The pole's GlowMesh disc, stood up as two crossed discs (one across the other) of `radius` at the filament's middle,
    in the bone's frame: (vertices, triangles). The pole's own halo turns to face the camera; this one cannot."""
    data = shape_data(src, "GlowMesh:0")
    disc = next(sh for sh in src.shapes() if sh["name"] == "GlowMesh:0")
    fil = [v for sh, t in mp["all_parts"](src) if sh["name"] == "BrightFilament:0" for tri in t for i in tri for v in (sh["verts"][i],)]
    mid = (0.0, y, foot + scale * (min(v[2] for v in fil) + max(v[2] for v in fil)) / 2)
    r0 = max(abs(v[0]) for v in disc["verts"])
    verts, tris = [], []
    for axis in (0, 1):
        base = len(verts)
        for i, p in enumerate(disc["verts"]):
            a, b = p[0] / r0 * radius, p[1] / r0 * radius
            v = (mid[0] + (a if axis == 0 else 0.0), mid[1] + (a if axis == 1 else 0.0), mid[2] + b)
            nrm = (0.0, 1.0, 0.0) if axis == 0 else (1.0, 0.0, 0.0)
            verts.append(_vertex(bones, v, nrm, data["vertices"][i][8:12]))
        tris += [tuple(base + i for i in t) for t in disc["tris"]]
        tris += [tuple(base + i for i in t[::-1]) for t in disc["tris"]]
    return verts, tris


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("pole")
    ap.add_argument("out")
    ap.add_argument("index", type=int)
    ap.add_argument("--helmet", help="pa_t51_helmet.nif: build the beacon into the helmet, skinned to HEAD, placed in the headlamp's frame")
    ap.add_argument("--y", type=float, help="with --lamp: the beacon's y in the lamp's frame")
    ap.add_argument("--scale", type=float, default=0.35)
    ap.add_argument("--foot", type=float, default=112.0)
    ap.add_argument("--light-z", type=float, default=208.0)
    ap.add_argument("--flame", type=float, default=1.6, help="the filament's size, about its foot")
    ap.add_argument("--halo", type=float, default=12.0, help="the halo discs' radius in suit units")
    ap.add_argument("--lamp", help="the headlamp model: build the beacon into it as static shapes (no skin) in its own frame instead")
    ap.add_argument("--tubes-only", action="store_true", help="the torso gets the launcher tubes only (the beacon is on the helmet)")
    ap.add_argument("--no-effects", action="store_true", help="fault finding: leave out the flame and halo effect shapes")
    ap.add_argument("--glow", type=float, default=1.0, help="multiplier on the flame and halo shaders' emissive multiple")
    ap.add_argument("--lean", type=float, default=0.0, help="torso only: lean the beacon forward this many degrees about its foot, as the launchers do")
    ap.add_argument("--tubes", type=float, default=1.0, help="torso only: the share of the launch tubes' showing length to keep")
    ap.add_argument("--cut", type=float, help="torso only: end the pole at this height (before the lean)")
    ap.add_argument("--beside", action="store_true", help="torso only: no launchers; the beacon stands beside the left canister and leans as it does (places: mockup_pharoslamp.py)")
    ap.add_argument("--housing", help="lighthouse01.nif: put its lantern room round the flame")
    ap.add_argument("--housing-scale", type=float, default=0.038)
    ap.add_argument("--housing-base", type=float, default=198.0, help="z of the housing's floor")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    static = bool(args.lamp)
    helmet = bool(args.helmet)
    if helmet:                                               # skinned to the helmet's HEAD bone, placed in the lamp's frame
        raw = bytes(block_of(Nif(args.helmet), 1))
        at = raw.index(b"p-Headlamp") + 10
        w, qx, qy, qz, tx, ty, tz = struct.unpack_from("<7f", raw, at)
        R = ((1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * w), 2 * (qx * qz + qy * w)),
             (2 * (qx * qy + qz * w), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * w)),
             (2 * (qx * qz - qy * w), 2 * (qy * qz + qx * w), 1 - 2 * (qx * qx + qy * qy)))
        bones = {BODY_BONE: None}
        place["to_bone"] = lambda bone, v: tuple(sum(R[r][c] * v[c] for c in range(3)) + (tx, ty, tz)[r] for r in range(3))
        y = args.y if args.y is not None else -27.73
        shapes_ = pole_shapes(args.pole, bones, args.scale, args.foot, y)
    elif static:                                               # the lamp's frame is the model frame: no bone, y is the beacon's own
        bones = {BODY_BONE: None}
        place["to_bone"] = lambda bone, v: v
        y = args.y if args.y is not None else -27.73
        shapes_ = pole_shapes(args.pole, bones, args.scale, args.foot, y)
    else:
        bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
        mock["PA"] = pa + "/"
        y = args.y if args.y is not None else mp["TANK_Y"] + 5.0      # the launchers' own forward shift, as the mockup
        if args.tubes != 1.0:
            mock["shoulder_launchers"] = shorter_tubes(meshes, args.tubes)
        tubes = [] if args.beside else [("PAXPharosTubes", *launcher_shape(meshes, bones))]
        if args.beside:                                      # everything placed from here on is the beacon's: built upright on the middle line, then moved out and leaned
            look = runpy.run_path(os.path.join(HERE, "mockup_pharoslamp.py"))
            straight, (x, y) = place["to_bone"], look["upright"](look["SIDE"])
            args.foot, args.scale, args.cut = look["POLE_FOOT"], look["POLE_SCALE"], look["full"]["POLE_END"]
            args.housing_base = args.foot + 86.0
            place["to_bone"] = lambda bone, v: straight(bone, look["lean"]((v[0] + x, v[1], v[2])))
        if args.lean:                                        # everything placed from here on is the beacon's
            straight, c, n = place["to_bone"], math.cos(math.radians(args.lean)), math.sin(math.radians(args.lean))
            place["to_bone"] = lambda bone, v: straight(bone, (v[0], y + (v[1] - y) * c + (v[2] - args.foot) * n, args.foot - (v[1] - y) * n + (v[2] - args.foot) * c))
        CUT[0] = args.cut
        shapes_ = tubes + ([] if args.tubes_only else pole_shapes(args.pole, bones, args.scale, args.foot, y))
    if args.housing and not args.tubes_only:
        hs = args.housing_scale
        shapes_ += pole_shapes(args.housing, bones, hs, args.housing_base - 1716 * hs, y,
                               names=("LighthouseGeometry:2 - L1_LighthouseMain:2",), only=HOUSING_PARTS, tag_as="PAXPharosHousing")
    body = Nif(args.lamp or args.helmet or os.path.join(meshes, BODY))
    blocks = [bytes(block_of(body, i)) for i in range(len(body.blocks))]
    names = [b[0] for b in body.blocks]
    strings = list(body.strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    node = None if static else next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == ("HEAD" if helmet else BODY_BONE))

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
        k = 1 if static else 3                               # blocks between the shape and its shader: the skin pair
        if static:
            struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] & ~SKINNED_FLAG)
        struct.pack_into("<i", shader, 40, first + k + 1 if textures >= 0 else -1)
        centre = sphere([v[0] for v in verts_])
        has_alpha = tag in ALPHA and textures >= 0
        if static:
            new = [("BSTriShape", static_block(string(tag), shape_flags, verts_, tris_, first + 1, first + 3 if has_alpha else -1))]
        else:
            new = [("BSTriShape", shape_block(string(tag), shape_flags, verts_, tris_, first + 1, first + 3, first + 5 if has_alpha else -1))]
        if not static:
            new += [("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                    ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1))]
        new.append(("BSLightingShaderProperty", bytes(shader)))
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(src, textures))))
        if has_alpha:
            alpha = bytearray(block_of(*ALPHA[tag]))
            struct.pack_into("<i", alpha, 0, -1)
            new.append(("NiAlphaProperty", bytes(alpha)))
        for kind, b_ in new:
            names.append(kind)
            blocks.append(b_)
        added.append(first)

    for tag, vs_, ts_, src_, at2_ in shapes_:
        add_lit(tag, vs_, ts_, src_, at2_)

    # the flame: the pole's own filament and halo shapes with their own effect shaders, recoloured, static
    pole_nif = Nif(args.pole)
    fil_v, fil_t = filament_shape(pole_nif, bones, args.scale, args.foot, y, args.flame)
    halo_v, halo_t = halo_shape(pole_nif, bones, args.scale, args.foot, y, args.halo)

    for tag, name, vs_, ts_ in (() if args.tubes_only or args.no_effects else (("PAXPharosFilament", "BrightFilament:0", fil_v, fil_t), ("PAXPharosHalo", "GlowMesh:0", halo_v, halo_t))):
        data = shape_data(pole_nif, name)
        shape_at = next(i for i, bl in enumerate(pole_nif.blocks) if bl[0].endswith("TriShape") and pole_nif.av_object(i)[0] == name)
        _, _, sp = pole_nif.av_object(shape_at)
        alpha_ref = struct.unpack_from("<i", pole_nif.d, sp + 24)[0]
        eff = bytearray(block_of(pole_nif, data["shader"]))
        ln = struct.unpack_from("<I", eff, 36)[0]
        struct.pack_into("<i", eff, 0, string(""))
        struct.pack_into("<i", eff, 8, -1)                                     # no colour controller
        f1, f2 = struct.unpack_from("<2I", eff, 12)
        struct.pack_into("<2I", eff, 12, f1 | SKINNED_FLAG, f2 & ~sap["hat"]["VERTEX_COLOURS"])
        struct.pack_into("<4f", eff, 44 + ln + 16, *FLAME, 1.0)                # the emissive colour the animation used to supply
        level = struct.unpack_from("<f", eff, 44 + ln + 32)[0] * args.glow
        struct.pack_into("<f", eff, 44 + ln + 32, level)
        if static:
            struct.pack_into("<2I", eff, 12, f1 & ~SKINNED_FLAG, f2 & ~sap["hat"]["VERTEX_COLOURS"])
        first = len(blocks)
        centre = sphere([v[0] for v in vs_])
        if static:
            new = [("BSTriShape", static_block(string(tag), shape_flags, vs_, ts_, first + 1, first + 2 if alpha_ref >= 0 else -1))]
        else:
            new = [("BSTriShape", shape_block(string(tag), shape_flags, vs_, ts_, first + 1, first + 3, first + 4 if alpha_ref >= 0 else -1)),
                   ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                   ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1))]
        new.append(("BSEffectShaderProperty", bytes(eff)))
        if alpha_ref >= 0:
            alpha = bytearray(block_of(pole_nif, alpha_ref))
            struct.pack_into("<i", alpha, 0, -1)                               # its name is a string number in the pole's table: none here
            new.append(("NiAlphaProperty", bytes(alpha)))
        if not static:                                                         # the flicker, as the T-60 Tesla armor animates its coils: a loop (72) that runs by itself
            keys, at_eff, at_loop = flicker(level), first + 3, first + len(new)
            new[3] = (new[3][0], new[3][1][:8] + ints(at_loop) + new[3][1][12:])
            new += [("BSEffectShaderPropertyFloatController", struct.pack("<iHffffiiI", -1, 72, 1.0, 0.0, 0.0, FLICKER_TIME, at_eff, at_loop + 1, 0)),      # 0: the glow's strength
                    ("NiFloatInterpolator", struct.pack("<fi", -3.4028234663852886e+38, at_loop + 2)),
                    ("NiFloatData", struct.pack("<2I", len(keys), 1) + b"".join(struct.pack("<2f", *k) for k in keys))]
        for kind, b_ in new:
            names.append(kind)
            blocks.append(b_)
        added.append(first)
        shapes_.append((tag, vs_, ts_, None, None))

    # the light: a value node on the Tank_Armor bone node at the pole's top (INDEX 0: none)
    # the light, laid out as the headlamp's is: root -> "Helper" node -> BSValueNode (an ADDN record with that number and our
    # light makes the game spawn it)
    def node_bytes(name, at, children, value=None):
        head = struct.pack("<iIiI", string(name), 0, -1, 14) + struct.pack("<3f", *at) + struct.pack("<9f", 1, 0, 0, 0, 1, 0, 0, 0, 1) \
            + struct.pack("<fi", 1.0, -1) + struct.pack("<I", len(children)) + b"".join(struct.pack("<i", c) for c in children)
        return head if value is None else head + struct.pack("<IB", value, 0)

    if args.index > 0:
        names.append("BSValueNode")
        blocks.append(node_bytes("AddOnNode%d" % args.index, (0.0, 0.0, 0.0), [], args.index))
        names.append("NiNode")
        blocks.append(node_bytes("Helper", (0.0, y, args.light_z), [len(blocks) - 1]))
        added.append(len(blocks) - 1)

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
        if bytes(block_of(check, i)) != bytes(block_of(body, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    if not static and not helmet:
        originals = place["posed"](os.path.join(meshes, BODY), bones)
        shapes = place["posed"](args.out, bones)
        if len(shapes) != len(originals) + len(shapes_):
            raise SystemExit("FAIL: %d shapes read back, expected %d" % (len(shapes), len(originals) + len(shapes_)))
    found = [check.string(struct.unpack_from("<i", check.d, o)[0]) for (t, o, s) in check.blocks if t == "BSValueNode"]
    if found != (["AddOnNode121"] if static else []) + (["AddOnNode%d" % args.index] if args.index > 0 else []):
        raise SystemExit("FAIL: value nodes read back as %r" % found)
    print("wrote %s, %d bytes; %s; %d added shapes, light node %s; reads back" % (
        args.out, len(out), ", ".join("%s %d vertices" % (s[0], len(s[1])) for s in shapes_), len(shapes_), ("at (0, %.1f, %.1f)" % (y, args.light_z)) if args.index > 0 else "none"))


if __name__ == "__main__":
    main()
