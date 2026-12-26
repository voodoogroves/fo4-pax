#!/usr/bin/env python3
"""Mock up Cherry Bomb on the T-51 (flat colours; no game model is written). Standard library only.

  python3 -I mockup_cherrybomb.py [OUTDIR] [--only NAME]

Reads the T-51 pieces from the build's extracted folder (~/Games/pax-build/extracted, made by
build/build.sh) and the pre-war sports car (`vehicles/automotive/sportscar01.nif`, record
SportsCar01_Prewar_Clean) from work/cars/meshes (extract it with baunpack from
"Fallout4 - Meshes.ba2"). Draws cherrybomb_<name>.png (six views). Coordinates: X to the wearer's
right, Y forward, Z up. The pictures are derived from game files: keep them out of every repo.

Car parts used (numbers are nifpreview's loose-part numbers for sportscar01.nif):
  19, 20  bullet tailpipes (37 long)        27, 28  their flared rings
  10, 11  the long tail fins                14, 15  bullet pods at the front fenders (nacelles)
Car axes: X is the length (rear at +X), Y across, Z up.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
nifpreview = runpy.run_path(os.path.join(HERE, "nifpreview.py"))
Nif, render, all_parts = nifpreview["Nif"], nifpreview["render"], nifpreview["all_parts"]
COLOURS = nifpreview["COLOURS"]
place = runpy.run_path(os.path.join(HERE, "placeshield.py"))

PA = os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/powerarmor/characterassets/")
CAR = os.path.join(REPO, "work/cars/meshes/vehicles/automotive/sportscar01.nif")
SENTRY = os.path.join(REPO, "work/cars/meshes/actors/robot/parts/torsosentrybot.nif")   # parts 7, 8: the back cylinders

# Preview colours (index in the palette set in main).
BODY, CHROME, FRAME, LAMP, LENS, BRAKE = 1, 2, 3, 4, 5, 6


def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    n = math.sqrt(sum(c * c for c in a)) or 1.0
    return tuple(c / n for c in a)


def car_parts():
    nif = Nif(CAR)
    return {n: p for n, p in enumerate(all_parts(nif), 1)}


def bbox_centre(shape, tris):
    vs = [shape["verts"][i] for t in tris for i in t]
    return tuple((min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3))


def put(part, colour, bx, by, bz, scale, at, anchor=None):
    """One car part in suit space. bx, by, bz: where the car's X, Y, Z axes point in the suit;
    scale: (along X, along Y, along Z); at: where the part's anchor (default its box centre) lands."""
    shape, tris = part
    o = anchor or bbox_centre(shape, tris)
    out = []
    for v in shape["verts"]:
        d = [(v[k] - o[k]) * scale[k] for k in range(3)]
        out.append(tuple(at[a] + d[0] * bx[a] + d[1] * by[a] + d[2] * bz[a] for a in range(3)))
    return (colour, ({"verts": out, "tris": tris, "weights": [], "bones": [], "of": shape.get("of")}, tris))      # of: the game shape, for a writer


def frame_back(tilt):
    """Car X (the tip) points backward and up by `tilt` degrees; car Y to the wearer's right."""
    t = math.radians(tilt)
    bx = (0.0, -math.cos(t), math.sin(t))
    by = (1.0, 0.0, 0.0)
    return bx, by, cross(bx, by)


def box(lo, hi, colour):
    """A plain box from corner lo to corner hi (a housing)."""
    v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    tris = [t for a, b, c, d in q for t in ((a, b, c), (a, c, d))]
    return (colour, ({"verts": v, "tris": tris, "weights": [], "bones": []}, tris))


def exhausts(car, scale=(0.8, 0.5, 0.5), x=13.0, y=-28.0, base=114.0, pipe_dx=3.6, tilts=(25.0, 45.0)):
    """Two exhaust systems: a housing flush against each side of the back, two pipes leaving it
    backward and upward at different angles (their base ends sit on the housing's back face)."""
    out = []
    length = 37.0 * scale[0]
    for side, (pipe, ring) in ((-1, (19, 27)), (1, (20, 28))):
        out.append(box((side * x - 6.0, y - 5.0, base - 5.0), (side * x + 6.0, y + 3.0, base + 5.0), FRAME))
        for dx, tilt in zip((-pipe_dx, pipe_dx), tilts):
            bx, by = frame_back(tilt)[:2]
            bz = cross(bx, by)
            a = bbox_centre(*car[pipe])
            root = (side * x + dx, y - 5.0, base)
            at = tuple(root[k] + bx[k] * length / 2 for k in range(3))
            for part in (pipe, ring):
                out.append(put(car[part], CHROME, bx, by, bz, scale, at, anchor=a))
    return out


def tank_cones(car, scale=(0.6, 0.45, 0.45), x=9.0, y=-30.0, z=118.0, tilt=45.0):
    """One cone on the rear of each of the two back cylinders, leaving backward and up by `tilt` degrees."""
    out = []
    length = 37.0 * scale[0]
    for side, (pipe, ring) in ((-1, (19, 27)), (1, (20, 28))):
        bx, by = frame_back(tilt)[:2]
        bz = cross(bx, by)
        a = bbox_centre(*car[pipe])
        root = (side * x, y, z)
        at = tuple(root[k] + bx[k] * length / 2 for k in range(3))
        for part in (pipe, ring):
            out.append(put(car[part], CHROME, bx, by, bz, scale, at, anchor=a))
    return out


TANK_X, TANK_Y, TANK_TOP = 8.4, -26.5, 139.7     # the T-51's back canisters: centre, and the top of the dome
TANK_D = 10.0                                     # canister diameter
LAUNCHER = os.path.join(REPO, "work/cars/meshes/actors/robot/parts/sentry%sshouldercluster" "grenadelauncher.nif")


def fit_axis(vs):
    """Direction of a long tube: the principal axis of its vertices (power iteration on the covariance).
    Returns (centre, axis, median distance from the axis)."""
    n = len(vs)
    c = tuple(sum(v[k] for v in vs) / n for k in range(3))
    d = [tuple(v[k] - c[k] for k in range(3)) for v in vs]
    cov = [[sum(p[i] * p[j] for p in d) / n for j in range(3)] for i in range(3)]
    a = (0.3, 0.5, 0.8)
    for _ in range(200):
        a = norm(tuple(sum(cov[i][j] * a[j] for j in range(3)) for i in range(3)))
    r = sorted(math.sqrt(max(0.0, sum(x * x for x in p) - sum(p[k] * a[k] for k in range(3)) ** 2)) for p in d)
    return c, a, r[len(r) // 2]


def shoulder_launchers(rise=21.0, forward=5.0, spread=1.5, frames=None):
    """The sentry's shoulder launcher (whole piece, left and right), scaled so its blue tube is as wide as a
    T-51 canister, stood upright on the canister's axis. The red housing is sunk over the canister dome: the
    housing's floor sits `rise` below the dome top. `spread` moves each launcher outward from the canister axis: from
    behind, the housings looked pulled toward the middle (they sit forward of and above the domes). Parts: 1 red
    housing, 2 blue tube, 3 arm, 4 nub."""
    out = []
    for side, word in ((-1, "left"), (1, "right")):
        parts = {n: p for n, p in enumerate(all_parts(Nif(LAUNCHER % word)), 1)}
        tube = parts[2]
        tv = [tube[0]["verts"][i] for t in tube[1] for i in t]
        c, a, rad = fit_axis(tv)
        # a points from the housing toward the free end of the tube
        red = [parts[1][0]["verts"][i] for t in parts[1][1] for i in t]
        rc = tuple(sum(v[k] for v in red) / len(red) for k in range(3))
        if sum((c[k] - rc[k]) * a[k] for k in range(3)) < 0:
            a = tuple(-x for x in a)
        s = (TANK_D / 2) / rad
        tmin = min(sum((v[k] - c[k]) * a[k] for k in range(3)) for v in red)
        # the housing floor, a little above its lowest point (the cone tip)
        base = tuple(c[k] + a[k] * (tmin + 4.0) for k in range(3))
        e0 = (1.0, 0.0, 0.0)
        d = sum(e0[k] * a[k] for k in range(3))
        u1 = norm(tuple(e0[k] - d * a[k] for k in range(3)))
        u2 = cross(a, u1)
        bx = (u1[0], u2[0], a[0]); by = (u1[1], u2[1], a[1]); bz = (u1[2], u2[2], a[2])
        for n, col in ((1, BODY), (2, CHROME), (3, FRAME), (4, LAMP)):
            out.append(put(parts[n], col, bx, by, bz, (s,) * 3, (side * (TANK_X + spread), TANK_Y + forward, TANK_TOP - rise), anchor=base))
        if frames is not None:       # the placement, for the writer: part number -> source vertices and triangles
            frames.append({"side": side, "parts": parts, "b": (bx, by, bz), "s": s,
                           "at": (side * (TANK_X + spread), TANK_Y + forward, TANK_TOP - rise), "base": base})
        print("launcher", word, "axis", tuple(round(x, 2) for x in a), "tube radius", round(rad, 1), "scale", round(s, 2))
    return out


def bolt_pairs(arm):
    """The forearm's two grooves, each marked by a pair of bolts (arm[0] holds all four bolts, loose):
    (upper bolt, lower bolt) for the back groove and for the front groove."""
    vs = arm[0]["verts"]
    ymid = (min(v[1] for v in vs) + max(v[1] for v in vs)) / 2
    pairs = []
    for grp in ([v for v in vs if v[1] < ymid], [v for v in vs if v[1] >= ymid]):
        zmid = (min(v[2] for v in grp) + max(v[2] for v in grp)) / 2
        up = [v for v in grp if v[2] >= zmid]
        lo = [v for v in grp if v[2] < zmid]
        mean = lambda L: tuple(sum(v[k] for v in L) / len(L) for k in range(3))
        pairs.append((mean(up), mean(lo)))
    return pairs


def ridge_fins(arm, height=6.0, thick=1.0, elbow_z=106.0):
    """Two triangular fins on a forearm, one on each groove: base along the groove, tall end toward the elbow,
    tapering to a point toward the hand. `arm` is the posed arm piece list (0 = the four bolts, 1 = the forearm)."""
    fore = [v for v in arm[1]["verts"] if v[2] < elbow_z]
    fc = tuple(sum(v[k] for v in fore) / len(fore) for k in range(3))
    out = []
    for U, L in bolt_pairs(arm):
        a = norm(tuple(L[k] - U[k] for k in range(3)))        # down the groove, toward the hand
        # the forearm's ends along this groove: forearm vertices close to the groove line, below the elbow joint
        ts = []
        for v in fore:
            r = tuple(v[k] - U[k] for k in range(3))
            t = sum(r[k] * a[k] for k in range(3))
            off = math.sqrt(max(0.0, sum(x * x for x in r) - t * t))
            if off < 8.0:
                ts.append(t)
        top = tuple(U[k] + a[k] * min(ts) for k in range(3))
        bot = tuple(U[k] + a[k] * max(ts) for k in range(3))
        mid = tuple((U[k] + L[k]) / 2 for k in range(3))
        n = tuple(mid[k] - fc[k] for k in range(3))           # from the forearm toward the groove
        d = sum(n[k] * a[k] for k in range(3))
        n = norm(tuple(n[k] - d * a[k] for k in range(3)))
        w = cross(a, n)
        sink = 0.5
        A = tuple(top[k] - n[k] * sink for k in range(3))
        B = tuple(bot[k] - n[k] * sink for k in range(3))
        C = tuple(A[k] + n[k] * (height + sink) for k in range(3))
        pts = [tuple(q[k] + w[k] * sg * thick / 2 for k in range(3)) for q in (A, B, C) for sg in (1, -1)]
        tris = [(0, 2, 4), (1, 5, 3), (0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 1), (4, 1, 0)]
        out.append((CHROME, ({"verts": pts, "tris": tris, "weights": [], "bones": []}, tris)))
    return out


def outer_line(arm, side, y0=-8.0, y1=0.0, shift=(-4.4, -2.6)):
    """The ridge down the outside of a forearm: (upper, lower) points on it. It runs the way the forearm does (the mean
    of the two grooves' directions), through the outermost forearm surface between y0 and y1; then each end is moved
    along Y by `shift` (the upper end, the lower end), so the line turns a little (the panel is nearly flat there,
    and the fin is sunk 1 into it). side -1 left arm, +1 right. Y is the same way on both arms (negative is the back of the arm)."""
    dirs = [norm(tuple(L[k] - U[k] for k in range(3))) for U, L in bolt_pairs(arm)]
    a = norm(tuple(sum(d[k] for d in dirs) for k in range(3)))
    vs = [v for v in arm[1]["verts"] if y0 <= v[1] <= y1 and 82.0 <= v[2] <= 106.0]
    vs.sort(key=lambda v: -side * v[0])
    row = vs[:max(3, len(vs) // 8)]
    m = tuple(sum(v[k] for v in row) / len(row) for k in range(3))
    ends = []
    for sign, dy in ((-1.0, shift[0]), (1.0, shift[1])):
        q = tuple(m[k] + sign * a[k] * 12.0 for k in range(3))
        ends.append((q[0], q[1] + dy, q[2]))
    return tuple(ends)


def roll_round(fore, fc, a, top, bot, n, deg):
    """Turn the fin's two end points and its up direction round the forearm's axis (through fc, along a) by `deg`
    degrees toward the front (+Y), then pull each point out or in to the forearm's real surface at the new angle (the
    largest distance from the axis among forearm vertices within 12 degrees of it and 4 along the arm)."""
    def spin(v, th):
        c, s_ = math.cos(th), math.sin(th)
        k = cross(a, v)
        d = sum(a[i] * v[i] for i in range(3))
        return tuple(v[i] * c + k[i] * s_ + a[i] * d * (1 - c) for i in range(3))
    th = math.radians(deg)
    if spin(n, th)[1] < n[1]:
        th = -th                                   # make a positive `deg` go toward +Y
    def radial(p):
        r = tuple(p[i] - fc[i] for i in range(3))
        t = sum(r[i] * a[i] for i in range(3))
        return t, tuple(r[i] - t * a[i] for i in range(3))
    def settle(p):
        t, r = radial(p)
        r = spin(r, th)
        u = norm(r)
        best = math.sqrt(sum(x * x for x in r))
        for v in fore:
            tv, rv = radial(v)
            L = math.sqrt(sum(x * x for x in rv))
            if abs(tv - t) < 4.0 and L > 0 and sum(rv[i] * u[i] for i in range(3)) / L > math.cos(math.radians(12)):
                best = max(best, sum(rv[i] * u[i] for i in range(3)))
        return tuple(fc[i] + a[i] * t + u[i] * best for i in range(3)), u
    return settle(top)[0], settle(bot)[0], settle(bot)[1]


def car_fins(arm, car, height=6.0, thick=4.0, elbow_z=104.5, sink=1.0, which=(0, 1), lines=None, frames=None, colour=None, wrist_trim=4.0, slide=1.0, roll=18.0, top_back=0.8, part=10):
    """The same two grooves, with the car's own tail fin (car part 10) in place of the plain triangle: its tail (tall,
    +X) toward the elbow, its nose (low, -X) toward the hand, the car's up toward the way the groove faces."""
    fore = [v for v in arm[1]["verts"] if v[2] < elbow_z]
    fc = tuple(sum(v[k] for v in fore) / len(fore) for k in range(3))
    sh, tr = car[part]        # 10 for the right arm, its mirror twin 11 for the left
    cv = list(sh["verts"])
    car = dict(car)
    # The whole car part: a thin ridge (the fin) on a wide rounded fender piece, tall at the rear (+X, toward the
    # elbow) and fading out at the front (-X, toward the hand); behind the fin's tail hangs the tail-light drop.
    # The fender's lower edge slopes, so fit a straight line to it over the main run (X 44 to 212, before the tail
    # light) and lift every vertex by that line: the underside lies flat on the forearm, and what hangs below the
    # line (the tail-light drop) goes into the arm and disappears.
    ids = sorted({i for t in tr for i in t})
    low = {}
    for i in ids:
        x = round(cv[i][0] / 4) * 4
        if 44 <= x <= 212:
            low[x] = min(low.get(x, 1e9), cv[i][2])
    n_ = len(low)
    mx, mz = sum(low) / n_, sum(low.values()) / n_
    slope = sum((x - mx) * (z - mz) for x, z in low.items()) / sum((x - mx) ** 2 for x in low)
    base_z = lambda x: mz + slope * (x - mx)
    flat = list(cv)
    for i in ids:
        v = cv[i]
        flat[i] = (v[0], v[1], v[2] - base_z(v[0]))
    fp = ({"verts": flat, "tris": sh["tris"], "weights": [], "bones": []}, tr)
    vs = [flat[i] for i in ids]
    lo = tuple(min(v[k] for v in vs) for k in range(3))
    hi = tuple(max(v[k] for v in vs) for k in range(3))
    out = []
    for U, L in (lines or [g for i, g in enumerate(bolt_pairs(arm)) if i in which]):
        a = norm(tuple(L[k] - U[k] for k in range(3)))
        ts = []
        for v in fore:
            r = tuple(v[k] - U[k] for k in range(3))
            t = sum(r[k] * a[k] for k in range(3))
            if math.sqrt(max(0.0, sum(x * x for x in r) - t * t)) < 8.0:
                ts.append(t)
        top = tuple(U[k] + a[k] * (min(ts) + slide) for k in range(3))        # slide: toward the hand
        bot = tuple(U[k] + a[k] * (max(ts) - wrist_trim + slide) for k in range(3))
        mid = tuple((U[k] + L[k]) / 2 for k in range(3))
        n = tuple(mid[k] - fc[k] for k in range(3))
        d = sum(n[k] * a[k] for k in range(3))
        n = norm(tuple(n[k] - d * a[k] for k in range(3)))
        if roll:
            top, bot, n = roll_round(fore, fc, a, top, bot, n, roll)
        if top_back:
            # swing the top end `top_back` toward the back (-Y) about the bottom end, which stays where it is
            side_ = cross(a, n)
            if side_[1] > 0:
                side_ = tuple(-x for x in side_)
            top = tuple(top[k] + side_[k] * top_back for k in range(3))
            a = norm(tuple(bot[k] - top[k] for k in range(3)))
            d = sum(n[k] * a[k] for k in range(3))
            n = norm(tuple(n[k] - d * a[k] for k in range(3)))
        w = cross(a, n)
        length = math.sqrt(sum((top[k] - bot[k]) ** 2 for k in range(3)))
        sx = length / (hi[0] - lo[0])
        sz = height / hi[2]                             # the tallest point (the tail's top) is `height`
        sy = thick / (hi[1] - lo[1])
        bx = tuple(-x for x in a)                       # car +X (the tail) up the arm toward the elbow
        anchor = (lo[0], (lo[1] + hi[1]) / 2, 0.0)      # the nose end, on the flat underside line
        at = tuple(bot[k] - n[k] * sink for k in range(3))
        if frames is not None:     # the placement, for the writer
            frames.append({"part": (sh, tr), "verts": flat, "b": (bx, w, n), "s": (sx, sy, sz), "at": at, "base": anchor})
        out.append(put(fp, colour or CHROME, bx, w, n, (sx, sy, sz), at, anchor=anchor))
    return out


def ellipsoid(c, r, colour, rings=8, segs=16, pitch=0.0):
    """A smooth blob: centre c, radii r = (x, y, z). pitch (degrees) turns it about the X axis so its long (Y)
    end drops at the front when positive."""
    v = [(c[0], c[1], c[2] + r[2]), (c[0], c[1], c[2] - r[2])]
    for i in range(1, rings):
        th = math.pi * i / rings
        for j in range(segs):
            ph = 2 * math.pi * j / segs
            v.append((c[0] + r[0] * math.sin(th) * math.cos(ph), c[1] + r[1] * math.sin(th) * math.sin(ph),
                      c[2] + r[2] * math.cos(th)))
    if pitch:
        cs, sn = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        v = [(p[0], c[1] + (p[1] - c[1]) * cs + (p[2] - c[2]) * sn, c[2] - (p[1] - c[1]) * sn + (p[2] - c[2]) * cs)
             for p in v]
    tris = []
    for j in range(segs):
        k = (j + 1) % segs
        tris.append((0, 2 + j, 2 + k))
        tris.append((1, 2 + (rings - 2) * segs + k, 2 + (rings - 2) * segs + j))
        for i in range(rings - 2):
            a0, a1 = 2 + i * segs + j, 2 + i * segs + k
            b0, b1 = a0 + segs, a1 + segs
            tris += [(a0, b0, b1), (a0, b1, a1)]
    return (colour, ({"verts": v, "tris": tris, "weights": [], "bones": []}, tris))


def side_lights(z=43.5, y=-1.0, outer=24.3, lean=12.0):
    """A look-alike of the Cherry Bomb's fender marker light (a chrome oval pod with a red lens on top; it is
    part of the car body in the game files, so it can't be lifted), on the outside of each leg's strap below the
    knee. The leg leans forward at the top by about `lean` degrees, so the light is turned square to the leg
    bone: its front end lower, its back end higher."""
    out = []
    cs, sn = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    for side in (-1, 1):
        out.append(ellipsoid((side * (outer + 0.3), y, z), (2.6, 5.5, 3.0), CHROME, pitch=lean))
        # the lens sits 1.6 along the leg bone from the pod's centre ("up" leans forward) and 1.1 further out
        lens = (side * (outer + 1.4), y + 0.3 + 1.6 * sn, z + 1.6 * cs)
        out.append(ellipsoid(lens, (1.8, 4.0, 1.5), LENS, pitch=lean))
    return out


def shoulder_lights():
    """A forward-facing running light on each shoulder hinge (the hex bolt on the front of each pauldron;
    raw model position (-/+18.1, 6.7, 124.4))."""
    out = []
    for side in (-1, 1):
        c = (side * 18.1, 7.0, 124.4)
        out.append(ellipsoid(c, (3.4, 1.8, 3.4), CHROME))
        out.append(ellipsoid((c[0], c[1] + 1.2, c[2]), (2.4, 1.2, 2.4), LAMP))
    return out


def helmet_lights():
    """A pair of lamps on the helmet's forehead, either side of the vanilla headlamp point (which sits on the
    centre line, 3.6 forward and 152 up), facing forward."""
    out = []
    for side in (-1, 1):
        c = (side * 6.0, 3.4, 150.5)
        out.append(ellipsoid(c, (2.8, 2.2, 2.8), CHROME))
        out.append(ellipsoid((c[0], c[1] + 1.2, c[2]), (2.0, 1.4, 2.0), LAMP))
    return out


def brake_lights(car, scale=(0.3, 0.3, 0.22), z=97.0, x=10.0, y=-21.0):
    """Rear-facing red lights at the waist: the Cherry Bomb's flared exhaust rings (car parts 27 left, 28 right)
    as housings, a red lens in each."""
    out = []
    for side, n in ((-1, 27), (1, 28)):
        out.append(put(car[n], CHROME, (0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), scale, (side * x, y, z)))
        out.append(ellipsoid((side * x, y - 0.8, z), (3.8, 1.6, 5.0), BRAKE))
    return out


def heel_lights(car, scale=(0.22, 0.22, 0.16), z=14.0, x=18.5, y=-18.3):
    """Two small rear-facing brake lights on the back of the heels, same look as the waist pair."""
    out = []
    for side, n in ((-1, 27), (1, 28)):
        out.append(put(car[n], CHROME, (0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), scale, (side * x, y, z)))
        out.append(ellipsoid((side * x, y - 0.6, z), (2.8, 1.2, 3.6), BRAKE))
    return out


def fins(car, side, at, length, height, thick, down=True):
    """A tail fin lying along a limb on its outer side. side -1 left, +1 right; at = centre."""
    bx = (0.0, 0.0, -1.0 if down else 1.0)
    bz = (float(side), 0.0, 0.0)
    by = cross(bz, bx)
    return put(car[10 if side < 0 else 11], CHROME, bx, by, bz, (length, thick, height), at)


def pods(car, side, at, scale=0.5):
    """A front-fender bullet pod, nose forward, as a running-light nacelle."""
    bx = (0.0, -1.0, 0.0)               # car X (the nose is at -X) to the suit's back, so the nose faces forward
    by = (1.0, 0.0, 0.0)
    bz = cross(bx, by)
    return put(car[14 if side < 0 else 15], LAMP, bx, by, bz, (scale,) * 3, at)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/atomcats"))
    ap.add_argument("--only", default="")
    ap.add_argument("--size", type=int, default=560)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    COLOURS[:] = [("body", (170, 24, 34)), ("chrome", (205, 210, 216)), ("frame", (70, 70, 72)),
                  ("lamp", (250, 190, 60)), ("lens", (255, 80, 80)), ("brake", (255, 30, 30)), ("z", (0, 0, 0))]
    bones = place["skeleton"](PA + "skeleton.nif")
    suit = []
    for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg"):
        if n.endswith("leg") and args.only.startswith("back"):
            continue
        suit += [(BODY, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % n, bones)]
    suit_upper = len(suit)
    suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    car = car_parts()
    larm = place["posed"](PA + "mods/pa_t51_larm.nif", bones)
    rarm = place["posed"](PA + "mods/pa_t51_rarm.nif", bones)
    looks = {
        "suit": lambda: [],
        "exhaust": lambda: exhausts(car),
        "back": lambda: exhausts(car),
        "back_cones": lambda: tank_cones(car),
        "back_sentry": lambda: shoulder_launchers(),
        "fins_car": lambda: car_fins(larm, car) + car_fins(rarm, car),
        "fin_outer": lambda: (car_fins(larm, car, lines=[outer_line(larm, -1)], part=11)
                             + car_fins(rarm, car, lines=[outer_line(rarm, 1)])),
        "fin_back": lambda: car_fins(larm, car, which=(0,)) + car_fins(rarm, car, which=(0,)),
        "fin_front": lambda: car_fins(larm, car, which=(1,)) + car_fins(rarm, car, which=(1,)),
        "fins_tri": lambda: ridge_fins(larm) + ridge_fins(rarm),
        "back_up": lambda: exhausts(car, tilts=(55.0, 75.0)),            # semi-style stacks
        "back_down": lambda: exhausts(car, tilts=(-15.0, -35.0)),        # venting at speed
        "full": lambda: (shoulder_launchers()
                         + ridge_fins(larm) + ridge_fins(rarm) + side_lights() + shoulder_lights() + helmet_lights() + brake_lights(car) + heel_lights(car)),
    }
    for name, make in looks.items():
        if args.only and args.only != name:
            continue
        parts = make()
        scene = suit if not name.startswith("back") else suit[:suit_upper]
        render(scene + parts, args.size, os.path.join(args.outdir, "cherrybomb_%s.png" % name))
        print("drew", name, len(parts), "objects", flush=True)


if __name__ == "__main__":
    main()
