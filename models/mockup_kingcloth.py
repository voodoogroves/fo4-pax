#!/usr/bin/env python3
"""Mock up the King in Yellow's tabard on a plain T-60: the game's own raider tent cloth, front and back. Writes pictures only; writekingcloth.py writes the model.

  python3 -I mockup_kingcloth.py [--look robe|strip|torn|full] [--name N] [--pose stand|stride|crouch|aim|bend] [--back spine|hatch] [--bare] [--size W,H] [--views front,back,...]

The cloth is not made up: each panel is a tent cloth model (`setdressing/habitat/raidercamptentcloth0N.nif`) with its own outline, texture places, holes and rags,
cut finer and laid on the suit. It hangs by its two pulled corners from the T-60's own handle loops (chest and back). Going down, it lies on whatever sticks out most
and then falls straight; across, it is stretched tight, so it never dips into a hollow of the armor. Coordinates: X the wearer's right, Y forward, Z up.
Poses turn bones by hand; they show which parts the cloth hits, they are not the game's animations.
Sources go to work/king-cloth/src, pictures to work/renders/king-cloth, both git-ignored: they come from game files, keep them out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC, OUT = REPO + "/work/king-cloth/src", REPO + "/work/renders/king-cloth"
for d in (SRC, OUT, REPO + "/work/whisperer2"):
    os.makedirs(d, exist_ok=True)
scene = runpy.run_path(os.path.join(HERE, "whisperer2", "scene.py"))
scene["fetch"].__globals__.update(SRC=SRC, OUT=OUT, MAIN=REPO)
place, PA = scene["place"], scene["PA"]
YELLOW, STONE, FRAME = (222, 168, 62), (92, 91, 88), (62, 61, 59)
TENT = "setdressing/habitat/raidercamptentcloth%02d"
CELL, FALL, GAP, LIP = 1.0, 0.04, 0.7, 4.0                # the measuring grid; how far a hanging cloth falls back in per unit down; how far it stays off the armor; how much of the corners folds over the edge

# cloth: the tent's number; hooks: half the distance between its two corners and their height, on the handles; long: stretch down; turn: mirrored; folds: depth at the hem
LOOKS = {"strip": {"front": dict(cloth=6, hooks=(13.5, 132.5), long=1.12, turn=False, folds=2.4), "back": dict(cloth=6, hooks=(15.0, 143.0), long=1.12, turn=True, folds=2.8)},
         "torn": {"front": dict(cloth=7, hooks=(14.0, 132.5), long=1.25, turn=False, folds=2.4), "back": dict(cloth=6, hooks=(15.0, 143.0), long=1.12, turn=True, folds=2.8)},
         "full": {"front": dict(cloth=5, hooks=(15.0, 133.5), long=1.6, turn=False, folds=2.6), "back": dict(cloth=5, hooks=(16.0, 143.5), long=1.75, turn=True, folds=3.0)}}


def finer(part, longest):
    """The part with every edge at most `longest`, texture places in between. `longest` may be a rule: it gets the edge's middle, so neighbors always agree."""
    limit = longest if callable(longest) else lambda m: longest
    V, UV, T, mid = list(part["verts"]), list(part["uv"]), list(part["tris"]), {}
    while True:
        cut = {}
        for t in T:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                e = (min(a, b), max(a, b))
                if e not in cut and math.dist(V[a], V[b]) > limit(tuple((x + y) / 2 for x, y in zip(V[a], V[b]))):
                    cut[e] = len(V)
                    V.append(tuple((x + y) / 2 for x, y in zip(V[a], V[b])))
                    UV.append(tuple((x + y) / 2 for x, y in zip(UV[a], UV[b])))
        if not cut:
            return dict(part, verts=V, uv=UV, tris=T)
        new = []
        for a, b, c in T:
            m = [cut.get((min(p, q), max(p, q))) for p, q in ((a, b), (b, c), (c, a))]
            n = sum(x is not None for x in m)
            if n == 0:
                new.append((a, b, c))
            elif n == 3:
                new += [(a, m[0], m[2]), (m[0], b, m[1]), (m[2], m[1], c), (m[0], m[1], m[2])]
            else:
                while m[0] is None or (n == 2 and m[1] is None):      # turn it until the first cut edge leads
                    a, b, c, m = b, c, a, m[1:] + m[:1]
                new += [(a, m[0], c), (m[0], b, c)] if n == 1 else [(m[0], b, m[1]), (a, m[0], m[1]), (a, m[1], c)]
        T = new


def outside(shapes, side):
    """How far out the suit reaches (toward the front, side 1, or the back, -1) in every cell (x, z)."""
    far = {}
    for s in shapes:
        V = s["verts"]
        for a, b, c in s["tris"]:
            p, q, r = V[a], V[b], V[c]
            if min(abs(p[0]), abs(q[0]), abs(r[0])) > 26:
                continue
            n = max(1, int(max(math.dist(p, q), math.dist(q, r), math.dist(r, p)) / (CELL * .7)) + 1)
            for i in range(n + 1):
                for j in range(n + 1 - i):
                    u, v = i / n, j / n
                    w = 1 - u - v
                    x, y, z = (w * p[k] + u * q[k] + v * r[k] for k in range(3))
                    key = round(x / CELL), round(z / CELL)
                    y *= side
                    if y > far.get(key, -1e9):
                        far[key] = y
    return far


def tight(row):
    """A string pulled over the row's points from outside: the upper hull of (x, y)."""
    pts = sorted(row.items())
    hull = []
    for p in pts:
        while len(hull) > 1 and (hull[-1][0] - hull[-2][0]) * (p[1] - hull[-2][1]) >= (hull[-1][1] - hull[-2][1]) * (p[0] - hull[-2][0]):
            hull.pop()
        hull.append(p)
    out, k = {}, 0
    for x, _ in pts:
        while hull[k + 1:] and hull[k + 1][0] < x:
            k += 1
        a, b = hull[k], hull[min(k + 1, len(hull) - 1)]
        out[x] = a[1] if a == b else a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    return out


def panel(side, cloth, hooks, long, turn, folds, suit):
    """One hanging cloth. side: 1 front, -1 back."""
    part = next(p for p in scene["load"](TENT % cloth) if p["tris"])
    V = part["verts"]                                     # flat in Y and Z in its own model, X its small bulges
    left, right = (max(V, key=lambda v: v[2] * 1.0 + s * v[1]) for s in (-1, 1))
    scale, middle, top = 2 * hooks[0] / (right[1] - left[1]), (left[1] + right[1]) / 2, (left[2] + right[2]) / 2
    part = finer(dict(part, verts=[((v[1] - middle) * scale * (-1 if turn else 1), v[0] * scale, (top - v[2]) * scale * long) for v in V]), 2.4)      # (across, bulge, down)
    half = math.ceil(max(abs(v[0]) for v in part["verts"])) + 2
    cols, start = range(-half, half + 1), hooks[1] + 3
    far = outside(suit, side)
    rows, last = [], None
    for z in range(int(start), 8, -1):
        row = {x: far.get((x, z), -1e9) + GAP for x in cols}
        if last:
            row = {x: max(row[x], last[x] - FALL) for x in cols}
        elif min(row.values()) < -1e8:                    # nothing there yet: start from what is just below
            low = max(max(far.get((x, z - k), -1e9) for x in cols if abs(x) <= hooks[0] + 1) for k in range(6)) + GAP
            row = {x: max(row[x], low - 4) for x in cols}
        last = tight(row)
        rows.append(last)
    soft = [{x: sum(rows[min(len(rows) - 1, max(0, k + d))][min(half, max(-half, x + e))] * w * q for d, w in ((-2, .1), (-1, .2), (0, .4), (1, .2), (2, .1)) for e, q in ((-1, .25), (0, .5), (1, .25)))
             for x in cols} for k in range(len(rows))]
    rows = [{x: max(soft[k][x], far.get((x, int(start) - k), -1e9) + GAP * .6) for x in cols} for k in range(len(rows))]

    def depth(x, z):
        x, k = max(-half, min(half - 1e-6, x)), max(0, min(len(rows) - 1.000001, int(start) - z))
        i, j = math.floor(x), int(k)
        u, v = x - i, k - j
        return (1 - v) * ((1 - u) * rows[j][i] + u * rows[j][i + 1]) + v * ((1 - u) * rows[j + 1][i] + u * rows[j + 1][i + 1])
    # the cloth keeps its length: where the armor bulges, its hem comes up
    walk = {}
    for x in cols:
        z, run, line = hooks[1], 0.0, [(0.0, hooks[1])]
        while z > 10:
            run += math.hypot(.5, depth(x, z) - depth(x, z - .5))
            z -= .5
            line.append((run, z))
        walk[x] = line

    def height(x, down):
        def on(i):
            line = walk[max(-half, min(half, i))]
            if down <= 0:
                return hooks[1] - down
            k = next((k for k, q in enumerate(line) if q[0] >= down), len(line) - 1)
            a, b = line[k - 1], line[k]
            return a[1] + (b[1] - a[1]) * (down - a[0]) / (b[0] - a[0])
        i = math.floor(x)
        return on(i) + (on(i + 1) - on(i)) * (x - i)
    longest, verts = max(v[2] for v in part["verts"]), []
    for x, bulge, down in part["verts"]:
        z = height(x, down)
        t = max(0.0, min(1.0, down / longest))
        wave = folds * t ** 1.3 * (1 + math.sin(x * .62 + side * 1.1 + 1.3 * t)) / 2 + .35 * t * (1 + math.sin(x * 1.45 + 4 * t)) / 2      # only outward, so it stays off the armor
        over = max(0.0, LIP - down)                       # the corner tips fold in over the armor's edge, instead of standing up like horns
        z = min(z, hooks[1] - LIP + .2 * over)
        verts.append((x * (1 - .05 * t), side * (depth(x, z) + wave - 1.1 * over), z))
    return dict(part, verts=verts, name="front" if side > 0 else "back", col=YELLOW)


# ---- the belted robe: cloth wrapped round the body, not only hung before it ----
# half: how far each panel reaches round from the middle, along the armor; top, long: where it starts and its stretch down; crop: how much of the tent's upper part
# is left away; inner: (height, how far its inner edge stays from the middle of the back), for the two back strips
# how far each back strip's inner edge stays from the middle, by height; not the same on both sides, and only the wheel (|x| < 7.4, z 102 to 116) has to stay clear
NEAR = ((143, 0.0), (122, -1.0), (116.5, 4.2), (108, 5.0), (101, 4.6), (97, -4.0), (60, -4.0))       # the wearer's right: close round the wheel, and across the middle below it
WIDE = ((143, 5.5), (133, 5.5), (125, 7.0), (115, 7.5), (107, 4.8), (101, 4.2), (94, 1.0), (60, 1.0))      # the left: clear of the pipe's housing from the top on, and hanging wider
ROBE = dict(under=dict(cloth=7, half=29.0, top=133.0, long=.49, turn=True, folds=1.4, raw=(1.5, 2.6, 4, 0)), front=dict(cloth=6, half=14.0, top=133.0, long=1.09, turn=False, folds=2.0, raw=(1.0, 3.2, 11, 3.0)),
            backs=(dict(cloth=6, half=13.5, top=143.0, long=1.06, turn=True, folds=1.5, inner=NEAR, way=1, torn=(6.0, 3), raw=(9.5, 0, 0, 0)), dict(cloth=6, half=13.5, top=143.0, long=.97, turn=False, folds=1.5, inner=WIDE, way=-1, torn=(7.5, 7), raw=(9.5, 0, 0, 0))),
            rear=dict(cloth=5, half=17.0, top=101.5, long=.60, turn=True, folds=1.2, crop=.32), belt=(103.0, 109.0, 99.0),
            right=dict(cloth=5, half=36.0, top=135.0, long=.62, turn=False, folds=1.8, crop=.52, off=.7), left=dict(cloth=6, half=35.0, top=135.0, long=.40, turn=True, folds=1.8, crop=.5, off=.7),
  # a darker rag under each of them, at the back, toward the body: it fills the gap under the upper plate (start: the direction of its middle)
  right_tuck=dict(start=58, cloth=6, half=17.0, top=133.0, long=.62, turn=False, folds=1.0, crop=.45), left_tuck=dict(start=62, cloth=5, half=22.0, top=133.0, long=.66, turn=True, folds=1.0, crop=.45))
# raw: (how far down it is cut off, how deep the tears go, a number for them, how far its middle sags): a torn top edge, lying on the plate, instead of a straight one folded in; the back's is hidden under the hatch plate
HANG = .2                                                 # how far the back falls in toward the legs per unit below the belt (the front: FALL)
BELT, UNDER = (170, 122, 52), (196, 144, 54)
# the left forearm. strips: height of the middle at its two ends (0 the wrist joint), the direction it starts in, turns, width, how far off the arm, a number for its tears, color
FORE = dict(strips=((18.0, 2.5, 20, 4.2, 5.4, .3, 2, YELLOW), (4.5, 15.0, 75, 1.4, 3.8, 1.0, 9, UNDER)), end=dict(start=-38, cloth=6, half=3.4, top=3.5, long=1.6, turn=False, folds=.6, crop=.6, off=1.0))
STEP = 3.4                                                # how finely the cloth is cut, in units; the torn edges are cut finer
TURN = 120                                                # directions round the body: 0 is ahead, a quarter of them later is the wearer's right


def ring(a):
    return math.sin(2 * math.pi * a / TURN), math.cos(2 * math.pi * a / TURN)


def slices(shapes, middle, z0, z1):
    """The armor's points by height, from every triangle."""
    out = {}
    for s in shapes:
        V = s["verts"]
        for t in s["tris"]:
            p, q, r = (V[i] for i in t)
            if max(p[2], q[2], r[2]) < z0 or min(p[2], q[2], r[2]) > z1:
                continue
            n = int(max(math.dist(p, q), math.dist(q, r), math.dist(r, p)) / .9) + 1
            for i in range(n + 1):
                for j in range(n + 1 - i):
                    u, v = i / n, j / n
                    x, y, z = ((1 - u - v) * p[k] + u * q[k] + v * r[k] for k in range(3))
                    out.setdefault(round(z), set()).add((round(x - middle[0], 1), round(y - middle[1], 1)))
    return out


def around(points):
    """A string pulled round the points: its distance from the middle in every direction."""
    pts = sorted(points)
    half = []
    for order in (pts, pts[::-1]):
        h = []
        for p in order:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        half += h[:-1]
    out = []
    for a in range(TURN):
        dx, dy = ring(a)
        best = 0.0
        for (x0, y0), (x1, y1) in zip(half, half[1:] + half[:1]):
            ex, ey = x1 - x0, y1 - y0
            det = dx * ey - dy * ex
            if abs(det) > 1e-9:
                r, k = (x0 * ey - y0 * ex) / det, (x0 * dy - y0 * dx) / det
                if r > best and -1e-6 <= k <= 1 + 1e-6:
                    best = r
        out.append(best)
    return out


class Wrap:
    """The surface a cloth lies on: a distance from the middle for every direction and height."""

    def __init__(self, shapes, middle, top, low, belt=None):
        self.middle, self.top, self.low = middle, top, low
        pts, rows, last, empty = slices(shapes, middle, low, top + 2), {}, None, [0.0] * TURN
        smooth = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))
        body = {z: [r + GAP * .6 for r in around(pts[z])] if len(pts.get(z, ())) > 2 else empty for z in range(low, int(top) + 2)}
        self.belt = [belt[1] + (belt[0 if ring(a)[1] > 0 else 2] - belt[1]) * ring(a)[1] ** 2 for a in range(TURN)] if belt else None
        cinch = None
        for z in range(int(top) + 1, low - 1, -1):
            row = body[z] if last is None else [max(b, r - FALL * 2) for b, r in zip(body[z], last)]
            row = around([(r * ring(a)[0], r * ring(a)[1]) for a, r in enumerate(row)])
            last, rows[z] = row, row
        if belt:                                           # drawn in at the belt, and hanging free again below it
            cinch = [max(body[int(b)][a], body[int(b) - 1][a], .72 * rows[int(b)][a]) + .3 for a, b in enumerate(self.belt)]
            cinch = [sum(cinch[(a + d) % TURN] for d in range(-4, 5)) / 9 for a in range(TURN)]
            run = list(cinch)
            for z in range(int(top) + 1, low - 1, -1):
                for a in range(TURN):
                    up = z - self.belt[a]
                    if up >= 0:
                        rows[z][a] = max(min(body[z][a], rows[z][a]) if up > 2 else 0, cinch[a] + (rows[z][a] - cinch[a]) * smooth(up / 11))
                    else:
                        rear = smooth(-1.6 * ring(a)[1])      # 1 at the back, 0 at the sides and in front
                        run[a] = max(run[a] - FALL - (HANG - FALL) * rear, body[z][a] if up < -1.5 else 0, cinch[a] + min(1.6, -up * .22) * (1 - rear) - 20 * rear)
                        rows[z][a] = run[a]
        for _ in range(3):
            rows = {z: [(2 * r[a] + r[a - 1] + r[(a + 1) % TURN] + rows.get(z + 1, r)[a] + rows.get(z - 1, r)[a]) / 6 for a in range(TURN)] for z, r in rows.items()}
        for z, row in rows.items():                        # the smoothing must not let the armor through, least of all at its upper rim
            for a in range(TURN):
                if not belt or abs(z - self.belt[a]) > 2:
                    row[a] = max(row[a], body[z][a])
        self.rows, self.cinch = {z: [max(5.0, q) for q in r] for z, r in rows.items()}, cinch      # never nothing: a walk along it must get somewhere
        self.length = {z: sum(math.dist(self.flat(z, a), self.flat(z, a + 1)) for a in range(TURN)) for z in rows}

    def flat(self, z, a):
        i = math.floor(a)
        r = self.rows[z][i % TURN]
        if a != i:
            r += (self.rows[z][(i + 1) % TURN] - r) * (a - i)
        return r * ring(a)[0], r * ring(a)[1]

    def reach(self, z, a):
        z, i = max(self.low, min(self.top, z)), math.floor(a)
        k = min(int(z), int(self.top))
        v, u = z - k, a - i
        g = lambda q: self.rows[q][i % TURN] * (1 - u) + self.rows[q][(i + 1) % TURN] * u
        return g(k) * (1 - v) + g(min(k + 1, int(self.top) + 1)) * v

    def turned(self, z, start, way):
        """The direction that lies `way` along the cloth from `start` at this height."""
        row, a, left, step = max(self.low, min(int(self.top), int(z))), start, abs(way), 1 if way > 0 else -1
        while left > 0:
            d = math.dist(self.flat(row, a), self.flat(row, a + step))
            if d >= left:
                return a + step * left / d
            left -= d
            a += step
        return a

    def at(self, z, a, out=0.0):
        r = self.reach(z, a) + out
        f = 2 * math.pi * a / TURN
        return self.middle[0] + r * math.sin(f), self.middle[1] + r * math.cos(f), z


def notch(run, deep, seed):
    """How far a torn edge is eaten in at a place along it: long bites, and small uneven teeth on them."""
    pick = lambda n, k: (math.sin((n + 1) * 12.9898 * k + seed * 78.233) * 43758.5453) % 1
    out = 0.0
    for size, part in ((9.0, .5), (3.7, .32), (1.5, .18)):
        n = math.floor(run / size)
        t = run / size - n
        out += part * (pick(n, size) * (1 - t) + pick(n + 1, size) * t)
    return deep * max(0.0, out * 1.7 - .35)


def tear(part, keep):
    """Cut a cloth along keep(vertex) = 0, exactly, and throw away the side below it."""
    V, UV, T, new = list(part["verts"]), list(part["uv"]), [], {}
    K = [keep(v) for v in V]

    def cut(a, b):
        e = (min(a, b), max(a, b))
        if e not in new:
            t = K[e[0]] / (K[e[0]] - K[e[1]])
            new[e] = len(V)
            V.append(tuple(p + (q - p) * t for p, q in zip(V[e[0]], V[e[1]])))
            UV.append(tuple(p + (q - p) * t for p, q in zip(UV[e[0]], UV[e[1]])))
        return new[e]
    for t in part["tris"]:
        face = []
        for a, b in zip(t, t[1:] + t[:1]):
            if K[a] >= 0:
                face.append(a)
            if (K[a] >= 0) != (K[b] >= 0):
                face.append(cut(a, b))
        T += [(face[0], face[i], face[i + 1]) for i in range(1, len(face) - 1)]
    used = sorted({i for t in T for i in t})
    at = {i: n for n, i in enumerate(used)}
    return dict(part, verts=[V[i] for i in used], uv=[UV[i] for i in used], tris=[tuple(at[i] for i in t) for t in T])


def wrapped(wrap, name, start, cloth, half, top, long, turn, folds, col=YELLOW, lip=LIP, fold_at=.62, off=0.0, crop=0.0, inner=None, way=1, torn=None, raw=None):
    """A tent cloth laid round a Wrap. start: the direction of its middle."""
    part = next(p for p in scene["load"](TENT % cloth) if p["tris"])
    V = part["verts"]
    left, right = (max(V, key=lambda v: v[2] + s * v[1]) for s in (-1, 1))
    scale, middle, high = 2 * half / (right[1] - left[1]), (left[1] + right[1]) / 2, (left[2] + right[2]) / 2
    part = finer(dict(part, verts=[((v[1] - middle) * scale * (-1 if turn else 1), 0.0, (high - v[2]) * scale * long) for v in V]), STEP)
    if crop:                                               # only its lower part, with the ragged hem; the straight cut is hidden
        cut = crop * max(v[2] for v in part["verts"])
        keep = [t for t in part["tris"] if max(part["verts"][i][2] for i in t) > cut]
        used = sorted({i for t in keep for i in t})
        at = {i: n for n, i in enumerate(used)}
        part = dict(part, verts=[(part["verts"][i][0], 0.0, max(0.0, part["verts"][i][2] - cut)) for i in used], uv=[part["uv"][i] for i in used], tris=[tuple(at[i] for i in t) for t in keep])
    if torn:                                               # its inner edge eaten away
        part = tear(finer(part, lambda m: 1.2 if half + way * m[0] < 9 else STEP), lambda v: half + way * v[0] - .05 - notch(v[2], *torn))

    if raw:
        lip = 0
        part = tear(finer(part, lambda m: 1.2 if m[2] < raw[0] + raw[1] + raw[3] + 1 else STEP), lambda v: v[2] - raw[0] - .01 - notch(v[0] + 60, *raw[1:3]) - raw[3] * max(0.0, 1 - (v[0] / half) ** 2))

    def across(z, x):
        """How far from the middle a cloth point lies at a height."""
        if not inner:
            return x * gather(z)
        (z1, d1), (z0, d0) = next(((p, q) for p, q in zip(inner, inner[1:]) if z >= q[0]), inner[-2:])
        t = max(0.0, min(1.0, (z - z0) / (z1 - z0)))
        return way * (d0 + (d1 - d0) * t * t * (3 - 2 * t) + (half + way * x) * gather(z))
    ref = wrap.length[min(int(top) - 10, int(wrap.top))]
    gather = lambda z: .35 + .65 * wrap.length[max(wrap.low, min(int(wrap.top), int(z)))] / ref      # the belt draws the folds together
    walks = {}

    def walk(k):
        if k not in walks:
            z, run, line = top, 0.0, [(0.0, top)]
            r = wrap.reach(z, wrap.turned(z, start, across(z, k)))
            while z > wrap.low + 1:
                z -= .5
                q = wrap.reach(z, wrap.turned(z, start, across(z, k)))
                run += math.hypot(.5, min(1.2, abs(q - r)))
                r = q
                line.append((run, z))
            walks[k] = line
        return walks[k]

    def height(x, down):
        def on(k):
            line = walk(k)
            i = min(len(line) - 1, max(1, next((i for i, q in enumerate(line) if q[0] >= down), len(line) - 1)))
            (r0, z0), (r1, z1) = line[i - 1], line[i]
            return z0 + (z1 - z0) * (down - r0) / (r1 - r0)
        k = math.floor(x)
        return on(k) + (on(k + 1) - on(k)) * (x - k)
    longest, verts = max(v[2] for v in part["verts"]), []
    for x, _, down in part["verts"]:
        over = max(0.0, lip - down)
        z = min(height(x, max(0.0, down)), top - lip + .2 * over)
        a = wrap.turned(z, start, across(z, x))
        t = max(0.0, min(1.0, down / longest))
        tight = min(1.0, abs(z - wrap.belt[round(a) % TURN]) / 7) if wrap.belt else 1.0
        wave = tight * (folds * t ** 1.1 * (1 + math.sin(x * fold_at + start + 1.3 * t)) / 2 + .4 * t * (1 + math.sin(x * 1.45 + 4 * t)) / 2)
        if wrap.belt:                                      # small gathers just above and below the belt
            wave += .5 * max(0.0, 1 - abs(z - wrap.belt[round(a) % TURN]) / 9) * (1 + math.sin(x * 2.3)) / 2
        lift = off * min(1.0, .35 + max(0.0, (124 - z) / 12))    # the upper layer lies close on the chest
        verts.append(wrap.at(z, a, lift + wave - 1.1 * over))
    return dict(part, verts=verts, name=name, col=col)


def rag_belt(wrap, model):
    """A twisted strip of the same cloth round the belt line, a knot at the wearer's left front, and two loose ends. Its texture is a strip of the tent's."""
    out, n, across = [], 2 * TURN, 7
    for name, first, last in (("belt_front", -n // 4, n // 4), ("belt_back", n // 4, 3 * n // 4)):
        verts, uv, tris = [], [], []
        for i in range(first, last + 1):
            a = i / 2
            for j in range(across):
                w = j / (across - 1) * 2 - 1               # -1 lower edge, 1 upper edge
                width = 2.1 + .35 * math.sin(i * .21) + .25 * math.sin(i * .57 + 1)
                z = wrap.belt[round(a) % TURN] + w * width + .5 * math.sin(i * .13)
                thick = 1.0 + 1.0 * math.sqrt(max(0.0, 1 - w * w)) + .28 * math.sin(4.2 * w + i * .33)      # two or three twisted folds along it
                r = wrap.cinch[round(a) % TURN] * (1 - a % 1) + wrap.cinch[(round(a - .01) + 1) % TURN] * (a % 1) if a % 1 else wrap.cinch[int(a) % TURN]
                f = 2 * math.pi * a / TURN
                verts.append((wrap.middle[0] + (r + thick) * math.sin(f), wrap.middle[1] + (r + thick) * math.cos(f), z))
                k = abs((i * .011) % 2 - 1)
                uv.append((.07 + .045 * (w + 1), .10 + .16 * k))
        for i in range(last - first):
            for j in range(across - 1):
                p = i * across + j
                tris += [(p, p + across, p + 1), (p + 1, p + across, p + across + 1)]
        out.append(dict(model, verts=verts, uv=uv, tris=tris, name=name, col=BELT))
    spot = -9.0                                            # where the knot is, in directions
    x, y, z = wrap.at(wrap.belt[int(spot)], spot, 2.6)
    verts, uv, tris = [], [], []
    for i in range(9):
        for j in range(16):
            p, q = math.pi * i / 8, 2 * math.pi * j / 16
            k = 1 + .12 * math.sin(3 * q + 2 * p)
            verts.append((x + 2.9 * k * math.sin(p) * math.cos(q), y + 1.7 * k * math.sin(p) * math.sin(q), z + 2.7 * k * math.cos(p)))
            uv.append((.08 + .006 * j, .12 + .02 * i))
    for i in range(8):
        for j in range(16):
            a, b = i * 16 + j, i * 16 + (j + 1) % 16
            tris += [(a, a + 16, b), (b, a + 16, b + 16)]
    out.append(dict(model, verts=verts, uv=uv, tris=tris, name="belt_front", col=BELT))
    for shift, long, half in ((-2.0, .92, 2.9), (1.6, .7, 2.5)):
        end = wrapped(wrap, "front", spot + shift, 6, half, wrap.belt[int(spot)] - .5, long * 3.2, shift > 0, .8, BELT, 0)
        end["verts"] = [(lambda m, d: (v[0] + d[0] * m, v[1] + d[1] * m, v[2]))(1.9, ring(spot)) for v in end["verts"]]
        out.append(end)
    return out


def forearm(whole, model):
    """Ragged strips wound tight round the wearer's left forearm, and a short torn end at the wrist. Worked out with the forearm standing upright
    (up: toward the elbow), then turned back. All of it rides the one forearm bone."""
    bones = place["skeleton"](PA + "skeleton.nif")
    elbow, wrist = (place["to_model"](bones[b], (0, 0, 0)) for b in ("LArm_ForeArm1", "LArm_Hand"))
    size = math.dist(elbow, wrist)
    up = [(a - b) / size for a, b in zip(elbow, wrist)]
    ahead = [(1.0 if k == 1 else 0.0) - up[1] * up[k] for k in range(3)]
    n = math.sqrt(sum(q * q for q in ahead))
    ahead = [q / n for q in ahead]
    side = [ahead[1] * up[2] - ahead[2] * up[1], ahead[2] * up[0] - ahead[0] * up[2], ahead[0] * up[1] - ahead[1] * up[0]]
    axes = (side, ahead, up)
    stand = lambda p: tuple(sum((p[k] - wrist[k]) * e[k] for k in range(3)) for e in axes)
    back = lambda p: tuple(wrist[k] + sum(p[i] * axes[i][k] for i in range(3)) for k in range(3))
    arm = []
    for s in whole:
        if s["piece"] not in ("larm", "frame") or "Hands" in s["name"]:
            continue
        mine = lambda i: sum(w for b, w in s["weights"][i] if s["bones"][b].startswith("LArm_ForeArm")) > .5
        keep = [t for t in s["tris"] if all(mine(i) for i in t)]
        if keep:
            arm.append(dict(s, tris=keep, verts=[stand(v) for v in s["verts"]]))
    zs = [s["verts"][i][2] for s in arm for t in s["tris"] for i in t]
    low, top = math.floor(min(zs)), math.ceil(max(zs))
    limb = Wrap(arm, (0.0, 0.0), top, low - 12)
    pts, rows = slices(arm, (0.0, 0.0), low, top), {}      # pulled tight at every height; a Wrap by itself hangs straight down from the widest place
    for z in sorted(limb.rows, reverse=True):
        rows[z] = [r + .35 for r in around(pts[z])] if len(pts.get(z, ())) > 2 and low < z < top else rows.get(z + 1, limb.rows[z])
    for _ in range(2):
        rows = {z: [max(r[a], (r[a - 1] + r[(a + 1) % TURN] + rows.get(z + 1, r)[a] + rows.get(z - 1, r)[a]) / 4) for a in range(TURN)] for z, r in rows.items()}
    limb.rows = {z: [max(3.0, q) for q in r] for z, r in rows.items()}
    limb.length = {z: sum(math.dist(limb.flat(z, a), limb.flat(z, a + 1)) for a in range(TURN)) for z in rows}
    print("forearm: from %.0f to %.0f along its axis, wrist at 0, elbow at %.0f" % (low, top, size))
    out = []
    for first, last, start, turns, wide, lift, seed, col in FORE["strips"]:
        steps, rows = int(turns * 72), 9
        verts = [(i, 0.0, j * wide / (rows - 1)) for i in range(steps + 1) for j in range(rows)]
        uv = [(.07 + .09 * j / (rows - 1), .10 + .16 * abs((i * .013 + seed * .37) % 2 - 1)) for i in range(steps + 1) for j in range(rows)]
        tris = [t for i in range(steps) for j in range(rows - 1) for q in (i * rows + j,) for t in ((q, q + 1, q + rows), (q + 1, q + rows + 1, q + rows))]
        flat = dict(model, verts=verts, uv=uv, tris=tris, name="forearm", col=col)
        flat = tear(flat, lambda v: v[2] - notch(v[0] * .7, 1.9, seed) - .01)      # both long edges, then both ends, torn
        flat = tear(flat, lambda v: wide - v[2] - notch(v[0] * .7, 1.3, seed + 3) - .01)
        flat = tear(flat, lambda v: min(v[0], steps - v[0]) * .7 - notch(v[2] * 2, 4.0, seed + 5) - .01)
        put = []
        for i, _, w in flat["verts"]:
            t = i / steps
            z = first + (last - first) * t + .9 * math.sin(i * .061 + seed) + .4 * math.sin(i * .17 + 2 * seed) + (w - wide / 2)
            a = start + i * TURN / 72
            fold = .22 * (1 + math.sin(w * 2.4 + i * .05 + seed)) + .12 * math.sin(i * .4 + w)
            put.append(back(limb.at(max(low, min(top, z)), a, lift + .55 * (1 - w / wide) + fold)[:2] + (z,)))       # its lower edge lies over the next turn
        out.append(dict(flat, verts=put))
    end = wrapped(limb, "forearm", FORE["end"]["start"], col=UNDER, lip=0, **{k: v for k, v in FORE["end"].items() if k != "start"})
    out.append(dict(end, verts=[back(v) for v in end["verts"]]))
    return out


def robe(whole):
    """The belted robe: front and back panels, the belt, and a stole from under each upper shoulder plate."""
    whole = weighed(whole)
    limb = lambda s, ids: any("Arm" in s["bones"][b] or "Pauldron" in s["bones"][b] or "HEAD" in s["bones"][b] for i in ids for b, w in s["weights"][i] if w > .3)
    core, sides = [], {"r": [], "l": []}
    for s in whole:
        if "Hands" in s["name"] or s["piece"] == "helmet":
            continue
        for g in scene["NP"]["loose_parts"](s):
            pts = [s["verts"][i] for t in g for i in t]
            lo, hi = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
            if s["piece"] in ("larm", "rarm"):
                if hi[2] < 140:                            # not the upper plate: the cloth comes from under it
                    sides[s["piece"][0]].append(dict(s, tris=g))
            elif s["piece"] == "body" and (lo[1] > 16.5 and lo[2] > 122 or lo[2] > 135 and hi[1] - lo[1] < 2):
                continue                                   # the handles: they stick out through the cloth
            elif hi[1] < -19 and max(-lo[0], hi[0]) < 7.6 and lo[2] > 100:
                continue                                   # the wheel and the pipe over it, which show between the back strips
            else:
                keep = [t for t in g if not limb(s, t)]      # "Arm" also leaves out all on Tank_Armor, the hatch: the back comes from under its plate
                if keep:
                    core.append(dict(s, tris=keep))
    body = Wrap(core, (0.0, -6.0), 145, 34, ROBE["belt"])
    under = wrapped(body, "front", 0, col=UNDER, **ROBE["under"])
    backs = [wrapped(body, "back", TURN // 2, **b) for b in ROBE["backs"]]      # split round the wheel, so the hand can reach it
    rear = wrapped(body, "back", TURN // 2, col=UNDER, lip=0, **ROBE["rear"])      # over the backside, from under the belt, under the strips
    backs = [tear(b, lambda v: 134.0 - v[2]) for b in backs]      # above that they would stand out behind the neck, inside the hatch plate
    for b in backs:
        b["verts"] = [(v[0], v[1] - .9 * max(0.0, min(1.0, (102 - v[2]) / 6)), v[2]) if v[1] < -12 else v for v in b["verts"]]
    front = wrapped(body, "front", 0, off=.9, **ROBE["front"])      # the long, moth-eaten strip, over the wide cloth that goes round the sides
    out = [under, front, rear] + backs + rag_belt(body, front)
    for side, piece, sign in (("right", "r", 1), ("left", "l", -1)):
        out.append(wrapped(Wrap(sides[piece], (sign * 24.0, -6.0), 135, 78), side, sign * TURN // 4, fold_at=.8, **ROBE[side]))
        out.append(wrapped(Wrap(sides[piece], (sign * 24.0, -6.0), 135, 78), side, sign * ROBE[side + "_tuck"]["start"], fold_at=.9, col=UNDER, **{k: v for k, v in ROBE[side + "_tuck"].items() if k != "start"}))
    out += forearm(whole, front)
    return out


def suit(pieces=("body", "helmet", "larm", "rarm", "lleg", "rleg")):
    return scene["suit"](pieces, True, STONE, FRAME, "t60")


def tabard(look, around=None):
    """Both panels of a look, as parts."""
    if look == "robe":
        return robe(around or suit())
    around = [s for s in around or suit() if s["piece"] in ("body", "lleg", "rleg", "frame") and "Hands" not in s["name"]]
    return [panel(1, suit=around, **LOOKS[look]["front"]), panel(-1, suit=around, **LOOKS[look]["back"])]


LOW = ["legs"]                                            # what the front below the belt follows: "legs" (the thighs, as a coat's skirt) or "spine"
BACK = ["hatch"]                                          # the whole back rises with the hatch (owner, 2027-01-01); or "spine": below the belt it hangs from the spine


def share(name, v):
    """Which bones carry a cloth point, and how much. Never the pelvis, whose sway moved the Whisperer's vines. The front hangs from the chest and passes to the
    spine below the belt. The back hangs from the hatch, which is what its handles are on (it opens when you get in), and passes to the spine below the belt;
    BACK "hatch", the one built, keeps all of it on the hatch: nothing stretches when that opens, but in a crouch the panel stands out more."""
    step = lambda a, b: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (a - v[2]) / (a - b))))
    if name in ("left", "right"):                          # the stoles ride the shoulder plates they come from
        return [("LR"[name == "right"] + "_Pauldron", 1.0)]
    if name == "forearm":
        return [("LArm_ForeArm1", 1.0)]
    if name.startswith("belt"):                            # as the cloth under it, one share for its whole height
        name, v = name[5:], (v[0], v[1], 102.0)
    if name == "back":
        low = step(112.0, 88.0) if BACK[0] == "spine" else 0.0
        return [(b, w) for b, w in (("Tank_Armor", 1 - low), ("SPINE1", low)) if w > 1e-4]
    if LOW[0] == "legs":
        low, leg, right = step(110.0, 102.0), .85 * step(103.0, 88.0), (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (v[0] + 7) / 14)))
        return [(b, w) for b, w in (("Chest", 1 - low), ("SPINE1", low * (1 - leg)), ("RLeg_Thigh", low * leg * right), ("LLeg_Thigh", low * leg * (1 - right))) if w > 1e-4]
    low, lower = step(110.0, 100.0), step(100.0, 84.0)
    return [(b, w) for b, w in (("Chest", 1 - low), ("SPINE2", low * (1 - lower)), ("SPINE1", low * lower)) if w > 1e-4]


# degrees about the wearer's left-right axis (plus: leans forward, or swings a leg back), and how far the whole body drops
POSES = {"stand": ({}, 0), "stride": ({"RLeg_Thigh": -32, "RLeg_Calf": 22, "LLeg_Thigh": 26, "LLeg_Calf": 24, "Chest": 5}, 3),
         "crouch": ({"RLeg_Thigh": -68, "RLeg_Calf": 95, "LLeg_Thigh": -52, "LLeg_Calf": 95, "SPINE1": 10, "SPINE2": 10, "Chest": 12}, 26),
         "aim": ({"LArm_UpperArm": -25, "LArm_ForeArm1": -60, "RArm_UpperArm": -25, "RArm_ForeArm1": -60}, 0),      # both arms brought up, as with a weapon
         "open": ({"Tank_Armor": 55}, 0),                     # the hatch up, about as when getting in
         "bend": ({"SPINE1": 10, "SPINE2": 10, "Chest": 12}, 0)}


def poser(pose):
    """A function (weights by bone name, point) -> the point in the pose."""
    nif = scene["Nif"](PA + "skeleton.nif")
    up, name = nif.parents(), {i: nif.av_object(i)[0] for i, b in enumerate(nif.blocks) if b[0] in place["NODES"]}
    parent = {name[i]: name.get(up.get(i)) for i in name}
    bones = place["skeleton"](PA + "skeleton.nif")
    turns, drop = POSES[pose]
    at = {b: place["to_model"](bones[b], (0, 0, 0)) for b in turns}
    chains = {}

    def move(weights, p):
        total = sum(w for _, w in weights)
        out = [0.0, 0.0, 0.0]
        for bone, w in weights:
            if bone not in chains:
                chain, b = [], bone
                while b:
                    if b in turns:
                        chain.append((at[b], math.radians(turns[b])))
                    b = parent.get(b)
                chains[bone] = chain
            q = p
            for (_, cy, cz), a in chains[bone]:           # from the bone up to the root
                y, z, c, s = q[1] - cy, q[2] - cz, math.cos(a), math.sin(a)
                q = (q[0], cy + y * c + z * s, cz - y * s + z * c)
            for k in range(3):
                out[k] += w * q[k] / total
        return out[0], out[1], out[2] - drop
    return move


def moved(parts, cloth, pose):
    move, out = poser(pose), []
    for s in parts:
        out.append(dict(s, verts=[move([(s["bones"][b], w) for b, w in ws], v) for v, ws in zip(s["verts"], s["weights"])]))
    for s in cloth:
        out.append(dict(s, verts=[move(share(s["name"], v), v) for v in s["verts"]]))
    return out


def weighed(parts):
    """The suit's shapes with their bones, which scene.py leaves out."""
    bones, found = place["skeleton"](PA + "skeleton.nif"), {}
    for piece in {s["piece"] for s in parts}:
        for q in place["posed"](PA + ("frame.nif" if piece == "frame" else "mods/pa_t60_%s.nif" % piece), bones):
            found[piece, q["name"]] = q
    return [dict(s, bones=found[s["piece"], s["name"]]["bones"], weights=found[s["piece"], s["name"]]["weights"]) for s in parts]


VIEWS = {"front": (0, -1, 0), "back": (0, 1, 0), "left": (1, 0, 0), "right": (-1, 0, 0), "fr": (-.75, -1, -.15), "fl": (.75, -1, -.15), "br": (-.75, 1, -.15), "bl": (.75, 1, -.15)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--look", default="robe", choices=["robe"] + list(LOOKS))
    ap.add_argument("--name")
    ap.add_argument("--pose", default="stand", choices=POSES)
    ap.add_argument("--back", default="hatch", choices=("spine", "hatch"), help="what the lower back panel is tied to")
    ap.add_argument("--low", default="legs", choices=("legs", "spine"), help="what the front below the belt follows")
    ap.add_argument("--bare", action="store_true", help="the torso alone: no helmet, arms or legs")
    ap.add_argument("--size", default="560,820")
    ap.add_argument("--views", default="front,fr,back,br")
    args = ap.parse_args()
    BACK[0], LOW[0] = args.back, args.low
    whole = suit()
    cloth = tabard(args.look, whole)
    parts = [s for s in whole if not args.bare or s["piece"] in ("body", "frame")]
    parts = moved(weighed(parts), cloth, args.pose) if args.pose != "stand" else parts + cloth
    views = args.views.split(",")
    for s in cloth:
        zs = [v[2] for v in s["verts"]]
        print("%s: %d triangles, hangs from %.0f to %.0f" % (s["name"], len(s["tris"]), max(zs), min(zs)))
    scene["picture"](parts, "%s.png" % (args.name or "%s_%s" % (args.look, args.pose)), [(VIEWS[v],) for v in views], tuple(int(x) for x in args.size.split(",")), len(views))


if __name__ == "__main__":
    main()
