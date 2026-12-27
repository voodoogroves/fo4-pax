#!/usr/bin/env python3
"""Write the Construction PAL's six pieces and its paint, from the mockup (mockup_pal.py). Standard library plus ffmpeg.

  python3 -I writepal.py EXTRACTED OUTDIR [--no-paint] [knob=value ...]      # knobs go to the mockup, e.g. claw=0

EXTRACTED holds the unpacked meshes (pa_raider_*.nif). Unlike the other suits, nothing of the vanilla piece stays but one tiny triangle
a shape: the raider parts the mockup keeps come back as parts of their own, so they can be left out, mirrored (the right leg is the left one) and painted.
Each part rides wholly on the bone its `on` names; "dome" is the helmet piece, held by the chest so it stays lined up with the shell.
Paint: a part with a `how` gets our copy of its material with the mockup's own repainted texture; one without keeps the game's. Lenses glow by themselves and light nothing.
The headlamp is the game's T-51 one (build/pal.py), its point moved inside the tractor lamp on the front of the hood. Derived from game files: keep the output out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
kj = runpy.run_path(os.path.join(HERE, "writekaiju.py"))
mk = runpy.run_path(os.path.join(HERE, "makekaiju.py"))
bowl = runpy.run_path(os.path.join(HERE, "writebowl.py"))
strings_of = runpy.run_path(os.path.join(HERE, "texpreview.py"))["strings_of"]
(Nif, block_of, shape_block, sphere, ints, place, save, shape_data, carried, NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL, VERTEX_COLOURS, GLOW) = (kj[k] for k in (
    "Nif", "block_of", "shape_block", "sphere", "ints", "place", "save", "shape_data", "carried", "NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL", "VERTEX_COLOURS", "GLOW"))
PIECES = kj["PIECES"]
LIGHTS = {6: (1.0, 1.0, 1.0), 7: (1.0, .42, .03)}           # the mockup's lens colors: headlamp, running light
STRENGTH = {6: 1.2, 7: 1.0}                                # how bright each glows; the headlamps are white to match the real beam's bulb in the middle one (owner, 2026-12-27: cream at .8 showed it as a white dot); orange at 2.0 came out yellow
GLASS = (74, 77, 74, 165)                                  # the canopy's color and how solid it is: plain, with the sky mirrored in it. The look of the clean spot on the Nuka-Girl helmet's glass, without needing that DLC
LAMP = (0.0, 19.0, 119.0)                                  # the headlamp's point, in suit coordinates: inside the tractor lamp on the hood (headx, headz in the mockup)
RES = 1024
ENAMEL = (49, 68, 0)                                       # the hood's shine, strength and smoothness: measured on the shell's own sheet
PLAIN = "materials/actors/CreateABot/ProtectronArmorCONSTRUCT.BGSM"      # the settings a shape without a material gets: its neighbor's, the shell's


def piece_of(on):
    if on == "dome":
        return "helmet", "Chest"
    if on in ("Chest", "Tank_Armor", "Pelvis", "Pelvis_Armor"):
        return "body", on
    return on[0].lower() + ("leg" if "Leg" in on else "arm"), on


def own(look, how):
    """Our material's name for one of the game's, repainted."""
    return os.path.splitext(os.path.basename(look.replace("\\", "/")))[0] + how.capitalize()


def look_of(shape):
    src, name = shape["of"]
    shader = shape_data(src, name)["shader"]
    key = struct.unpack_from("<i", block_of(src, shader), 4)[0]
    return src, shader, src.string(key) if key >= 0 else ""


def emptied(model, bones):
    """The vanilla piece's blocks with one triangle left in each shape."""
    base = Nif(model)
    blocks, names = [bytes(block_of(base, i)) for i in range(len(base.blocks))], [b[0] for b in base.blocks]
    segmented = 0
    vanilla = place["posed"](model, bones)
    at = [i for i, n in enumerate(names) if n.endswith("TriShape")]
    if len(at) != len(vanilla):
        raise SystemExit("FAIL: %s: %d shapes, %d read" % (model, len(at), len(vanilla)))
    for i, shape in zip(at, vanilla):
        keep = bowl["smallest"](shape)
        if names[i] == "BSSubIndexTriShape":
            bowl["chop"](blocks, names, shape, set(range(len(shape["tris"]))) - {keep}, which=segmented)
            segmented += 1
            continue
        b, h = blocks[i], NODE_HEAD
        count, points, size = *struct.unpack_from("<I", b, h + 36), *struct.unpack_from("<HI", b, h + 40)
        faces = h + 46 + points * (struct.unpack_from("<Q", b, h + 28)[0] & 15) * 4
        if faces + 6 * count != h + 46 + size or struct.unpack_from("<3H", b, faces + 6 * keep) != tuple(shape["tris"][keep]):
            raise SystemExit("FAIL: %s is not laid out as expected" % shape["name"])
        new = bytearray(b[:faces] + b[faces + 6 * keep:faces + 6 * keep + 6] + b[faces + 6 * count:])
        struct.pack_into("<I", new, h + 36, 1)
        struct.pack_into("<I", new, h + 42, size - 6 * (count - 1))
        blocks[i] = bytes(new)
    return base, blocks, names, len(vanilla)


def pane(name):
    """The canopy's glass: (shader, transparency) blocks; `name` is the string number of an empty name."""
    sized = lambda s: struct.pack("<I", len(s)) + s
    shader = (struct.pack("<iIiII4f", name, 0, -1, 0x80000082, 0x00000081, 0, 0, 1, 1) + sized(b"Textures\\PAL\\Glass_d.dds") + bytes((3, 255, 0, 0))
              + struct.pack("<4f4f2f", 1, 1, 0, 0, 1, 1, 1, .5, 1, 100) + sized(b"") + sized(b"Textures\\Shared\\Cubemaps\\mipblur_DefaultOutside1.dds")
              + sized(b"Textures\\PAL\\Flat_n.dds") + sized(b"") + struct.pack("<f", 1.0))
    return shader, struct.pack("<iIiHB", name, 0, -1, 0x10ED, 17)


def write(piece, model, out, parts, bones):
    base, blocks, names, vanilla = emptied(model, bones)
    strings, kept = list(base.strings), len(blocks)
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    if piece == "helmet":
        bowl["move_lamp"].__globals__["BONE"] = "Chest"
        n = names.index("BSConnectPoint::Parents")
        if b"p-Headlamp" not in blocks[n]:
            raise SystemExit("FAIL: the raider helmet has no headlamp point")
        blocks[n] = bowl["move_lamp"](blocks[n], place["to_bone"](bones["Chest"], LAMP))
    groups = {}
    for shape, tris, bone in parts:
        lit = shape["lit"]
        src, shader, look = look_of(shape)
        if lit in LIGHTS:
            mark = "light %d" % lit
        elif lit == 2:
            mark = "glass"
        else:
            mark = own(look or shape["of"][1], shape["how"]) if shape["how"] else look.lower() or shape["of"][1]
            look = "materials\\PAL\\%s.bgsm" % mark if shape["how"] else look
        v, t, _ = carried(shape, tris, bones[bone])
        g = groups.setdefault((mark, bone), [src, shader, look, [], []])
        start = len(g[3])
        g[3] += v
        g[4] += [tuple(start + i for i in tri) for tri in t]
    added = []
    for number, ((mark, bone), (src, shader_at, look, verts, tris)) in enumerate(groups.items()):
        if len(verts) > 65535:
            raise SystemExit("FAIL: %s is too big" % mark)
        node = next(i for i in range(kept) if names[i] in NODES and base.av_object(i)[0] == bone)
        first, extra, alpha = len(blocks), [], -1
        if mark.startswith("light "):
            GLOW.__globals__["GLOW"], GLOW.__globals__["GLOW_STRENGTH"] = LIGHTS[int(mark[-1])], STRENGTH[int(mark[-1])]
            kind, shader = "BSEffectShaderProperty", GLOW(string(""))
        elif mark == "glass":
            kind, (shader, clear) = "BSEffectShaderProperty", pane(string(""))
            alpha = first + 4
            extra.append(("NiAlphaProperty", clear))
        else:
            kind, shader = src.blocks[shader_at][0], bytearray(block_of(src, shader_at))
            lighting = kind == "BSLightingShaderProperty"
            flags_at = 16 if lighting else 12
            if lighting:
                textures = struct.unpack_from("<i", shader, 40)[0]
                if textures >= 0:
                    struct.pack_into("<i", shader, 40, first + 4)
                    extra.append(("BSShaderTextureSet", bytes(block_of(src, textures))))
                struct.pack_into("<i", shader, 12, -1)
                root = struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
                struct.pack_into("<i", shader, ROOT_MATERIAL, -1 if root < 0 else string(src.string(root)))
                struct.pack_into("<i", shader, 4, string(look) if look else -1)
            elif kind == "BSEffectShaderProperty":
                old = struct.unpack_from("<i", shader, 0)[0]
                struct.pack_into("<i", shader, 0, -1 if old < 0 else string(src.string(old)))
            else:
                raise SystemExit("FAIL: a shader of kind " + kind)
            f1, f2 = struct.unpack_from("<2I", shader, flags_at)
            struct.pack_into("<2I", shader, flags_at, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
        for k, b in [("BSTriShape", shape_block(string("PALConstruction:%d" % number), flags, verts, tris, first + 1, first + 3, alpha)),
                     ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                     ("BSSkin::BoneData", struct.pack("<I17f", 1, *sphere([v[0] for v in verts]), 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)), (kind, bytes(shader))] + extra:
            names.append(k)
            blocks.append(b)
        added.append(first)
        print("   %-44s on %-18s %5d vertices %5d triangles" % (os.path.basename(mark.replace("\\", "/")), bone, len(verts), len(tris)))
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:at] + struct.pack("<I", count + len(added)) + root[at + 4:] + ints(*added)
    save(base, blocks, names, strings, out)
    back = place["posed"](out, bones)
    if [q["bones"] for q in back[vanilla:]] != [[b] for _, b in groups] or any(len(q["tris"]) != 1 for q in back[:vanilla]):
        raise SystemExit("FAIL: the shapes do not read back")
    box = lambda pts: [f(p[k] for p in pts) for k in range(3) for f in (min, max)]
    want, got = box([s["verts"][i] for s, tr, _ in parts for t in tr for i in t]), box([p for q in back[vanilla:] for p in q["verts"]])
    if max(abs(a - b) for a, b in zip(want, got)) > 0.1:
        raise SystemExit("FAIL: %s: the parts stand at %s, the mockup's at %s" % (piece, got, want))
    print("%s: wrote %s, %d bytes; stands where the mockup does" % (piece, out, os.path.getsize(out)))


def paint(kit, files, out):
    """A material and a texture for every repainted one in the kit."""
    jobs = {}
    for _, (shape, _) in kit:
        if shape["on"] and shape["how"] and shape["lit"] is None:
            look = look_of(shape)[2]
            tex = shape.get("paint")
            if not isinstance(tex, (bytes, bytearray)) or len(tex) != 3 * RES * RES:
                raise SystemExit("FAIL: no texture for %s" % look)
            jobs[own(look or shape["of"][1], shape["how"])] = look, bytes(tex)
    for d in ("Textures/PAL", "Materials/PAL"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    for name, colour in (("Flat_n", (128, 128, 255)), ("Enamel_s", ENAMEL)):
        with open(os.path.join(out, "Textures/PAL", name + ".dds"), "wb") as f:
            f.write(mk["dds"](bytes(colour) * 16, 4, False))
    glass = bytearray(mk["dds"](bytes(GLASS[:3]) * 16, 4, False))
    glass[151::4] = bytes([GLASS[3]]) * len(glass[151::4])      # after the header, every fourth byte is how solid it is
    with open(os.path.join(out, "Textures/PAL/Glass_d.dds"), "wb") as f:
        f.write(glass)
    kids = []
    for name, (look, tex) in jobs.items():
        bgsm = open(files[(look or PLAIN).lower().replace("\\", "/")], "rb").read()
        with open(os.path.join(out, "Materials/PAL", name + ".bgsm"), "wb") as f:
            f.write(mk["material"](bgsm, {0: "PAL/%s_d.dds" % name, 3: "", **({} if look else {1: "PAL/Flat_n.dds", 2: "PAL/Enamel_s.dds"})}, strings_of))
        pid = os.fork()
        if pid == 0:
            ok = 1
            try:
                with open(os.path.join(out, "Textures/PAL", name + "_d.dds"), "wb") as f:
                    f.write(mk["dds"](tex, RES))
                ok = 0
            finally:
                os._exit(ok)
        kids.append((pid, name))
    for pid, name in kids:
        if os.waitpid(pid, 0)[1]:
            raise SystemExit("FAIL: painting %s" % name)
    print("wrote %d materials and textures: %s" % (len(jobs), ", ".join(sorted(jobs))))


def main():
    extracted, outdir = sys.argv[1:3]
    knobs = [a for a in sys.argv[3:] if "=" in a]
    painting = "--no-paint" not in sys.argv
    sys.argv = ["mockup_pal.py", "dry", "head=1", "dry=1"] + (["res=%d" % RES] if painting else []) + knobs
    m = runpy.run_path(os.path.join(HERE, "mockup_pal.py"))
    mods = os.path.join(extracted, "meshes/actors/powerarmor/characterassets/mods/pa_raider_%s.nif")
    armor = os.path.join(outdir, "Meshes/PAL/Construction")
    os.makedirs(armor, exist_ok=True)
    parts, swaps = {p: [] for p in PIECES}, {}
    for _, (shape, tris) in m["kit"]:
        if shape["on"]:
            piece, bone = piece_of(shape["on"])
            parts[piece].append((shape, tris, bone))
            if shape["how"] == "steel" and "Raider_" in shape["of"][1]:
                look = look_of(shape)[2]
                swaps[look] = "materials\\PAL\\%s.bgsm" % own(look, "steel")
    for piece, name in PIECES.items():
        write(piece, mods % piece, os.path.join(armor, "%s.nif" % name), parts[piece], m["bones"])
        if piece in ("larm", "rarm"):                      # first person, for now: the plain raider arm in our steel
            nif = Nif(mods % (piece + "_1st"))
            new = [swaps.get(s, s) for s in nif.strings]
            if new == list(nif.strings):
                raise SystemExit("FAIL: the first-person arm's material is not the one we painted: %s" % nif.strings)
            save(nif, [bytes(block_of(nif, i)) for i in range(len(nif.blocks))], [b[0] for b in nif.blocks], new, os.path.join(armor, "%s_1st.nif" % name))
    if painting:
        paint(m["kit"], m["BRUSH"].files, outdir)


if __name__ == "__main__":
    main()
