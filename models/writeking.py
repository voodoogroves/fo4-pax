#!/usr/bin/env python3
"""Write the King in Yellow's first rough suit from its two mockups: the belted robe (mockup_kingcloth.py) on the T-60's torso and arms, and the hood, plated face and
iron crown (mockup_kingcrown.py) in place of the T-60's helmet. Standard library plus ffmpeg.

  python3 -I models/writeking.py OUTDIR

OUTDIR gets Meshes/PAX3/King/{Torso,LeftArm,LeftArm_1st,RightArm,RightArm_1st,HelmetChrome,LeftLeg,RightLeg,...Gold}.nif with their materials and textures. The legs are the game's own, in stone.
Gold (`GLOWS`) has light crawling up the cracks: see-through copies of the armor just above it (`lights`). A piece in `BREATHES` fades in and out as a whole instead.
Torso and arms: the vanilla blocks stay byte for byte, but for the root's child list; each cloth's points are stored near one bone and shared among the bones its
`share` names, and bones the vanilla piece lacks are added as nodes at the root. Helmet: the vanilla shapes keep one tiny triangle each (writepal.py `emptied`), and
everything rides HEAD. First person: the left arm has the forearm wrap, fitted to the shorter first-person plate; there is no first-person torso, as on our other suits.
Colors are the mockups' own, baked into textures. The output is derived from game files: keep it out of every repo.
"""
import math
import os
import runpy
import struct
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.abspath(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
wk = runpy.run_path(os.path.join(HERE, "writekingcloth.py"))
ww, mock, scene, place, PA = (wk[k] for k in ("ww", "mock", "scene", "place", "PA"))
pal = ww["pal"]
GLOW = pal["GLOW"]
(Nif, block_of, shape_block, sphere, ints, save, NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL, VERTEX_COLOURS, unit, sub, cross, dot, cutout, strings_of) = (ww[k] for k in (
    "Nif", "block_of", "shape_block", "sphere", "ints", "save", "NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL", "VERTEX_COLOURS", "unit", "sub", "cross", "dot", "cutout", "strings_of"))
frame, into, node, weigh, material = (wk[k] for k in ("frame", "into", "node", "weigh", "material"))
FOLDER = "PAX3\\King\\"
RES = 1024                                                 # the cloth's textures; the crown's are the mockup's own size
BONES = place["skeleton"](PA + "skeleton.nif")
FRAMES = {}
TINTS = {mock["YELLOW"]: "Yellow", mock["UNDER"]: "Under", mock["BELT"]: "Belt"}
FACES = runpy.run_path(os.path.join(HERE, "kingface.py"))
STONE = runpy.run_path(os.path.join(HERE, "kingstone.py"))
PARTS = {stem: piece.capitalize() for piece, (stem, _) in STONE["PIECES"].items()}
STEMS = {"body": "body", "larm": "arm", "rarm": "arm", "lleg": "leg", "rleg": "leg"}
STONE_LOOK = "chapel"                                      # the owner's pick, 2027-01-01, over grave: "loses all detail in bright light and kinda fades in dark light"
# The light in the cracks: the end of the file names -> color and strength. Added to the stone, so much more than 1 turns it white.
# Gold is the owner's pick, 2027-01-01 ("amazing"), over violet: (.60, .16, 1.0), 1.5. Crawling is their lean over breathing ("both are awesome").
GLOWS = {"Gold": ((1.0, .70, .10), 1.5)}
BREATHES = ()                                              # of body, larm, rarm, lleg, rleg
BREATH, CRAWL, LIFT = 5.0, 6.0, .12                        # seconds for a breath; for a stretch of light to reach the next; how far the light stands off the stone
# The tent cloth is gray and halves every color, so our yellow is past 255 (owner's pick, 2027-01-01).
# (Average on the suit: the first, mustard, 113, 84, 28; this 137, 110, 40. 322, 276, 92 was tried: a raincoat.)
CLEAN = {"Yellow": (268, 222, 88), "Under": (234, 190, 76), "Belt": (206, 162, 70)}
CLOTHS, METALS = {}, {}                                    # material name -> what it is made from


def at_bone(b):
    if b not in FRAMES:
        FRAMES[b] = frame(BONES[b])
    return FRAMES[b]


def shader_of(src, at, name, string, texture_block):
    """A game shape's shader under our material's name, for a skinned shape without vertex colors; and its texture list, if it has one."""
    shader = bytearray(block_of(src, at))
    if src.blocks[at][0] != "BSLightingShaderProperty":
        raise SystemExit("FAIL: %s: another kind of shader" % name)
    textures, root = struct.unpack_from("<i", shader, 40)[0], struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
    struct.pack_into("<i", shader, 4, string("Materials\\" + FOLDER + name + ".bgsm"))
    struct.pack_into("<I", shader, 8, 0)
    if struct.unpack_from("<I", block_of(src, at), 8)[0]:
        raise SystemExit("FAIL: %s: the shader carries extra data" % name)
    struct.pack_into("<i", shader, 12, -1)
    struct.pack_into("<i", shader, 40, texture_block if textures >= 0 else -1)
    struct.pack_into("<i", shader, ROOT_MATERIAL, -1 if root < 0 else string(src.string(root)))
    f1, f2 = struct.unpack_from("<2I", shader, 16)
    struct.pack_into("<2I", shader, 16, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
    return bytes(shader), bytes(block_of(src, textures)) if textures >= 0 else None


def outward(part, middle):
    """The cloth with its triangles facing away from `middle` (a point for every point): a whole cloth is wound one way, so it is turned at once."""
    V, lean = part["verts"], 0
    for a, b, c in part["tris"]:
        lean += dot(cross(sub(V[b], V[a]), sub(V[c], V[a])), sub(V[a], middle(V[a])))
    return part if lean >= 0 else dict(part, tris=[(a, c, b) for a, b, c in part["tris"]])


def cloth_points(part, home):
    """writekingcloth.py `points`, with the winding left as it is."""
    V = part["verts"]
    lean = sum(cross(sub(V[b], V[a]), sub(V[c], V[a]))[1] for a, b, c in part["tris"])
    return wk["points"](dict(part, name="front" if lean >= 0 else "back"), home)


def cloth_shapes(cloth):
    """The mockup's cloths as (name, material, source, home bone, points, triangles, shares, suit points), those of one color and place together."""
    groups = {}
    for part in cloth:
        name = part["name"]
        if name in ("left", "right"):
            home, x = ("L_Pauldron", -24.0) if name == "left" else ("R_Pauldron", 24.0)
            middle = lambda p, x=x: (x, -6.0, p[2])
        elif name == "forearm":
            home, (e, w) = "LArm_ForeArm1", (place["to_model"](BONES[b], (0, 0, 0)) for b in ("LArm_ForeArm1", "LArm_Hand"))
            along = unit(sub(e, w))
            middle = lambda p, w=w, along=along: tuple(w[k] + along[k] * dot(sub(p, w), along) for k in range(3))
        elif len(part["tris"]) == 256 and name == "belt_front":      # the knot, a ball of its own
            c = tuple(sum(v[k] for v in part["verts"]) / len(part["verts"]) for k in range(3))
            home, middle = "Chest", lambda p, c=c: c
        else:
            home, middle = "Chest", lambda p: (0.0, -6.0, p[2])
        part = outward(part, middle)
        number = part["tex"].split("habitatcloth")[1][:2]
        look = "Cloth%s%s" % (number, TINTS[tuple(part["col"])])
        CLOTHS[look] = part["tex"], tuple(part["col"])
        pts, tris = cloth_points(part, at_bone(home))
        g = groups.setdefault((home, look), dict(name=look, look=look, src=part["tex"], home=home, points=[], tris=[], shares=[], verts=[], cloth=True))
        n = len(g["points"])
        g["points"] += pts
        g["tris"] += [tuple(n + i for i in t) for t in tris]
        g["shares"] += [mock["share"](name, v) for v in part["verts"]]
        g["verts"] += part["verts"]
    return list(groups.values())


def crown_shapes():
    """The hood, face and iron crown, all on HEAD."""
    argv, sys.argv = sys.argv, ["mockup_kingcrown.py", "iron", "/dev/null", "dry=1"]
    K = runpy.run_path(os.path.join(HERE, "mockup_kingcrown.py"))
    sys.argv = argv
    groups, names, stems = {}, {}, {}
    for _, (q, tris) in K["kit"]:
        src, shader, look = pal["look_of"](q)
        mark = id(q["paint"])
        if mark not in names:
            stem = {"cloth": "Hood", "rim": "HoodRim", "enamel": "Face"}.get(q.get("how")) or "Crown" + os.path.basename(look.replace("\\", "/")).split(".")[0]
            stems[stem] = stems.get(stem, 0) + 1
            names[mark] = stem + ("" if stems[stem] == 1 else str(stems[stem]))
            METALS[names[mark]] = look, bytes(q["paint"]), K["BRUSH"].files, K["T"]["SIZE"]
        used = sorted({i for t in tris for i in t})
        n = {i: k for k, i in enumerate(used)}
        part = dict(verts=[q["verts"][i] for i in used], uv=[q["uv"][i] for i in used], tris=[tuple(n[i] for i in t) for t in tris], name="metal")
        pts, faces = ww["points"](part, BONES["HEAD"], False)
        g = groups.setdefault(mark, dict(name=names[mark], look=names[mark], src=(src, shader), home="HEAD", points=[], tris=[], cloth=False))
        k = len(g["points"])
        g["points"] += pts
        g["tris"] += [tuple(k + i for i in t) for t in faces]
    f = at_bone("HEAD")
    for g in groups.values():
        g["verts"] = [tuple(f[1][k] + sum(p[0][j] * f[0][j][k] for j in range(3)) for k in range(3)) for p in g["points"]]
        g["shares"] = [[("HEAD", 1.0)]] * len(g["points"])
    return list(groups.values())


def renamed(s):
    """A material's name turned into ours: T-60 armor into stone, the mockup's yellow into the cleaner one; any other string as it is."""
    stem = s.replace("/", "\\").rsplit("\\", 1)[-1]
    stem = stem[:-5] if stem.lower().endswith(".bgsm") else stem      # the game writes it in capitals at places
    if stem.lower() in PARTS:
        return "Materials\\" + FOLDER + "Stone" + STONE_LOOK.capitalize() + PARTS[stem.lower()] + ".bgsm"
    return s.replace(stem, stem + "Clean") if stem.startswith(("Cloth", "Hood")) and FOLDER in s else s


def helmets(shapes):
    """One helmet for each paint of the face (kingface.py). The hood's own shader cannot mirror, so a face with metal takes the crown's."""
    metal = next(g["src"] for g in shapes if g["look"] == "CrownRailroadSpike")
    return [("Helmet" + look.removeprefix("Face"), "helmet", [dict(g, look=look, src=metal if mirrors else g["src"]) if g["look"] == "Face" else g for g in shapes])
            for look, mirrors in FACES["LOOKS"].items()]


def lights(model, piece, suit, base, blocks, names, string, flags):
    """Add the light to a piece; the new shapes' numbers. Each is the armor's own shape and skin, lifted a little, seen through, lit only where its texture is."""
    at = next(i for i in range(len(base.blocks)) if base.blocks[i][0].endswith("TriShape") and "decal" not in base.av_object(i)[0].lower())
    raw, head = blocks[at], base.av_object(at)[2] - base.blocks[at][1]
    skin, _, _, desc, faces, count, size = struct.unpack_from("<3iQIHI", raw, head + 16)
    body, step = bytearray(raw[:head + 46 + size]), (desc & 15) * 4
    if desc != 0x5B00050430208 or step * count + 6 * faces != size or names[skin] != "BSSkin::Instance":
        raise SystemExit("FAIL: %s: the armor is not laid out as expected" % model)
    spots = [head + 46 + step * k for k in range(count)]
    points = [struct.unpack_from("<3e", body, s) for s in spots]
    lean = {}                                              # one direction for points that share a place, so the light does not tear at hard edges
    for p, s in zip(points, spots):
        lean[p] = [a + b / 127.5 - 1 for a, b in zip(lean.get(p, (0, 0, 0)), body[s + 12:s + 15])]
    for p, s in zip(points, spots):
        struct.pack_into("<3e", body, s, *(a + LIFT * b for a, b in zip(p, unit(lean[p]))))
    bones, added = struct.unpack_from("<i", blocks[skin], 4)[0], []
    color, level = GLOWS[suit]
    breathes = model.split("_")[0] in BREATHES
    for k in (0,) if breathes else (1, 2, 3):
        first, time, steps = len(blocks), BREATH if breathes else CRAWL, 24
        swell = lambda i: (.5 + .5 * math.cos(2 * math.pi * (i / steps - (.5 if breathes else (k - 1) / 3)))) ** 2
        keys = [(time * i / steps, level * (.25 + .75 * swell(i) if breathes else swell(i))) for i in range(steps + 1)]
        struct.pack_into("<i", body, 0, string("PAXKing:Glow%d" % k))
        struct.pack_into("<I", body, 12, flags)
        struct.pack_into("<3i", body, head + 16, first + 1, first + 3, first + 4)
        picture = ("textures\\" + FOLDER + "Glow%s%d.dds" % (piece.capitalize(), k)).encode()
        GLOW.__globals__["GLOW"], GLOW.__globals__["GLOW_STRENGTH"] = color, level
        shader = GLOW(string(""))
        n = struct.unpack_from("<I", shader, 36)[0]
        shader = shader[:8] + ints(first + 5) + shader[12:16] + struct.pack("<I", 0) + shader[20:36] + struct.pack("<I", len(picture)) + picture + shader[40 + n:]
        for kind, block in [("BSTriShape", bytes(body)), ("BSSkin::Instance", ints(0, first + 2) + blocks[skin][8:]), ("BSSkin::BoneData", blocks[bones]), ("BSEffectShaderProperty", shader),
                            ("NiAlphaProperty", struct.pack("<iIiHB", -1, 0, -1, 0x100D, 0x80)),      # added to what is behind it; from here on as Mercury's lights, which run by themselves
                            ("BSEffectShaderPropertyFloatController", struct.pack("<iHffffiiI", -1, 72, 1.0, 0.0, 0.0, time, first + 3, first + 6, 0)),
                            ("NiFloatInterpolator", struct.pack("<fi", -3.4028234663852886e+38, first + 7)),
                            ("NiFloatData", struct.pack("<2I", len(keys), 1) + b"".join(struct.pack("<2f", *q) for q in keys))]:
            names.append(kind)
            blocks.append(block)
        added.append(first)
    return added


def write(model, out, shapes, suit="", empty=False):
    vanilla = place["posed"](model, BONES)
    if empty:
        base, blocks, names, _ = pal["emptied"](model, BONES)
    else:
        base = Nif(model)
        blocks, names = [bytes(block_of(base, i)) for i in range(len(base.blocks))], [b[0] for b in base.blocks]
    game, strings, kept, added = list(blocks), [renamed(s) for s in base.strings], len(blocks), []
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        s = renamed(s)
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    at = {base.av_object(i)[0]: i for i in range(kept) if names[i] in NODES}
    for b in sorted({b for g in shapes for s in g["shares"] for b, _ in s} - set(at)):
        at[b] = len(blocks)
        added.append(len(blocks))
        names.append("NiNode")
        blocks.append(node(string(b), at_bone(b)))
        print("   added the bone", b)
    for g in shapes:
        verts, home, first, alpha = g["points"], at_bone(g["home"]), len(blocks), None
        if len(verts) > 65535 or len(g["tris"]) > 65535:
            raise SystemExit("FAIL: %s is too big" % g["name"])
        used = sorted({b for s in g["shares"] for b, _ in s})
        if g["cloth"]:
            path, shape_at, _ = scene["OF"][g["src"]]
            src = Nif(path)
            shader_at, alpha_at = struct.unpack_from("<2i", src.d, src.av_object(shape_at)[2] + 20)
            alpha = bytes(block_of(src, alpha_at))
        else:
            src, shader_at = g["src"]
        shader, textures = shader_of(src, shader_at, g["look"], string, first + 4)
        extra = ([("BSShaderTextureSet", textures)] if textures else []) + ([("NiAlphaProperty", struct.pack("<i", -1) + alpha[4:])] if alpha else [])
        shape = shape_block(string("PAXKing:%s:%s" % (g["name"], g["home"])), flags, verts, g["tris"], first + 1, first + 3, first + 3 + len(extra) if alpha else -1)
        shape = weigh(shape, [[(used.index(b), w) for b, w in s] for s in g["shares"]])
        data = struct.pack("<I", len(used))
        for b in used:                                     # from the home bone's frame to this bone's
            axes, _ = at_bone(b)
            near = [into(at_bone(b), v) for v, s in zip(g["verts"], g["shares"]) if b in dict(s)]
            data += (struct.pack("<4f", *sphere(near)) + struct.pack("<9f", *(dot(axes[r], home[0][c]) for r in range(3) for c in range(3)))
                     + struct.pack("<3f", *into(at_bone(b), home[1])) + struct.pack("<f", 1))
        for kind, block in [("BSTriShape", shape), ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", len(used)) + ints(*(at[b] for b in used)) + struct.pack("<I", 0)),
                            ("BSSkin::BoneData", data), ("BSLightingShaderProperty", shader)] + extra:
            names.append(kind)
            blocks.append(block)
        added.append(first)
        print("   %-22s %5d points %5d triangles on %s" % (g["name"], len(verts), len(g["tris"]), ", ".join(used)))
    lit = lights(os.path.basename(model)[7:-4], STEMS[os.path.basename(model)[7:-4].split("_")[0]], suit, base, blocks, names, string, flags) if suit else []
    added += lit
    root = blocks[0]
    spot = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, spot)[0]
    if len(root) != spot + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:spot] + struct.pack("<I", count + len(added)) + root[spot + 4:] + ints(*added)
    if any("powerarmor\\t60" in s.lower().replace("/", "\\") and "helmet" not in s.lower() and "decal_blank" not in s.lower() for s in strings):
        raise SystemExit("FAIL: a T-60 material is left in %s" % out)
    save(base, blocks, names, strings, out)
    check(out, game, len(vanilla), shapes, len(lit))


def check(out, game, vanilla, shapes, lit):
    """Read the file back: the game's blocks as they were, every string in the table, bone lists that agree, every point where the mockup has it, whole weights."""
    nif, back = Nif(out), place["posed"](out, BONES)
    if any(bytes(block_of(nif, i)) != game[i] for i in range(1, len(game))):
        raise SystemExit("FAIL: a vanilla block changed")
    for i, (kind, at, _) in enumerate(nif.blocks):
        for s in {"BSLightingShaderProperty": (4, ROOT_MATERIAL), "NiNode": (0,), "BSTriShape": (0,), "NiAlphaProperty": (0,), "BSEffectShaderProperty": (0,)}.get(kind, ()):
            if not -1 <= struct.unpack_from("<i", nif.d, at + s)[0] < len(nif.strings):
                raise SystemExit("FAIL: block %d (%s) names a string that is not there" % (i, kind))
        if kind == "BSSkin::Instance":
            data, n = struct.unpack_from("<iI", nif.d, at + 4)
            if struct.unpack_from("<I", nif.d, nif.blocks[data][1])[0] != n:
                raise SystemExit("FAIL: a skin's bone lists differ")
    worst = 0
    armor = next(q for q in back if q["name"].startswith("PA_T60"))
    for got in back[len(back) - lit:] if lit else ():
        gap = [math.dist(a, b) for a, b in zip(armor["verts"], got["verts"], strict=True)]
        if got["tris"] != armor["tris"] or got["weights"] != armor["weights"] or min(gap) < LIFT - .09 or max(gap) > LIFT + .09:
            raise SystemExit("FAIL: the light does not lie on the armor: %.2f to %.2f off it" % (min(gap), max(gap)))
    for g, got in zip(shapes, back[vanilla:len(back) - lit], strict=True):
        worst = max([worst] + [math.dist(a, b) for a, b in zip(g["verts"], got["verts"], strict=True)])
        if any(abs(sum(w for _, w in ws) - 1) > .01 for ws in got["weights"]):
            raise SystemExit("FAIL: weights do not add up to 1")
    if worst > .06:
        raise SystemExit("FAIL: a point stands %.2f from the mockup" % worst)
    print("%s: %d bytes, %d triangles added, within %.3f of the mockup" % (os.path.basename(out), os.path.getsize(out), sum(len(g["tris"]) for g in shapes), worst))


def first_person(shapes):
    """The forearm wrap on the first-person arm, whose plate is shorter: moved and shrunk in the forearm bone's frame, box to box."""
    def box(model, name):
        q = next(q for q in place["posed"](PA + "mods/%s.nif" % model, BONES) if q["name"] == name)
        near = [place["to_bone"](BONES["LArm_ForeArm1"], v) for v, ws in zip(q["verts"], q["weights"]) if sum(w for k, w in ws if q["bones"][k].startswith("LArm_ForeArm")) > .5]
        return [(min(p[k] for p in near), max(p[k] for p in near)) for k in range(3)]
    old, new = box("pa_t60_larm", "PA_T60_LArm:0"), box("pa_t60_larm_1st", "PA_T60_LArm_1st:0")
    fit = lambda p: tuple(c + (x - a) * (d - c) / (b - a) for x, (a, b), (c, d) in zip(p, old, new))
    f, out = at_bone("LArm_ForeArm1"), []
    for g in shapes:
        if g["home"] == "LArm_ForeArm1":
            pts = [(fit(p[0]),) + tuple(p[1:]) for p in g["points"]]
            out.append(dict(g, points=pts, verts=[tuple(f[1][k] + sum(p[0][j] * f[0][j][k] for j in range(3)) for k in range(3)) for p in pts]))
    return out


def paint():
    """The materials and textures: the cloth's with its holes, the hood's, face's and crown's from the mockup's own pixels. A process each."""
    for d in ("Textures", "Materials"):
        os.makedirs(os.path.join(OUTDIR, d, "PAX3", "King"), exist_ok=True)

    def put(kind, name, data):
        with open(os.path.join(OUTDIR, kind, "PAX3", "King", name), "wb") as f:
            f.write(data)

    def cloth(name, tex, col):
        stem = tex.removesuffix("_d.dds")
        scene["TEX"].clear()
        n, _, px = scene["TEX"][scene["texture"](tex, RES)]
        rgba = bytearray(px)
        for k, c in enumerate(col):
            rgba[k::4] = px[k::4].translate(bytes(min(255, round(v * c / 255)) for v in range(256)))
        bgsm = open(os.path.join(mock["SRC"], "materials/%sstatic.bgsm" % stem), "rb").read()
        if bgsm[ww["CUTOUT"]] != 1 or bgsm[ww["TWOSIDED"]] != 1:
            raise SystemExit("FAIL: %s has no holes, or is seen from one side only" % stem)
        put("Textures", name + "_d.dds", cutout(bytes(rgba), n))
        put("Materials", name + ".bgsm", material(bgsm, {0: "PAX3/King/%s_d.dds" % name}, strings_of))

    def metal(name, look, rgb, files, size):
        if name.endswith("Clean"):                         # the hood, moved as the robe's yellow is
            old = next(c for c, n in TINTS.items() if n == "Yellow")
            new = bytearray(rgb)
            for k in range(3):
                new[k::3] = rgb[k::3].translate(bytes(min(255, round(v * CLEAN["Yellow"][k] / old[k])) for v in range(256)))
            rgb = bytes(new)
        bgsm = bytearray(open(files[look.lower().replace("\\", "/")], "rb").read())
        if bgsm[ww["CUTOUT"]]:
            print("   note: %s has holes in the game; ours is solid" % look)
            bgsm[ww["CUTOUT"]] = 0
        if name.startswith("Hood"):
            bgsm[ww["TWOSIDED"]] = 1                       # the inside of the hood shows at its opening
        put("Textures", name + "_d.dds", ww["mk"]["dds"](rgb, size))
        put("Materials", name + ".bgsm", material(bytes(bgsm), {0: "PAX3/King/%s_d.dds" % name, 3: ""}, strings_of))

    def faces(name, look, _, files, size):
        own = open(files[look.lower().replace("\\", "/")], "rb").read()
        car = open(os.path.expanduser("~/Games/pax-build/extracted/materials/vehicles/automotive/sportscar02.bgsm"), "rb").read()
        bumps = strings_of(own)[1]
        color = os.path.join(HERE, "../work/king-crown/src/textures", strings_of(own)[0].lower())
        for paint_, (rgb, shine) in FACES["painted"](color).items():
            put("Textures", paint_ + "_d.dds", ww["mk"]["dds"](rgb, FACES["N"]))
            slots = {0: "PAX3/King/%s_d.dds" % paint_}
            if shine:
                put("Textures", paint_ + "_s.dds", FACES["shine_file"](shine, runpy.run_path(os.path.join(HERE, "makechrome.py"))["encode_bc4"]))
                slots.update({1: bumps, 2: "PAX3/King/%s_s.dds" % paint_})
            put("Materials", paint_ + ".bgsm", material(car if shine else own, slots if shine else slots | {3: ""}, strings_of))
    scene["fetch"]("mat", sorted({"materials/%sstatic.bgsm" % t.removesuffix("_d.dds") for t, _ in CLOTHS.values()}))
    STONE["ready"](scene, [STONE_LOOK])
    kids = []
    cloths = {n + "Clean": (t, CLEAN[n[7:]]) for n, (t, _) in CLOTHS.items()}
    for n in [n for n in METALS if n.startswith("Hood")]:
        METALS[n + "Clean"] = METALS.pop(n)
    stone = lambda piece: STONE["files"](scene, [STONE_LOOK], piece, ww["mk"], strings_of, put, "PAX3/King/")
    for job, name, args in [(stone, p, ()) for p in STONE["PIECES"]] + [(cloth, n, a) for n, a in cloths.items()] + [(faces if n == "Face" else metal, n, a) for n, a in METALS.items()]:
        pid = os.fork()
        if not pid:
            ok = 1
            try:
                job(name, *args)
                ok = 0
            except Exception:
                traceback.print_exc()
            finally:
                sys.stderr.flush()
                sys.stdout.flush()
                os._exit(ok)
        kids.append((pid, name))
    bad = [name for pid, name in kids if os.waitpid(pid, 0)[1]]
    if bad:
        raise SystemExit("FAIL: painting " + ", ".join(bad))
    print("painted %d materials: %s" % (len(kids), ", ".join(sorted(n for _, n in kids))))


def main():
    folder = os.path.join(OUTDIR, "Meshes", "PAX3", "King")
    os.makedirs(folder, exist_ok=True)
    cloth = cloth_shapes(mock["tabard"]("robe"))
    pick = lambda *homes: [g for g in cloth if g["home"] in homes]
    left = pick("L_Pauldron", "LArm_ForeArm1")
    heads = [h for h in helmets(crown_shapes()) if h[0] == "HelmetChrome"]      # the owner's pick, 2027-01-01; the other two faces stay in kingface.py
    for suit in ("", *GLOWS):
        for name, model, shapes in (("Torso", "body", pick("Chest")), ("LeftArm", "larm", left), ("RightArm", "rarm", pick("R_Pauldron")), ("LeftArm_1st", "larm_1st", first_person(left)),
                                    ("RightArm_1st", "rarm_1st", []), *(heads if not suit else []), ("LeftLeg", "lleg", []), ("RightLeg", "rleg", [])):
            first = name.endswith("_1st")
            write(PA + "mods/pa_t60_%s.nif" % model, os.path.join(folder, name.removesuffix("_1st") + suit + "_1st" * first + ".nif"), shapes, suit, model == "helmet")
    sys.stdout.flush()
    paint()


if __name__ == "__main__":
    main()
