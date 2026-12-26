#!/usr/bin/env python3
"""Mock up Pharos's legs (flat colours; no game model is written). Standard library only.

  python3 -I mockup_pharoslegs.py rope|boots|both [OUTDIR]

rope: the right calf has rope wound round it with a ship's anchor and a Far Harbor buoy hanging from it, the left calf
has two round pipes (owner, 2026-12-25). boots (turned down, they hardly show): the Far Harbor diving suit's shoes, scaled over the T-51's feet. both: all of it.
Models are extracted by hand into work/pharos/legs and work/pharos/diver (baunpack; paths below).
The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ph = runpy.run_path(os.path.join(HERE, "mockup_pharos.py"))
cb = ph["cb"]
place, PA, render, put, all_parts, Nif = (cb[k] for k in ("place", "PA", "render", "put", "all_parts", "Nif"))
Nif.shapes.__globals__["SHAPES"] += ("BSMeshLODTriShape",)     # same layout as BSTriShape, three counts more at the end
S = os.path.join(REPO, "work/pharos/legs/meshes/")
ANCHOR = S + "setdressing/boats/anchorstatic.nif"
BUOY = S + "dlc03/setdressing/boatingbuoy/buoyhangsm01.nif"
ARMOR, ROPE, IRON, BUOY_C, BOOT, PIPE = 1, 2, 3, 4, 5, 6


def section(tris, z):
    """Where the leg's triangles cross the level z: (x, y) points."""
    out = []
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if (a[2] - z) * (b[2] - z) < 0:
                k = (z - a[2]) / (b[2] - a[2])
                out.append((a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])))
    return out


def hull(pts):
    pts = sorted(set(pts))
    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return half(pts) + half(pts[::-1])


LEVELS = {}          # hulls already worked out, by leg and height


def skin(tris, z, angle):
    """The point of a rope pulled tight round the leg at level z, at this angle (0 = the wearer's right, 90 = front)."""
    if (id(tris), z) not in LEVELS:
        LEVELS[id(tris), z] = hull(section(tris, z))
    h = LEVELS[id(tris), z]
    c = tuple((min(p[k] for p in h) + max(p[k] for p in h)) / 2 for k in range(2))
    d = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
    best = 0.0
    for a, b in zip(h, h[1:] + h[:1]):
        e = (b[0] - a[0], b[1] - a[1])
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) > 1e-9:
            r = ((a[0] - c[0]) * e[1] - (a[1] - c[1]) * e[0]) / den
            u = ((a[0] - c[0]) * d[1] - (a[1] - c[1]) * d[0]) / den
            if r > best and -1e-6 <= u <= 1 + 1e-6:
                best = r
    return (c[0] + d[0] * best, c[1] + d[1] * best, z), d


def rope(path, radius, sides=7, colour=None):
    """A round rope or pipe along the points."""
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
    verts, tris = [], []
    for i, p in enumerate(path):
        t = cb["norm"](sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
        u = cb["norm"](cb["cross"](t, (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0.0, 0.0)))
        w = cb["cross"](t, u)
        for s in range(sides):
            a = 2 * math.pi * s / sides
            verts.append(tuple(p[k] + radius * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3)))
        if i:
            for s in range(sides):
                a, b = (i - 1) * sides + s, (i - 1) * sides + (s + 1) % sides
                tris += [(a, b, a + sides), (b, b + sides, a + sides)]
    return (colour or ROPE, ({"verts": verts, "tris": tris, "weights": [], "bones": [], "tube": (path, radius, sides)}, tris))


def wraps(tris, z0, turns, radius, start):
    path = []
    for i in range(int(turns * 30) + 1):
        z = z0 + i / 30 * radius * 1.95
        p, d = skin(tris, z, start + i * 12)
        path.append((p[0] + d[0] * radius * 0.8, p[1] + d[1] * radius * 0.8, z))
    return rope(path, radius)


def lashed(tris, z0, turns, radius, angle):
    """The rope round the calf, both its ends tied off (owner, 2026-12-25: they just stopped). Its two ends cross over the turns side by side at `angle`
    and are tucked in behind them, one at the top and one at the bottom; a short band is pulled tight round the pair. Returns [rope, band]."""
    pitch = radius * 1.95
    top = turns * pitch
    mean = sum(math.dist(skin(tris, z0 + top / 2, angle)[0], skin(tris, z0 + top / 2, angle + s)[0]) for s in (-6, 6)) / 12      # units along the skin in a degree

    def spot(a, h, out):
        """a: units round the leg from the knot, h: up from the first turn, out: off the skin."""
        p, d = bed(tris, z0 + min(max(h, 0.0), top), angle + a / mean, radius)
        return (p[0] + d[0] * out, p[1] + d[1] * out, z0 + h)
    lie, over, w = radius * 0.8, radius * 2.6, radius * 1.05
    down = [(-w, top + h, out) for h, out in tuck(radius, radius)[::-1]]      # from behind the top turn, over them all, into the first
    down += [(-w, top * k, over) for k in (0.75, 0.5, 0.3)] + [(-w, 0.75 * pitch, over * 0.85), (-w * 0.6, 0.15 * pitch, lie * 1.2), (w, 0.0, lie)]
    tail = [(-w, top, lie), (w * 0.6, top - 0.15 * pitch, over * 0.75), (w, top - 0.75 * pitch, over)]            # off the last turn, down over them all, in behind the first
    tail += [(w, top * k, over) for k in (0.7, 0.5, 0.25)] + [(w, -h, out) for h, out in tuck(radius, radius)]
    path = smooth([spot(*p) for p in down])
    first, last = 1, int(turns * 30) - 1
    for i in range(first, last + 1):
        p, d = bed(tris, z0 + i / 30 * pitch, angle + i * 12, radius)
        path.append((p[0] + d[0] * lie, p[1] + d[1] * lie, z0 + i / 30 * pitch))
    path += smooth([spot(*p) for p in tail])
    band = []
    for i in range(int(2 * 16) + 1):                       # two turns round the pair, their ends hidden behind it
        t = 2 * math.pi * (i / 16 - 0.25)
        band.append(spot(w * 1.9 * math.cos(t), top / 2 + (i / 32 - 0.5) * pitch, over + radius * 1.75 * math.sin(t)))
    return [rope(path, radius), rope(band, radius)]


def bed(tris, z, angle, radius):
    """`skin` for a rope of this thickness: it lies on the widest part of the leg it touches, not only on what is level with its middle."""
    p, d = skin(tris, z, angle)
    more = max((q[0] - p[0]) * d[0] + (q[1] - p[1]) * d[1] for q in (skin(tris, z + k * radius, angle)[0] for k in (-0.9, -0.45, 0, 0.45, 0.9)))
    return (p[0] + d[0] * more, p[1] + d[1] * more, z), d


def tuck(radius, own):
    """A rope of thickness `own` curling round an outer turn of thickness `radius`, from in front of it to right behind it: (past the turn, off the skin)."""
    far = radius + own * 0.95
    return [(far * math.sin(math.radians(a)), radius * 0.8 + far * math.cos(math.radians(a))) for a in (0, 40, 80, 120, 160, 190)]


def smooth(pts, steps=4):
    """A soft curve through the points (Catmull-Rom)."""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for n in range(steps):
            t = n / steps
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(3)))
    return out + [pts[-1]]


def plumb(parts, top, d, tris, deg):
    """Swing what hangs from `top` forward at its foot by this much, and keep it as clear of the leg as it was."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    swing = lambda v: (v[0], top[1] + (v[1] - top[1]) * c - (v[2] - top[2]) * s, top[2] + (v[1] - top[1]) * s + (v[2] - top[2]) * c)
    rings = {}

    def inside(v):
        z = round(v[2] * 2) / 2
        if z not in rings:
            h = hull(section(tris, z))
            mid = tuple((min(p[k] for p in h) + max(p[k] for p in h)) / 2 for k in range(2))
            rings[z] = (mid, [math.dist(skin(tris, z, a)[0][:2], mid) for a in range(0, 360, 5)])
        mid, reach = rings[z]
        a = math.degrees(math.atan2(v[1] - mid[1], v[0] - mid[0])) % 360 / 5
        i = int(a) % 72
        return reach[i] + (reach[(i + 1) % 72] - reach[i]) * (a - int(a)) - math.dist(v[:2], mid)
    used = [[p[0]["verts"][i] for i in {i for t in p[1] for i in t}] for _, p in parts]
    before, after = max(inside(v) for vs in used for v in vs), max(inside(swing(v)) for vs in used for v in vs)
    push = max(0.0, after - before)
    print("   swung %.0f degrees, pushed out %.1f" % (deg, push))
    move = lambda v: tuple(x + push * y for x, y in zip(swing(v), (d[0], d[1], 0.0)))
    return [(colour, (dict(s0, verts=[move(v) for v in s0["verts"]]), ts)) for colour, (s0, ts) in parts], move


def pipe(tris, angle, z0, z1, radius, stand, bend=2.6):
    """A round pipe up the calf at this angle: out of the armor at z0, along it `stand` off the skin, back in at z1,
    with a collar at each end. Straight between its two bends, so it stays clear of the bulges."""
    (a, d), (b, _) = skin(tris, z0, angle), skin(tris, z1, angle)
    d = (d[0], d[1], 0.0)
    lift = stand
    for i in range(1, 10):                               # raise it where the calf bulges past the straight line
        k = i / 10
        q, _ = skin(tris, z0 + (z1 - z0) * k, angle)
        lift = max(lift, stand + sum((q[n] - a[n] - (b[n] - a[n]) * k) * d[n] for n in range(3)))
    P = lambda base, out, dz=0.0: tuple(base[n] + d[n] * out + (dz if n == 2 else 0.0) for n in range(3))
    def corner(p0, p1, p2):
        return [tuple((1 - t) ** 2 * p0[n] + 2 * t * (1 - t) * p1[n] + t * t * p2[n] for n in range(3)) for t in (0, .15, .3, .5, .7, .85, 1)]
    path = ([P(a, -1.5)] + corner(P(a, lift - bend), P(a, lift), P(a, lift, bend))
            + corner(P(b, lift, -bend), P(b, lift), P(b, lift - bend)) + [P(b, -1.5)])
    return [rope(path, radius, 12, PIPE)] + [rope([P(e, -0.5), P(e, 0.9)], radius * 1.5, 12, IRON) for e in (a, b)]


def hang(path, colour, scale, long_axis, tris, angle, z_top):
    """A model hung against a calf at this angle: its long axis upright, its top at z_top, just clear of the skin.
    Returns its parts, its top and the outward direction."""
    parts = all_parts(Nif(path))
    vs = [s["verts"][i] for s, ts in parts for t in ts for i in t]
    lo, hi = [min(v[k] for v in vs) for k in range(3)], [max(v[k] for v in vs) for k in range(3)]
    length = (hi[long_axis] - lo[long_axis]) * scale
    pts = [skin(tris, z_top - length * k, angle) for k in (0.05, 0.2, 0.4, 0.6, 0.8, 0.95)]
    d = pts[0][1]
    n, along = (d[0], d[1], 0.0), (-d[1], d[0], 0.0)
    if long_axis == 1:                                   # the anchor: Y runs from the ring down to the flukes
        axes, anchor, thick = (along, (0.0, 0.0, -1.0), n), (0.0, lo[1], 0.0), 10.5 * scale     # the shank's half depth
    else:
        axes, anchor = ((-along[0], -along[1], 0.0), n, (0.0, 0.0, 1.0)), ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2])
        thick = (hi[1] - lo[1]) / 2 * scale
    far = max(pts, key=lambda q: q[0][0] * d[0] + q[0][1] * d[1])[0]
    at = (far[0] + d[0] * thick, far[1] + d[1] * thick, z_top)
    print("%s: %.1f tall, z %.1f to %.1f" % (os.path.basename(path), length, z_top - length, z_top))
    return [put(p, colour, *axes, (scale,) * 3, at, anchor=anchor) for p in parts], at, d


PLUMB = 9.0        # degrees: standing, the calf leans forward about this much, and what hangs from it should not (owner, 2026-12-25; measured on the screenshot)


def gear(side, tris, anchor=0.115, buoy=0.36, radius=0.75, z=41.0):
    """What hangs on one calf (tris: that leg's triangles): two pipes on the left; rope, anchor and buoy on the right."""
    if side < 0:
        return pipe(tris, 172, 25.0, 48.0, 1.15, 2.4) + pipe(tris, 200, 29.0, 44.0, 0.85, 1.9)
    out = lashed(tris, z, 4, radius, 17)
    high = z + 4 * radius * 1.95
    for path, colour, k, axis, angle, drop in ((ANCHOR, IRON, anchor, 1, -8, -1.0), (BUOY, BUOY_C, buoy, 2, 42, 0.5)):
        parts, at, d = hang(path, colour, k, axis, tris, angle, z - drop)
        parts, move = plumb(parts, at, d, tris, PLUMB)
        ring, h0 = move((at[0], at[1], at[2] - 1.5)), hull(section(tris, z))
        mid = [(min(q[k] for q in h0) + max(q[k] for q in h0)) / 2 for k in range(2)]
        above = math.degrees(math.atan2(ring[1] - mid[1], ring[0] - mid[0]))      # straight above its ring
        thin, line = radius * 0.7, []                      # its line: from behind the top turn, over them all, down to its ring
        for h, off in [(high + h, off) for h, off in tuck(radius, thin)[::-1]] + [(z + 3.0, radius * 2.5), (z + 0.6, radius * 2.5)]:
            p, e = bed(tris, min(h, high), above, radius)
            line.append((p[0] + e[0] * off, p[1] + e[1] * off, h))
        out += parts + [rope(smooth(line + [ring]), thin)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("rope", "boots", "both"))
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/pharos/legs"))
    ap.add_argument("--anchor", type=float, default=0.115)
    ap.add_argument("--buoy", type=float, default=0.36)
    ap.add_argument("--boot", type=float, default=1.3)
    ap.add_argument("--radius", type=float, default=0.75, help="rope radius")
    ap.add_argument("--size", type=int, default=420)
    args = ap.parse_args()
    bones = place["skeleton"](PA + "skeleton.nif")
    out, legs = [], {}
    for side, word in ((-1, "lleg"), (1, "rleg")):
        qs = place["posed"](PA + "mods/pa_t51_%s.nif" % word, bones)
        out += [(ARMOR, (q, q["tris"])) for q in qs]
        legs[side] = [tuple(q["verts"][i] for i in t) for q in qs for t in q["tris"]]
        if args.what == "boots":
            continue
        out += gear(side, legs[side], args.anchor, args.buoy, args.radius)
    if args.what != "rope":
        for side, bone in ((-1, "LLeg_Foot"), (1, "RLeg_Foot")):
            feet = [p for b, n, p in ph["outfit"](bones) if b == bone]
            pts = [s["verts"][i] for s, ts in feet for t in ts for i in t]
            lo, hi = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
            anchor = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
            foot = [v for t in legs[side] for v in t if v[2] < 16]
            fl, fh = [min(p[k] for p in foot) for k in range(3)], [max(p[k] for p in foot) for k in range(3)]
            print("diver foot", [round(h - l, 1) for l, h in zip(lo, hi)], "T-51 foot", [round(h - l, 1) for l, h in zip(fl, fh)])
            at = ((fl[0] + fh[0]) / 2, (fl[1] + fh[1]) / 2, fl[2])
            out += [put(p, BOOT, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (args.boot,) * 3, at, anchor=anchor) for p in feet]
    cb["COLOURS"][:] = [("armor", (150, 112, 62)), ("rope", (214, 190, 140)), ("iron", (62, 66, 72)), ("buoy", (225, 95, 45)), ("boot", (70, 150, 130)), ("pipe", (120, 165, 150))]
    up = (0, 0, 1)
    cb["nifpreview"]["VIEWS"][:] = [("front", (0, -1, 0), up), ("wearer's right", (-1, 0, 0), up), ("front right", (-1, -1, -0.25), up),
                                    ("back", (0, 1, 0), up), ("wearer's left", (1, 0, 0), up), ("front left", (1, -1, -0.25), up)]
    os.makedirs(args.outdir, exist_ok=True)
    render(out, args.size, os.path.join(args.outdir, "legs_%s.png" % args.what))


if __name__ == "__main__":
    main()
