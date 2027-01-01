#!/usr/bin/env python3
"""Write the King in Yellow's first rough suit from its two mockups: the belted robe (mockup_kingcloth.py) on the T-60's torso and arms, and the hood, plated face and
iron crown (mockup_kingcrown.py) in place of the T-60's helmet. Standard library plus ffmpeg.

  python3 -I models/writeking.py OUTDIR

OUTDIR gets Meshes/PAX3/King/{Torso,LeftArm,LeftArm_1st,RightArm,RightArm_1st,HelmetIvory,HelmetWorn,HelmetChrome,LeftLeg,RightLeg,...Grave}.nif with their materials and textures. The legs are the game's own, in stone.
Two suits to compare (`SUITS`): chapel stone, and, with "Grave" at the end of their names, grave stone with the chrome face. Both in the cleaner yellow (the owner's pick).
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
# Two suits to compare (owner, 2027-01-01): the end of the file names -> its stone, and its yellow. The tent cloth is gray and halves every color, so the cleaner yellow
# is past 255: brighter, and less red. (Average on the suit: mustard 113, 84, 28; clean 137, 110, 40. 322, 276, 92 was tried: a raincoat.)
SUITS = {"": ("chapel", "Clean"), "Grave": ("grave", "Clean")}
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


def renamed(s, suit):
    """A material's name turned into a suit's own: T-60 armor into its stone, our yellow into its yellow; any other string as it is."""
    stone, yellow = SUITS[suit]
    stem = s.replace("/", "\\").rsplit("\\", 1)[-1]
    stem = stem[:-5] if stem.lower().endswith(".bgsm") else stem      # the game writes it in capitals at places
    if stem.lower() in PARTS:
        return "Materials\\" + FOLDER + "Stone" + stone.capitalize() + PARTS[stem.lower()] + ".bgsm"
    return s.replace(stem, stem + yellow) if stem.startswith(("Cloth", "Hood")) and FOLDER in s else s


def helmets(shapes):
    """One helmet for each paint of the face (kingface.py). The hood's own shader cannot mirror, so a face with metal takes the crown's."""
    metal = next(g["src"] for g in shapes if g["look"] == "CrownRailroadSpike")
    return [("Helmet" + look.removeprefix("Face"), "helmet", [dict(g, look=look, src=metal if mirrors else g["src"]) if g["look"] == "Face" else g for g in shapes])
            for look, mirrors in FACES["LOOKS"].items()]


def write(model, out, shapes, suit="", empty=False):
    vanilla = place["posed"](model, BONES)
    if empty:
        base, blocks, names, _ = pal["emptied"](model, BONES)
    else:
        base = Nif(model)
        blocks, names = [bytes(block_of(base, i)) for i in range(len(base.blocks))], [b[0] for b in base.blocks]
    game, strings, kept, added = list(blocks), [renamed(s, suit) for s in base.strings], len(blocks), []
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        s = renamed(s, suit)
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
    root = blocks[0]
    spot = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, spot)[0]
    if len(root) != spot + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:spot] + struct.pack("<I", count + len(added)) + root[spot + 4:] + ints(*added)
    if any("powerarmor\\t60" in s.lower().replace("/", "\\") and "helmet" not in s.lower() and "decal_blank" not in s.lower() for s in strings):
        raise SystemExit("FAIL: a T-60 material is left in %s" % out)
    save(base, blocks, names, strings, out)
    check(out, game, len(vanilla), shapes)


def check(out, game, vanilla, shapes):
    """Read the file back: the game's blocks as they were, every string in the table, bone lists that agree, every point where the mockup has it, whole weights."""
    nif, back = Nif(out), place["posed"](out, BONES)
    if any(bytes(block_of(nif, i)) != game[i] for i in range(1, len(game))):
        raise SystemExit("FAIL: a vanilla block changed")
    for i, (kind, at, _) in enumerate(nif.blocks):
        for s in {"BSLightingShaderProperty": (4, ROOT_MATERIAL), "NiNode": (0,), "BSTriShape": (0,), "NiAlphaProperty": (0,)}.get(kind, ()):
            if not -1 <= struct.unpack_from("<i", nif.d, at + s)[0] < len(nif.strings):
                raise SystemExit("FAIL: block %d (%s) names a string that is not there" % (i, kind))
        if kind == "BSSkin::Instance":
            data, n = struct.unpack_from("<iI", nif.d, at + 4)
            if struct.unpack_from("<I", nif.d, nif.blocks[data][1])[0] != n:
                raise SystemExit("FAIL: a skin's bone lists differ")
    worst = 0
    for g, got in zip(shapes, back[vanilla:], strict=True):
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
    STONE["ready"](scene, [s for s, _ in SUITS.values()])
    kids = []
    cloths = {**CLOTHS, **{n + "Clean": (t, CLEAN[n[7:]]) for n, (t, _) in CLOTHS.items()}}
    for n in [n for n in METALS if n.startswith("Hood")]:
        METALS[n + "Clean"] = METALS[n]
    stone = lambda piece: STONE["files"](scene, [s for s, _ in SUITS.values()], piece, ww["mk"], strings_of, put, "PAX3/King/")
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
    heads = helmets(crown_shapes())
    for suit in SUITS:
        for name, model, shapes in (("Torso", "body", pick("Chest")), ("LeftArm", "larm", left), ("RightArm", "rarm", pick("R_Pauldron")), ("LeftArm_1st", "larm_1st", first_person(left)),
                                    ("RightArm_1st", "rarm_1st", []), *(heads if not suit else [("Helmet",) + heads[-1][1:]]), ("LeftLeg", "lleg", []), ("RightLeg", "rleg", [])):
            first = name.endswith("_1st")
            write(PA + "mods/pa_t60_%s.nif" % model, os.path.join(folder, name.removesuffix("_1st") + suit + "_1st" * first + ".nif"), shapes, suit, model == "helmet")
    sys.stdout.flush()
    paint()


if __name__ == "__main__":
    main()
