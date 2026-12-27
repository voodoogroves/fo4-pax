#!/usr/bin/env python3
"""Write Kaiju's six pieces, the helmet once per eye colour: the T-45 models with every part of the mockup (mockup_kaiju.py) added as skinned shapes. Standard library.

  python3 -I writekaiju.py MODS OUTDIR [knob=value ...]      # knobs go to the mockup, e.g. tires=0

MODS holds the vanilla pa_t45_*.nif. The mockup runs once without drawing; each part goes on the bone its `on(...)` names. Game parts keep their own shader
and texture (writejuggernaut.py `carry`); the rebar, chain, thigh plates, claws and jars are made here and wear a plain rust or venom texture. Whatever
makekaiju.py painted is renamed to our material (`swap`). The vanilla blocks stay byte for byte. Derived from game files: keep the output out of every repo.
"""
import math
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
jug = runpy.run_path(os.path.join(HERE, "writejuggernaut.py"))
PAINTED = runpy.run_path(os.path.join(HERE, "makekaiju.py"))["PAINTED"]
(Nif, block_of, shape_block, sphere, ints, unit, cross, place, save, take, dot, size, in_bone, square, carry, fitted, NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL,
 VERTEX_COLOURS) = (jug[k] for k in (
     "Nif", "block_of", "shape_block", "sphere", "ints", "unit", "cross", "place", "save", "take", "dot", "size", "in_bone", "square", "carry", "fitted", "NODES",
     "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL", "VERTEX_COLOURS"))
plain_data = jug["shape_data"]
PIECES = {"body": "Torso", "larm": "LeftArm", "rarm": "RightArm", "lleg": "LeftLeg", "rleg": "RightLeg", "helmet": "Helmet"}
GLOW = runpy.run_path(os.path.join(HERE, "writehat.py"))["glow_shader"]      # the lit bulb proved in the game on the training hat
EYES = {"": ((.25, 1.0, .08), (.7, 1.0, .4)), "Yellow": ((1.0, .9, .04), (1.0, 1.0, .5))}      # helmet variant: the lens, the slit in it
RUST, VENOM = "materials\\PAX\\KaijuRust.bgsm", "materials\\PAX\\KaijuVenom.bgsm"
GUNMETAL = "materials\\weapons\\handmade\\piperifle\\piperifle.bgsm"      # the receiver names no material; this one holds its palette
TILE = 1 / 28                                              # how much of the rust sheet a made-up face shows per unit


def shape_data(nif, name):
    """writeclaw.py's, with full-size points packed into the half-size layout the rest reads."""
    d = plain_data(nif, name)
    if (d["desc"] >> 44) & 0x400:
        d = dict(d, desc=d["desc"] & ~(0x400 << 44), vertices=[struct.pack("<4e", *struct.unpack_from("<4f", v)) + v[16:] for v in d["vertices"]])
    return d


carry.__globals__["shape_data"] = shape_data


def swap(strings):
    new = {"materials/%s.bgsm" % k: v for k, v in PAINTED.items()}
    return ["materials\\PAX\\%s.bgsm" % new[k] if (k := s.lower().replace("\\", "/")) in new else s for s in strings]


def home(shape, tris):
    """The piece and bone of a placed part; the side is where its middle is."""
    where = shape["on"]
    if where in ("Chest", "Tank_Armor", "Pelvis", "Pelvis_Armor"):
        return "body", where
    if where == "HEAD":
        return "helmet", where
    x = sum(shape["verts"][i][0] for t in tris for i in t)
    side, word = ("l", "L") if x < 0 else ("r", "R")
    return side + ("leg" if "Leg" in where else "arm"), word + ("_" if where == "Pauldron" else "") + where


def loose(verts, tris):
    """Triangles in connected groups; points at the same spot count as one."""
    spot, parent = {}, {}
    weld = {i: spot.setdefault(tuple(round(c, 3) for c in verts[i]), i) for t in tris for i in t}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in tris:
        for i in t[1:]:
            parent[find(weld[i])] = find(weld[t[0]])
    groups = {}
    for t in tris:
        groups.setdefault(find(weld[t[0]]), []).append(t)
    return list(groups.values())


def carried(shape, tris, chain):
    """`carry` for the whole part, or for each loose piece of it where the mockup did not move them all alike (parts on several robot bones)."""
    data = shape_data(*shape["of"])
    ids = shape["ids"]
    used = sorted({i for t in tris for i in t})
    raw = [struct.unpack_from("<3e", data["vertices"][ids[i]]) for i in used]
    if fitted(raw, [shape["verts"][i] for i in used])[1] <= 0.1:
        v, t, _ = carry(shape, tris, chain)
        return v, t, 0
    out, faces, bent = [], [], 0
    for group in loose(shape["verts"], tris):
        try:
            v, t, b = carry(shape, group, chain)
        except ZeroDivisionError:                          # a sliver with no area to measure by
            continue
        bent += b
        faces += [tuple(len(out) + i for i in f) for f in t]
        out += v
    return out, faces, bent


def made(shape, tris, chain, sheet):
    """A part the mockup made up: flat faces, the rust laid on from the side each faces. sheet: an open plate, seen from both sides."""
    out, faces = [], []
    for group in loose(shape["verts"], tris):
        corner = shape["verts"][group[0][0]]
        volume = sum(dot(a, cross(b, c)) for t in group for a, b, c in ([take(shape["verts"][i], corner) for i in t],))
        smooth = {}                                        # round bars shade round: a point's normal is the mean of its faces', unless the edge is sharp
        spot = lambda i: tuple(round(c, 3) for c in shape["verts"][i])
        if not sheet:
            for t in group:
                a, b, c = (shape["verts"][i] for i in t)
                f = cross(take(b, a), take(c, a))
                for i in t:
                    smooth[spot(i)] = tuple(x + y for x, y in zip(smooth.get(spot(i), (0, 0, 0)), f))
        for turn in ((1, -1) if sheet else (1 if volume >= 0 else -1,)):
            for t in group:
                v = [shape["verts"][i] for i in (t if turn > 0 else t[::-1])]
                f = cross(take(v[1], v[0]), take(v[2], v[0]))
                if size(f) < 1e-7:
                    continue
                n = unit(f)
                a = square((0.0, 0.0, 1.0), n)
                b = cross(n, a)
                start = len(out)
                for p, i in zip(v, t if turn > 0 else t[::-1]):
                    m = unit(tuple(turn * x for x in smooth[spot(i)])) if not sheet and size(smooth[spot(i)]) > 1e-7 else n
                    q = in_bone(chain, p, m if dot(m, n) > .5 else n, a, b)
                    out.append((q[0], struct.pack("<2e", dot(p, b) * TILE, dot(p, a) * TILE)) + q[1:])
                faces.append((start, start + 1, start + 2))
    return out, faces


def write(piece, model, out, parts, bones, template, eyes=EYES[""]):
    base = Nif(model)
    blocks, names = [bytes(block_of(base, i)) for i in range(len(base.blocks))], [b[0] for b in base.blocks]
    strings, kept, vanilla = list(base.strings), len(base.blocks), place["posed"](model, bones)
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    groups = {}                                            # one new shape per material and bone
    for (colour, shape, tris), bone in parts:
        if "of" in shape:
            src, name = shape["of"]
            v, t, _ = carried(shape, tris, bones[bone])
            shader = shape_data(src, name)["shader"]
            key = struct.unpack_from("<i", block_of(src, shader), 4)[0]
            look = src.string(key) if key >= 0 else ""
            if not look:
                look = GUNMETAL if name.startswith("PipeRifle") else ""
            mark = look.lower() or name
        else:
            src, shader = template
            look = mark = VENOM if colour == 9 else RUST
            if colour in (12, 13):
                look, mark = "", "eye %d" % (colour - 12)
            v, t = made(shape, tris, bones[bone], colour in (8, 12, 13))
        g = groups.setdefault((mark, bone), [src, shader, look, [], []])
        start = len(g[3])
        g[3] += v
        g[4] += [tuple(start + i for i in tri) for tri in t]
    added = []
    for number, ((mark, bone), (src, shader_at, look, verts, tris)) in enumerate(groups.items()):
        node = next(i for i in range(kept) if names[i] in NODES and base.av_object(i)[0] == bone)
        first = len(blocks)
        body = [("BSTriShape", shape_block(string("PAXKaiju:%d" % number), flags, verts, tris, first + 1, first + 3, -1)),
                ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                ("BSSkin::BoneData", struct.pack("<I17f", 1, *sphere([v[0] for v in verts]), 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1))]
        if mark.startswith("eye "):
            GLOW.__globals__["GLOW"] = eyes[int(mark[-1])]
            for kind, block in body + [("BSEffectShaderProperty", GLOW(string("")))]:
                names.append(kind)
                blocks.append(block)
            added.append(first)
            print("   %-30s on %-14s %5d vertices %5d triangles" % (mark, bone, len(verts), len(tris)))
            continue
        shader = bytearray(block_of(src, shader_at))
        if src.blocks[shader_at][0] != "BSLightingShaderProperty" or struct.unpack_from("<I", shader, 8)[0] != 0 or len(verts) > 65535 or len(tris) > 65535:
            raise SystemExit("FAIL: %s is not a plain textured shape, or too big (%d vertices)" % (mark, len(verts)))
        textures = struct.unpack_from("<i", shader, 40)[0]
        if src.blocks[textures][0] != "BSShaderTextureSet":
            raise SystemExit("FAIL: %s has an unexpected shader layout" % mark)
        struct.pack_into("<i", shader, 12, -1)
        struct.pack_into("<i", shader, 40, first + 4)
        root = struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
        struct.pack_into("<i", shader, 4, string(look) if look else -1)
        struct.pack_into("<i", shader, ROOT_MATERIAL, -1 if root < 0 else string(src.string(root)))
        f1, f2 = struct.unpack_from("<2I", shader, 16)
        struct.pack_into("<2I", shader, 16, f1 | SKINNED_FLAG, f2 & ~VERTEX_COLOURS)
        for kind, block in body + [("BSLightingShaderProperty", bytes(shader)), ("BSShaderTextureSet", bytes(block_of(src, textures)))]:
            names.append(kind)
            blocks.append(block)
        added.append(first)
        print("   %-30s on %-14s %5d vertices %5d triangles" % (os.path.basename(mark.replace("\\", "/")), bone, len(verts), len(tris)))
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:at] + struct.pack("<I", count + len(added)) + root[at + 4:] + ints(*added)
    save(base, blocks, names, swap(strings), out)
    check = Nif(out)
    if any(bytes(block_of(check, i)) != bytes(block_of(base, i)) for i in range(1, kept)):
        raise SystemExit("FAIL: a vanilla block changed")
    back = place["posed"](out, bones)
    if [q["bones"] for q in back[len(vanilla):]] != [[b] for _, b in groups]:
        raise SystemExit("FAIL: the added shapes do not read back")
    # every part has to stand where the mockup put it
    box = lambda pts: [f(p[k] for p in pts) for k in range(3) for f in (min, max)]
    want, got = box([s["verts"][i] for (_, s, tr), _ in parts for t in tr for i in t]), box([p for q in back[len(vanilla):] for p in q["verts"]])
    if max(abs(a - b) for a, b in zip(want, got)) > 0.1:
        raise SystemExit("FAIL: %s: the added parts stand at %s, the mockup's at %s" % (piece, got, want))
    print("%s: wrote %s, %d bytes; reads back in place" % (piece, out, os.path.getsize(out)))


def main():
    mods, outdir = sys.argv[1:3]
    knobs = sys.argv[3:]
    sys.argv = ["mockup_kaiju.py", "dry", "dry=1"] + knobs
    m = runpy.run_path(os.path.join(HERE, "mockup_kaiju.py"))
    bones, parts = m["bones"], {p: [] for p in PIECES}
    plate = next(s for _, (s, _) in m["kit"] if "of" in s and "Wasteland" in s["of"][1])["of"]      # its shader dresses the made-up parts
    for colour, (shape, tris) in m["kit"]:
        if shape["on"]:
            piece, bone = home(shape, tris)
            parts[piece].append(((colour, shape, tris), bone))
    for piece, name in PIECES.items():
        for variant, eyes in EYES.items() if piece == "helmet" else [("", EYES[""])]:
            write(piece, os.path.join(mods, "pa_t45_%s.nif" % piece), os.path.join(outdir, "Kaiju%s%s.nif" % (name, variant)), parts[piece], bones,
                  (plate[0], shape_data(*plate)["shader"]), eyes)
        if piece in ("larm", "rarm"):                      # first person: the plain T-45's arm in his paint
            nif = Nif(os.path.join(mods, "pa_t45_%s_1st.nif" % piece))
            save(nif, [bytes(block_of(nif, i)) for i in range(len(nif.blocks))], [b[0] for b in nif.blocks], swap(list(nif.strings)),
                 os.path.join(outdir, "Kaiju%s_1st.nif" % name))


if __name__ == "__main__":
    main()
