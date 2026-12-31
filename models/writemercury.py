#!/usr/bin/env python3
"""Write Mercury's six pieces: the X-01 in the game's Institute paint, with the mockup's parts (mockup_mercury.py `look`) added as skinned shapes. Standard library plus ffmpeg.

  python3 -I models/writemercury.py EXTRACTED OUTDIR

EXTRACTED holds the unpacked meshes (pa_x1_*.nif). The vanilla shapes stay whole; only their material's name changes. Each part rides on the bone the mockup
says (`on`): change a place or a size there and run this again. The lights glow by themselves and light nothing. The red and green parts get our copy of
their texture. Derived from game files: keep the output out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
pal = runpy.run_path(os.path.join(HERE, "writepal.py"))
kj, mk = pal["kj"], pal["mk"]
(Nif, block_of, shape_block, sphere, ints, place, save, carried, NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL, VERTEX_COLOURS, GLOW, look_of) = (pal[k] for k in (
    "Nif", "block_of", "shape_block", "sphere", "ints", "place", "save", "carried", "NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL", "VERTEX_COLOURS", "GLOW", "look_of"))
plain_look = look_of
PIECES = {"body": "Torso", "helmet": "Helmet", "larm": "LeftArm", "rarm": "RightArm", "lleg": "LeftLeg", "rleg": "RightLeg"}
WHITE = {"materials\\actors\\powerarmor\\x1%s01.bgsm" % n.lower(): "Materials\\PAX2\\Mercury%s.bgsm" % n for n in ("Body", "Helmet", "Arm", "Leg")}      # our copies: makemercury.py
# The mockup's light colors, color and strength. LEDs: a blue bulb (3) with a pale cap (5), so it looks lit in sunlight too. The ankle pucks: the same blue
# at the edge (4), paler (6) to the middle (7). Strengths stay near 1: more clips the color (PAL's orange came out yellow at 2.0).
BLUE, PALE = ((.36, .72, 1.0), 1.1), ((.82, .95, 1.0), 1.2)
LIGHTS = {3: BLUE, 5: PALE, 4: BLUE, 6: ((.58, .84, 1.0), 1.15), 7: PALE, 8: ((.15, 1.0, .35), .9), 9: ((1.0, .12, .06), .9)}      # 8, 9: soft glows on the sensors and the applicators
PULSING = (3, 5)                                           # the LEDs breathe exactly as the holotapes' light does (tapeled.py); the pucks stay lit
tape = runpy.run_path(os.path.join(HERE, "tapeled.py"))
# The helmet lamp: the game's blue X-01 lamp in green. `NODE` is the number its light node goes by, also in build/test/build_mercury.py; Pharos has 3520.
NODE = 3521
GLOWS = {(0, 70, 114, 255): (0, 114, 40, 255), (50, 175, 255, 255): (50, 255, 110, 255)}
RES = 512


def look_of(shape):
    """writepal.py's, and an effect shader too, which keeps its material's name in another place."""
    src, shader, look = plain_look(shape)
    return src, shader, src.string(struct.unpack_from("<i", block_of(src, shader), 0)[0]) if src.blocks[shader][0] == "BSEffectShaderProperty" else look


def painted(strings, path):
    new = [WHITE.get(s.lower(), s) for s in strings]
    if new == list(strings):
        raise SystemExit("FAIL: %s has no X-01 material to paint: %s" % (path, strings))
    return new


TRAY = .061                                                # how far right on the texture the collar tray's floor moves: from the strip it shares with the back's pipes to the dark cables


def dark_tray(base, posed):
    """The body's block with the tray's floor on the dark patch, so the pipes can be chrome and the floor stays dark (owner)."""
    at = next(i for i, b in enumerate(base.blocks) if b[0].endswith("TriShape") and base.av_object(i)[0] == "PA_X1_Body:1")
    base.av_object(at)
    base._u("4f"), base._u("3i")
    desc, _, count, _ = base._u("Q"), base._u("I"), base._u("H"), base._u("I")
    raw, body = block_of(base, at), next(q for q in posed if q["name"] == "PA_X1_Body:1")
    start, step, spot = base.p - base.blocks[at][1], (desc & 15) * 4, (desc >> 8 & 15) * 4
    uv = [struct.unpack_from("<2e", raw, start + step * k + spot) for k in range(count)]
    group, first = list(range(count)), {}

    def of(k):
        while group[k] != k:
            k = group[k]
        return k
    for k, p in enumerate(uv):
        group[of(k)] = of(first.setdefault(p, k))
    for a, b, c in body["tris"]:
        group[of(a)] = of(b)
        group[of(b)] = of(c)
    patches = {}
    for k in range(count):
        patches.setdefault(of(k), []).append(k)
    new, moved = bytearray(raw), 0
    for patch in patches.values():
        if all(.705 < uv[k][0] < .768 and uv[k][1] < .21 for k in patch) and min(body["verts"][k][1] for k in patch) > 7:
            moved += 1
            for k in patch:
                struct.pack_into("<e", new, start + step * k + spot, uv[k][0] + TRAY)
    if moved != 4:
        raise SystemExit("FAIL: the tray's floor is %d patches, not 4" % moved)
    return at, bytes(new)


def write(piece, model, out, parts, bones):
    base = Nif(model)
    blocks, names = [bytes(block_of(base, i)) for i in range(len(base.blocks))], [b[0] for b in base.blocks]
    if piece == "body":
        at, block = dark_tray(base, place["posed"](model, bones))
        blocks[at] = block
    game = list(blocks)
    strings, kept, vanilla = painted(base.strings, model), len(blocks), len(place["posed"](model, bones))
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    groups = {}
    for shape, tris in parts:
        bone = shape["on"][1]
        if "lit" in shape:
            mark, src, shader, look = "light %d bulb %d" % (shape["lit"], shape.get("bulb", 0)), None, None, ""
            v, t = kj["made"](shape, tris, bones[bone], True)
            if "card" in shape:                            # lay the round glow texture over the card
                c, a, b, r = shape["card"]
                o, a, b = (place["to_bone"](bones[bone], p) for p in (c, tuple(x + y for x, y in zip(c, a)), tuple(x + y for x, y in zip(c, b))))
                on = lambda p, q: sum((x - y) * (z - y) for x, y, z in zip(p, o, q)) / r / 2 + .5
                v = [(q[0], struct.pack("<2e", on(q[0], a), on(q[0], b))) + tuple(q[2:]) for q in v]
        else:
            src, shader, look = look_of(shape)
            if not src_ok(shape):
                print("   left out: %s, an effect shape" % shape["of"][1])
                continue
            if shape["how"]:
                name, kind = os.path.splitext(os.path.basename(look.replace("\\", "/")))
                look = "Materials\\PAX2\\%s%s%s" % (name, shape["how"], kind.lower())
            mark = look.lower()
            v, t, _ = carried(shape, tris, bones[bone])
        g = groups.setdefault((mark, bone), [src, shader, look, [], []])
        start = len(g[3])
        g[3] += v
        g[4] += [tuple(start + i for i in tri) for tri in t]
    added = []
    for number, ((mark, bone), (src, shader_at, look, verts, tris)) in enumerate(groups.items()):
        if len(verts) > 65535:
            raise SystemExit("FAIL: %s is too big" % mark)
        node = next((i for i in range(kept) if names[i] in NODES and base.av_object(i)[0] == bone), None)
        if node is None:
            raise SystemExit("FAIL: %s has no bone %s" % (piece, bone))
        first, extra = len(blocks), []
        if mark.startswith("light "):
            lit, bulb = int(mark.split()[1]), int(mark.split()[3])
            GLOW.__globals__["GLOW"], GLOW.__globals__["GLOW_STRENGTH"] = LIGHTS[lit]
            kind, shader = "BSEffectShaderProperty", GLOW(string(""))
            if lit in (8, 9):                              # added to what is behind it, never hiding anything
                n = struct.unpack_from("<I", shader, 36)[0]
                shader = shader[:16] + struct.pack("<I", 0) + shader[20:36] + struct.pack("<I", len(tape["HALO_TEXTURE"])) + tape["HALO_TEXTURE"] + shader[40 + n:]
                extra.append(("NiAlphaProperty", struct.pack("<iIiHB", -1, 0, -1, tape["ADDED"], 0x80)))
            if lit in PULSING:                   # a loop (72) that runs by itself on the glow's strength (0), as Pharos's flame
                keys = started(tape["pulse"](LIGHTS[lit][1]), bulb)
                shader = shader[:8] + ints(first + 4) + shader[12:]
                extra += [("BSEffectShaderPropertyFloatController", struct.pack("<iHffffiiI", -1, 72, 1.0, 0.0, 0.0, tape["PULSE"], first + 3, first + 5, 0)),
                          ("NiFloatInterpolator", struct.pack("<fi", -3.4028234663852886e+38, first + 6)),
                          ("NiFloatData", struct.pack("<2I", len(keys), 1) + b"".join(struct.pack("<2f", *k) for k in keys))]
        elif src.blocks[shader_at][0] == "BSEffectShaderProperty":      # the synth component's white end: its shader and its see-through settings as they are
            kind, shader = "BSEffectShaderProperty", bytearray(block_of(src, shader_at))
            struct.pack_into("<i", shader, 0, string(look))
            f1, f2 = struct.unpack_from("<2I", shader, 12)
            struct.pack_into("<2I", shader, 12, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
            clear = bytes(block_of(src, shader_at + 1))
            if src.blocks[shader_at + 1][0] != "NiAlphaProperty":
                raise SystemExit("FAIL: %s is not laid out as expected" % mark)
            extra.append(("NiAlphaProperty", ints(-1) + clear[4:]))
        else:
            kind, shader = "BSLightingShaderProperty", bytearray(block_of(src, shader_at))
            textures = struct.unpack_from("<i", shader, 40)[0]
            if textures >= 0:
                struct.pack_into("<i", shader, 40, first + 4)
                extra.append(("BSShaderTextureSet", bytes(block_of(src, textures))))
            struct.pack_into("<i", shader, 12, -1)
            root = struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
            struct.pack_into("<i", shader, ROOT_MATERIAL, -1 if root < 0 else string(src.string(root)))
            struct.pack_into("<i", shader, 4, string(look) if look else -1)
            f1, f2 = struct.unpack_from("<2I", shader, 16)
            struct.pack_into("<2I", shader, 16, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
        body = bytearray(shape_block(string("PAXMercury:%d" % number), flags, verts, tris, first + 1, first + 3, -1))
        if extra and extra[0][0] == "NiAlphaProperty":
            if struct.unpack_from("<3i", body, 88) != (first + 1, first + 3, -1):
                raise SystemExit("FAIL: the shape is not laid out as expected")
            struct.pack_into("<i", body, 96, first + 4)
        for k, b in [("BSTriShape", bytes(body)),
                     ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                     ("BSSkin::BoneData", struct.pack("<I17f", 1, *sphere([v[0] for v in verts]), 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)), (kind, bytes(shader))] + extra:
            names.append(k)
            blocks.append(b)
        added.append(first)
        print("   %-34s on %-20s %5d vertices %5d triangles" % (os.path.basename(mark.replace("\\", "/")), bone, len(verts), len(tris)))
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:at] + struct.pack("<I", count + len(added)) + root[at + 4:] + ints(*added)
    save(base, blocks, names, strings, out)
    check, back = Nif(out), place["posed"](out, bones)
    if any(bytes(block_of(check, i)) != game[i] for i in range(1, kept)):
        raise SystemExit("FAIL: a vanilla block changed")
    if [q["bones"] for q in back[vanilla:]] != [[b] for _, b in groups]:
        raise SystemExit("FAIL: the added shapes do not read back")
    if groups:
        box = lambda pts: [f(p[k] for p in pts) for k in range(3) for f in (min, max)]
        want = box([s["verts"][i] for s, tr in parts if "lit" in s or src_ok(s) for t in tr for i in t])
        got = box([p for q in back[vanilla:] for p in q["verts"]])
        if max(abs(a - b) for a, b in zip(want, got)) > 0.1:
            raise SystemExit("FAIL: %s: the parts stand at %s, the mockup's at %s" % (piece, got, want))
    print("%s: wrote %s, %d bytes; stands where the mockup does" % (piece, out, os.path.getsize(out)))


def lamp(mods, outdir):
    """MercuryLamp.nif, whose node makes the game light our green lamp, and MercuryLampGlow.nif, the glow on the lenses."""
    base = Nif(mods + "pa_x1_headlampblue.nif")
    blocks, strings = [bytearray(block_of(base, i)) for i in range(len(base.blocks))], ["AddOnNode%d" % NODE if t == "AddOnNode178" else t for t in base.strings]
    if blocks[-1][-5:] != struct.pack("<IB", 178, 0) or strings == list(base.strings):
        raise SystemExit("FAIL: the blue lamp is not laid out as expected")
    blocks[-1][-5:] = struct.pack("<IB", NODE, 0)
    save(base, [bytes(b) for b in blocks], [b[0] for b in base.blocks], strings, os.path.join(outdir, "MercuryLamp.nif"))
    base = Nif(mods + "pa_x1_headlamp_fxblue.nif")
    blocks, n = [bytearray(block_of(base, i)) for i in range(len(base.blocks))], 0
    for at in range(118 + 20, 118 + 39 * 24, 24):          # 39 points of 24 bytes, the color last
        old = tuple(blocks[1][at:at + 4])
        n += old in GLOWS
        blocks[1][at:at + 4] = bytes(GLOWS.get(old, old))
    if n != 18:
        raise SystemExit("FAIL: %d lit points in the blue lamp's glow, not 18" % n)
    save(base, [bytes(b) for b in blocks], [b[0] for b in base.blocks], base.strings, os.path.join(outdir, "MercuryLampGlow.nif"))
    if "AddOnNode%d" % NODE not in Nif(os.path.join(outdir, "MercuryLamp.nif")).strings or len(list(Nif(os.path.join(outdir, "MercuryLampGlow.nif")).shapes())) != 1:
        raise SystemExit("FAIL: the lamp does not read back")
    print("wrote the green helmet lamp")


def src_ok(shape):
    """Whether we can carry this shape over. Of the effect shapes only the synth component's white end."""
    src, shader, _ = look_of(shape)
    return src.blocks[shader][0] == "BSLightingShaderProperty" or shape["of"][1] == "SynthChip:0"


def started(keys, bulb):
    """The same pulse, begun somewhere else in its loop, so the LEDs twinkle one after another and not all at once (owner). The golden ratio spreads
    the starts evenly and looks random; a bulb always gets the same one, and its cap keeps time with it."""
    steps = len(keys) - 1                                  # the last key repeats the first
    skip = round((bulb // 2 * 0.618034 % 1) * steps)
    return [(keys[i][0], keys[(i + skip) % steps][1]) for i in range(steps + 1)]


def main():
    extracted, outdir = sys.argv[1:3]
    m = runpy.run_path(os.path.join(HERE, "mockup_mercury.py"))
    kit, bones = [p for _, p in m["look"](True)], place["skeleton"](m["PA"] + "skeleton.nif")
    mods = os.path.join(extracted, "meshes/actors/powerarmor/characterassets/mods/pa_x1_%s.nif")
    for d in ("Meshes/PAX2/Mercury", "Materials/PAX2", "Textures/PAX2"):
        os.makedirs(os.path.join(outdir, d), exist_ok=True)
    lamp(os.path.dirname(mods) + "/", os.path.join(outdir, "Meshes/PAX2/Mercury"))
    for piece, name in PIECES.items():
        write(piece, mods % piece, os.path.join(outdir, "Meshes/PAX2/Mercury", name + ".nif"), [p for p in kit if p[0]["on"][0] == piece], bones)
        if piece in ("larm", "rarm"):                      # first person, for now: the plain arm in white
            nif = Nif(mods % (piece + "_1st"))
            save(nif, [bytes(block_of(nif, i)) for i in range(len(nif.blocks))], [b[0] for b in nif.blocks], painted(nif.strings, name), os.path.join(outdir, "Meshes/PAX2/Mercury", name + "_1st.nif"))
    for look in runpy.run_path(os.path.join(HERE, "mercuryplates.py"))["LOOKS"]:      # the two test sets with more chrome: the same models, their own paint
        os.makedirs(os.path.join(outdir, "Meshes/PAX2", look), exist_ok=True)
        for name in [n for n in PIECES.values() if n != "Helmet"] + ["LeftArm_1st", "RightArm_1st"]:
            data = open(os.path.join(outdir, "Meshes/PAX2/Mercury", name + ".nif"), "rb").read()
            if data.count(b"PAX2\\Mercury") != 1 or len(look) != len("Mercury"):
                raise SystemExit("FAIL: %s should name one Mercury material, and %s be as long a word" % (name, look))
            with open(os.path.join(outdir, "Meshes/PAX2", look, name + ".nif"), "wb") as f:
                f.write(data.replace(b"PAX2\\Mercury", b"PAX2\\" + look.encode()))
    looks = {}
    for shape, _ in kit:
        if shape.get("how"):
            look = look_of(shape)[2]
            looks[os.path.splitext(os.path.basename(look.replace("\\", "/")))[0] + shape["how"]] = look, bytes(shape["paint"])
    for name, (look, tex) in looks.items():
        if len(tex) != 3 * RES * RES:
            raise SystemExit("FAIL: no texture for %s" % look)
        bgsm = open(m["BRUSH"].files.get(look.lower().replace("\\", "/")) or os.path.join(m["SRC"], look.lower().replace("\\", "/")), "rb").read()
        if look.lower().endswith(".bgem"):                 # an effect material: its first string is the color texture
            at = bgsm.index(b"_d.dds\0")
            start = next(k for k in range(at, 3, -1) if struct.unpack_from("<I", bgsm, k - 4)[0] == at + 7 - k)
            own = b"PAX2/%s_d.dds\0" % name.encode()
            made = bgsm[:start - 4] + struct.pack("<I", len(own)) + own + bgsm[at + 7:]
        else:
            made = mk["material"](bgsm, {0: "PAX2/%s_d.dds" % name}, pal["strings_of"])
        with open(os.path.join(outdir, "Materials/PAX2", name + os.path.splitext(look)[1].lower()), "wb") as f:
            f.write(made)
        with open(os.path.join(outdir, "Textures/PAX2", name + "_d.dds"), "wb") as f:
            f.write(mk["dds"](tex, RES))
    print("wrote materials and textures:", ", ".join(sorted(looks)))


if __name__ == "__main__":
    main()
