#!/usr/bin/env python3
"""Write a Dark Whisperer piece: a vanilla X-01 model with the mockup's vines and moss added as skinned alpha cards. Standard library.

  python3 -I writewhisperer.py MESHES OUT.nif --piece body|larm|rarm|helmet|lleg|rleg [--seed N] [--no-plants]

MESHES is the build's extracted folder (build.sh / build/test/whisperer.sh). The vine and moss models come from
work/whisperer/vines/meshes (baunpack of landscape/plants and dlc04/landscape/plants).
mockup_vines.py lays every strand in world space (`layout`); this keeps the ones that belong to the piece and writes each
as a card of the piece's own model, as writebearowl.py does for fur: the vanilla blocks byte for byte, new shapes after them,
each shape wholly weighted to one bone, with the source plant's own shader, textures and alpha settings copied.
Strands that share a bone and a source plant are one shape.
Groups: body = front and back waistcloths (Pelvis) and the hood tails (Chest); larm / rarm = that shoulder's drapes
(upper arm bone); helmet = the hood (HEAD). The horns are not written yet.
The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import writeglow as glow
import makedark as dark
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
mv = runpy.run_path(os.path.join(HERE, "mockup_vines.py"))
plants = runpy.run_path(os.path.join(HERE, "plants.py"))
Nif, NODES, ints, block_of, sphere = (claw[n] for n in ("Nif", "NODES", "ints", "block_of", "sphere"))
shape_data, SKINNED_FLAG, ROOT_MATERIAL, NODE_HEAD = (
    claw["shape_data"], claw["SKINNED_FLAG"], claw["ROOT_MATERIAL"], claw["NODE_HEAD"])
shape_block, header_parts, place = leg["shape_block"], shield["header_parts"], leg["place"]
unit, sub, cross, dot = claw["unit"], claw["sub"], claw["cross"], claw["dot"]
loose_parts = mv["loose_parts"]
LIMIT = 60000
HOOD = os.path.join(HERE, "..", "work/whisperer/hood/meshes/armor/raider03/hoodgo.nif")    # the base game's green hood: its shader and texture

# piece: (model, groups it takes: label -> bone, radial centre (x, y) the cards face away from)
PIECES = {
    "body": ("actors/powerarmor/characterassets/mods/pa_x1_body.nif",
             {"front": ("Chest", (0.0, -2.0)), "back": ("Tank_Armor", (0.0, -2.0)), "tails": ("Chest", (0.0, -2.0))}),
    "larm": ("actors/powerarmor/characterassets/mods/pa_x1_larm.nif", {"L": ("LArm_UpperArm", (-22.5, -4.0))}),
    "rarm": ("actors/powerarmor/characterassets/mods/pa_x1_rarm.nif", {"R": ("RArm_UpperArm", (22.5, -4.0))}),
    "helmet": ("actors/powerarmor/characterassets/mods/pa_x1_helmet.nif", {"helmet": ("HEAD", (0.0, -2.0, 141.0))}),
    "lleg": ("actors/powerarmor/characterassets/mods/pa_x1_lleg.nif", {}),
    "rleg": ("actors/powerarmor/characterassets/mods/pa_x1_rleg.nif", {})}

REGISTRY = {}        # id(tris list) -> (tris, source path, shape name, source vertex ids)


def recording_strands(path, min_tris=9, min_height=100.0, max_aspect=0.5, min_aspect=0.16):
    """mockup_vines.strands, remembering which source vertices each strand's vertices are."""
    out = []
    for q in Nif(path).shapes():
        for part in loose_parts(q):
            ids = sorted({i for t in part for i in t})
            at = {v: n for n, v in enumerate(ids)}
            verts = [q["verts"][i] for i in ids]
            height = max(v[2] for v in verts) - min(v[2] for v in verts)
            width = max(v[0] for v in verts) - min(v[0] for v in verts)
            if len(part) >= min_tris and height >= min_height and min_aspect * height <= width <= max_aspect * height:
                tris = [tuple(at[i] for i in t) for t in part]
                REGISTRY[id(tris)] = (tris, path, q["name"], ids)
                out.append((verts, tris))
    return out


def half(raw, at):
    return struct.unpack_from("<e", raw, at)[0]


def card_frame(verts, tris, uvs, centre):
    """Per-vertex normal and tangent for a strand: face normals turned to face away from `centre`, tangents along the
    texture's u direction."""
    nrm = [(0.0, 0.0, 0.0)] * len(verts)
    tan = [(0.0, 0.0, 0.0)] * len(verts)
    whole = None
    if centre is None:             # a solid piece (a horn): keep its winding, turned all one way so it faces out of its middle
        mean = tuple(sum(v[k] for v in verts) / len(verts) for k in range(3))
        out_ = sum(dot(cross(sub(verts[b], verts[a]), sub(verts[c], verts[a])),
                       sub(tuple((verts[a][k] + verts[b][k] + verts[c][k]) / 3 for k in range(3)), mean)) for a, b, c in tris)
        whole = 1.0 if out_ >= 0 else -1.0
    for a, b, c in tris:
        e1, e2 = sub(verts[b], verts[a]), sub(verts[c], verts[a])
        n = cross(e1, e2)
        mid = tuple((verts[a][k] + verts[b][k] + verts[c][k]) / 3 for k in range(3))
        if whole is not None:
            n = tuple(whole * x for x in n)
        elif dot(n, (mid[0] - centre[0], mid[1] - centre[1], mid[2] - centre[2] if len(centre) > 2 else 0.0)) < 0:
            n = tuple(-x for x in n)
        du1, dv1 = uvs[b][0] - uvs[a][0], uvs[b][1] - uvs[a][1]
        du2, dv2 = uvs[c][0] - uvs[a][0], uvs[c][1] - uvs[a][1]
        det = du1 * dv2 - du2 * dv1
        t = tuple((e1[k] * dv2 - e2[k] * dv1) / det for k in range(3)) if abs(det) > 1e-9 else (0.0, 0.0, 0.0)
        for i in (a, b, c):
            nrm[i] = tuple(nrm[i][k] + n[k] for k in range(3))
            tan[i] = tuple(tan[i][k] + t[k] for k in range(3))
    out = []
    for n, t in zip(nrm, tan):
        n = unit(n) if dot(n, n) > 1e-12 else (0.0, 0.0, 1.0)
        t = tuple(t[k] - n[k] * dot(t, n) for k in range(3))
        t = unit(t) if dot(t, t) > 1e-12 else unit(cross(n, (0.0, 0.0, 1.0)) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0))
        out.append((n, t))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--piece", choices=sorted(PIECES), required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--no-plants", action="store_true", help="leave out the plants (models/plants.py)")
    ap.add_argument("--no-limbs", action="store_true", help="leave out the forearm and calf growth (models/mockup_limbs.py)")
    ap.add_argument("--no-curtain", action="store_true", help="leave out the collar curtain (models/mockup_curtain.py) and keep the older shoulder drapes")
    ap.add_argument("--tails", action="store_true", help="body only: the hood tails over the back (parked with the head)")
    ap.add_argument("--hood", action="store_true", help="helmet only: the green hood shell (set aside 2026-12-15: it did not read as cloth)")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets") + "/"
    model, groups = PIECES[args.piece]

    live = mv["layout"].__globals__           # run_path hands back a copy; the functions read this dict
    live["strands"] = recording_strands
    bones = place["skeleton"](pa + "skeleton.nif")
    live["PA"] = pa
    names_ = ("body", "helmet", "larm", "rarm", "lleg", "rleg")
    pieces = {n: place["posed"](pa + "mods/pa_x1_%s.nif" % n, bones) for n in names_}
    frame = place["posed"](pa + "frame.nif", bones)
    cli = mv["parser"]().parse_args(["--seed", str(args.seed), "--head-vines"] if args.piece == "helmet" or args.tails else ["--seed", str(args.seed)])
    # the head vines stay parked (2026-12-15): the helmet gets only its horns and ridge from plants.py, unless --hood
    drape = mv["layout"](cli, pieces, frame) if args.piece not in ("lleg", "rleg") and (args.piece != "helmet" or args.hood) else mv["Tagged"]()

    # strands of this piece: bone -> source (path, shape) -> [(verts, tris, ids, centre)]
    mine = {}
    for (_, (shape, tris)), label in zip(drape, drape.labels):
        if label not in groups or id(tris) not in REGISTRY:
            continue
        if label in ("L", "R") and not args.no_curtain:      # the curtain replaces the shoulder drapes under the pauldron rim
            continue
        bone, centre = groups[label]
        _, path, name, ids = REGISTRY[id(tris)]
        mine.setdefault((bone, path, name), []).append((shape["verts"], tris, ids, centre))

    # the collar curtain (2026-12-17): strands from the collar crest over the pauldrons and the back. The back sector rides the back
    # plate (Tank_Armor, on the body), the sides ride each pauldron (on the arm pieces)
    if not args.no_curtain and args.piece in ("body", "larm", "rarm"):
        cur = runpy.run_path(os.path.join(HERE, "mockup_curtain.py"))
        got, _, stats = cur["generate"](pieces, recording_strands)
        print("curtain: %d strands, %d parted around horns and plants" % (stats["kept"], stats["dropped"]))
        for _, (shape, tris), th in got:
            if abs(((th - 270.0 + 180.0) % 360.0) - 180.0) < 50.0:
                where, bone = "body", "Tank_Armor"
            elif 55.0 < th <= 100.0:                         # down the right front of the chest
                where, bone = "body", "Chest"
            elif 90.0 < th < 270.0:
                where, bone = "larm", "L_Pauldron"
            else:
                where, bone = "rarm", "R_Pauldron"
            if where != args.piece:
                continue
            _, path, name, ids = REGISTRY[id(tris)]
            mine.setdefault((bone, path, name), []).append((shape["verts"], tris, ids, (0.0, -6.5, 115.0)))

    # forearm and calf growth (2026-12-17): a short fringe, one thorned vine and small leaf tufts, all on the limb's own bone
    limb_keys = {"larm": "arm", "rarm": "rarm", "lleg": "leg", "rleg": "rleg"}
    if not args.no_limbs and args.piece in limb_keys:
        lm = runpy.run_path(os.path.join(HERE, "mockup_limbs.py"))
        spec = lm["LIMBS"][limb_keys[args.piece]]
        calf = lm["BONE_FOR"][args.piece]
        # above the knee (the calf bone sits at z 60) the armor is skinned to the thigh, so strands there ride the thigh bone
        thigh = calf.replace("Calf", "Thigh")
        zbone = lambda vs: thigh if "Calf" in calf and sum(v[2] for v in vs) / len(vs) > 62.0 else calf
        got = lm["decorate"](spec, pieces[args.piece], recording_strands, args.seed + {"larm": 0, "rarm": 7, "lleg": 3, "rleg": 11}[args.piece])
        limb = got["limb"]
        axis = lambda z: limb.centre(z)
        for _, (shape, tris) in got["fringe"]:
            _, path, name, ids = REGISTRY[id(tris)]
            cx, cy = axis(sum(v[2] for v in shape["verts"]) / len(shape["verts"]))
            mine.setdefault((zbone(shape["verts"]), path, name), []).append((shape["verts"], tris, ids, (cx, cy)))
        for _, (shape, tris) in got["tufts"]:
            _, path, name, ids = REGISTRY[id(tris)]
            mine.setdefault((zbone(shape["verts"]), path, name), []).append((shape["verts"], tris, ids, shape["face"]))
        for _, (shape, tris) in got["sprouts"]:
            _, path, name, ids = REGISTRY[id(tris)]
            mine.setdefault((zbone(shape["verts"]), path, name), []).append((shape["verts"], tris, ids, shape["face"]))
        # the vine borrows a vine strand's shader and a narrow band of its texture; its own uvs: u round the tube, v along it (reflected)
        _, vpath, vname, vids = REGISTRY[id(got["vine_src"][1])]
        vraw = shape_data(Nif(vpath), vname)["vertices"]
        us = [half(vraw[i], 8) for i in vids]
        vs = [half(vraw[i], 10) for i in vids]
        u0, du, v0, dv = min(us) + 0.35 * (max(us) - min(us)), 0.3 * (max(us) - min(us)), min(vs), max(vs) - min(vs)
        tri_wave = lambda t: abs(((t % 2.0) + 2.0) % 2.0 - 1.0)
        for _, (shape, tris) in got["vine"]:
            raws = [bytes(8) + struct.pack("<ee", u0 + du * q, v0 + dv * (0.1 + 0.8 * tri_wave(a / 14.0))) + bytes(12)
                    for q, a in shape["uvp"]]
            cx, cy = axis(sum(v[2] for v in shape["verts"]) / len(shape["verts"]))
            mine.setdefault((zbone(shape["verts"]), vpath, vname), []).append((shape["verts"], tris, raws, (cx, cy)))
        print("limb %s: %d vine runs, %d fringe strands, %d tuft leaves, %d sprout cards" % (args.piece, len(got["vine"]), len(got["fringe"]), len(got["tufts"]), len(got["sprouts"])))

    # the Brahmiluff horns on the pauldrons: each a solid skinned shape on its upper arm, from the horn model's own vertices
    horn_bone = {"larm": "L_Pauldron", "rarm": "R_Pauldron"}.get(args.piece)
    for (_, (shape, tris)), label in zip(drape, drape.labels):
        if label != "horns" or id(tris) not in live["HORN_SRC"] or horn_bone is None:
            continue
        if (sum(v[0] for v in shape["verts"]) > 0) != (args.piece == "rarm"):
            continue
        hpath, kind = live["HORN_SRC"][id(tris)]
        hq = next(iter(Nif(hpath).shapes()))
        parts = sorted(loose_parts(hq), key=len, reverse=True)
        ids = sorted({i for t in parts[int(kind[4:])] for i in t})
        mine.setdefault((horn_bone, hpath, hq["name"]), []).append((shape["verts"], tris, ids, None))

    # the plants (brain fungus, blight, glowing fungus): whole solid parts of their own models, each on the bone of its spec
    if not args.no_plants:
        for p in plants["layout"](pieces, plants["SPECS"]):
            if p["piece"] == args.piece:
                mine.setdefault((p["bone"], p["path"], p["shape"]), []).append((p["verts"], p["tris"], p["ids"], p.get("centre")))

    if args.piece == "helmet" and args.hood and os.path.exists(HOOD):
        # the green hood over the whole helmet: the helmet's own shell pushed out (mockup_vines.hood_shell), UVs wrapped round the head
        hnif = Nif(HOOD)
        hq = list(hnif.shapes())[0]
        hood_name = hq["name"]
        hraw = shape_data(hnif, hood_name)["vertices"]
        huv = [(half(r, 8), half(r, 10)) for r in hraw]
        # the vanilla hood's uv sheet is a folded unwrap, so stretching it over a head swirls: take one small flat patch of it
        # (the middle of its biggest triangle in uv) and lay that over the hood, a little spread along x and y
        cu = cv = None
        parts = list(loose_parts(hq))
        best = -1.0
        for part in parts:
            for t in part:
                (u0, v0), (u1, v1), (u2, v2) = (huv[i] for i in t)
                area = abs((u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0))
                if area > best:
                    best, cu, cv = area, (u0 + u1 + u2) / 3, (v0 + v1 + v2) / 3
        for _, (shape, htris) in mv["hood_shell"](pieces["helmet"], cli.hood_offset):
            raws = []
            for x, y, z in shape["verts"]:
                raws.append(bytes(8) + struct.pack("<ee", cu + 0.003 * x, cv + 0.003 * (y + 2.0)) + bytes(12))
            mine.setdefault(("HEAD", HOOD, hood_name), []).append((shape["verts"], htris, raws, (0.0, -2.0, 140.0)))

    if not mine:
        raise SystemExit("FAIL: no strands for " + args.piece)
    arm = Nif(os.path.join(meshes, model))
    blocks = [bytes(block_of(arm, i)) for i in range(len(arm.blocks))]
    names = [b[0] for b in arm.blocks]
    strings = list(arm.strings)
    for i, s in enumerate(strings):                 # the fixed dark paint: our own material names (models/makedark.py), so no paint changes them
        if s.lower() in dark.SWAP:
            strings[i] = dark.SWAP[s.lower()]
    painted = list(strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    added, expected = [], []

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    def add(label, bone, vertices, tris, source, shader_at, alpha_at):
        """Append one skinned shape on `bone`, with a copy of the source's shader."""
        node = next(i for i in range(len(arm.blocks)) if names[i] in NODES and arm.av_object(i)[0] == bone)
        shader = block_of(source, shader_at)
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and source.blocks[textures][0] != "BSShaderTextureSet") or \
                struct.unpack_from("<Ii", shader, 8) != (0, -1):
            raise SystemExit("unexpected shader layout")
        refs = []
        for at in (4, ROOT_MATERIAL):
            old = struct.unpack_from("<i", shader, at)[0]
            text = source.string(old) if old >= 0 else None
            if at == 4 and text is not None:
                text = glow.swap(text)      # the glowing plants get our brighter copy of their material
            struct.pack_into("<i", shader, at, -1 if text is None else string(text))
            refs.append(text)
        expected.append(tuple(refs))
        struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
        first = len(blocks)
        struct.pack_into("<i", shader, 40, first + 4 if textures >= 0 else -1)
        centre = sphere([v[0] for v in vertices])
        alpha_block = first + (5 if textures >= 0 else 4) if alpha_at >= 0 else -1
        new = [("BSTriShape", shape_block(string("PAXWhisperer%d:0" % len(added)), shape_flags, vertices, tris,
                                          first + 1, first + 3, alpha_block)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSLightingShaderProperty", bytes(shader))]
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(source, textures))))
        if alpha_at >= 0:
            alpha = block_of(source, alpha_at)
            name, extra, controller = struct.unpack_from("<iIi", alpha)
            if source.blocks[alpha_at][0] != "NiAlphaProperty" or (extra, controller) != (0, -1):
                raise SystemExit("unexpected alpha settings")
            struct.pack_into("<i", alpha, 0, -1 if name < 0 else string(source.string(name)))
            new.append(("NiAlphaProperty", bytes(alpha)))
        for kind, body in new:
            names.append(kind)
            blocks.append(body)
        added.append((first, bone, len(vertices), len(tris)))
        print("%s on %s: %d vertices, %d triangles" % (label, bone, len(vertices), len(tris)))

    sources = {}
    for (bone, path, name), cards in sorted(mine.items()):
        if path not in sources:
            nif = Nif(path)
            data = shape_data(nif, name)
            alpha_at = next((i for i, b in enumerate(nif.blocks) if b[0] == "NiAlphaProperty"), -1)
            sources[path] = (nif, data, alpha_at)
        nif, data, alpha_at = sources[path]
        vertices, tris, batches = [], [], []
        for verts, ctris, ids, centre in cards:
            if len(vertices) + len(verts) > LIMIT:
                batches.append((vertices, tris))
                vertices, tris = [], []
            raws = ids if ids and isinstance(ids[0], bytes) else [data["vertices"][i] for i in ids]
            uvs = [(half(r, 8), half(r, 10)) for r in raws]
            frames = card_frame(verts, ctris, uvs, centre)
            base = len(vertices)
            for v, raw, (n, t) in zip(verts, raws, frames):
                p = place["to_bone"](bones[bone], v)
                d = lambda w, v=v, p=p: unit(sub(place["to_bone"](bones[bone], tuple(v[k] + w[k] for k in range(3))), p))
                nb, tb = d(n), d(t)
                vertices.append((p, raw[8:12], nb, tb, unit(cross(nb, tb))))
            tris += [tuple(base + i for i in t) for t in ctris]
        batches.append((vertices, tris))
        for k, (vs, ts) in enumerate(batches):
            add("%s %s%d" % (os.path.basename(path)[:-4], bone, k), bone, vs, ts, nif, data["shader"], alpha_at)

    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + tuple(a[0] for a in added)
    blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

    (before, after), _ = header_parts(arm.d)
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
    end = arm.blocks[-1][1] + arm.blocks[-1][2]
    out += arm.d[end:]
    with open(args.out, "xb") as f:
        f.write(out)

    # Read it back: the vanilla blocks untouched, every reference inside its table, every shape on its bone.
    check = Nif(args.out)
    for i in range(1, kept):
        if bytes(block_of(check, i)) != bytes(block_of(arm, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    if check.strings[:len(arm.strings)] != painted[:len(arm.strings)]:
        raise SystemExit("FAIL: vanilla strings moved")
    found = []
    for i, (kind, offset, _) in enumerate(check.blocks):
        if kind == "BSLightingShaderProperty" and i >= kept:
            refs = [struct.unpack_from("<i", check.d, offset + at_)[0] for at_ in (4, ROOT_MATERIAL)]
            if any(not -1 <= r < len(check.strings) for r in refs):
                raise SystemExit("FAIL: shader %d has a string reference outside the table" % i)
            found.append(tuple(check.strings[r] if r >= 0 else None for r in refs))
    if found != expected:
        raise SystemExit("FAIL: shader names read back wrong: %s" % found)
    originals = place["posed"](os.path.join(meshes, model), bones)
    shapes = place["posed"](args.out, bones)
    if len(shapes) != len(originals) + len(added):
        raise SystemExit("FAIL: expected %d shapes" % (len(originals) + len(added)))
    for shape, (_, bone, nv, nt) in zip(shapes[len(originals):], added):
        if shape["bones"] != [bone] or len(shape["tris"]) != nt or len(shape["verts"]) != nv:
            raise SystemExit("FAIL: an added shape does not read back")
    print("added %d shapes, %d triangles (vanilla %d); wrote %s, %d bytes; reads back" % (
        len(added), sum(a[3] for a in added), sum(len(q["tris"]) for q in originals), args.out, len(out)))


if __name__ == "__main__":
    main()
