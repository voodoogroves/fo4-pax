#!/usr/bin/env python3
"""Mock up the Dark Whisperer's vine CURTAIN: strands that start on the collar crest, run outward over the pauldron tops and
the back, and hang down, parting around the horns and plants (flat colours; no game model is written). Standard library only.

  python3 -I models/mockup_curtain.py [--tag T] [--step 9] [--layers 2] [--seed 1]

Reuses mockup_vines.py (suit loading, strand sources, renderer). Writes work/renders/vines/curtain_x1<tag>.png.
Coordinates: +X the wearer's right, +Y front (the chest plates are at +y, the back tanks at -y), +Z up. The collar crest is a ring
about (0, -6.5) at z 143 to 146, radius about 15.

Method: for each anchor angle theta about the collar centre, take the slice of the suit (body and both arms, not the helmet)
within a few degrees of theta. Walk a path along its upper surface outward from the crest (offset by `margin`); at a cliff
(the pauldron's edge) switch to hanging down the outermost wall. The strand's length runs along that path, its width
sideways. A strand whose path comes near a keep-out sphere (horn, fungus, blight, glow stalks) is dropped: the gap is the parting.
"""
import argparse
import math
import os
import random
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
mv = runpy.run_path(os.path.join(HERE, "mockup_vines.py"))
strands, dense, TONES, PLANTS, DLC = mv["strands"], mv["dense"], mv["TONES"], mv["PLANTS"], mv["DLC"]
GREEN, BROWN, BLACK, MOSS, TAN, BONE = mv["GREEN"], mv["BROWN"], mv["BLACK"], mv["MOSS"], mv["TAN"], mv["BONE"]
place, nifpreview, render = mv["place"], mv["nifpreview"], mv["render"]
PA = mv["PA"]

CENTRE = (0.0, -6.5)
R0 = 14.0                      # where each strand starts: just inside the crest (the top tucks under the helmet's neck)
RBIN = 1.0
ELBOW = 102.0
HORN_ROOT, HORN_DIR = (25.8, -2.0, 138.0), (0.55, 0.45, 0.75)


def keepouts():
    """(x, y, z, radius) spheres the curtain must part around: horns (root and two points along the horn), the plants."""
    out = []
    n = math.sqrt(sum(c * c for c in HORN_DIR))
    for sx in (1.0, -1.0):
        for k, r in ((0.0, 6.5), (7.0, 6.0), (14.0, 5.0), (21.0, 4.5)):
            out.append((sx * (HORN_ROOT[0] + HORN_DIR[0] / n * k), HORN_ROOT[1] + HORN_DIR[1] / n * k, HORN_ROOT[2] + HORN_DIR[2] / n * k, r))
    out += [(-23.5, -8.0, 140.0, 11.0),      # brain cluster on the left pauldron
            (9.0, -32.0, 131.0, 9.0),        # blight on the back
            (11.5, -10.5, 135.0, 7.0),       # three glowing stalks at the right of the collar
            (-24.0, 6.0, 114.0, 7.0),        # flower on the left arm
            (12.0, 11.0, 110.0, 6.0),        # flower on the torso
            (7.0, 17.0, 124.5, 7.0)]         # single brain fungus on the right chest
    return out


class Slice:
    """One angular slice of the suit about the collar centre: the top height by radius, the outer radius by height."""
    def __init__(self, polar, theta, half):
        self.top, self.wall = {}, {}
        for r, ang, z in polar:
            d = abs((ang - theta + 180.0) % 360.0 - 180.0)
            if d > half:
                continue
            i, j = int(r / RBIN), int(z / RBIN)
            if z > self.top.get(i, -1e9):
                self.top[i] = z
            if r > self.wall.get(j, -1e9):
                self.wall[j] = r
        # smooth the top over three bins; the wall, as a running maximum going down from the highest point
        self.zmax = max(self.wall) if self.wall else 0
        self.run = {}
        run = 0.0
        for j in range(self.zmax, -1, -1):
            run = max(run, self.wall.get(j, 0.0))
            self.run[j] = run

    def top_at(self, r):
        i = int(r / RBIN)
        vals = [self.top[k] for k in (i - 1, i, i + 1) if k in self.top]
        return max(vals) if vals else None

    def wall_at(self, z):
        return self.run.get(max(0, min(self.zmax, int(z / RBIN))), 0.0)


def walk(sl, z_end, margin, h=1.0):
    """The path (list of (r, z)) from the crest outward over the surface, then down the wall to z_end."""
    r = R0
    t = sl.top_at(r)
    if t is None:
        return None
    z = t + margin
    path = [(r, z)]
    hang = False
    for _ in range(400):
        if not hang:
            r2 = r + h
            zs = sl.top_at(r2)
            if zs is None or zs + margin < z - 1.5 * h:
                hang = True
                continue
            r, z = r2, zs + margin
        else:
            z -= h
            r = max(r, sl.wall_at(z) + margin)
            if z <= z_end:
                path.append((r, z))
                break
        path.append((r, z))
    return path


def length_of(path):
    return sum(math.dist(path[i], path[i + 1]) for i in range(len(path) - 1))


def at(path, cum, u):
    """Point and unit normal (outward and up) at arclength u along the path."""
    u = max(0.0, min(cum[-1], u))
    k = max(1, next((i for i, c in enumerate(cum) if c >= u), len(cum) - 1))
    a, b = path[k - 1], path[k]
    seg = (cum[k] - cum[k - 1]) or 1.0
    f = (u - cum[k - 1]) / seg
    p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    dr, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dr, dz) or 1.0
    return p, (-dz / n, dr / n)


def ribbon(st, path, theta, mir, wmax, depth):
    """One strand laid along `path` in the slice at angle theta: its length along the path, its width sideways."""
    verts, tris = st
    top = max(v[2] for v in verts)
    bot = min(v[2] for v in verts)
    cum = [0.0]
    for i in range(1, len(path)):
        cum.append(cum[-1] + math.dist(path[i - 1], path[i]))
    s = cum[-1] / (top - bot)
    width = max(v[0] for v in verts) - min(v[0] for v in verts)
    kx = min(1.0, wmax / (width * s)) if width * s > 0 else 1.0
    cx = (max(v[0] for v in verts) + min(v[0] for v in verts)) / 2
    cy = sum(v[1] for v in verts) / len(verts)
    ct, st_ = math.cos(math.radians(theta)), math.sin(math.radians(theta))
    out = []
    for lx, ly, lz in verts:
        (r, z), (nr, nz) = at(path, cum, (top - lz) * s)
        off = (ly - cy) * s * depth
        r += nr * off
        z += nz * off
        side = (lx - cx) * s * kx * mir
        x = CENTRE[0] + r * ct - side * st_
        y = CENTRE[1] + r * st_ + side * ct
        out.append((x, y, z))
    return {"verts": out, "tris": tris, "weights": [], "bones": []}


def near_keepout(shape, ko):
    pts = shape["verts"]
    for x, y, z, rad in ko:
        for p in pts[::2]:
            if (p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - z) ** 2 < rad * rad:
                return True
    return False


def octa(c, r, colour):
    vv = [(c[0] + r, c[1], c[2]), (c[0] - r, c[1], c[2]), (c[0], c[1] + r, c[2]), (c[0], c[1] - r, c[2]), (c[0], c[1], c[2] + r), (c[0], c[1], c[2] - r)]
    tt = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    return (colour, ({"verts": vv, "tris": tt, "weights": [], "bones": []}, tt))


def generate(pieces, strands_fn, step=5.0, layers=3, seed=1, front_gap=50.0, front_right=22.0, end_front=112.0, wmax=4.5, half=5.0, end_side=ELBOW, end_back=108.0,
             ko_scale=0.75, vary=1.0, min_aspect=0.08, max_aspect=0.22, use_keepouts=True):
    """The curtain's strands: a list of (tone, (shape, tris), theta) in world space. `strands_fn` is mockup_vines.strands (or the
    writer's recording copy of it)."""
    pts = dense([q for n in ("body", "larm", "rarm") for q in pieces[n]])
    polar = [(math.hypot(x - CENTRE[0], y - CENTRE[1]), math.degrees(math.atan2(y - CENTRE[1], x - CENTRE[0])) % 360.0, z)
             for x, y, z in pts if z > 95.0]
    hangers = [PLANTS + "vinehanging%02d.nif" % n for n in (3, 5, 7, 9, 11)] + [PLANTS + "vinehanginglarge0%d.nif" % n for n in (1, 2, 3)]
    dead = [PLANTS + "blastedforestvineshanging0%d.nif" % n for n in (1, 2)] + [DLC + "blastedforestvineshanging03.nif"]
    pool = [x for f in hangers + dead for x in strands_fn(f, min_aspect=min_aspect, max_aspect=max_aspect)]
    tones = [GREEN, BROWN, BLACK, MOSS, TAN]
    ko = [(x, y, z, r * ko_scale) for x, y, z, r in keepouts()] if use_keepouts else []
    rnd = random.Random(seed)
    items = []
    stats = {"kept": 0, "dropped": 0}
    for layer in range(layers):
        margin = 0.5 + 0.9 * layer
        theta = 90.0 + front_gap / 2 + step * (0.5 * layer)
        stop = 90.0 - front_gap / 2 + front_right + 360.0
        while theta <= stop:
            th = theta % 360.0
            back = abs(((th - 270.0 + 180.0) % 360.0) - 180.0) < 45.0           # within 45 degrees of straight back
            front = 20.0 < th < 100.0                                              # the right front: down the chest, ending above the belt
            z_end = (end_front if front else end_back if back else end_side) + rnd.uniform(-6.0, 4.0) - 3.0 * layer
            sl = Slice(polar, th, half)
            roll = rnd.random()
            if roll < 0.25 * vary:                           # a short tuft: a part of the way down
                frac = rnd.uniform(0.4, 0.62)
            elif roll < 0.8 * vary:                          # medium
                frac = rnd.uniform(0.68, 0.92)
            else:
                frac = 1.0
                if roll > 1.0 - 0.2 * vary:                  # a long one, well past the elbow
                    z_end -= rnd.uniform(8.0, 16.0)
            path = walk(sl, z_end, margin)
            if path and frac < 1.0:
                target, acc, cut = length_of(path) * frac, 0.0, 1
                while cut < len(path) - 1 and acc + math.dist(path[cut - 1], path[cut]) < target:
                    acc += math.dist(path[cut - 1], path[cut])
                    cut += 1
                path = path[:cut + 1]
            if path and length_of(path) > 12.0:
                st = pool[rnd.randrange(len(pool))]
                sh = ribbon(st, path, th, rnd.choice((-1.0, 1.0)), wmax, 0.6)
                if near_keepout(sh, ko):
                    stats["dropped"] += 1
                else:
                    items.append((tones[len(items) % len(tones)], (sh, sh["tris"]), th))
                    stats["kept"] += 1
            theta += step * rnd.uniform(0.85, 1.15)
    return items, ko, stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", default="")
    ap.add_argument("--size", type=int, default=420)
    ap.add_argument("--step", type=float, default=5.0, help="degrees between strands")
    ap.add_argument("--layers", type=int, default=3, help="how many offset layers of strands")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--front-gap", type=float, default=50.0, help="degrees left open at the front (+y)")
    ap.add_argument("--front-right", type=float, default=22.0, help="degrees the curtain reaches round the front on the right (+x) side")
    ap.add_argument("--end-front", type=float, default=112.0)
    ap.add_argument("--wmax", type=float, default=4.5, help="widest a strand may be")
    ap.add_argument("--half", type=float, default=5.0, help="half width of a slice in degrees")
    ap.add_argument("--end-side", type=float, default=ELBOW, help="z where the side strands end")
    ap.add_argument("--end-back", type=float, default=108.0, help="z where the back strands end")
    ap.add_argument("--no-keepouts", action="store_true")
    ap.add_argument("--vary", type=float, default=1.0, help="how much the lengths differ (0: all alike, 1: short, medium and long mixed)")
    ap.add_argument("--ko-scale", type=float, default=0.75, help="scale on the keep-out radii")
    ap.add_argument("--min-aspect", type=float, default=0.08)
    ap.add_argument("--max-aspect", type=float, default=0.22, help="strand width over height in the source (smaller: narrower strands)")
    ap.add_argument("--marks", action="store_true", help="draw the keep-out spheres as small markers")
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    nifpreview["COLOURS"][:] = TONES
    bones = place["skeleton"](PA + "skeleton.nif")
    pieces = {n: place["posed"](PA + "mods/pa_x1_%s.nif" % n, bones) for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg")}
    frame = place["posed"](PA + "frame.nif", bones)
    suit = [(mv["SUIT"], (q, q["tris"])) for n in pieces for q in pieces[n]] + [(mv["FRAME"], (q, q["tris"])) for q in frame]
    got, ko, stats = generate(pieces, strands, args.step, args.layers, args.seed, args.front_gap, args.front_right, args.end_front, args.wmax, args.half, args.end_side,
                              args.end_back, args.ko_scale, args.vary, args.min_aspect, args.max_aspect, not args.no_keepouts)
    items = [(c, sh) for c, sh, _ in got]
    if not args.no_keepouts:
        wh = runpy.run_path(os.path.join(HERE, "mockup_whisperer.py"))
        f3 = lambda t: tuple(float(n) for n in t.split(","))
        items += mv["horns_on_shoulders"](wh, HORN_ROOT, HORN_DIR, f3("-0.45,0.17,0.9"), 23.2, 1.0)
        if args.marks:
            items += [octa((x, y, z), 1.5, BONE) for x, y, z, _ in ko]
    nifpreview["VIEWS"][:] = [("back", (0, 1, 0), (0, 0, 1)), ("back right", (-1, 1, -0.2), (0, 0, 1)), ("right side", (-1, 0, 0), (0, 0, 1)),
                              ("top", (0, 0, -1), (0, 1, 0)), ("left side", (1, 0, 0), (0, 0, 1)), ("front left", (1, -1, -0.2), (0, 0, 1)), ("front", (0, -1, 0), (0, 0, 1)), ("front right", (-1, -1, -0.2), (0, 0, 1))]
    if args.only:
        nifpreview["VIEWS"][:] = [v for v in nifpreview["VIEWS"] if v[0] in args.only.split(",")]
    keep = lambda lst: [(c, (q, [t for t in q["tris"] if all(q["verts"][i][2] > 85 for i in t)])) for c, (q, _) in lst]
    out = os.path.join(REPO, "work/renders/vines")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "curtain_x1%s.png" % args.tag)
    render(keep(suit) + keep(items), args.size, path)
    print("drew", path, "strands kept", stats["kept"], "dropped near keep-outs", stats["dropped"])


if __name__ == "__main__":
    main()
