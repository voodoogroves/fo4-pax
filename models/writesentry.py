#!/usr/bin/env python3
"""Write Sentry T-60 pieces: the T-60 model with sentry bot armor (and the manhole shield) added as skinned shapes. Standard library.

  python3 -I writesentry.py MESHES OUT.nif [--piece larm|rarm]

MESHES is the build's extracted folder (actors/powerarmor/characterassets, actors/robot, setdressing/sidewalkclutter).
The vanilla model's blocks are kept byte for byte; new shapes are added after them, each wholly on one bone, with the
source model's own shader and textures (the way writecherrybomb.py does it). The placements are the approved mockup's
(mockup_sentry.py, docs/sentry/notes.md):
  larm, rarm: the sentry forearm armor (parts 2, 4, 5 of arm{left,right}sentryarmor) carried bone to bone onto the T-60
              forearm bone, spun 30 degrees about the forearm axis (the right arm the other way), its end level with the
              T-60 forearm's; larm also gets the manhole cover shield (diameter 68, back face 13 off the forearm axis,
              10 toward the hand from the forearm middle, face straight out).
The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
mock = runpy.run_path(os.path.join(HERE, "mockup_sentry.py"))
Nif, NODES, ints, block_of, sphere = (claw[n] for n in ("Nif", "NODES", "ints", "block_of", "sphere"))
shape_data, SKINNED_FLAG, ROOT_MATERIAL, NODE_HEAD = (
    claw["shape_data"], claw["SKINNED_FLAG"], claw["ROOT_MATERIAL"], claw["NODE_HEAD"])
shape_block, header_parts, place = leg["shape_block"], shield["header_parts"], leg["place"]
unit, sub = claw["unit"], claw["sub"]
loose_parts = mock["loose_parts"]
PA = "actors/powerarmor/characterassets"
ARMS = {"larm": (PA + "/mods/pa_t60_larm.nif", "L", "left", 30.0),
        "rarm": (PA + "/mods/pa_t60_rarm.nif", "R", "right", -30.0)}
LEGS = {"lleg": (PA + "/mods/pa_t60_lleg.nif", "LLeg_Calf", "left", -45.0, -1.5, (-14.0, 5.95, 43.5), None),
        "rleg": (PA + "/mods/pa_t60_rleg.nif", "RLeg_Calf", "right", 45.0, 1.5, (14.0, 5.95, 43.5), (-0.15, 0.31, 0.94))}
LEG_PITCH = -1.6
SLEEVE_TILT = 7.0      # degrees the cuff is swung in at its hand end (owner, 2026-12-18: canted out by about 7)
SLEEVE_SHRINK = 0.9    # the sleeve's width across the arm, about its own centre (owner, 2026-12-18: it bells out wider than the arm)
BODY = PA + "/mods/pa_t60_body.nif"
HELMET = PA + "/mods/pa_t60_helmet.nif"
CAP = "dlc01/armor/roboarmor/roboarmorsentryhelmet.nif"   # the Sentry Robot Armor helmet; its top and back go over the T-60 helmet (owner, 2026-12-18)
# placement in suit coordinates (the helmet's rest pose), then the cut: keep n.p <= d. Not on the sides (x), not past the brow (y), not down the back.
CAPSET = dict(scale=1.75, at=(0.0, -7.5, 131.5),
              planes=(((1, 0, 0), 10.5), ((-1, 0, 0), 10.5), ((0, 0.5, -1), -141.0), ((0, 1, -0.84), -118.7), ((0, 0, -1), -136.0)),   # the brow edge slants with the head (owner, 2026-12-18)
              hole=dict(y=-3.5, z=144.0, a=8.5, b=5.5, x=6.0, sides=16))   # an oval cut out of each side, from |x| = x outward
HOOD = "actors/robot/parts/headsentrytype1.nif"
HANDLES = (12, 13, 14, 15, 16, 17)        # loose parts of PA_T60_Body:0: the two front wire loops and their end studs (the back ones, 8 and 9, stay)
PLATE = dict(scale=1.4, sx=0.75, at=(0, 9, 130), zcut=137.0, theta=-30.0, dy=6.0, rise=-2.0, gap=1.5, front_top=132.6, fold=0.5)   # fold: how far back the folded top runs per unit folded (was 1.0; owner: it clipped the helmet hoses)
BACK_PART = 0                              # loose part 0 of the body shape is the back: never cut
SLEEVE_PARTS = (2, 4, 5)                 # the mockup's numbering (1-based loose parts of the sentry armor shape)
MANHOLE = "setdressing/sidewalkclutter/roadmanholefree01.nif"
MANHOLE_SHAPES = (0,)               # lid and rim (shapes 0 and 1); shape 2 is the frame ring. The mockup took (0, 3, 4) by mistake and showed the lid alone
BOLTS = dict(angles=(45, 135, 225, 315), ring=7.5, radius=0.8, height=0.6)   # on the lid's outer face; ring in source units, the rest in suit units
LID_TOP = -1.84    # the lid's top face height in the source; its bottom is 1.1 lower
SHIELD = dict(diam=68.0, stand=10.0, slide=10.0, thick=2.0, lean=9.5, back=3.0, down=1.5)   # thick: the lid's depth times this (owner: very thin)
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
val = lambda b_: tuple(x / 127.5 - 1 for x in b_)


def rng(pts, k):
    return min(p[k] for p in pts), max(p[k] for p in pts)


def sleeve_map(meshes, bones, skel_s, piece):
    """The sleeve's placement as a function from sentry model coordinates to the T-60 forearm bone's frame, plus the source shape and its loose parts."""
    model, L, word, spin = ARMS[piece]
    sb, tb = skel_s[L + "Forearm1"], bones[L + "Arm_ForeArm1"]
    arm = place["posed"](os.path.join(meshes, model), bones)
    ash = max(arm, key=lambda q: len(q["tris"]))
    parts_t = loose_parts(ash)
    fore = max((p for p in parts_t[:6] if 75 < min(ash["verts"][i][2] for t in p for i in t) < 90), key=len)
    loc_f = [place["to_bone"](tb, ash["verts"][i]) for t in fore for i in t]
    src = Nif(os.path.join(meshes, "actors/robot/parts/arm%ssentryarmor.nif" % word))
    sh, = list(src.shapes())
    parts = loose_parts(sh)
    mine = [parts[i - 1] for i in SLEEVE_PARTS]
    raw = [place["to_bone"](sb, sh["verts"][i]) for p in mine for t in p for i in t]
    cy, cz = sum(rng(raw, 1)) / 2, sum(rng(raw, 2)) / 2
    c_, s_ = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    k = SLEEVE_SHRINK
    spun = lambda q: (q[0], cy + k * ((q[1] - cy) * c_ - (q[2] - cz) * s_), cz + k * ((q[1] - cy) * s_ + (q[2] - cz) * c_))
    loc_s = [spun(q) for q in raw]
    shift = (rng(loc_f, 0)[1] - rng(loc_s, 0)[1], sum(rng(loc_f, 1)) / 2 - sum(rng(loc_s, 1)) / 2,
             sum(rng(loc_f, 2)) / 2 - sum(rng(loc_s, 2)) / 2)
    # the cuff leans out at its hand end: swing it back in about its own middle, in the plane of the arm's sideways direction
    o = (-1.0, 0.0, 0.0) if word == "left" else (1.0, 0.0, 0.0)
    c0 = place["to_model"](tb, (0, 0, 0))
    ob = [b - a for a, b in zip(place["to_bone"](tb, c0), place["to_bone"](tb, tuple(x + y for x, y in zip(c0, o))))]
    ob = [0.0, ob[1], ob[2]]
    m = math.sqrt(ob[1] ** 2 + ob[2] ** 2)
    ob = [x / m for x in ob]
    e = (0.0, -ob[2], ob[1])            # the arm axis (x) crossed with the outward direction
    t = math.radians(-SLEEVE_TILT)
    pivot = (sum(rng(loc_f, 0)) / 2, sum(rng(loc_f, 1)) / 2, sum(rng(loc_f, 2)) / 2)

    def tilt(q):
        r = [a - b for a, b in zip(q, pivot)]
        ex = e[1] * r[2] - e[2] * r[1], e[2] * r[0] - e[0] * r[2], e[0] * r[1] - e[1] * r[0]
        d = sum(a * b for a, b in zip(e, r))
        return tuple(pivot[i] + r[i] * math.cos(t) + ex[i] * math.sin(t) + e[i] * d * (1 - math.cos(t)) for i in range(3))
    fn = lambda q: tilt(tuple(c + s for c, s in zip(spun(place["to_bone"](sb, q)), shift)))
    return fn, src, sh, mine


def carried(src, sh, tris, fn):
    """Source triangles `tris` (indices into the shape sh of nif src) through fn: (vertices, triangles, shader block index).
    A vertex is (position, uv bytes, normal, tangent, bitangent bits), the layout shape_block takes."""
    data = shape_data(src, next(q["name"] for q in src.shapes() if len(q["verts"]) == len(sh["verts"]) and q["verts"][0] == sh["verts"][0]))
    if data["local"][1] != (1, 0, 0, 0, 1, 0, 0, 0, 1):
        raise SystemExit("the source shape is rotated; not handled")
    verts, where = [], {}
    for t in tris:
        for i in t:
            if i in where:
                continue
            where[i] = len(verts)
            raw = data["vertices"][i]
            q = sh["verts"][i]
            p0 = fn(q)
            dj = lambda d, q=q, p0=p0: unit(sub(fn(tuple(q[a] + d[a] for a in range(3))), p0))
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            verts.append((p0, raw[8:12], dj(val(raw[12:15])), dj(val(raw[16:19])), bit))
    return verts, [tuple(where[i] for i in t) for t in tris], data["shader"]


def lid_wall(src, sh, fn, base):
    """The lid's edge: a band joining its top and bottom rims (the source has none, only two faces). Returns (vertices, triangles
    numbered from `base`), each vertex with an outward normal; the winding faces away from the lid's middle."""
    data = shape_data(src, next(q["name"] for q in src.shapes() if len(q["verts"]) == len(sh["verts"]) and q["verts"][0] == sh["verts"][0]))
    V = sh["verts"]
    zmid = (max(v[2] for v in V) + min(v[2] for v in V)) / 2
    top = sorted((i for i, v in enumerate(V) if v[2] > zmid), key=lambda i: math.atan2(V[i][1], V[i][0]))
    bot = {(round(V[i][0], 2), round(V[i][1], 2)): i for i, v in enumerate(V) if v[2] <= zmid}
    ring = [(i, bot[(round(V[i][0], 2), round(V[i][1], 2))]) for i in top]
    verts, tris, mid = [], [], fn((0.0, 0.0, zmid))
    for i, j in ring:
        for k in (i, j):
            raw = data["vertices"][k]
            q = V[k]
            p0 = fn(q)
            r = math.hypot(q[0], q[1])
            out = (q[0] / r, q[1] / r, 0.0)
            dj = lambda d, q=q, p0=p0: unit(sub(fn(tuple(q[a] + d[a] for a in range(3))), p0))
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            verts.append((p0, raw[8:12], dj(out), dj(val(raw[16:19])), bit))
    m = len(ring)
    for n in range(m):
        a, b = 2 * n, 2 * ((n + 1) % m)          # top, bottom are a, a+1
        for tri in ((a, b, a + 1), (b, b + 1, a + 1)):
            P = [verts[x][0] for x in tri]
            nrm = cross(sub(P[1], P[0]), sub(P[2], P[0]))
            cen = [sum(p[c] for p in P) / 3 - mid[c] for c in range(3)]
            if sum(x * y for x, y in zip(nrm, cen)) < 0:
                tri = (tri[0], tri[2], tri[1])
            tris.append(tuple(base + x for x in tri))
    return verts, tris


def lid_bolts(src, sh, fn, base):
    """Bolt heads on the lid's outer face (its low side in the source): short eight-sided studs with a flat cap. Returns (vertices,
    triangles numbered from `base`). The texture is sampled from the lid at each bolt's spot, so they read as the same rusty iron."""
    data = shape_data(src, next(q["name"] for q in src.shapes() if len(q["verts"]) == len(sh["verts"]) and q["verts"][0] == sh["verts"][0]))
    V = sh["verts"]
    zb = min(v[2] for v in V)
    face = [i for i, v in enumerate(V) if v[2] <= zb + 0.01]
    uvs = {i: struct.unpack_from("<2e", data["vertices"][i], 8) for i in face}
    i0 = face[0]
    i1 = max(face, key=lambda i: math.hypot(V[i][0] - V[i0][0], V[i][1] - V[i0][1]))
    i2 = max(face, key=lambda i: abs((V[i1][0] - V[i0][0]) * (V[i][1] - V[i0][1]) - (V[i1][1] - V[i0][1]) * (V[i][0] - V[i0][0])))
    # uv = M (x, y) + b, from three of the face's vertices
    ax, ay = V[i1][0] - V[i0][0], V[i1][1] - V[i0][1]
    bx_, by_ = V[i2][0] - V[i0][0], V[i2][1] - V[i0][1]
    det = ax * by_ - ay * bx_
    du = [uvs[i1][k] - uvs[i0][k] for k in (0, 1)]
    dv = [uvs[i2][k] - uvs[i0][k] for k in (0, 1)]
    M = [[(du[k] * by_ - dv[k] * ay) / det, (dv[k] * ax - du[k] * bx_) / det] for k in (0, 1)]
    raw0 = data["vertices"][i0]
    bit = (struct.unpack_from("<e", raw0, 6)[0], raw0[15] / 127.5 - 1, raw0[19] / 127.5 - 1)
    verts, tris = [], []
    for ang in BOLTS["angles"]:
        sx, sy = BOLTS["ring"] * math.cos(math.radians(ang)), BOLTS["ring"] * math.sin(math.radians(ang))
        uv = struct.pack("<2e", *[uvs[i0][k] + M[k][0] * (sx - V[i0][0]) + M[k][1] * (sy - V[i0][1]) for k in (0, 1)])
        c0 = fn((sx, sy, zb))
        o = unit(sub(fn((sx, sy, zb - 1.0)), c0))
        ex = unit(sub(fn((sx + 1.0, sy, zb)), c0))
        ey = cross(o, ex)
        r, h, k = BOLTS["radius"], BOLTS["height"], 8
        ring = [[math.cos(2 * math.pi * j / k), math.sin(2 * math.pi * j / k)] for j in range(k)]
        pt = lambda c, d, hh: tuple(c0[m] + r * (c * ex[m] + d * ey[m]) * (1 if hh == 0 else 0.8) + o[m] * hh for m in range(3))
        n0 = len(verts)
        for j, (c, d) in enumerate(ring):              # side: base ring then cap ring
            rad = tuple(c * ex[m] + d * ey[m] for m in range(3))
            verts.append((pt(c, d, 0.0), uv, rad, ex, bit))
        for j, (c, d) in enumerate(ring):
            rad = tuple(c * ex[m] + d * ey[m] for m in range(3))
            verts.append((pt(c, d, h), uv, rad, ex, bit))
        cap0 = len(verts)
        for j, (c, d) in enumerate(ring):              # cap ring (flat normal) and its centre
            verts.append((pt(c, d, h), uv, o, ex, bit))
        verts.append((tuple(c0[m] + o[m] * h for m in range(3)), uv, o, ex, bit))
        centre = tuple(c0[m] + o[m] * h / 2 for m in range(3))
        T = []
        for j in range(k):
            a, b = n0 + j, n0 + (j + 1) % k
            T += [(a, b, a + k), (b, b + k, a + k), (cap0 + j, cap0 + (j + 1) % k, cap0 + k)]
        for tri in T:
            P = [verts[x][0] for x in tri]
            nr = cross(sub(P[1], P[0]), sub(P[2], P[0]))
            cen = [sum(q_[m] for q_ in P) / 3 - centre[m] for m in range(3)]
            if sum(x * y for x, y in zip(nr, cen)) < 0:
                tri = (tri[0], tri[2], tri[1])
            tris.append(tuple(base + x for x in tri))
    return verts, tris


def shield_map(bones, bone_name):
    """The manhole's placement (the mockup's manhole(), approved): source (x, y, z) to the left forearm bone's frame."""
    elbow, hand = (-23.8, -8.8, 106.5), (-35.2, -1.0, 83.4)
    # the forearm axis from the bones themselves, not the mockup's rounded numbers
    tb = bones[bone_name]
    elbow, hand = place["to_model"](tb, (0, 0, 0)), place["to_model"](bones["LArm_Hand"], (0, 0, 0))
    a = [h - e for e, h in zip(elbow, hand)]
    length = math.sqrt(sum(x * x for x in a))
    a = [x / length for x in a]
    n = [-1.0, 0.0, 0.0]
    d = sum(x * y for x, y in zip(n, a))
    n = [x - d * y for x, y in zip(n, a)]
    m = math.sqrt(sum(x * x for x in n))
    n = [x / m for x in n]
    e2 = [a[1] * n[2] - a[2] * n[1], a[2] * n[0] - a[0] * n[2], a[0] * n[1] - a[1] * n[0]]
    mid = [(e + h) / 2 + SHIELD["slide"] * a[i] for i, (e, h) in enumerate(zip(elbow, hand))]
    sc = SHIELD["diam"] / 99.6
    # lean it: the hand end swings in toward the arm and the top out, about the lid's middle (owner, 2026-12-18)
    ph = math.radians(SHIELD["lean"])
    a2 = [a[i] * math.cos(ph) - n[i] * math.sin(ph) for i in range(3)]
    n2 = [n[i] * math.cos(ph) + a[i] * math.sin(ph) for i in range(3)]
    # the lid's middle moves back (toward the wearer's back) and a little toward the hand (owner, 2026-12-18)
    sg = 1.0 if e2[1] < 0 else -1.0
    mid = [mid[i] + n[i] * SHIELD["stand"] + sg * SHIELD["back"] * e2[i] + SHIELD["down"] * a[i] for i in range(3)]
    # turned over about the forearm axis (y flips with z), so the outer face reads right and the winding stays
    fn = lambda q: place["to_bone"](tb, tuple(mid[i] + n2[i] * (LID_TOP - q[2]) * sc * SHIELD["thick"] + a2[i] * q[0] * sc - e2[i] * q[1] * sc
                                              for i in range(3)))
    return fn


def leg_map(piece):
    """The sentry leg shell's placement (the mockup's, approved) as a function from sentry model coordinates to suit coordinates, and its nif."""
    _, _, word, spin, roll, at, calf_axis = LEGS[piece]
    path = os.path.join(mock["SENTRY"], "sentry%slegarmor.nif" % word)
    mine = list(Nif(path).shapes())
    a = mock["axis_of"]([v for sh in mine for v in sh["verts"]])
    if calf_axis is None:
        shin = max(mock["t60"](("lleg",), frame=False), key=lambda q: len(q[1][1]))[1][0]
        c = mock["axis_of"]([shin["verts"][i] for t in loose_parts(shin)[0] for i in t])
    else:
        c = calf_axis
    mock["moved"](path, 1.0, 0, LEG_PITCH, roll, at, align=mock["turning"](a, c, spin))
    return mock["moved"].last_move, Nif(path)


def plate_map(meshes):
    """The chest plate (the hood shell with its cowl cut off), as in the approved mockup: placed at scale 1.4, width 0.75; its top edge
    put at the top of the T-60 front armor plus `rise`; tilted `theta` about that edge (negative swings the bottom in); moved `dy` forward;
    and everything above the front armor's top folded back flat onto it. Returns (fn, source nif, shape, triangles kept): fn takes
    sentry model coordinates to suit coordinates."""
    path = os.path.join(meshes, HOOD)
    nif = Nif(path)
    sh = max(nif.shapes(), key=lambda q: len(q["tris"]))
    big = max(loose_parts(sh), key=len)
    mock["moved"](path, PLATE["scale"], 0, 0.0, 0, PLATE["at"], sx=PLATE["sx"])
    move = mock["moved"].last_move
    V = [move(v) for v in sh["verts"]]
    tris = [t for t in big if sum(V[i][2] for i in t) / 3 < PLATE["zcut"]]
    used = sorted({i for t in tris for i in t})
    top = max(V[i][2] for i in used)
    ring = [V[i] for i in used if V[i][2] > top - 2.0]
    py = sum(v[1] for v in ring) / len(ring)
    c, s_ = math.cos(math.radians(PLATE["theta"])), math.sin(math.radians(PLATE["theta"]))
    ztop, zf = PLATE["front_top"] + PLATE["rise"], PLATE["front_top"]

    def fn(q):
        x, y, z = move(q)
        y0, z0 = y - py, z - top
        y, z = py + PLATE["dy"] + y0 * c - z0 * s_, ztop + y0 * s_ + z0 * c
        if z > zf:
            y, z = y - PLATE["fold"] * (z - zf), zf + 0.3
        return (x, y, z)
    return fn, nif, sh, tris


CHEST = "retex"   # "hood": the head cowl laid over the chest; "top": sentrytoparmor.nif, which turned out to be the back-of-neck cylinder (owner, 2026-12-18)
TOP = "actors/robot/parts/sentrytoparmor.nif"
TOPPLATE = dict(scale=1.15, z=121.0, gap=1.0)   # the sentry's curved top plate across the upper chest (owner, 2026-12-18)


def top_map(meshes, tfront):
    """The sentry top armor (a curved band, 232 triangles, clean edges) laid across the upper chest: source (x, y, z) to suit coordinates.
    Its middle is centred on the chest and moved to TOPPLATE z; it is set GAP in front of the T-60 surface there (the conform step in
    main() then holds every point clear of the shell). Returns (fn, nif, shape, all triangles)."""
    nif = Nif(os.path.join(meshes, TOP))
    sh, = list(nif.shapes())
    V = sh["verts"]
    zc = (min(v[2] for v in V) + max(v[2] for v in V)) / 2
    yb = max(v[1] for v in V)                    # the plate's rearmost (inner) face
    sc = TOPPLATE["scale"]
    y0 = tfront(0.0, TOPPLATE["z"]) + TOPPLATE["gap"] - sc * yb
    fn = lambda q: (q[0] * sc, y0 + q[1] * sc, TOPPLATE["z"] + (q[2] - zc) * sc)
    return fn, nif, sh, [tuple(t) for t in sh["tris"]]


DEBUG_BOWL = False
BOWL = dict(z0=108.0, z1=127.0, half=14.0, inset=1.0, base=0.3, bulge=3.5, nu=19, nv=13, roll=8,
            studs=((-0.8, 0.3), (-0.8, 0.7), (0.8, 0.3), (0.8, 0.7)), stud_r=1.2, stud_h=0.9)   # owner, 2026-12-18


def bowl(meshes, tfront, to_bone):
    """A plain curved chest plate built to the T-60's chest front: a rounded-edge bowl whose rim rolls back onto the shell (no lip),
    a plain fold along the top, and four bolt heads on its face either side. The sentry hood plate supplies the shader and a planar
    texture mapping. Returns (vertices, triangles, shader block, source nif) with vertices in the bone frame."""
    fn_h, src, sh, htris = plate_map(meshes)
    data = shape_data(src, next(q["name"] for q in src.shapes() if len(q["verts"]) == len(sh["verts"]) and q["verts"][0] == sh["verts"][0]))
    used = sorted({i for t in htris for i in t})
    pts = [(fn_h(sh["verts"][i]), struct.unpack_from("<2e", data["vertices"][i], 8)) for i in used]
    # uv = a*x + b*z + c, least squares (normal equations, 3x3 by Cramer's rule)
    def fit(k):
        S = [[0.0] * 3 for _ in range(3)]
        R = [0.0] * 3
        for (x, y, z), uv in pts:
            row = (x, z, 1.0)
            for a in range(3):
                R[a] += row[a] * uv[k]
                for b in range(3):
                    S[a][b] += row[a] * row[b]
        det = lambda m: (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                         + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
        d = det(S)
        return [det([[R[a] if b == c else S[a][b] for b in range(3)] for a in range(3)]) / d for c in range(3)]
    fu, fv = fit(0), fit(1)
    uvof = lambda x, z: struct.pack("<2e", fu[0] * x + fu[1] * z + fu[2], fv[0] * x + fv[1] * z + fv[2])
    raw0 = data["vertices"][used[0]]
    bit = (struct.unpack_from("<e", raw0, 6)[0], raw0[15] / 127.5 - 1, raw0[19] / 127.5 - 1)

    B = BOWL
    edge = lambda t: math.sqrt(max(0.0, 1.0 - abs(t) ** B["roll"]))
    # the T-60 front is bumpy and has gaps: ride on the highest point within 2 units, so the plate stays smooth and never sinks in
    def surf(x, z):
        got = [f for f in (tfront(x + a, z + b) for a in (-2.0, 0.0, 2.0) for b in (-2.0, 0.0, 2.0)) if f is not None]
        return max(got) if got else 0.0
    half = lambda z: B["half"]
    grid, V = [], []
    for j in range(B["nv"]):
        w = j / (B["nv"] - 1)
        z = B["z0"] + (B["z1"] - B["z0"]) * w
        wd = min(half(z), 16.0)
        for i in range(B["nu"]):
            u = -1.0 + 2.0 * i / (B["nu"] - 1)
            x = u * wd
            f = surf(x, z)
            y = f + B["base"] + B["bulge"] * edge(u) * edge(2 * w - 1)
            V.append((x, y, z))
    T = []
    for j in range(B["nv"] - 1):
        for i in range(B["nu"] - 1):
            a = j * B["nu"] + i
            for tri in ((a, a + 1, a + B["nu"]), (a + 1, a + B["nu"] + 1, a + B["nu"])):
                P = [V[k] for k in tri]
                n = cross(sub(P[1], P[0]), sub(P[2], P[0]))
                T.append(tri if n[1] > 0 else (tri[0], tri[2], tri[1]))
    dirb = lambda p, d: unit(sub(to_bone(tuple(p[m] + d[m] for m in range(3))), to_bone(p)))
    plate = [(to_bone(p), uvof(p[0], p[2]), dirb(p, (0.0, 1.0, 0.0)), dirb(p, (1.0, 0.0, 0.0)), bit) for p in V]
    plate = facing_normals(plate, T)
    verts, tris = plate, list(T)
    for (su, sw) in B["studs"]:
        z = B["z0"] + (B["z1"] - B["z0"]) * sw
        x = su * min(half(z), 16.0)
        w_ = sw
        y = surf(x, z) + B["base"] + B["bulge"] * edge(su) * edge(2 * w_ - 1) - 0.2
        c0 = (x, y, z)
        r, h, k = B["stud_r"], B["stud_h"], 8
        uv = uvof(x, z)
        ring = [(math.cos(2 * math.pi * m / k), math.sin(2 * math.pi * m / k)) for m in range(k)]
        pt = lambda c, d, hh, sc=1.0: (c0[0] + r * c * sc, c0[1] + hh, c0[2] + r * d * sc)
        n0 = len(verts)
        for hh, sc in ((0.0, 1.0), (h, 1.0)):
            for c, d in ring:
                p = pt(c, d, hh, sc)
                verts.append((to_bone(p), uv, dirb(p, (c, 0.0, d)), dirb(p, (1.0, 0.0, 0.0)), bit))
        cap0 = len(verts)
        for c, d in ring:
            p = pt(c, d, h, 0.8)
            verts.append((to_bone(p), uv, dirb(p, (0.0, 1.0, 0.0)), dirb(p, (1.0, 0.0, 0.0)), bit))
        pc = (c0[0], c0[1] + h, c0[2])
        verts.append((to_bone(pc), uv, dirb(pc, (0.0, 1.0, 0.0)), dirb(pc, (1.0, 0.0, 0.0)), bit))
        centre = (c0[0], c0[1] + h / 2, c0[2])
        raw = []
        for m in range(k):
            a, b = n0 + m, n0 + (m + 1) % k
            raw += [(a, b, a + k), (b, b + k, a + k), (cap0 + m, cap0 + (m + 1) % k, cap0 + k)]
        for tri in raw:
            P = [verts[q][0] for q in tri]
            nr = cross(sub(P[1], P[0]), sub(P[2], P[0]))
            cen = [sum(pp[m] for pp in P) / 3 - to_bone(centre)[m] for m in range(3)]
            tris.append(tri if sum(x_ * y_ for x_, y_ in zip(nr, cen)) >= 0 else (tri[0], tri[2], tri[1]))
    if DEBUG_BOWL:
        for j in range(B["nv"]):
            row = V[j * B["nu"]:(j + 1) * B["nu"]]
            print("z %.0f half %.1f y(mid) %.1f y(edge) %.1f" % (row[0][2], row[-1][0], row[B["nu"] // 2][1], row[0][1]))
    return verts, tris, data["shader"], src


def front_of(points, tris, cell=2.0):
    """A function (x, z) -> the plate's frontmost y there (None where it does not reach), by a 2-unit grid over its triangles."""
    import collections
    grid = collections.defaultdict(list)
    T = [[points[i] for i in t] for t in tris]
    for tr in T:
        for gx in range(int(min(p[0] for p in tr) // cell), int(max(p[0] for p in tr) // cell) + 1):
            for gz in range(int(min(p[2] for p in tr) // cell), int(max(p[2] for p in tr) // cell) + 1):
                grid[(gx, gz)].append(tr)

    def front(x, z):
        best = None
        for tr in grid.get((int(x // cell), int(z // cell)), []):
            (ax, _, az), (bx, _, bz), (cx, _, cz) = tr
            d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9:
                continue
            l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d
            l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d
            if min(l1, l2, 1 - l1 - l2) < 0:
                continue
            y = l1 * tr[0][1] + l2 * tr[1][1] + (1 - l1 - l2) * tr[2][1]
            best = y if best is None else max(best, y)
        return best
    return front


def chop(blocks, names, shape, remove, which=0):
    """Take the triangles `remove` (indices) out of a vanilla BSSubIndexTriShape block by collapsing each to a point (all three
    indices the same vertex): it draws nothing, and the triangle count, sizes and segment data stay exactly as the game wrote them
    (this body's segments are not the simple all-in-the-last pattern writesuper.py's chop handles)."""
    at = [i for i, n in enumerate(names) if n == "BSSubIndexTriShape"][which]
    b = bytearray(blocks[at])
    ntris, = struct.unpack_from("<I", b, NODE_HEAD + 36)
    nverts, size = struct.unpack_from("<HI", b, NODE_HEAD + 40)
    desc, = struct.unpack_from("<Q", b, NODE_HEAD + 28)
    first = NODE_HEAD + 46
    faces = first + nverts * (desc & 0xF) * 4
    if faces + ntris * 6 != first + size:
        raise SystemExit("FAIL: the shape block is not laid out as expected")
    old = [struct.unpack_from("<3H", b, faces + 6 * i) for i in range(ntris)]
    if old != [tuple(t) for t in shape["tris"]]:
        raise SystemExit("FAIL: the triangles are not the ones the preview reads")
    for i in remove:
        struct.pack_into("<3H", b, faces + 6 * i, old[i][0], old[i][0], old[i][0])
    blocks[at] = bytes(b)
    return at


def facing_normals(verts, tris):
    """Replace each vertex normal with the area-weighted normal of its triangles (kept on the side of the old one), and the tangent with the old one made square to it."""
    acc = [[0.0, 0.0, 0.0] for _ in verts]
    for a, b, c in tris:
        u, v = sub(verts[b][0], verts[a][0]), sub(verts[c][0], verts[a][0])
        f = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        for i in (a, b, c):
            for k in range(3):
                acc[i][k] += f[k]
    out = []
    for (p0, uv, n, t, bit), f in zip(verts, acc):
        length = math.sqrt(sum(x * x for x in f))
        if length < 1e-9:
            out.append((p0, uv, n, t, bit))
            continue
        f = [x / length for x in f]
        if sum(x * y for x, y in zip(f, n)) < 0:
            f = [-x for x in f]
        d = sum(x * y for x, y in zip(t, f))
        t2 = [x - d * y for x, y in zip(t, f)]
        tl = math.sqrt(sum(x * x for x in t2))
        t2 = tuple(x / tl for x in t2) if tl > 1e-6 else t
        out.append((p0, uv, tuple(f), t2, bit))
    return out


def clip_planes(verts, tris, planes):
    """Cut a skinned mesh along planes, keeping the side where n.p <= d for every (n, d), with new vertices on the planes
    (position, uv, normal, tangent and bitangent bits all blended), so the edge is straight instead of following the triangles."""
    def lerp(a, b, t):
        pos = tuple(a[0][i] + (b[0][i] - a[0][i]) * t for i in range(3))
        uv = struct.pack("<2e", *(struct.unpack("<e", a[1][2 * k:2 * k + 2])[0] * (1 - t) + struct.unpack("<e", b[1][2 * k:2 * k + 2])[0] * t
                                   for k in range(2)))
        mix = lambda u, w: unit(tuple(u[i] + (w[i] - u[i]) * t for i in range(3)))
        return (pos, uv, mix(a[2], b[2]), mix(a[3], b[3]), tuple(a[4][i] + (b[4][i] - a[4][i]) * t for i in range(3)))
    verts, tris = list(verts), list(tris)
    for n, d in planes:
        dist = lambda v: sum(n[i] * v[0][i] for i in range(3)) - d
        out, cut = [], {}

        def mid(i, j):
            key = (min(i, j), max(i, j))
            if key not in cut:
                di, dj = dist(verts[i]), dist(verts[j])
                verts.append(lerp(verts[i], verts[j], di / (di - dj)))
                cut[key] = len(verts) - 1
            return cut[key]
        for tri in tris:
            poly = []
            for k in range(3):
                i, j = tri[k], tri[(k + 1) % 3]
                ins_i, ins_j = dist(verts[i]) <= 0, dist(verts[j]) <= 0
                if ins_i:
                    poly.append(i)
                if ins_i != ins_j:
                    poly.append(mid(i, j))
            out += [(poly[0], poly[k], poly[k + 1]) for k in range(1, len(poly) - 1)]
        tris = out
    used = sorted({i for t in tris for i in t})
    where = {i: k for k, i in enumerate(used)}
    return [verts[i] for i in used], [tuple(where[i] for i in t) for t in tris]


def cut_out(verts, tris, region):
    """Remove the convex region (n.p <= d for every (n, d)): the mesh outside it, as one piece per face, each cut clean on its planes."""
    out_v, out_t = [], []
    for j in range(len(region)):
        planes = list(region[:j]) + [(tuple(-c for c in region[j][0]), -region[j][1])]
        v, t = clip_planes(verts, tris, planes)
        out_t += [tuple(i + len(out_v) for i in tri) for tri in t]
        out_v += v
    return out_v, out_t


def oval_region(h, side):
    """The planes of a prism along x: an oval in (y, z) around (h.y, h.z), for the side (+1 or -1) beyond |x| = h.x."""
    region = [((-side, 0, 0), -h["x"])]
    n = h["sides"]
    pts = [(h["y"] + h["a"] * math.cos(2 * math.pi * k / n), h["z"] + h["b"] * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        (y0, z0), (y1, z1) = pts[k], pts[(k + 1) % n]
        ny, nz = z1 - z0, -(y1 - y0)
        r = math.hypot(ny, nz)
        ny, nz = ny / r, nz / r
        region.append(((0, ny, nz), ny * y0 + nz * z0))
    return region


PLATE_PART = 1                             # loose part 1 of the body shape: the front chest plate (the slab across the chest, owner outline 2026-12-19)
PLATE_UV = dict(u0=0.53, v0=0.40, k=0.22)
# The plate's front band (v < 0.3 in the T-60 texture) is laid over the sentry's own breastplate island of SentryArms_d (lower left: rivet collar, stitched
# pocket, vent slats, centre port; u .02-.31, v .74-.995) so it carries that detail (owner, 2026-12-19). The rest of the plate keeps the flat panel above.
BAND_V = 0.3
BAND_UV = dict(u0=0.03, ku=0.27, v0=0.755, kv=0.235)   # island span across the plate (x) and down it (z)  # the plate's T-60 texture coordinates (0..1) are squeezed into a flat armor panel of SentryArms_d (u .53-.75, v .40-.58)


def retex_plate(meshes, body_path, posed_shape, parts, to_b):
    """The T-60 front plate (PLATE_PART) as its own shape with the sentry arm shader: same geometry, same skin bone, its texture
    coordinates remapped onto a flat panel of the sentry's own texture. Returns vertices, triangles, shader block, source nif, and
    the plate's triangles (to be collapsed in the T-60 body shape)."""
    body = Nif(body_path)
    data = shape_data(body, "PA_T60_Body:0")
    src = Nif(os.path.join(meshes, "actors/robot/parts/armleftsentryarmor.nif"))
    sh, = list(src.shapes())
    shader_at = shape_data(src, sh["name"])["shader"]
    tris = [tuple(t) for t in parts[PLATE_PART]]
    where, verts = {}, []
    # the front band is laid on the breastplate island by where it stands (x across, z up), not by the T-60 unwrap, which is not
    # the same on the two halves (owner, 2026-12-19: wonky on the suit's right); the rest of the plate keeps the flat panel
    band = {i for t in tris for i in t if struct.unpack_from("<2e", data["vertices"][i], 8)[1] < BAND_V}
    xs = [posed_shape["verts"][i][0] for i in band]
    zs = [posed_shape["verts"][i][2] for i in band]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    for t in tris:
        for i in t:
            if i in where:
                continue
            where[i] = len(verts)
            raw = data["vertices"][i]
            u, v = struct.unpack_from("<2e", raw, 8)
            p = posed_shape["verts"][i]
            if i in band:
                uv = struct.pack("<2e", BAND_UV["u0"] + (p[0] - x0) / (x1 - x0) * BAND_UV["ku"],
                                 BAND_UV["v0"] + (z1 - p[2]) / (z1 - z0) * BAND_UV["kv"])
            else:
                uv = struct.pack("<2e", PLATE_UV["u0"] + u * PLATE_UV["k"], PLATE_UV["v0"] + v * PLATE_UV["k"])
            bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
            verts.append((to_b(p), uv, val(raw[12:15]), val(raw[16:19]), bit))
    return verts, [tuple(where[i] for i in t) for t in tris], shader_at, src, tris


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("--piece", choices=tuple(ARMS) + tuple(LEGS) + ("body", "helm"), default="larm")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, PA)
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    skel_s = place["skeleton"](os.path.join(meshes, "actors/robot/characterassets/skeletonsentrybodypart.nif"))
    mock["PA"] = pa + "/"
    shapes = []                                          # (tag, vertices, triangles, source nif, shader block)
    remove = set()
    if args.piece == "body":
        model, bone = BODY, "Chest"
        posed = next(q for q in place["posed"](os.path.join(meshes, model), bones) if q["name"] == "PA_T60_Body:0")
        parts = loose_parts(posed)
        index = {tuple(t): i for i, t in enumerate(posed["tris"])}
        # the plate lies over the T-60's chest front instead of cutting into it: nothing of the T-60 is cut except the chest handles,
        # and every plate vertex is held GAP in front of the T-60 surface under it (owner, 2026-12-18: the cut left jagged sides)
        fronts = [t for k, part in enumerate(parts) if k not in HANDLES and k != BACK_PART for t in part
                  if sum(posed["verts"][a][1] for a in t) / 3 > 0]
        tfront = front_of(posed["verts"], fronts)
        for k in HANDLES:
            for t in parts[k]:
                remove.add(index[tuple(t)])
        print("T-60 triangles removed: %d (the handles)" % len(remove))

        def conform(pt):
            f = tfront(pt[0], pt[2])
            return (pt[0], max(pt[1], f + PLATE["gap"]), pt[2]) if f is not None else pt
        if CHEST == "retex":
            v, t, shader_at, src, gone = retex_plate(meshes, os.path.join(meshes, model), posed, parts, lambda p: place["to_bone"](bones[bone], p))
            shapes.append(("PAXSentryChest:0", v, t, src, shader_at))
            for tri in gone:
                remove.add(index[tuple(tri)])
            print("T-60 plate triangles moved to the sentry texture: %d" % len(gone))
        elif CHEST == "bowl":
            v, t, shader_at, src = bowl(meshes, tfront, lambda p: place["to_bone"](bones[bone], p))
            shapes.append(("PAXSentryChest:0", v, t, src, shader_at))
        else:
            fn_p, src, sh, tris = top_map(meshes, tfront) if CHEST == "top" else plate_map(meshes)
            v, t, shader_at = carried(src, sh, tris, lambda q: place["to_bone"](bones[bone], conform(fn_p(q))))
            shapes.append(("PAXSentryChest:0", facing_normals(v, t), t, src, shader_at))
    elif args.piece == "helm":
        model, bone = HELMET, "HEAD"
        src = Nif(os.path.join(meshes, CAP))
        cap_world = []
        for k, q in enumerate(s_ for s_ in src.shapes() if s_["name"].startswith("HelmetSentryBotCowl")):
            world = lambda p: tuple(p[i] * CAPSET["scale"] + CAPSET["at"][i] for i in range(3))
            v, t, shader_at = carried(src, q, q["tris"], world)
            v, t = clip_planes(v, t, CAPSET["planes"])
            for side in (1, -1):
                v, t = cut_out(v, t, oval_region(CAPSET["hole"], side))
            cap_world += [[v[i][0] for i in tri] for tri in t]
            to_b = lambda p: place["to_bone"](bones[bone], p)
            v = [(to_b(a[0]), a[1], unit(sub(to_b(tuple(a[0][i] + a[2][i] for i in range(3))), to_b(a[0]))),
                  unit(sub(to_b(tuple(a[0][i] + a[3][i] for i in range(3))), to_b(a[0]))), a[4]) for a in v]
            shapes.append(("PAXSentryCap:%d" % k, v, t, src, shader_at))
        # the little T-60 bumps on the brow (the two studs and the hex bolt) would poke through the cap: they come off (owner, 2026-12-18)
        shell = next(q for q in place["posed"](os.path.join(meshes, model), bones) if q["name"] == "PA_T60_Helmet:0")
        bumps = [p for p in loose_parts(shell) if len(p) < 60 and all(w[1] > 5.0 and 147.0 < w[2] < 152.0
                                                                       for w in (shell["verts"][i] for t in p for i in t))]
        if len(bumps) != 6:
            raise SystemExit("FAIL: found %d brow bumps, expected 6" % len(bumps))
        index = {tuple(t): i for i, t in enumerate(shell["tris"])}
        remove = [index[tuple(t)] for p in bumps for t in p]

        def top(tris, x, y):
            best = None
            for P in tris:
                if max(w[0] for w in P) < x or min(w[0] for w in P) > x or max(w[1] for w in P) < y or min(w[1] for w in P) > y:
                    continue
                (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = P
                d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                if abs(d) < 1e-9:
                    continue
                a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
                b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
                if min(a, b, 1 - a - b) < -1e-9:
                    continue
                z = a * z0 + b * z1 + (1 - a - b) * z2
                best = z if best is None or z > best else best
            return best
        # where the T-60 shell reaches the cap's surface it shows through as rust-orange slivers: the shell triangles there come off,
        # and the cap's own surface (it covers every one of those spots) stands in (owner, 2026-12-18)
        shell_tris = [[shell["verts"][i] for i in tri] for tri in shell["tris"]]
        cut = 0
        for n, P in enumerate(shell_tris):
            if n in remove:
                continue
            cx, cy = sum(w[0] for w in P) / 3, sum(w[1] for w in P) / 3
            if cy < -1.0 or abs(cx) > 6.5 or cy > 6.0:
                continue
            c, t = top(cap_world, cx, cy), top(shell_tris, cx, cy)
            if c is not None and t is not None and t > c - 2.5 and min(w[2] for w in P) > 145:
                remove.append(n)
                cut += 1
        print("T-60 triangles removed under the cap: %d" % cut)
    elif args.piece in LEGS:
        model, bone = LEGS[args.piece][:2]
        fn_s, src = leg_map(args.piece)
        # the silver loop on the front of the T-60 ankle (the one 78-triangle part there) comes off (owner, 2026-12-18)
        leg_sh = next(iter(Nif(os.path.join(meshes, model)).shapes()))
        lv = lambda p: [leg_sh["verts"][i] for t in p for i in t]
        loop = [p for p in loose_parts(leg_sh) if (len(p) == 78 and all(10.0 < v[1] < 14.5 for v in lv(p)))
                or (len(p) == 172 and all(-36.0 < v[2] < -22.0 and 0.5 < v[1] < 12.0 for v in lv(p)))]
        if len(loop) != 2:
            raise SystemExit("FAIL: did not find the ankle loop")
        remove = [leg_sh["tris"].index(t) for p in loop for t in p]
        for k, q in enumerate(src.shapes()):
            v, t, shader_at = carried(src, q, q["tris"], lambda p, f=fn_s: place["to_bone"](bones[bone], f(p)))
            shapes.append(("PAXSentryLeg:%d" % k, v, t, src, shader_at))
    else:
        model, L, word, _ = ARMS[args.piece]
        bone = L + "Arm_ForeArm1"
        fn, src, sh, mine = sleeve_map(meshes, bones, skel_s, args.piece)
        sleeve = [t for p in mine for t in p]
        v, t, shader_at = carried(src, sh, sleeve, fn)
        shapes.append(("PAXSentryArm:0", v, t, src, shader_at))
        if args.piece == "larm":
            man = Nif(os.path.join(meshes, MANHOLE))
            fn_m = shield_map(bones, bone)
            for k, q in enumerate(man.shapes()):
                if k not in MANHOLE_SHAPES:
                    continue
                v, t, shader_at = carried(man, q, q["tris"], fn_m)
                # some of the source's lid triangles wind the wrong way, which left a hole in the middle: face every one away from the middle
                zm = (max(u[2] for u in q["verts"]) + min(u[2] for u in q["verts"])) / 2
                mid_o = fn_m((0.0, 0.0, zm))
                fixed = []
                for tri in t:
                    P = [v[x][0] for x in tri]
                    nr = cross(sub(P[1], P[0]), sub(P[2], P[0]))
                    cen = [sum(pt[c] for pt in P) / 3 - mid_o[c] for c in range(3)]
                    fixed.append(tri if sum(x * y for x, y in zip(nr, cen)) >= 0 else (tri[0], tri[2], tri[1]))
                t = fixed
                wv, wt = lid_wall(man, q, fn_m, len(v))
                v, t = v + wv, t + wt
                bv, bt = lid_bolts(man, q, fn_m, len(v))
                v, t = v + bv, t + bt
                shapes.append(("PAXManhole:%d" % k, v, t, man, shader_at))
    for tag, v, t, *_ in shapes:
        if len(v) > 65535:
            raise SystemExit("too many vertices in " + tag)

    body = Nif(os.path.join(meshes, model))
    blocks = [bytes(block_of(body, i)) for i in range(len(body.blocks))]
    names = [b[0] for b in body.blocks]
    strings = list(body.strings)
    kept = len(blocks)
    shape_flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    node = next(i for i in range(kept) if names[i] in NODES and body.av_object(i)[0] == bone)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    added = []

    def add_lit(tag, verts_, tris_, srcn, at_):
        shader = bytearray(block_of(srcn, at_))
        textures = struct.unpack_from("<i", shader, 40)[0]
        if (textures >= 0 and srcn.blocks[textures][0] != "BSShaderTextureSet") or \
                struct.unpack_from("<Ii", shader, 8) != (0, -1):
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
               ("BSSkin::Instance", ints(0, first + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
               ("BSSkin::BoneData", struct.pack("<I17f", 1, *centre, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
               ("BSLightingShaderProperty", bytes(shader))]
        if textures >= 0:
            new.append(("BSShaderTextureSet", bytes(block_of(srcn, textures))))
        for kind, b_ in new:
            names.append(kind)
            blocks.append(b_)
        added.append(first)

    for tag, v, t, srcn, at_ in shapes:
        add_lit(tag, v, t, srcn, at_)

    cut_block = None
    if remove:
        if args.piece == "helm":
            cut_block = chop(blocks, names, next(q for q in body.shapes() if q["name"] == "PA_T60_Helmet:0"), remove, which=1)
        elif args.piece in LEGS:
            cut_block = chop(blocks, names, next(iter(body.shapes())), remove, which=0)
        else:
            cut_block = chop(blocks, names, next(q for q in body.shapes() if q["name"] == "PA_T60_Body:0"), remove, which=1)
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("the root node is not laid out as expected")
    children = struct.unpack_from("<%di" % count, root, at + 4) + tuple(added)
    blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

    (before, after), _ = header_parts(body.d)
    types = list(dict.fromkeys(names))
    out = bytearray(before + struct.pack("<I", len(blocks)) + after)
    out += struct.pack("<H", len(types))
    for t_ in types:
        out += struct.pack("<I", len(t_)) + t_.encode()
    out += struct.pack("<%dH" % len(names), *(types.index(t_) for t_ in names))
    out += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    out += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        out += struct.pack("<I", len(s)) + s.encode("latin1")
    out += struct.pack("<I", 0)
    for b in blocks:
        out += b
    end = body.blocks[-1][1] + body.blocks[-1][2]
    out += body.d[end:]
    with open(args.out, "xb") as fh:
        fh.write(out)

    check = Nif(args.out)
    for i in range(1, kept):
        if i != cut_block and bytes(block_of(check, i)) != bytes(block_of(body, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    originals = place["posed"](os.path.join(meshes, model), bones)
    posed = place["posed"](args.out, bones)
    if len(posed) != len(originals) + len(shapes) or any(q["bones"] != [bone] for q in posed[-len(shapes):]):
        raise SystemExit("FAIL: the added shapes do not read back")
    print("%s: %s on %s; wrote %s, %d bytes; reads back" % (
        args.piece, ", ".join("%s %dv/%dt" % (tag, len(v), len(t)) for tag, v, t, *_ in shapes), bone, args.out, len(out)))


if __name__ == "__main__":
    main()
