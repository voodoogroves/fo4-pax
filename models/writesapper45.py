#!/usr/bin/env python3
"""Write Sapper's six pieces: the T-45 models with every part of the approved look (mockup_sapper45.py) added as skinned shapes. Standard library.

  python3 -I writesapper45.py MODS OUTDIR [knob=value ...]      # knobs go to the mockup, e.g. thick=.9

MODS holds the vanilla pa_t45_*.nif. The mockup runs once without drawing and names each part's bone (`on`); writekaiju.py's `write` does the mesh work.
Game parts (collar, charge, spool, sight) keep their own material. The pads and straps are bent or made here, so their normals are worked out here (`soft`); they
and the T-45 wear our own materials (makesapper45.py). The vanilla blocks stay byte for byte. Derived from game files: keep the output out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KAIJU = runpy.run_path(os.path.join(HERE, "writekaiju.py"))
OURS = runpy.run_path(os.path.join(HERE, "makesapper45.py"))["T45"]
write, Nif, save, block_of, in_bone, square, cross, dot, take, unit, size, PIECES = (KAIJU[k] for k in (
    "write", "Nif", "save", "block_of", "in_bone", "square", "cross", "dot", "take", "unit", "size", "PIECES"))
PAD, STRAP, LAMP = 4, 9, 12                                # what writekaiju.py calls rust, venom and an eye
RED = (1.0, .10, .03)
EDGE = .35                                                 # faces that turn away more than this (cosine) keep a sharp edge


def swap(strings):
    new = {"materials/actors/powerarmor/%s.bgsm" % k.lower(): v for k, v in OURS.items()}
    return [new.get(s.lower().replace("\\", "/"), s) for s in strings]


def soft(shape, tris, chain, _sheet):
    """A pad or strap in its bone's frame. The faces already wind outward; a point's normal is the mean of its faces', but not over a sharp edge."""
    uv = shape.get("uv") or [(0.0, 0.0)] * len(shape["verts"])      # the lamp may come without
    spot = lambda i: tuple(round(c, 3) for c in shape["verts"][i])
    faces, round_it = [], {}
    for t in tris:
        a, b, c = (shape["verts"][i] for i in t)
        f = cross(take(b, a), take(c, a))
        if size(f) < 1e-7:
            continue
        # which way the texture runs over this face
        (u0, v0), (u1, v1), (u2, v2) = (uv[i] for i in t)
        det = (u1 - u0) * (v2 - v0) - (u2 - u0) * (v1 - v0)
        k = 1 if det >= 0 else -1
        along = [tuple(k * (p * y - q * x) for x, y in zip(take(b, a), take(c, a))) for p, q in ((u1 - u0, u2 - u0), (v1 - v0, v2 - v0))]
        faces.append((t, f, along[0], tuple(-x for x in along[1])))      # up the texture, across the texture
        for i in t:
            round_it.setdefault(spot(i), []).append(faces[-1])
    out, known, made = [], {}, []
    for t, f, _, _ in faces:
        corner = []
        for i in t:
            near = [g for g in round_it[spot(i)] if dot(unit(g[1]), unit(f)) > EDGE]
            total = [tuple(sum(g[w][k] for g in near) for k in range(3)) for w in (1, 2, 3)]
            n = unit(total[0])
            up = square(total[1], n)
            across = square(total[2], n)
            key = (i,) + tuple(round(x, 2) for x in n)
            if key not in known:
                known[key] = len(out)
                q = in_bone(chain, shape["verts"][i], n, up, across)
                out.append((q[0], struct.pack("<2e", *uv[i])) + q[1:])
            corner.append(known[key])
        made.append(tuple(corner))
    return out, made


def main():
    mods, outdir = sys.argv[1:3]
    sys.argv = ["mockup_sapper45.py", "dry", "dry=1"] + sys.argv[3:]
    m = runpy.run_path(os.path.join(HERE, "mockup_sapper45.py"))
    write.__globals__.update(made=soft, swap=swap, SET="PAXSapper", EYES=(RED,), RUST="materials\\PAX\\SapperPad.bgsm", VENOM="materials\\PAX\\SapperStrap.bgsm")
    parts = {p: [] for p in PIECES}
    for colour, (shape, tris) in m["kit"]:
        bone = shape["on"]
        piece = "body" if bone in ("Chest", "Pelvis") else "helmet" if bone == "HEAD" else bone[0].lower() + ("leg" if "Leg_" in bone else "arm")
        colour = PAD if colour == PAD else STRAP
        if "of" in shape and shape["of"][1].startswith("m_Light"):      # the charge's little lamp has a shader of its own: ours glows without one
            shape, colour = {k: v for k, v in shape.items() if k != "of"}, LAMP
        parts[piece].append(((colour, shape, tris), bone))
    if any(not p for p in parts.values()):
        raise SystemExit("FAIL: a piece has nothing on it")
    bag = m["parts_of"](m["SRC"], m["SOFT"]["bag"], None)[0][0]["of"]
    template = bag[0], KAIJU["shape_data"](*bag)["shader"]      # its shader dresses the pads and straps
    for piece, name in PIECES.items():
        write(piece, os.path.join(mods, "pa_t45_%s.nif" % piece), os.path.join(outdir, "Sapper%s.nif" % name), parts[piece], m["bones"], template)
        if piece in ("larm", "rarm"):                      # first person: the plain T-45's arm in our olive
            nif = Nif(os.path.join(mods, "pa_t45_%s_1st.nif" % piece))
            if swap(list(nif.strings)) == list(nif.strings):
                raise SystemExit("FAIL: no T-45 material in the first person arm")
            save(nif, [bytes(block_of(nif, i)) for i in range(len(nif.blocks))], [b[0] for b in nif.blocks], swap(list(nif.strings)),
                 os.path.join(outdir, "Sapper%s_1st.nif" % name))


if __name__ == "__main__":
    main()
