#!/usr/bin/env python3
"""Mock up Dark Whisperer on the T-60 or the X-01 (flat colours; no game model is written). Standard library only.

  python3 -I mockup_whisperer.py [OUTDIR] [--frame t60|x1|both] [--look plain|bones] [--tusk-scale S] [--tusk-up U]

Reads the power armor pieces from the build's extracted folder (~/Games/pax-build/extracted, made by build/build.sh)
and the Far Harbor whale tusks from work/whisperer/meshes (extract dlc03/setdressing/whalebones/ from
"DLCCoast - Main.ba2" with baunpack). Draws whisperer_<frame>_<look>.png (six views).
Coordinates: X to the wearer's right, Y forward, Z up. The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
nifpreview = runpy.run_path(os.path.join(HERE, "nifpreview.py"))
Nif, render, loose_parts = nifpreview["Nif"], nifpreview["render"], nifpreview["loose_parts"]
COLOURS = nifpreview["COLOURS"]
place = runpy.run_path(os.path.join(HERE, "placeshield.py"))

PA = os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/powerarmor/characterassets/")
WHALE = os.path.join(REPO, "work/whisperer/meshes/dlc03/setdressing/whalebones/")
SUIT, FRAME, BONE, SKULL = 1, 2, 3, 4
# The brahmin cranium's eye sockets (model space, read off ruler renders): on the sides, about +-9.3 from the middle,
# 3 units across, at the same height and distance from the back; the pivot is the midpoint between them.
ORBITS_MID = (-34.625, 6.8, 19.2)
ORBIT_HALF_GAP = 9.3
BRAHMILUFF = os.path.join(REPO, "work/whisperer/meshes/actors/dlc04/brahmiluff/lbrahmiluffhorns01.nif")   # a pair: the left head's two horns
SMALL = os.path.join(REPO, "work/whisperer/meshes/actors/brahmin/characterassets/brahminhorns01l.nif")    # three loose horns (163, 107, 71 tris)
BRAHMIN = os.path.expanduser("~/Games/pax-build/extracted/meshes/setdressing/brahminskull/brahmincranium.nif")


def sub(a, b): return tuple(a[k] - b[k] for k in range(3))
def add(a, b): return tuple(a[k] + b[k] for k in range(3))
def mul(a, s): return tuple(c * s for c in a)
def dot(a, b): return sum(a[k] * b[k] for k in range(3))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return tuple(c / n for c in a)


def shape_of(verts, tris):
    return {"verts": verts, "tris": tris, "weights": [], "bones": []}


def whole(path, kind):
    """One bone of a tusk model as (verts, tris), in the model's own space. The model holds two bones:
    a long curved one (the biggest loose part, `curve`) and a straight tusk broken in two (the rest, `straight`)."""
    q = next(iter(Nif(path).shapes()))
    parts = sorted(loose_parts(q), key=len, reverse=True)
    if kind.startswith("horn"):                  # the brahmin cranium: part 0 is the skull, 1 and 3 the side horns, 2 a centre spike
        chosen = parts[int(kind[4:])]
    else:
        chosen = parts[0] if kind == "curve" else [t for g in parts[1:] for t in g]
    ids = sorted({i for t in chosen for i in t})
    at = {v: n for n, v in enumerate(ids)}
    return [q["verts"][i] for i in ids], [tuple(at[i] for i in t) for t in chosen]


def bounds(shapes):
    vs = [v for q in shapes for v in q["verts"]]
    return tuple(min(v[k] for v in vs) for k in range(3)), tuple(max(v[k] for v in vs) for k in range(3))


def principal(verts):
    """The long axis of a point cloud (power iteration on its covariance) and its centre."""
    c = tuple(sum(v[k] for v in verts) / len(verts) for k in range(3))
    cov = [[sum((v[i] - c[i]) * (v[j] - c[j]) for v in verts) for j in range(3)] for i in range(3)]
    a = (1.0, 0.3, 0.2)
    for _ in range(60):
        a = norm(tuple(sum(cov[i][j] * a[j] for j in range(3)) for i in range(3)))
    return c, a


def rotation_to(a, b):
    """Rows of the rotation that turns unit a onto unit b."""
    v, c = cross(a, b), dot(a, b)
    if c < -0.9999:
        return [[-1, 0, 0], [0, -1, 0], [0, 0, 1]]
    k = 1.0 / (1.0 + c)
    return [[v[0] * v[0] * k + c, v[0] * v[1] * k - v[2], v[0] * v[2] * k + v[1]],
            [v[1] * v[0] * k + v[2], v[1] * v[1] * k + c, v[1] * v[2] * k - v[0]],
            [v[2] * v[0] * k - v[1], v[2] * v[1] * k + v[0], v[2] * v[2] * k + c]]


def tusk(path, base, direction, length, kind="straight", bend=None, thick=1.0):
    """The tusk scaled to `length`, its thick end at `base`, its tip along `direction`."""
    verts, tris = whole(path, kind)
    c, a = principal(verts)
    lo = min(dot(sub(v, c), a) for v in verts)
    hi = max(dot(sub(v, c), a) for v in verts)
    # thick end: the end whose cross-section is wider
    def width(sel):
        pts = [v for v in verts if sel(dot(sub(v, c), a))]
        return sum(math.sqrt(max(0.0, dot(sub(v, c), sub(v, c)) - dot(sub(v, c), a) ** 2)) for v in pts) / max(1, len(pts))
    mid = (lo + hi) / 2
    def knob(lo_end):
        """Spread of the outer fifth at one end: the jaw's joint end (a knob) spreads more than its pointed end."""
        sl = [v for v in verts if (dot(sub(v, c), a) <= lo + (hi - lo) * 0.15 if lo_end else dot(sub(v, c), a) >= hi - (hi - lo) * 0.15)]
        m = tuple(sum(v[k] for v in sl) / len(sl) for k in range(3))
        return sum(math.dist(v, m) for v in sl) / len(sl)
    if kind == "curve":
        flip = knob(True) > knob(False)          # the root is the knob end; flip if the knob is at the low end
        flip = not flip
    else:
        flip = width(lambda t: t < mid) < width(lambda t: t > mid)
    if flip:
        a = mul(a, -1.0)
        lo, hi = -hi, -lo
    s = length / (hi - lo)
    R = rotation_to(a, norm(direction))
    if bend is not None:
        # roll about the axis so the curve bows toward `bend`: the bow is where the far-from-axis vertices sit
        axis = norm(direction)
        def turned(v):
            d = sub(v, c)
            return tuple(sum(R[i][j] * d[j] for j in range(3)) for i in range(3))
        pts = [turned(v) for v in verts]
        farthest = max(pts, key=lambda d: dot(d, d) - dot(d, axis) ** 2)
        now = norm(sub(farthest, mul(axis, dot(farthest, axis))))
        want = norm(sub(bend, mul(axis, dot(bend, axis))))
        ang = math.atan2(dot(cross(now, want), axis), dot(now, want))
        ca, sa = math.cos(ang), math.sin(ang)
        K = [[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]]
        Rr = [[(1 if i == j else 0) + sa * K[i][j] + (1 - ca) * sum(K[i][k] * K[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        R = [[sum(Rr[i][k] * R[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    out = []
    for v in verts:
        d = sub(v, c)
        d = tuple(sum(R[i][j] * d[j] for j in range(3)) for i in range(3))
        if thick != 1.0:                                   # fatter across the axis only (the curved bone is a thin rib)
            along = dot(d, norm(direction))
            d = add(mul(norm(direction), along), mul(sub(d, mul(norm(direction), along)), thick))
        d = add(d, mul(norm(direction), -lo))
        out.append(add(base, mul(d, s)))
    return out, tris


def horn_on(path, kind, base, tangent, tipward, length, thick=1.0):
    """A curled horn with its cut root end at `base`, the root running off along `tangent` (the root face is flat to it),
    and the curl turned so the tip ends up toward `tipward`. `length` is the horn's overall reach."""
    verts, tris = whole(path, kind)
    c, a = principal(verts)
    t = [dot(sub(v, c), a) for v in verts]
    lo, hi = min(t), max(t)
    def spread(sel):
        pts = [v for v, u in zip(verts, t) if sel(u)]
        m = tuple(sum(v[k] for v in pts) / len(pts) for k in range(3))
        return sum(math.dist(v, m) for v in pts) / len(pts)
    root_low = spread(lambda u: u <= lo + (hi - lo) * 0.15) > spread(lambda u: u >= hi - (hi - lo) * 0.15)
    sgn = 1.0 if root_low else -1.0
    def end(f, which):          # centroid of the vertices within fraction f of the root (which=0) or tip (which=1) end
        def depth(u):
            p = (u - lo) / (hi - lo)
            return p if root_low == (which == 0) else 1.0 - p
        sel = [v for v, u in zip(verts, t) if depth(u) <= f]
        return tuple(sum(v[k] for v in sel) / len(sel) for k in range(3))
    root = end(0.06, 0)
    ahead = end(0.2, 0)
    tip = end(0.06, 1)
    tan = norm(sub(ahead, root))
    R = rotation_to(tan, norm(tangent))
    def turn(R, d): return tuple(sum(R[i][j] * d[j] for j in range(3)) for i in range(3))
    axis = norm(tangent)
    tipv = turn(R, sub(tip, root))
    now = norm(sub(tipv, mul(axis, dot(tipv, axis))))
    want = norm(sub(tipward, mul(axis, dot(tipward, axis))))
    ang = math.atan2(dot(cross(now, want), axis), dot(now, want))
    ca, sa = math.cos(ang), math.sin(ang)
    K = [[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]]
    Rr = [[(1 if i == j else 0) + sa * K[i][j] + (1 - ca) * sum(K[i][k] * K[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    R = [[sum(Rr[i][k] * R[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    reach = math.sqrt(max(dot(sub(v, root), sub(v, root)) for v in verts))
    s = length / reach
    out = []
    for v in verts:
        d = turn(R, sub(v, root))
        if thick != 1.0:
            al = dot(d, axis)
            d = add(mul(axis, al), mul(sub(d, mul(axis, al)), thick))
        out.append(add(base, mul(d, s)))
    return out, tris


TAXI = "/home/deck/Games/pax-build/extracted/meshes/setdressing/taxidermy/taxidermyradstag01.nif"      # two mounted radstag heads, antlers fused to the head


def antler_on(side, base, direction, length, cut=38.0, part=0):
    """One radstag antler (the taxidermy head cut off below z=`cut`; `side` +1/-1 picks the head's own left/right antler),
    its root centred on `base`, its main stem turned along `direction`, `length` long."""
    q = next(iter(Nif(TAXI).shapes()))
    head = sorted(loose_parts(q), key=len, reverse=True)[part]
    xs = [q["verts"][i][0] for t in head for i in t]
    mid = (min(xs) + max(xs)) / 2
    keep = [t for t in head if sum(q["verts"][i][2] for i in t) / 3 > cut and (sum(q["verts"][i][0] for i in t) / 3 - mid) * side > 0]
    got = sorted(loose_parts({"verts": q["verts"], "tris": keep, **{k: v for k, v in q.items() if k not in ("verts", "tris")}}), key=len, reverse=True)
    keep = [t for g in got for t in g]
    ids = sorted({i for t in keep for i in t})
    at = {v: n for n, v in enumerate(ids)}
    verts = [q["verts"][i] for i in ids]
    zs = sorted(v[2] for v in verts)
    root = [v for v in verts if v[2] <= zs[len(zs) // 10]]
    r = tuple(sum(v[k] for v in root) / len(root) for k in range(3))
    tops = [v for v in verts if v[2] >= zs[-len(zs) // 10]]
    tp = tuple(sum(v[k] for v in tops) / len(tops) for k in range(3))
    stem = norm(sub(tp, r))
    R = rotation_to(stem, norm(direction))
    sc = length / math.dist(tp, r)
    out = []
    for v in verts:
        d = sub(v, r)
        d = tuple(sum(R[i][j] * d[j] for j in range(3)) for i in range(3))
        out.append(add(base, mul(d, sc)))
    return out, [tuple(at[i] for i in t) for t in keep]


WHALE_SPINE = WHALE + "dlc03whalebonesvertebrae01.nif"      # a whale's spine with its ribs, ribs arching down from it either side


def whale_rib():
    """One whale rib (a middle one of the +X row), as (verts, tris) with its vertebra end at the origin, the arch going out
    along +X and down, and the spine's up along +Z. The same rib is used for every one of the skirt."""
    q = next(s for s in Nif(WHALE_SPINE).shapes() if len(s["verts"]) > 9000)
    ribs = []
    for g in loose_parts(q):
        vs = [q["verts"][i] for i in {i for t in g for i in t}]
        if max(max(v[k] for v in vs) - min(v[k] for v in vs) for k in range(3)) > 80 and sum(v[0] for v in vs) / len(vs) > 0:
            ribs.append((sum(v[1] for v in vs) / len(vs), g))
    ribs.sort(key=lambda r: r[0])
    g = ribs[len(ribs) // 2][1]
    ids = sorted({i for t in g for i in t})
    at_ = {v: n for n, v in enumerate(ids)}
    verts = [q["verts"][i] for i in ids]
    near = sorted(verts, key=lambda v: abs(v[0]))[:max(8, len(verts) // 40)]       # the vertebra end: the vertices nearest the spine
    r = tuple(sum(v[k] for v in near) / len(near) for k in range(3))
    return [sub(v, r) for v in verts], [tuple(at_[i] for i in t) for t in g]


def skirt_path(rx, ry, cy, open_deg, count):
    """Points and outward normals, evenly spaced round the neck rim: an ellipse centred (0, cy), left out from `open_deg` off
    the front, round the back and up the other side (open at the front). The normal is radial, so the ribs fan out
    perpendicular to the ring."""
    a0, a1 = math.radians(open_deg), math.radians(360 - open_deg)
    out = []
    for k in range(count):
        a = a0 + (a1 - a0) * (k + 0.5) / count                # angle from the front (+Y), going round through +X
        x, y = rx * math.sin(a), cy + ry * math.cos(a)
        nx, ny = x / (rx * rx), (y - cy) / (ry * ry)
        out.append(((x, y), (nx, ny)))
    return out


def skirt(pieces, o):
    """The whale ribs as a skirt: roots on the U round the neck (the red line the owner drew on the top view, 2026-12-14),
    each rib arching out and down over the pauldron. Returns (list of (colour, (shape, tris)), {piece: count})."""
    rib, tris = whale_rib()
    tipv = max(rib, key=lambda v: math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2))
    chord = norm(tipv)
    def straightened(k):
        out = []
        for v in rib:
            on = mul(chord, dot(v, chord))
            out.append(add(on, mul(sub(v, on), 1.0 - k)))
        return out
    straight = {k: straightened(k) for k in (0.0, 0.5, 0.7, o.skirt_flat)}
    surface = {n: [v for q in pieces[n] for v in q["verts"] if v[2] > 105] for n in ("body", "larm", "rarm")}
    ca, sa = math.cos(math.radians(o.skirt_tilt)), math.sin(math.radians(o.skirt_tilt))
    made, owners, lost, sizes = [], {}, 0, []
    cells = {}
    for vs_ in surface.values():
        for v in vs_:
            key = (math.floor(v[0] / 1.5), math.floor(v[1] / 1.5))
            if v[2] > cells.get(key, -1e9):
                cells[key] = v[2]
    def plate(px, py):
        """The highest armor within about a cell of (px, py)."""
        cx, cy_ = math.floor(px / 1.5), math.floor(py / 1.5)
        zs = [cells[(cx + i, cy_ + j)] for i in (-1, 0, 1) for j in (-1, 0, 1) if (cx + i, cy_ + j) in cells]
        return max(zs) if zs else None
    for (x, y), (nx, ny) in skirt_path(o.skirt_rx, o.skirt_ry, o.skirt_cy, o.skirt_open, int(o.skirt_count)):
        m = math.hypot(nx, ny)
        nx, ny = nx / m, ny / m
        # snap the root onto the rim: the highest armor along the way out from the line (the pauldron's crest)
        best = None
        for k in range(0, int(o.skirt_crest * 2) + 1):
            px, py = x + nx * k * 0.5, y + ny * k * 0.5
            zs = [top_z(vs, px, py, 3.0) for vs in surface.values()]
            zs = [z for z in zs if z is not None]
            if zs and (best is None or max(zs) > best[2] + 0.01):
                best = (px, py, max(zs))
        if best:
            x, y = best[0], best[1]
        tops = {n: top_z(vs, x, y, 3.0) for n, vs in surface.items()}
        tops = {n: z for n, z in tops.items() if z is not None}
        owner = max(tops, key=tops.get) if tops else "body"
        owners[owner] = owners.get(owner, 0) + 1
        z = (tops[owner] if tops else 135.0) - o.skirt_sink
        ex, ey = (nx, ny, 0.0), ((-ny, nx, 0.0) if x >= 0 else (ny, -nx, 0.0))      # the left half is the right half mirrored, so the slant matches
        everything = [v for vs in surface.values() for v in vs]
        def place(scale, tilt, k=0.0):
            ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            vs = []
            for v in straight[k]:
                a, b, c = v[0] * scale, v[1] * scale, v[2] * scale
                a, c = a * ct + c * st, -a * st + c * ct            # roll outward so the arch follows the slope
                vs.append((x + ex[0] * a + ey[0] * b, y + ex[1] * a + ey[1] * b, z + c))
            return vs

        def rests(vs):
            """The rib's lowest point is still over armor (there is a plate under it) and above that plate's lower edge, so the
            rib lies on the plate and does not poke out past its end."""
            tip = min(vs, key=lambda v: v[2])
            col = [v[2] for v in everything if (v[0] - tip[0]) ** 2 + (v[1] - tip[1]) ** 2 <= 16.0]
            return bool(col) and tip[2] >= min(col) + 3.0

        reach = math.dist((0, 0, 0), tipv) * o.skirt_scale

        def sunk(vs):
            """How many sampled vertices of the rib (past its root) sink into the plate under it."""
            bad = 0
            for v in vs[::3]:
                if math.dist(v, (x, y, z)) < reach * 0.3:
                    continue
                h = plate(v[0], v[1])
                if h is not None and v[2] < h - 1.0:
                    bad += 1
            return bad

        shoulder = abs(nx) > 0.5                                       # the ribs over the pauldrons; the back ones hang on a near-vertical plate
        if shoulder:
            # swing the rib about its anchor by a fixed angle (mirrored left and right; positive = tips toward the front)
            rad = math.atan2(ny, nx)
            extra = o.skirt_yaw_front * max(0.0, min(1.0, (y + 4.0) / 5.0))     # the front ribs (y above about -4) get more swing, full by y = +1
            ang = rad + (1.0 if x >= 0 else -1.0) * math.radians(o.skirt_yaw + extra)
            nx2, ny2 = math.cos(ang), math.sin(ang)
            ex, ey = (nx2, ny2, 0.0), ((-ny2, nx2, 0.0) if x >= 0 else (ny2, -nx2, 0.0))

        if shoulder:
            # the vertebra end stays anchored on the rim; the free end is lifted (the rib rolled outward about its root) until it clears the plate
            reach = math.dist((0, 0, 0), tipv) * o.skirt_scale
            def depth(vs):
                worst = 0.0
                for v in vs[::2]:
                    if math.dist(v, (x, y, z)) < reach * 0.15:        # the anchored end itself is left alone
                        continue
                    h = plate(v[0], v[1])
                    if h is not None:
                        worst = max(worst, h + o.skirt_gap - v[2])
                return worst
            pick = None
            for tilt in range(int(o.skirt_tilt), -91, -2):
                vs = place(o.skirt_scale, tilt, o.skirt_flat)
                d = depth(vs)
                if pick is None or d < pick[0]:
                    pick = (d, vs, tilt)
                if d <= 0.0:
                    break
            verts, rest = pick[1], pick[2]
            if pick[0] <= 0.0:
                for tilt in range(pick[2] + 1, 91):                   # now lower the rib again, a degree at a time, until some part of it meets the plate
                    vs = place(o.skirt_scale, tilt, o.skirt_flat)
                    if depth(vs) > 0.0:
                        break
                    verts, rest = vs, tilt
            if pick[0] <= 0.0:
                # curl the outer half of the rib down, a little more each step, until its end meets the plate (or the rest of the rib would sink)
                def bent(vs, bd):
                    out = []
                    hx, hy = x + ex[0] * reach * 0.5, y + ex[1] * reach * 0.5
                    for v in vs:
                        sx = (v[0] - x) * ex[0] + (v[1] - y) * ex[1]
                        t = sx / reach
                        th = bd * max(0.0, t - 0.5)
                        if th <= 0.0:
                            out.append(v)
                            continue
                        a_ = (v[0] - hx) * ex[0] + (v[1] - hy) * ex[1]
                        c_ = v[2] - z
                        a2, c2 = a_ * math.cos(th) + c_ * math.sin(th), -a_ * math.sin(th) + c_ * math.cos(th)
                        out.append((v[0] + ex[0] * (a2 - a_), v[1] + ex[1] * (a2 - a_), z + c2))
                    return out
                bd = 0.0
                while bd < 4.0:
                    bd += 0.1
                    vs = bent(verts, bd)
                    if depth(vs) > 0.3:
                        break
                    verts_b = vs
                    end = max(vs, key=lambda v: (v[0] - x) * ex[0] + (v[1] - y) * ex[1])
                    h = plate(end[0], end[1])
                    if h is not None and end[2] <= h + o.skirt_gap + 0.5:
                        break
                else:
                    verts_b = verts
                if bd > 0.1:
                    verts = verts_b
                if o.verbose:
                    print('   curl %.1f' % bd, flush=True)
            if o.verbose:
                print("rib (%.1f,%.1f) %s: clears at %d, rests at %d, sunk %.1f" % (x, y, owner, pick[2], rest, pick[0]), flush=True)
            sizes.append(1.0)
        else:
            verts = place(o.skirt_scale, o.skirt_tilt, 0.0)
            sizes.append(1.0)
        sh = shape_of(verts, tris)
        sh["head"] = False
        sh["owner"] = owner
        made.append((BONE, (sh, tris)))
    print("rib size factors:", [round(f, 2) for f in sizes], flush=True)
    if lost:
        print("skirt ribs that still poke past the armor:", lost, flush=True)
    return made, owners


def skull(scale, at, pitch_deg, yaw_deg, horns, xs=1.0):
    """The brahmin cranium (no jaw) as (verts, tris): centred, turned so its snout points forward (+Y), scaled, pitched
    about X (negative tips the snout down), yawed about Z, then moved so its centre sits at `at`."""
    q = next(iter(Nif(BRAHMIN).shapes()))
    parts = sorted(loose_parts(q), key=len, reverse=True)
    chosen = [t for g in (parts if horns else parts[:1]) for t in g]
    ids = sorted({i for t in chosen for i in t})
    at_ = {v: n for n, v in enumerate(ids)}
    verts = [q["verts"][i] for i in ids]
    lo = tuple(min(v[k] for v in verts) for k in range(3))
    hi = tuple(max(v[k] for v in verts) for k in range(3))
    c = ORBITS_MID                                       # pivot: the midpoint of the two eye sockets (measured off rulers, 2026-12-14)
    cp, sp = math.cos(math.radians(pitch_deg)), math.sin(math.radians(pitch_deg))
    cy, sy = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    out = []
    for v in verts:
        x, y, z = v[0] - c[0], v[1] - c[1], v[2] - c[2]
        x, y = -x, -y                                    # the model's snout is toward -Y: turn it half a turn about Z
        y, z = y * cp - z * sp, y * sp + z * cp          # pitch
        x, y = x * cy - y * sy, x * sy + y * cy          # yaw
        out.append((at[0] + scale * xs * x, at[1] + scale * y, at[2] + scale * z))
    return out, [tuple(at_[i] for i in t) for t in chosen]


def top_z(verts, x, y, r=2.5):
    """The highest point of `verts` within r of (x, y) seen from above, or None."""
    zs = [v[2] for v in verts if (v[0] - x) ** 2 + (v[1] - y) ** 2 <= r * r]
    return max(zs) if zs else None


def layout(pieces, o):
    """The whole Whisperer look (owner's layout, 2026-12-14): list of (colour, (shape, tris)); head items carry shape["head"]."""
    out = []

    def add(colour, path, kind, base, direction, length, bend, thick=1.0, head=False):
        v, t = tusk(path, base, direction, length, kind, bend=bend, thick=thick)
        sh = shape_of(v, t)
        sh["head"] = head
        out.append((colour, (sh, t)))

    helmet = [v for q in pieces["helmet"] for v in q["verts"] if v[2] > 140]
    body = [v for n in ("body", "larm", "rarm") for q in pieces[n] for v in q["verts"]]
    WL = WHALE + "dlc03whalebonestuskl.nif"
    WR = WHALE + "dlc03whalebonestuskr.nif"
    for side in (1.0, -1.0):
        # 1. the big Brahmiluff horns at the ear, sweeping out and back
        v, t = horn_on(BRAHMILUFF, "horn%d" % (0 if side > 0 else 1), (side * o.ear_x, o.ear_y, o.ear_z),
                       norm((side, 0.0, -o.ear_slope)), (-side * o.ear_in, math.sin(math.radians(o.ear_roll)), -math.cos(math.radians(o.ear_roll))), o.ear_len)
        sh = shape_of(v, t); sh["head"] = True; out.append((SKULL, (sh, t)))
        if o.antler and side > 0:
            v, t = antler_on(o.antler_head, (-o.antler_x, o.antler_y, (top_z(helmet, -o.antler_x, o.antler_y) or 148.0) - o.antler_sink), norm((-o.antler_out, -o.antler_back, 1.0)), o.antler_len, part=int(o.antler_part))
            sh = shape_of(v, t); sh["head"] = True; out.append((SKULL, (sh, t)))
        # 2. (small brahmin horns taken off; they go on the shoulders later)
        # 3. the shoulder ribs lying down along the pauldron, and flat stud blades sticking out of it
        for y0 in ((o.stud_y, -o.stud_y) if o.studs else ()):
            x0 = side * o.stud_x
            z0 = (top_z(body, x0, y0, 3.0) or 135.0) - 2.0
            add(BONE, WL if side < 0 else WR, "straight", (x0, y0, z0), norm((side * 0.8, 0.15 if y0 > 0 else -0.15, 0.45)), o.stud_len, None)
    if o.fins:
        # flat tusk blades standing on the back of the neck ring, flaring up and out (owner, 2026-12-14): the 4 centre points of the back arc
        for (fx, fy), (fnx, fny) in skirt_path(o.skirt_rx, o.skirt_ry, o.skirt_cy, o.skirt_open, int(o.skirt_count)):
            if abs(fx) > 6.0 or fy > -15.0:
                continue
            m = math.hypot(fnx, fny)
            fnx, fny = fnx / m, fny / m
            flare = math.radians(o.fin_flare + (o.fin_flare_outer if abs(fx) > 4.0 else 0.0))
            z0 = (top_z(body, fx, fy, 3.0) or 145.0) - o.fin_sink
            side = 1.0 if fx >= 0 else -1.0
            add(BONE, WL if side < 0 else WR, "straight", (fx, fy, z0),
                norm((fnx * math.sin(flare), fny * math.sin(flare), math.cos(flare))), o.fin_len, None)
    if o.cage:
        made, owners = skirt(pieces, o)
        out += made
        print("skirt ribs by piece:", owners, flush=True)
    # 4. a few small horns on the helmet's centre line
    for y0, ln, tilt in ((o.mid_y, o.mid_len, -0.15), (o.mid_y - 8.0, o.mid_len * 1.3, -0.3), (o.mid_y - 15.0, o.mid_len * 0.9, -0.45)):
        z0 = (top_z(helmet, 0.0, y0, 2.0) or 150.0) - 1.0
        add(SKULL, BRAHMIN, "horn2", (0.0, y0, z0), norm((0.0, tilt, 1.0)), ln, (0.0, 1.0, 0.0), 1.2, True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/whisperer"))
    ap.add_argument("--frame", default="both")
    ap.add_argument("--look", default="both")
    ap.add_argument("--tusk-len", type=float, default=30.0)
    ap.add_argument("--root-x", type=float, default=7.0, help="mix: tusk root, sideways from the head's middle")
    ap.add_argument("--root-z", type=float, default=6.0, help="mix: tusk root, up from the helmet's bottom")
    ap.add_argument("--spread", type=float, default=0.35, help="mix: how far the tusk's start points outward")
    ap.add_argument("--drop", type=float, default=-0.15, help="mix: how far the tusk's start points down (negative) or up")
    ap.add_argument("--thick", type=float, default=1.0, help="mix: how much fatter the curved tusk is across its length")
    ap.add_argument("--skull-scale", type=float, default=0.6)
    ap.add_argument("--skull-at", default="0,5,142", help="X,Y,Z of the skull's centre in suit space")
    ap.add_argument("--skull-pitch", type=float, default=0.0)
    ap.add_argument("--skull-xs", type=float, default=1.0, help="squash the skull's width (1 = true)")
    ap.add_argument("--tag", default="", help="added to the picture's file name")
    ap.add_argument("--skull-yaw", type=float, default=0.0)
    ap.add_argument("--horns", action="store_true", help="keep the brahmin skull's own horns")
    ap.add_argument("--head", action="store_true", help="draw the helmet only, close up")
    ap.add_argument("--shoulders", action="store_true", help="draw the upper body only, close up, with the shoulder pieces")
    for name, default in (("antler", 1.0), ("antler-head", 1.0), ("antler-part", 1.0), ("antler-x", 2.5), ("antler-y", -4.0), ("antler-sink", 2.0), ("antler-out", 0.35), ("antler-back", 0.2), ("antler-len", 18.0), ("ear-x", 10.7), ("ear-slope", 0.25), ("ear-in", 0.0), ("ear-roll", 60.0), ("ear-y", 1.8), ("ear-z", 138.5), ("ear-out", 0.7), ("ear-back", 0.5), ("ear-up", 0.5), ("ear-len", 14.0),
                          ("mask-len", 9.0), ("cage", 0.0), ("skirt-count", 20.0), ("skirt-tilt", 20.0), ("skirt-scale", 0.2), ("skirt-rx", 15.0), ("skirt-ry", 14.5), ("skirt-cy", -6.5), ("skirt-open", 38.0), ("skirt-sink", 1.0), ("skirt-crest", 2.0), ("skirt-min", 0.8), ("verbose", 0.0), ("skirt-flat", 0.0), ("skirt-yaw", -20.0), ("skirt-yaw-front", -15.0), ("skirt-gap", 0.4), ("studs", 0.0), ("fins", 0.0), ("fin-len", 14.0), ("fin-flare", 25.0), ("fin-flare-outer", 20.0), ("fin-sink", 1.5), ("rib-bow-y", 0.0), ("rib-x", 14.0), ("rib-y", 4.0), ("rib-lift", 1.0), ("rib-out", 0.75), ("rib-down", 0.45),
                          ("rib-len", 26.0), ("rib-thick", 1.5), ("stud-x", 27.0), ("stud-y", 6.0), ("stud-len", 11.0),
                          ("mid-y", 8.0), ("mid-len", 7.0)):
        ap.add_argument("--" + name, type=float, default=default)
    ap.add_argument("--skull", action="store_true", help="also draw the brahmin skull (dropped by the owner, 2026-12-14)")
    ap.add_argument("--horn-at", default="6.5,-2,150.5", help="X (the right horn's; the left mirrors it),Y,Z of each horn's base")
    ap.add_argument("--horn-out", type=float, default=0.8)
    ap.add_argument("--horn-back", type=float, default=-0.1)
    ap.add_argument("--horn-up", type=float, default=0.6)
    ap.add_argument("--horn-len", type=float, default=20.0)
    ap.add_argument("--horn-thick", type=float, default=1.3)
    ap.add_argument("--kind", default="straight", help="straight (the broken tusk) or curve (the long curved bone)")
    ap.add_argument("--size", type=int, default=560)
    ap.add_argument("--info", action="store_true", help="print each piece's bounds and exit")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    COLOURS[:] = [("suit", (120, 124, 130)), ("frame", (70, 70, 72)), ("bone", (232, 224, 200)), ("skull", (205, 190, 150)), ("z", (0, 0, 0))]
    bones = place["skeleton"](PA + "skeleton.nif")
    for frame in (("t60", "x1") if args.frame == "both" else (args.frame,)):
        pieces = {n: place["posed"](PA + "mods/pa_%s_%s.nif" % (frame, n), bones)
                  for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg")}
        if args.info:
            for n, shapes in pieces.items():
                print(frame, n, bounds(shapes))
            continue
        suit = [(SUIT, (q, q["tris"])) for n in pieces for q in pieces[n]]
        suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
        (lx, ly, lz), (hx, hy, hz) = bounds(pieces["larm"])
        (rx, ry, rz), (qx, qy, qz) = bounds(pieces["rarm"])
        tops = {"L": (lx + (hx - lx) * 0.5, (ly + hy) / 2, hz), "R": (rx + (qx - rx) * 0.5, (ry + qy) / 2, qz)}
        looks = {"plain": []}
        bone = []
        for side, name in (("L", "dlc03whalebonestuskl.nif"), ("R", "dlc03whalebonestuskr.nif")):
            top = tops[side]
            out = 1.0 if top[0] > 0 else -1.0
            # shoulder spike: up and a little outward and back
            direction = norm((0.35 * out, -0.25, 1.0))
            base = (top[0] - 3.0 * out, top[1], top[2] - 4.0)
            v, t = tusk(WHALE + name, base, direction, args.tusk_len, args.kind)
            bone.append((BONE, (shape_of(v, t), t)))
        looks["bones"] = bone
        # "mix": elephant tusks from the jaw bones either side of the head and neck, the flat broken blades on the shoulders
        (hx0, hy0, hz0), (hx1, hy1, hz1) = bounds(pieces["helmet"])
        mix = []
        for side, name in (("L", "dlc03whalebonestuskl.nif"), ("R", "dlc03whalebonestuskr.nif")):
            out = -1.0 if side == "L" else 1.0
            top = tops[side]
            v, t = tusk(WHALE + name, (top[0] - 4.0 * out, top[1], top[2] - 9.0), norm((0.5 * out, 0.3, 0.85)), 30.0, "straight")
            mix.append((BONE, (shape_of(v, t), t)))
            root = (out * args.root_x, hy1 - 2.0, hz0 + args.root_z)
            v, t = tusk(WHALE + name, root, norm((out * args.spread, 1.0, args.drop)), args.tusk_len, "curve", bend=(0.0, 0.0, -1.0), thick=args.thick)
            sh = shape_of(v, t)
            sh["head"] = True
            mix.append((BONE, (sh, t)))
        # the brahmin horns alone, a pair on the top sides of the helmet (the skull is dropped, owner 2026-12-14)
        hx, hy, hz = (float(n) for n in args.horn_at.split(","))
        for out, part in ((1.0, 3), (-1.0, 1)):                      # the cranium was turned half a turn, so the sides swap
            v, t = tusk(BRAHMIN, (out * hx, hy, hz), norm((out * args.horn_out, args.horn_back, args.horn_up)), args.horn_len,
                        "horn%d" % part, bend=(0.0, 1.0, 0.0), thick=args.horn_thick)
            sh = shape_of(v, t)
            sh["head"] = True
            mix.append((SKULL, (sh, t)))
        sx, sy_, sz = (float(n) for n in args.skull_at.split(","))
        sv, st = skull(args.skull_scale, (sx, sy_, sz), args.skull_pitch, args.skull_yaw, args.horns, args.skull_xs)
        if args.skull:
            mix.append((SKULL, (shape_of(sv, st), st)))
        looks["mix"] = mix
        looks["whisperer"] = layout(pieces, args)
        for look, extra in looks.items():
            if args.look not in ("both", look):
                continue
            path = os.path.join(args.outdir, "whisperer_%s_%s%s.png" % (frame, look, "" if args.kind == "straight" or look != "bones" else "_" + args.kind))
            scene = suit
            if args.head:
                # six close views of the head: front, two three-quarter fronts, the left side, the top, a front view from below
                nifpreview["VIEWS"][:] = [("front", (0, -1, 0), (0, 0, 1)), ("front left", (1, -1, -0.15), (0, 0, 1)),
                                          ("left side", (1, 0, 0), (0, 0, 1)), ("front, from above", (0, -1, -0.7), (0, 0, 1)),
                                          ("top", (0, 0, -1), (0, 1, 0)), ("front, from below", (0, -1, 0.6), (0, 0, 1))]                                     # the helmet only, close up, with the skull and the head tusks
                scene = [(SUIT, (q, q["tris"])) for q in pieces["helmet"]]
                extra = [o for o in extra if o[0] == SKULL or o[1][0].get("head")]
                path = path.replace(".png", "_head%s.png" % args.tag)
            if args.shoulders:
                # the upper body only: front, back, the left and right sides, a front three-quarter and the top
                nifpreview["VIEWS"][:] = [("front", (0, -1, 0), (0, 0, 1)), ("back", (0, 1, 0), (0, 0, 1)),
                                          ("left side", (1, 0, 0), (0, 0, 1)), ("front left", (1, -1, -0.2), (0, 0, 1)),
                                          ("top", (0, 0, -1), (0, 1, 0)), ("front right", (-1, -1, -0.2), (0, 0, 1))]
                scene = [(SUIT, (q, [t for t in q["tris"] if all(q["verts"][i][2] > 105 for i in t)])) for n in ("helmet", "body", "larm", "rarm") for q in pieces[n]]
                extra = [o for o in extra if not o[1][0].get("head")]
                path = path.replace(".png", "_shoulders%s.png" % args.tag)
            render(scene + extra, args.size, path)
            print("drew", path, flush=True)


if __name__ == "__main__":
    main()
