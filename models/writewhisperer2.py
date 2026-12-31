#!/usr/bin/env python3
"""Write the Dark Whisperer's second look: the X-01 in his near-black brown (makedark.py), with every part of whisperer2/looks.py `kit()` added as skinned shapes.
Standard library, ffmpeg, a C compiler and baunpack (looks.py unpacks its own sources into work/whisperer2/src).

  python3 -I models/writewhisperer2.py EXTRACTED OUTDIR

Each part rides wholly on the bone its `on` names. Its color is baked into a texture of our own (the bleached bone, the silver wood, the dark moss); its material keeps
the game's own bumps and shine. The flames glow by themselves, flicker, and light nothing. The vanilla blocks stay byte for byte, only the material names change.
Derived from game files: keep the output out of every repo.
"""
import math
import os
import random
import runpy
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import makedark
pal = runpy.run_path(os.path.join(HERE, "writepal.py"))
kj, mk = pal["kj"], pal["mk"]
(Nif, block_of, shape_block, sphere, ints, place, save, NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL, VERTEX_COLOURS, GLOW) = (pal[k] for k in (
    "Nif", "block_of", "shape_block", "sphere", "ints", "place", "save", "NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL", "VERTEX_COLOURS", "GLOW"))
strings_of, bowl = pal["strings_of"], pal["bowl"]
PIECES = {"body": "Torso", "helmet": "Helmet", "larm": "LeftArm", "rarm": "RightArm", "lleg": "LeftLeg", "rleg": "RightLeg"}
FOLDER = "PAX\\Whisperer\\"
CUTOUT, TWOSIDED = 42, 48                                  # where a material file says "has holes" and "seen from both sides"
MADE = ("root", "wax", "strap", "flame", "hose", "horn")                   # parts we built point by point: their faces are turned to look outward here
FLAMES = {(255, 150, 45): ((1.0, .50, .12), 1.0), (255, 235, 170): ((1.0, .90, .58), 1.2)}      # mockup color: glow color and strength
PERIOD, STEPS = 2.6, 13                                    # the flicker's loop in seconds
RES = 512
sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    l = math.sqrt(dot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 0.0, 1.0)


def outward(part):
    """The part's triangles, facing out."""
    V, T = part["verts"], [t for t in part["tris"] if len(set(t)) == 3]
    if part.get("name") not in MADE:
        return T
    c = (0, -8, 124) if part["name"] == "wax" else tuple(sum(v[k] for v in V) / len(V) for k in range(3))
    turn = sum(dot(sub(V[a], c), cross(sub(V[b], V[a]), sub(V[d], V[a]))) for a, b, d in T)
    return T if turn >= 0 else [(a, d, b) for a, b, d in T]


def points(part, chain, card):
    """(vertices for shape_block, triangles): smooth where the faces meet gently, split where the edge is sharp. card: leaves, lit as if facing away from the wearer."""
    V, T, uv = part["verts"], outward(part), part["uv"]
    spot, faces, tangents, corner = [tuple(round(c, 2) for c in v) for v in V], [], [], {}
    for a, b, c in T:
        e, g = sub(V[b], V[a]), sub(V[c], V[a])
        n = cross(e, g)
        if card and dot(n, (V[a][0], V[a][1] + 4, 0)) < 0:
            n = (-n[0], -n[1], -n[2])
        u1, v1, u2, v2 = uv[b][0] - uv[a][0], uv[b][1] - uv[a][1], uv[c][0] - uv[a][0], uv[c][1] - uv[a][1]
        det = u1 * v2 - u2 * v1
        tangents.append(tuple((e[k] * v2 - g[k] * v1) / det for k in range(3)) if abs(det) > 1e-9 else e)
        faces.append(n)
        for i in (a, b, c):
            m = corner.setdefault(spot[i], [0.0, 0.0, 0.0])
            for k in range(3):
                m[k] += n[k]
    out, at, tris = [], {}, []
    to = lambda p, w: unit(sub(place["to_bone"](chain, tuple(x + y for x, y in zip(p, w))), place["to_bone"](chain, p)))
    for t, n, tan in zip(T, faces, tangents):
        if dot(n, n) < 1e-12:
            continue
        n, new = unit(n), []
        for i in t:
            m = unit(corner[spot[i]])
            m = m if dot(m, n) > .45 or card else n
            key = (i,) + tuple(round(x * 8) for x in m)
            if key not in at:
                a = sub(tan, tuple(m[k] * dot(tan, m) for k in range(3)))
                a = unit(a) if dot(a, a) > 1e-9 else unit(cross(m, (0, 0, 1) if abs(m[2]) < .9 else (1, 0, 0)))
                nb, tb = to(V[i], m), to(V[i], a)
                at[key] = len(out)
                out.append((place["to_bone"](chain, V[i]), struct.pack("<2e", *uv[i]), nb, tb, unit(cross(nb, tb))))
            new.append(at[key])
        tris.append(tuple(new))
    return out, tris


def painted(strings, path):
    new = [makedark.SWAP.get(s.lower(), s) for s in strings]
    if new == list(strings):
        raise SystemExit("FAIL: %s has no X-01 material to paint: %s" % (path, strings))
    return new


NAMES = {}


def named(part):
    """Our name for a part's texture and color."""
    key = part["tex"] or "strap", tuple(round(c) for c in part["col"])
    if key not in NAMES:
        stem = os.path.basename(key[0].split("#")[0]).replace("_d.dds", "").capitalize()
        NAMES[key] = "Look%s%d" % (stem, 1 + sum(n[4:].rstrip("0123456789") == stem.rstrip("0123456789") for n in NAMES.values()))
    return NAMES[key]


def flicker(seed):
    rnd = random.Random(seed)
    keys = [rnd.uniform(.72, 1.0) if rnd.random() > .15 else rnd.uniform(.5, .7) for _ in range(STEPS)]
    return keys + keys[:1]


def write(piece, model, out, parts, bones, of, hose):
    base = Nif(model)
    blocks, names = [bytes(block_of(base, i)) for i in range(len(base.blocks))], [b[0] for b in base.blocks]
    game, strings, kept, vanilla = list(blocks), painted(base.strings, model), len(blocks), len(place["posed"](model, bones))
    if piece == "helmet":                                  # the thin hose comes out: `kit` has it again, led over the antler
        shape = place["posed"](model, bones)[1]
        gone = {t for g in kj["loose"](shape["verts"], shape["tris"]) if len(g) == hose and max(shape["verts"][i][0] for q in g for i in q) < -5 for t in g}
        if len(gone) != hose:
            raise SystemExit("FAIL: the helmet's hose is %d triangles, not %d" % (len(gone), hose))
        bowl["chop"](blocks, names, shape, {i for i, t in enumerate(shape["tris"]) if tuple(t) in {tuple(g) for g in gone}}, which=1)
        game = list(blocks)
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    groups, candle = {}, 0
    for part in parts:
        lit = part.get("name") == "flame"
        if lit:
            mark = ("flame", tuple(part["col"]), candle // 2 % 3)      # a flame is two shapes, its edge and its heart; three rhythms among the candles
            candle += 1
        else:
            mark = (named(part) if part["name"] != "hose" else "PA_X01_DarkHelmet", (part["tex"] or "").split("#")[0])      # the hose wears the helmet's own paint
        g = groups.setdefault((mark, part["on"][1]), [[], []])
        card = not lit and mark[1].startswith("landscape/plants/")
        v, t = points(part, bones[part["on"][1]], card)
        start = len(g[0])
        g[0] += v
        g[1] += [tuple(start + i for i in tri) for tri in t]
    added = []
    for number, ((mark, bone), (verts, tris)) in enumerate(groups.items()):
        if len(verts) > 65535:
            raise SystemExit("FAIL: %s is too big" % (mark,))
        node = next((i for i in range(kept) if names[i] in NODES and base.av_object(i)[0] == bone), None)
        if node is None:
            raise SystemExit("FAIL: %s has no bone %s" % (piece, bone))
        first, extra, alpha = len(blocks), [], -1
        if mark[0] == "flame":
            color, strength = FLAMES[mark[1]]
            GLOW.__globals__["GLOW"], GLOW.__globals__["GLOW_STRENGTH"] = color, strength
            kind, shader = "BSEffectShaderProperty", GLOW(string(""))
            keys = [(PERIOD * i / STEPS, strength * k) for i, k in enumerate(flicker(mark[2]))]
            shader = shader[:8] + ints(first + 4) + shader[12:]                                    # a loop (72) on the glow's strength (0), as Mercury's LEDs
            extra += [("BSEffectShaderPropertyFloatController", struct.pack("<iHffffiiI", -1, 72, 1.0, 0.0, 0.0, PERIOD, first + 3, first + 5, 0)),
                      ("NiFloatInterpolator", struct.pack("<fi", -3.4028234663852886e+38, first + 6)),
                      ("NiFloatData", struct.pack("<2I", len(keys), 1) + b"".join(struct.pack("<2f", *k) for k in keys))]
        else:
            path, at, _ = of[mark[1] or "setdressing/skeletons/skeleton_d.dds"]                     # the straps borrow the bones' shader; their texture is their own
            src = Nif(path)
            shader_at = struct.unpack_from("<i", src.d, src.av_object(at)[2] + 20)[0]
            kind, shader = "BSLightingShaderProperty", bytearray(block_of(src, shader_at))
            if src.blocks[shader_at][0] != kind:
                raise SystemExit("FAIL: %s has another kind of shader" % path)
            textures = struct.unpack_from("<i", shader, 40)[0]
            if textures >= 0:
                struct.pack_into("<i", shader, 40, first + 4)
                extra.append(("BSShaderTextureSet", bytes(block_of(src, textures))))
            struct.pack_into("<i", shader, 12, -1)
            root = struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
            struct.pack_into("<i", shader, ROOT_MATERIAL, -1 if root < 0 else string(src.string(root)))
            struct.pack_into("<i", shader, 4, string("Materials\\" + FOLDER + mark[0] + ".bgsm"))
            f1, f2 = struct.unpack_from("<2I", shader, 16)
            struct.pack_into("<2I", shader, 16, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
            if mark[1].startswith("landscape/plants/"):
                alpha = first + 4 + len(extra)
                extra.append(("NiAlphaProperty", struct.pack("<iIiHB", -1, 0, -1, 0x12EC, 100)))
        for k, b in [("BSTriShape", bytes(shape_block(string("PAXWhisperer:%d" % number), flags, verts, tris, first + 1, first + 3, alpha))),
                     ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                     ("BSSkin::BoneData", struct.pack("<I17f", 1, *sphere([v[0] for v in verts]), 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)), (kind, bytes(shader))] + extra:
            names.append(k)
            blocks.append(b)
        added.append(first)
        print("   %-30s on %-14s %5d vertices %5d triangles" % (mark[0], bone, len(verts), len(tris)))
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
    box = lambda pts: [f(p[k] for p in pts) for k in range(3) for f in (min, max)]
    want, got = box([s["verts"][i] for s in parts for t in s["tris"] for i in t]), box([p for q in back[vanilla:] for p in q["verts"]])
    if max(abs(a - b) for a, b in zip(want, got)) > 0.1:
        raise SystemExit("FAIL: %s: the parts stand at %s, the mockup's at %s" % (piece, got, want))
    print("%s: wrote %s, %d bytes, %d triangles added; stands where the mockup does" % (piece, out, os.path.getsize(out), sum(len(t) for _, t in groups.values())))


def cutout(rgba, n):
    """An uncompressed texture with holes, its mip levels keeping the leaves from thinning out with distance."""
    levels, w = [], n
    while w >= 1:
        px = rgba if w == n else subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "%dx%d" % (n, n), "-i", "-", "-vf", "scale=%d:%d:flags=area" % (w, w),
                                                 "-f", "rawvideo", "-pix_fmt", "rgba", "-"], input=rgba, capture_output=True, check=True).stdout
        fat = 1 + .16 * len(levels)
        out = bytearray(px)
        out[0::4], out[2::4], out[3::4] = px[2::4], px[0::4], px[3::4].translate(bytes(min(255, int(a * fat)) for a in range(256)))
        levels.append(bytes(out))
        w //= 2
    head = b"DDS " + struct.pack("<7I", 124, 0x2100F, n, n, n * 4, 0, len(levels)) + bytes(44) + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    return head + struct.pack("<5I", 87, 3, 0, 1, 0) + b"".join(levels)


def paint(outdir, tex, of, src):
    """A material and a texture for every look in the kit, a process each."""
    kids = []
    for (key, col), name in NAMES.items():
        pid = os.fork()
        if pid:
            kids.append((pid, name))
            continue
        ok = 1
        try:
            shade = [bytes(min(255, round(v * c / 255)) for v in range(256)) for c in col]
            if key == "strap":
                n, rgba = 16, bytes(col) * 0 + b"".join(bytes((*col, 255)) for _ in range(256))
            else:
                n, _, px = tex[key]
                rgba = bytearray(px)
                for k in range(3):
                    rgba[k::4] = px[k::4].translate(shade[k])
                rgba = bytes(rgba)
            bgsm = bytearray(open(os.path.join(src, of["setdressing/skeletons/skeleton_d.dds" if key == "strap" else key.split("#")[0]][2]), "rb").read())
            card = key.startswith("landscape/plants/")
            if card and bgsm[CUTOUT] != 1:
                raise SystemExit("FAIL: %s has no holes" % name)
            if card:
                bgsm[TWOSIDED] = 1
                made = cutout(rgba, n)
            else:
                rgb = bytearray(3 * n * n)
                for k in range(3):
                    rgb[k::3] = rgba[k::4]
                made = mk["dds"](bytes(rgb), n)
            with open(os.path.join(outdir, "Textures/PAX/Whisperer", name + "_d.dds"), "wb") as f:
                f.write(made)
            with open(os.path.join(outdir, "Materials/PAX/Whisperer", name + ".bgsm"), "wb") as f:
                f.write(mk["material"](bytes(bgsm), {0: "PAX/Whisperer/%s_d.dds" % name, 3: ""}, strings_of))
            ok = 0
        finally:
            os._exit(ok)
    if any([os.waitpid(pid, 0)[1] for pid, _ in kids]):
        raise SystemExit("FAIL: a texture was not painted")
    print("wrote %d materials and textures: %s" % (len(kids), ", ".join(n for _, n in kids)))


def main():
    extracted, outdir = sys.argv[1:3]
    sys.argv = ["looks.py"]
    looks = runpy.run_path(os.path.join(HERE, "whisperer2/looks.py"))
    R, kit = looks["R"], looks["kit"]()
    bones = place["skeleton"](R["PA"] + "skeleton.nif")
    mods = os.path.join(extracted, "meshes/actors/powerarmor/characterassets/mods/pa_x1_%s.nif")
    for d in ("Meshes", "Materials", "Textures"):
        os.makedirs(os.path.join(outdir, d, "PAX/Whisperer"), exist_ok=True)
    for piece, name in PIECES.items():
        write(piece, mods % piece, os.path.join(outdir, "Meshes/PAX/Whisperer", name + ".nif"), [p for p in kit if p["on"][0] == piece], bones, R["OF"], looks["HOSE"])
    paint(outdir, R["TEX"], R["OF"], R["SRC"])


if __name__ == "__main__":
    main()
