#!/usr/bin/env python3
"""Write Berserker pieces: the T-60 model with Automatron Wasteland sentry plates (and spikes) added as skinned shapes. Standard library.

  python3 -I writeberserker.py MESHES OUTDIR [--piece lleg|rleg|larm|rarm|body|helm|all] [--view NAME]

MESHES is the build's extracted folder (the T-60 models and skeleton); the plates are read from work/berserker/src (see
docs/berserker/notes.md for the extract command). Writes OUTDIR/Berserker{LeftLeg,RightLeg,LeftArm,RightArm,Torso,Helmet}.nif (overwritten). The vanilla blocks are kept byte for
byte except the triangle list of a T-60 shape that loses parts (ankle loop on the legs, the shoulder cap with the hole on the arms).
New shapes are added after them, one per (plate file, bone), wholly on one bone each, with the plate's own shader and textures.

The placements are the approved mockup's (mockup_berserker.py, docs/berserker/notes.md): this script calls the mockup's own `moved()` and
reads the placement back as a function (`moved.last_move`), so a mockup knob changed there changes here. Every selection (which loose parts
of a plate are kept) is checked against the mockup's own hook; a different count stops the build.
--view NAME: after writing, pose the written pieces on the skeleton and render work/renders/berserker/real_NAME.png (needs all six).
The output is derived from game files: keep it out of every repo."""
import argparse
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ws = runpy.run_path(os.path.join(HERE, "writesentry.py"))
mb = runpy.run_path(os.path.join(HERE, "mockup_berserker.py"))
M, SRC = mb["M"], mb["SRC"]
place, Nif, loose_parts, carried, chop = (ws[n] for n in ("place", "Nif", "loose_parts", "carried", "chop"))
block_of, ints, sphere, shape_block, header_parts = (ws[n] for n in ("block_of", "ints", "sphere", "shape_block", "header_parts"))
NODES, NODE_HEAD, SKINNED_FLAG, ROOT_MATERIAL = (ws[n] for n in ("NODES", "NODE_HEAD", "SKINNED_FLAG", "ROOT_MATERIAL"))

PA = ws["PA"]
MODEL = {"lleg": PA + "/mods/pa_t60_lleg.nif", "rleg": PA + "/mods/pa_t60_rleg.nif", "larm": PA + "/mods/pa_t60_larm.nif",
         "rarm": PA + "/mods/pa_t60_rarm.nif", "body": ws["BODY"], "helm": ws["HELMET"]}
OUTNAME = {"lleg": "BerserkerLeftLeg", "rleg": "BerserkerRightLeg", "larm": "BerserkerLeftArm", "rarm": "BerserkerRightArm",
           "body": "BerserkerTorso", "helm": "BerserkerHelmet"}

# ---- the approved placements (owner, 2026-12-19 and 2026-12-20; docs/berserker/notes.md) ----
SPIKE = "sentrywastelandfrontarmor_10.nif"      # spike cones are its loose part 23 (0-based, as the mockup counts)
SPIKE_PART = 23
# (scale, dx, dy, dz, x, y, z): the cone points along (dx,dy,dz), its middle at x,y,z
LEG_SPIKES = ((0.55, -0.85, 0.25, 0.45, -29, 10, 48), (0.45, -0.8, 0.4, -0.4, -28, 16, 30), (0.4, -0.4, 0.8, 0.45, -24, 23, 54),
              (0.55, 0.9, -0.1, 0.4, 30, 6, 40), (0.4, 0.5, 0.75, 0.4, 26, 23, 46), (0.45, 0.85, 0.3, -0.4, 28, 12, 24))
# the left rear one stood past the cap's end (x -41) and floated: moved in to x -32.2 on the rear half (owner, round two)
# off the cap's central spine (y -6) to the fore (+y) or rear (-y) by 4, bases sunk 1 under the cap surface (owner, 2026-12-20)
SHOULDER_SPIKES = ((0.6, -0.3, 0, 1, -30, -2, 135.8), (0.5, -0.8, 0, 0.6, -32.2, -10, 133.7), (0.5, 0.2, 0.1, 1, 24, -2, 138.4),
                   (0.6, 0.8, -0.1, 0.5, 38, -10, 131.4), (0.4, 0, -0.6, 0.8, 16, -10, 140.1))
# the lower three pushed back 0.5 along the plate's face normal (0, 0.97, 0.24) so they sink in (owner, 2026-12-20)
# the lowest two floated in game: pushed back another 0.5 (owner, 2026-12-20, second round)
CHEST_SPIKES = ((0.35, -0.3, 0.9, 0.3, -2, 31.7, 118.8), (0.4, 0.35, 0.9, 0.2, 3, 29.3, 124.9),
                (0.3, -0.2, 0.8, 0.55, -3, 27.4, 130), (0.3, 0.5, 0.8, 0.3, 5, 30.5, 121.3))
LEGS = {"lleg": dict(side="left", file_side="right", n="05", spin=40.0, roll=-4.5, at=(-16.0, 7.7, 38.0), bone="LLeg_Calf"),
        "rleg": dict(side="right", file_side="left", n="06", spin=-40.0, roll=4.5, at=(15.5, 7.7, 38.0), bone="RLeg_Calf")}
LEG_PITCH, LEG_WHD = 22.0, (0.65, 1.0, 0.75)
# the plate stood off the shin, more at the top: shifted toward the shin (-y) by 1 at z 14.5 rising to 3 at z 61 (owner, round two); the leg's spikes go with it
LEG_IN = (1.0, 4.0, 14.5, 61.0)


def leg_in(p):
    b, t, z0, z1 = LEG_IN
    k = min(1.0, max(0.0, (p[2] - z0) / (z1 - z0)))
    return (p[0], p[1] - (b + (t - b) * k), p[2])
CAP_SCALE = 1.38
DRUM_SCALE = 0.75
RF_BORROW = "sentryleftlegwastelandarmor_09.nif:3-7,9-11,18-27,29-30"   # the placement (its centre counts every part)
# the hoop pipes at the hand end clipped through the hand and are not drawn (owner, round two): plate 09 parts 6 and 7, plate 02 part 3
NO_PIPES = {"sentryleftlegwastelandarmor_09.nif": (6, 7), "sentryleftlegwastelandarmor_02.nif": (3,)}
CHEST = dict(file="sentrywastelandfrontarmor_06.nif", scale=0.75, pitch=-45.0, at=(0.0, 18.0, 119.0), borrow=(SPIKE, "23-26"))
HEAD = dict(file="sentryheadwastelandarmortype1_07.nif", scale=1.6, pitch=65.0, at=(0.0, -13.5, 150.8))


def spans(spec):
    out = set()
    for r in spec.split(","):
        lo, _, hi = r.partition("-")
        out |= set(range(int(lo), int(hi or lo) + 1))
    return out


def raw(name):
    path = name if os.path.exists(name) else SRC + name
    nif = Nif(path)
    shapes = list(nif.shapes())
    if len(shapes) != 1:
        raise SystemExit("FAIL: %s has %d shapes, the mockup hooks read one" % (name, len(shapes)))
    return path, nif, shapes[0]


def parts_tris(sh, which):
    parts = loose_parts(sh)
    return [tuple(t) for i in sorted(which) for t in parts[i]]


def without_parts(sh, doomed):
    gone = {tuple(t) for p in doomed for t in p}
    return [tuple(t) for t in sh["tris"] if tuple(t) not in gone]


def zmin(sh, p):
    return min(sh["verts"][i][2] for t in p for i in t)


def checked(mine, hook, sh, what):
    """The mockup's own hook run on the plate must keep as many triangles as the selection here."""
    if hook is None:
        return mine
    n = len(hook([sh])[0]["tris"])
    if n != len(mine):
        raise SystemExit("FAIL: %s keeps %d triangles here and %d in the mockup" % (what, len(mine), n))
    return mine


def move_of(path, scale, yaw, pitch, roll, at, **kw):
    M["moved"](path, scale, yaw, pitch, roll, at, **kw)
    return M["moved"].last_move


class Plan:
    """The shapes to add to one T-60 model: items of (plate path, bone, source triangles, placement), merged per (plate, bone)."""

    def __init__(self, bones):
        self.bones, self.items = bones, []

    def add(self, name, bone, tris, fn, mirror=False):
        path, nif, sh = raw(name)
        if mirror:
            tris = [(t[0], t[2], t[1]) for t in tris]
        self.items.append(dict(path=path, nif=nif, sh=sh, bone=bone, tris=tris, fn=fn))

    def spike(self, bone, spec, post=None):
        sc, dx, dy, dz, x, y, z = spec
        path, nif, sh = raw(SPIKE)
        part = loose_parts(sh)[SPIKE_PART]
        vs = [sh["verts"][j] for t in part for j in t]
        c = [sum(q[k] for q in vs) / len(vs) for k in range(3)]
        tip = max(vs, key=lambda q: sum((q[k] - c[k]) ** 2 for k in range(3)))
        ax = [tip[k] - c[k] for k in range(3)]
        ln = sum(v * v for v in ax) ** 0.5
        ax = tuple(v / ln for v in ax)
        dn = (dx * dx + dy * dy + dz * dz) ** 0.5
        fn = move_of(path, sc, 0, 0, 0, (x, y, z), align=M["turning"](ax, (dx / dn, dy / dn, dz / dn), 0.0), prep=mb["grafted_only"](SPIKE_PART))
        self.add(SPIKE, bone, [tuple(t) for t in part], fn if post is None else (lambda q, fn=fn: post(fn(q))))

    def groups(self):
        """(plate path, bone) -> (nif, shape, vertices in the bone frame, triangles, shader block)."""
        out = {}
        for it in self.items:
            to_b = lambda p, b=it["bone"], f=it["fn"]: place["to_bone"](self.bones[b], f(p))
            v, t, shader = carried(it["nif"], it["sh"], it["tris"], to_b)
            key = (it["path"], it["bone"])
            if key not in out:
                out[key] = [it["nif"], it["sh"], [], [], shader]
            base = len(out[key][2])
            out[key][2] += v
            out[key][3] += [tuple(base + i for i in tri) for tri in t]
        return out


def trimmed_leg(piece, meshes_model, bones):
    """Triangle numbers of the T-60 ankle loop and foot bars (the two loose parts Bulwark also cuts)."""
    sh = next(iter(Nif(meshes_model).shapes()))
    lv = lambda p: [sh["verts"][i] for t in p for i in t]
    loop = [p for p in loose_parts(sh) if (len(p) == 78 and all(10.0 < v[1] < 14.5 for v in lv(p)))
            or (len(p) == 172 and all(-36.0 < v[2] < -22.0 and 0.5 < v[1] < 12.0 for v in lv(p)))]
    if len(loop) != 2:
        raise SystemExit("FAIL: did not find the ankle loop")
    return [sh["tris"].index(t) for p in loop for t in p]


def peeled_cap(piece, meshes_model, bones):
    """Triangle numbers of the T-60 shoulder cap with the hole (the biggest loose part above z 118 of the big arm shape)."""
    for q in place["posed"](meshes_model, bones):
        if len(q["tris"]) > 1000:
            ps = [p for p in loose_parts(q) if zmin(q, p) > 118]
            cap = max(ps, key=len)
            index = {tuple(t): i for i, t in enumerate(q["tris"])}
            print("T-60 shoulder cap triangles removed:", len(cap))
            return q["name"], [index[tuple(t)] for t in cap]
    raise SystemExit("FAIL: no arm shape")


def plan_for(piece, bones):
    plan = Plan(bones)
    if piece in LEGS:
        L = LEGS[piece]
        n_ = L["n"]
        # the mockup's leg(): same call, so its last_move is this leg's placement; the whole plate is scaled about its middle first (sized)
        mb["leg"](L["side"], n_, 1.0, L["spin"], L["roll"], LEG_PITCH, L["at"], 1.0, L["file_side"], LEG_WHD, "")
        mv = M["moved"].last_move
        name = "sentry%slegwastelandarmor_%s.nif" % (L["file_side"], n_)
        path, nif, sh = raw(name)
        c = [(min(v[a] for v in sh["verts"]) + max(v[a] for v in sh["verts"])) / 2 for a in range(3)]
        w, h, d = LEG_WHD
        P = lambda q: (c[0] + (q[0] - c[0]) * w, c[1] + (q[1] - c[1]) * d, c[2] + (q[2] - c[2]) * h)
        plan.add(name, L["bone"], [tuple(t) for t in sh["tris"]], lambda q: leg_in(mv(P(q))))
        for sp in LEG_SPIKES:
            if (sp[4] < 0) == (L["side"] == "left"):
                plan.spike(L["bone"], sp, leg_in)
    elif piece in ("larm", "rarm"):
        left = piece == "larm"
        word, pb = ("left", "L_Pauldron") if left else ("right", "R_Pauldron")
        fb = "LArm_ForeArm1" if left else "RArm_ForeArm1"
        capfile = "sentryarmleftwastelandarmor_03.nif" if left else "sentryarmrightwastelandarmor_04.nif"
        path, nif, sh = raw(capfile)
        at = (-28.0, -6.0, 135.0) if left else (28.0, -6.0, 135.0)
        hook = mb["keep_cap"](not left)
        mv = move_of(path, CAP_SCALE, 0.0, 0.0, 0.0, at, prep=hook)
        if left:
            tris = [tuple(t) for t in sh["tris"]]
        else:
            tris = without_parts(sh, [p for p in loose_parts(sh) if zmin(sh, p) < 100])
        plan.add(capfile, pb, checked(tris, hook, sh, capfile), mv)
        fore = None
        for col, (q, tr) in M["t60"](("larm",), frame=False):
            for p_ in loose_parts(q):
                if len(p_) == 383:
                    fore = M["axis_of"]([q["verts"][j] for t in p_ for j in t])
        if fore is None:
            raise SystemExit("FAIL: the T-60 forearm part (383 triangles) is gone")
        if left:        # plate 09 without its shin part: barrel and barbs
            dfile, spin, at_d, hook, mirror = "sentryleftlegwastelandarmor_09.nif", 90.0, (-33.0, -6.0, 96.0), mb["keep_barrel"], False
        else:           # the half barrel (plate 02), mirrored, with plate 09's barbs
            dfile, spin, at_d, hook, mirror = "sentryleftlegwastelandarmor_02.nif", -90.0, (33.0, -6.0, 96.0), mb["grafted"](RF_BORROW), True
        dpath, dnif, dsh = raw(dfile)
        big = max(loose_parts(dsh), key=len)
        bar = M["axis_of"]([dsh["verts"][j] for t in big for j in t])
        f = fore
        if mirror:
            bar, f = (-bar[0], bar[1], bar[2]), (-f[0], f[1], f[2])
        mv = move_of(dpath, DRUM_SCALE, 0, 0, 0, at_d, mirror=mirror, align=M["turning"](bar, f, spin), prep=hook)
        if left:
            doomed = [p for p in loose_parts(dsh) if zmin(dsh, p) >= 40]
            tris = without_parts(dsh, doomed)
            checked(tris, hook, dsh, dfile)
            keep = set(tris) - {tuple(t) for k in NO_PIPES[dfile] for t in loose_parts(dsh)[k]}
            tris = [t for t in tris if t in keep]
        else:
            gone = {tuple(t) for k in NO_PIPES[dfile] for t in loose_parts(dsh)[k]}
            tris = [tuple(t) for t in dsh["tris"] if tuple(t) not in gone]
        plan.add(dfile, fb, tris, mv, mirror=mirror)
        if not left:    # the borrowed barbs ride the same placement
            bf, _, picks = RF_BORROW.partition(":")
            bpath, bnif, bsh = raw(bf)
            plan.add(bf, fb, parts_tris(bsh, spans(picks) - set(NO_PIPES[bf])), mv, mirror=True)
        for sp in SHOULDER_SPIKES:
            if (sp[4] < 0) == left:
                plan.spike(pb, sp)
    elif piece == "body":
        c = CHEST
        path, nif, sh = raw(c["file"])
        bf, picks = c["borrow"]
        hook = mb["grafted"]("%s:%s" % (bf, picks))
        mv = move_of(path, c["scale"], 0.0, c["pitch"], 0.0, c["at"], prep=hook)
        plan.add(c["file"], "Chest", [tuple(t) for t in sh["tris"]], mv)
        bpath, bnif, bsh = raw(bf)
        plan.add(bf, "Chest", parts_tris(bsh, spans(picks)), mv)
        for sp in CHEST_SPIKES:
            plan.spike("Chest", sp)
    else:
        c = HEAD
        path, nif, sh = raw(c["file"])
        gone = {tuple(t) for t in max(loose_parts(sh), key=len)}           # the jaw
        tris = [tuple(t) for t in sh["tris"] if tuple(t) not in gone]

        def nojaw(shapes):
            out = []
            for s in shapes:
                g = {tuple(t) for t in max(loose_parts(s), key=len)}
                n = dict(s)
                n["tris"] = [tuple(t) for t in s["tris"] if tuple(t) not in g]
                used = sorted({i for t in n["tris"] for i in t})
                idx = {o: k for k, o in enumerate(used)}
                n["verts"] = [s["verts"][i] for i in used]
                n["tris"] = [tuple(idx[i] for i in t) for t in n["tris"]]
                out.append(n)
            return out
        mv = move_of(path, c["scale"], 0.0, c["pitch"], 0.0, c["at"], prep=nojaw)
        plan.add(c["file"], "HEAD", tris, mv)
    return plan


def write_piece(meshes, piece, out, bones):
    model = os.path.join(meshes, MODEL[piece])
    plan = plan_for(piece, bones)
    groups = plan.groups()
    remove, shape_name = [], None
    if piece in LEGS:
        remove = trimmed_leg(piece, model, bones)
    elif piece in ("larm", "rarm"):
        shape_name, remove = peeled_cap(piece, model, bones)
    for key, (_, _, v, t, _) in groups.items():
        if len(v) > 65535:
            raise SystemExit("too many vertices in %s" % (key,))

    body = Nif(model)
    blocks = [bytes(block_of(body, i)) for i in range(len(body.blocks))]
    names = [b[0] for b in body.blocks]
    strings = list(body.strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]

    def node_of(bone):
        return next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == bone)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    added, order = [], []

    def add_lit(tag, bone, verts_, tris_, srcn, at_):
        shader = bytearray(block_of(srcn, at_))
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and srcn.blocks[textures][0] != "BSShaderTextureSet") or struct.unpack_from("<Ii", shader, 8) != (0, -1):
            raise SystemExit("unexpected shader layout")
        for at2 in (4, ROOT_MATERIAL):
            old = struct.unpack_from("<i", shader, at2)[0]
            text = srcn.string(old) if old >= 0 else None
            struct.pack_into("<i", shader, at2, -1 if text is None else string(text))
        struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
        first = len(blocks)
        struct.pack_into("<i", shader, 40, first + 4 if textures >= 0 else -1)
        centre = sphere([v_[0] for v_ in verts_])
        new = [("BSTriShape", shape_block(string(tag), shape_flags, verts_, tris_, first + 1, first + 3, -1)),
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node_of(bone)) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSLightingShaderProperty", bytes(shader))]
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(srcn, textures))))
        for kind, b_ in new:
            names.append(kind)
            blocks.append(b_)
        added.append(first)

    for k, ((path, bone), (srcn, sh, v, t, at_)) in enumerate(groups.items()):
        tag = "PAXBerserker:%d" % k
        add_lit(tag, bone, v, t, srcn, at_)
        order.append((tag, bone, len(v), len(t), os.path.basename(path)))

    cut_block = None
    if remove:
        shape = next(q for q in body.shapes() if shape_name is None or q["name"] == shape_name)
        for which in range(4):
            try:
                cut_block = chop(blocks, names, shape, remove, which=which)
                break
            except (SystemExit, IndexError):
                continue
        if cut_block is None:
            raise SystemExit("FAIL: could not find the T-60 shape block to cut")
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + tuple(added)
    blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

    (before, after), _ = header_parts(body.d)
    types = list(dict.fromkeys(names))
    data = bytearray(before + struct.pack("<I", len(blocks)) + after)
    data += struct.pack("<H", len(types))
    for t_ in types:
        data += struct.pack("<I", len(t_)) + t_.encode()
    data += struct.pack("<%dH" % len(names), *(types.index(t_) for t_ in names))
    data += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    data += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        data += struct.pack("<I", len(s)) + s.encode("latin1")
    data += struct.pack("<I", 0)
    for b in blocks:
        data += b
    end = body.blocks[-1][1] + body.blocks[-1][2]
    data += body.d[end:]
    target = os.path.join(out, OUTNAME[piece] + ".nif")
    with open(target, "wb") as fh:
        fh.write(data)

    check = Nif(target)
    for i in range(1, kept):
        if i != cut_block and bytes(block_of(check, i)) != bytes(block_of(body, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    originals = place["posed"](model, bones)
    posed = place["posed"](target, bones)
    if len(posed) != len(originals) + len(order) or [q["bones"] for q in posed[-len(order):]] != [[o[1]] for o in order]:
        raise SystemExit("FAIL: the added shapes do not read back")
    print("%s: wrote %s, %d bytes; reads back" % (piece, target, len(data)))
    for tag, bone, nv, nt, src in order:
        print("   %s  %s on %s  %dv/%dt" % (tag, src, bone, nv, nt))
    return target


def view(out, bones, name, size=520):
    parts = []
    for piece in MODEL:
        f = os.path.join(out, OUTNAME[piece] + ".nif")
        n0 = len(place["posed"](os.path.join(MESHES, MODEL[piece]), bones))
        for k, q in enumerate(place["posed"](f, bones)):
            parts.append((3 if k >= n0 else 1, (q, q["tris"])))
    M["COLOURS"][:] = [("suit", (110, 120, 128)), ("frame", (60, 60, 64)), ("plate", (232, 140, 40)), ("other", (170, 175, 180))]
    d = os.path.join(REPO, "work/renders/berserker")
    os.makedirs(d, exist_ok=True)
    M["render"](parts, size, os.path.join(d, "real_%s.png" % name))
    print("rendered real_%s.png" % name)


def main():
    global MESHES
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--piece", choices=tuple(MODEL) + ("all",), default="all")
    ap.add_argument("--view", default="")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    MESHES = meshes
    os.makedirs(args.out, exist_ok=True)
    bones = place["skeleton"](os.path.join(meshes, PA, "skeleton.nif"))
    for piece in (MODEL if args.piece == "all" else (args.piece,)):
        write_piece(meshes, piece, args.out, bones)
    if args.view:
        view(args.out, bones, args.view)


if __name__ == "__main__":
    main()
