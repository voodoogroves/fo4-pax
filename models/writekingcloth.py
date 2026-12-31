#!/usr/bin/env python3
"""Write the King in Yellow's cloth test: the plain T-60 torso with the tabard of mockup_kingcloth.py added as skinned cloth. Standard library.

  python3 -I writekingcloth.py OUTDIR [--look torn] [--back spine|hatch]

OUTDIR gets Meshes/PAX/King/ClothTorso.nif (and ClothTorso_1st.nif, the plain torso, so that no cloth hangs in first person: untested), and the cloth's
material and yellow texture. The vanilla blocks stay byte for byte, but for the root's child list. Each panel is one shape on several bones (`share` in the mockup):
its points are stored in the chest bone's frame, near zero, where half floats are fine enough. SPINE1 and SPINE2 are added as nodes: the vanilla torso has neither.
The material is the game's own static tent cloth, not the plain one, which has two more flags on (probably the wind).
The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
mock = runpy.run_path(os.path.join(HERE, "mockup_kingcloth.py"))
ww = runpy.run_path(os.path.join(HERE, "writewhisperer2.py"))
Nif, block_of, shape_block, sphere, ints, save, NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL, VERTEX_COLOURS, cutout, strings_of = (ww[k] for k in (
    "Nif", "block_of", "shape_block", "sphere", "ints", "save", "NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL", "VERTEX_COLOURS", "cutout", "strings_of"))
material = ww["mk"]["material"]
unit, sub, cross, dot = (ww[k] for k in ("unit", "sub", "cross", "dot"))
place, scene, PA = mock["place"], mock["scene"], mock["PA"]
HOME, NEW = "Chest", ("SPINE1", "SPINE2")                 # the frame the points are stored in; the bones the torso lacks
RES = 1024


def frame(chain):
    """A bone's place in the suit: (its three axes, its origin)."""
    o = place["to_model"](chain, (0, 0, 0))
    axes = [sub(place["to_model"](chain, tuple(float(k == j) for k in range(3))), o) for j in range(3)]
    if any(abs(math.sqrt(dot(a, a)) - 1) > 1e-3 for a in axes):
        raise SystemExit("FAIL: a scaled bone")
    return axes, o


def into(f, p, way=False):
    """A suit point (or a direction) in a bone's frame."""
    q = p if way else sub(p, f[1])
    return tuple(dot(a, q) for a in f[0])


def node(name, f):
    """A bone as a NiNode at the root, posed as the skeleton has it: name, extra data, controller, flags, place, turn, scale, collision, children."""
    axes, o = f
    return struct.pack("<iIiI", name, 0, -1, 0xE) + struct.pack("<3f", *o) + struct.pack("<9f", *(axes[c][r] for r in range(3) for c in range(3))) + struct.pack("<f", 1) + struct.pack("<iI", -1, 0)


def points(part, home):
    """The cloth's points as shape_block takes them (position, texture place, normal, tangent, bitangent), and its triangles, all facing away from the wearer."""
    V, UV, side = part["verts"], part["uv"], 1 if part["name"] == "front" else -1
    total, tangent, tris = [[0.0] * 3 for _ in V], [[0.0] * 3 for _ in V], []
    lean = 0
    for a, b, c in part["tris"]:
        n = cross(sub(V[b], V[a]), sub(V[c], V[a]))
        lean += n[1] * side
    for a, b, c in part["tris"]:
        if lean < 0:                                       # the whole panel is turned at once: every triangle of a flat cloth is wound the same way
            b, c = c, b
        e, g = sub(V[b], V[a]), sub(V[c], V[a])
        n = cross(e, g)
        if dot(n, n) < 1e-12:
            continue
        u1, v1, u2, v2 = UV[b][0] - UV[a][0], UV[b][1] - UV[a][1], UV[c][0] - UV[a][0], UV[c][1] - UV[a][1]
        det = u1 * v2 - u2 * v1
        for i in (a, b, c):
            for k in range(3):
                total[i][k] += n[k]
                tangent[i][k] += (e[k] * v2 - g[k] * v1) / det if abs(det) > 1e-9 else 0
        tris.append((a, b, c))
    out = []
    for p, uv, n, t in zip(V, UV, total, tangent):
        n = unit(n)
        t = sub(t, tuple(x * dot(t, n) for x in n))
        t = unit(t) if dot(t, t) > 1e-9 else unit(cross(n, (0, 0, 1)))
        nb, tb = into(home, n, True), into(home, t, True)
        out.append((into(home, p), struct.pack("<2e", *uv), nb, tb, unit(cross(nb, tb))))
    return out, tris


def weigh(block, weights):
    """shape_block ties every point to bone 0; put the real bones and shares in (four halves and four numbers at the end of each 32-byte point)."""
    out, first = bytearray(block), NODE_HEAD + 46
    for i, ws in enumerate(weights):
        ws = (ws + [(0, 0.0)] * 4)[:4]
        struct.pack_into("<4e4B", out, first + 32 * i + 20, *(w for _, w in ws), *(b for b, _ in ws))
    return bytes(out)


def write(look, out):
    model = PA + "mods/pa_t60_body.nif"
    base, bones = Nif(model), place["skeleton"](PA + "skeleton.nif")
    blocks, names = [bytes(block_of(base, i)) for i in range(len(base.blocks))], [b[0] for b in base.blocks]
    game, strings, kept = list(blocks), list(base.strings), len(blocks)
    vanilla = place["posed"](model, bones)
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    frames = {b: frame(bones[b]) for b in ("Chest", "Tank_Armor") + NEW}
    home = frames[HOME]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    at = {base.av_object(i)[0]: i for i in range(kept) if names[i] in NODES}
    added = []
    for b in NEW:
        if b in at:
            raise SystemExit("FAIL: the torso has %s already" % b)
        at[b] = len(blocks)
        added.append(len(blocks))
        names.append("NiNode")
        blocks.append(node(string(b), frames[b]))
    cloth = mock["tabard"](look)
    for part in cloth:
        verts, tris = points(part, home)
        shares = [mock["share"](part["name"], v) for v in part["verts"]]
        used = sorted({b for s in shares for b, _ in s})
        path, shape_at, _ = scene["OF"][part["tex"]]
        src = Nif(path)
        shader_at = struct.unpack_from("<i", src.d, src.av_object(shape_at)[2] + 20)[0]
        shader = bytearray(block_of(src, shader_at))
        if src.blocks[shader_at][0] != "BSLightingShaderProperty" or struct.unpack_from("<I", shader, 8)[0]:
            raise SystemExit("FAIL: %s has another kind of shader" % path)
        first, textures = len(blocks), struct.unpack_from("<i", shader, 40)[0]
        root = struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
        struct.pack_into("<i", shader, 4, string("Materials\\PAX\\King\\Cloth.bgsm"))
        struct.pack_into("<i", shader, 12, -1)
        struct.pack_into("<i", shader, 40, first + 4)
        struct.pack_into("<i", shader, ROOT_MATERIAL, -1 if root < 0 else string(src.string(root)))
        f1, f2 = struct.unpack_from("<2I", shader, 16)
        struct.pack_into("<2I", shader, 16, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
        alpha = block_of(src, struct.unpack_from("<i", src.d, src.av_object(shape_at)[2] + 24)[0])
        shape = shape_block(string("PAXKingCloth:" + part["name"]), flags, verts, tris, first + 1, first + 3, first + 5)
        shape = weigh(shape, [[(used.index(b), w) for b, w in s] for s in shares])
        data = struct.pack("<I", len(used))
        for b in used:                                     # from the chest's frame to this bone's
            axes, _ = frames[b]
            turn = [dot(axes[r], home[0][c]) for r in range(3) for c in range(3)]
            near = [into(frames[b], part["verts"][i]) for i, s in enumerate(shares) if b in dict(s)]
            data += struct.pack("<4f", *sphere(near)) + struct.pack("<9f", *turn) + struct.pack("<3f", *into(frames[b], home[1])) + struct.pack("<f", 1)
        for kind, block in (("BSTriShape", shape), ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", len(used)) + ints(*(at[b] for b in used)) + struct.pack("<I", 0)),
                            ("BSSkin::BoneData", data), ("BSLightingShaderProperty", bytes(shader)), ("BSShaderTextureSet", bytes(block_of(src, textures))),
                            ("NiAlphaProperty", struct.pack("<i", -1) + bytes(alpha)[4:])):
            names.append(kind)
            blocks.append(block)
        added.append(first)
        print("   %-6s %5d points %5d triangles on %s" % (part["name"], len(verts), len(tris), ", ".join(used)))
    root = blocks[0]
    spot = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, spot)[0]
    if len(root) != spot + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:spot] + struct.pack("<I", count + len(added)) + root[spot + 4:] + ints(*added)
    if os.path.exists(out):
        os.remove(out)
    save(base, blocks, names, strings, out)
    check(out, game, vanilla, cloth, bones, model)


def check(out, game, vanilla, cloth, bones, model):
    """Read the file back: the game's blocks untouched, every string in the table, bone lists that agree, the cloth where the mockup has it, facing out."""
    nif, back = Nif(out), place["posed"](out, bones)
    if any(bytes(block_of(nif, i)) != game[i] for i in range(1, len(game))):
        raise SystemExit("FAIL: a vanilla block changed")
    for i, (kind, at, _) in enumerate(nif.blocks):
        spots = {"BSLightingShaderProperty": (0, 4, ROOT_MATERIAL), "NiNode": (0,), "BSTriShape": (0,), "NiAlphaProperty": (0,)}.get(kind, ())
        for s in spots:
            if s == 0 and kind == "BSLightingShaderProperty":
                continue
            if not -1 <= struct.unpack_from("<i", nif.d, at + s)[0] < len(nif.strings):
                raise SystemExit("FAIL: block %d (%s) names a string that is not there" % (i, kind))
        if kind == "BSSkin::Instance":
            data, n = struct.unpack_from("<iI", nif.d, at + 4)
            if struct.unpack_from("<I", nif.d, nif.blocks[data][1])[0] != n:
                raise SystemExit("FAIL: a skin's bone lists differ")
    for want, got in zip(cloth, back[len(vanilla):], strict=True):
        off = max(math.dist(a, b) for a, b in zip(want["verts"], got["verts"], strict=True))
        if off > .05:
            raise SystemExit("FAIL: the %s cloth is %.2f off the mockup" % (want["name"], off))
        if any(abs(sum(w for _, w in ws) - 1) > .01 for ws in got["weights"]):
            raise SystemExit("FAIL: weights do not add up to 1")
        side, V = 1 if want["name"] == "front" else -1, got["verts"]
        n = [cross(sub(V[b], V[a]), sub(V[c], V[a]))[1] * side > 0 for a, b, c in got["tris"]]
        print("   %-6s reads back within %.3f units; %d%% of it faces away from the wearer" % (want["name"], off, 100 * sum(n) / len(n)))
    print("wrote %s, %d bytes" % (out, os.path.getsize(out)))


def paint(outdir):
    """The tent cloth's texture times the mockup's yellow, holes kept, and its static material."""
    src = mock["SRC"]
    name = "setdressing/habitat/habitatcloth%02d"
    kinds = {mock["LOOKS"][look][s]["cloth"] for look in [paint.look] for s in ("front", "back")}
    number = {5: 4, 6: 3, 7: 3}
    if len({number[k] for k in kinds}) != 1:
        raise SystemExit("FAIL: the two panels use different textures")
    stem = name % number[kinds.pop()]
    scene["TEX"].clear()
    n, _, px = scene["TEX"][scene["texture"](stem + "_d.dds", RES)]
    rgba = bytearray(px)
    for k, c in enumerate(mock["YELLOW"]):
        rgba[k::4] = px[k::4].translate(bytes(min(255, round(v * c / 255)) for v in range(256)))
    static = "materials/%sstatic.bgsm" % stem
    scene["fetch"]("mat", [static])
    bgsm = open(os.path.join(src, static), "rb").read()
    if bgsm[ww["CUTOUT"]] != 1 or bgsm[ww["TWOSIDED"]] != 1:
        raise SystemExit("FAIL: the cloth's material has no holes, or is seen from one side only")
    for d, f, data in (("Textures", "Cloth_d.dds", cutout(bytes(rgba), n)), ("Materials", "Cloth.bgsm", material(bgsm, {0: "PAX/King/Cloth_d.dds"}, strings_of))):
        os.makedirs(os.path.join(outdir, d, "PAX", "King"), exist_ok=True)
        with open(os.path.join(outdir, d, "PAX", "King", f), "wb") as fh:
            fh.write(data)
    print("wrote the cloth's material and texture (%d x %d) from %s" % (n, n, stem))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outdir")
    ap.add_argument("--look", default="torn", choices=mock["LOOKS"])
    ap.add_argument("--back", default="spine", choices=("spine", "hatch"), help="what the lower back panel is tied to (mockup_kingcloth.py, share)")
    args = ap.parse_args()
    mock["BACK"][0], mock["LOW"][0] = args.back, "spine"      # the tabard looks hang from the spine; the thighs are for the robe, which this does not write yet
    folder = os.path.join(args.outdir, "Meshes", "PAX", "King")
    os.makedirs(folder, exist_ok=True)
    write(args.look, os.path.join(folder, "ClothTorso.nif"))
    shutil.copyfile(PA + "mods/pa_t60_body.nif", os.path.join(folder, "ClothTorso_1st.nif"))
    paint.look = args.look
    paint(args.outdir)


if __name__ == "__main__":
    sys.exit(main())
