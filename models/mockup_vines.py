#!/usr/bin/env python3
"""Mock up the Dark Whisperer's vine and moss drapes on the X-01 (flat colours; no game model is written). Standard library only.

  python3 -I mockup_vines.py [--suit-only] [--tag T]

Reads the power armor pieces from ~/Games/pax-build/extracted (build/build.sh) and the vine and moss models from
work/whisperer/vines/meshes (extract landscape/plants/ vines and moss with baunpack). Draws work/renders/vines/drape_x1<tag>.png.
Coordinates: X to the wearer's right, Y forward?, Z up (checked by the suit-only render). Game-derived pictures: never commit them.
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
SUIT, FRAME = 1, 2      # the render's colour numbers start at 1
VINES = os.path.join(REPO, "work/whisperer/vines/meshes/")
PLANTS = VINES + "landscape/plants/"
DLC = VINES + "dlc04/landscape/plants/"
# flat colours for the render only: the game textures set the real tone (dark brown, black, green)
TONES = [("suit", (120, 124, 130)), ("frame", (70, 70, 72)), ("vine green", (62, 96, 48)), ("dark brown", (84, 58, 38)),
         ("black green", (34, 52, 36)), ("moss", (110, 120, 60)), ("dead tan", (128, 108, 72)), ("bone", (232, 224, 200))]
GREEN, BROWN, BLACK, MOSS, TAN, BONE = 3, 4, 5, 6, 7, 8
CELL = 1.5


class Envelope:
    """The suit's outer surface seen from the front (sign -1) or the back (+1), as a height map over (x, z): the
    outermost y of the body, frame and legs in each cell, then pushed outward by the largest bump nearby."""
    def __init__(self, shapes, sign, window=3):
        self.sign = sign
        xs = [v[0] for q in shapes for v in q["verts"]]
        zs = [v[2] for q in shapes for v in q["verts"]]
        self.x0, self.z0 = min(xs), min(zs)
        self.nx = int((max(xs) - self.x0) / CELL) + 1
        self.nz = int((max(zs) - self.z0) / CELL) + 1
        grid = [[None] * self.nz for _ in range(self.nx)]
        for q in shapes:
            for v in q["verts"]:
                i, j = int((v[0] - self.x0) / CELL), int((v[2] - self.z0) / CELL)
                best = grid[i][j]
                if best is None or sign * v[1] > sign * best:
                    grid[i][j] = v[1]
        for j in range(self.nz):                       # fill gaps (between the legs) from the nearest filled cell in the row
            for i in range(self.nx):
                if grid[i][j] is None:
                    near = [grid[k][j] for k in range(max(0, i - 14), min(self.nx, i + 15)) if grid[k][j] is not None]
                    grid[i][j] = max(near, key=lambda y: sign * y) if near else 0.0
        out = [[None] * self.nz for _ in range(self.nx)]
        for i in range(self.nx):
            for j in range(self.nz):
                out[i][j] = max((grid[k][m] for k in range(max(0, i - window), min(self.nx, i + window + 1))
                                 for m in range(max(0, j - window), min(self.nz, j + window + 1))), key=lambda y: sign * y)
        self.grid = out

    def cloth(self, z_top):
        """A per-column running outermost value going down from z_top: cloth cannot hang inside what is above it."""
        j_top = min(self.nz - 1, int((z_top - self.z0) / CELL))
        cum = [[None] * self.nz for _ in range(self.nx)]
        for i in range(self.nx):
            run = None
            for j in range(self.nz - 1, -1, -1):
                if j <= j_top:
                    y = self.grid[i][j]
                    run = y if run is None or self.sign * y > self.sign * run else run
                    cum[i][j] = run
                else:
                    cum[i][j] = self.grid[i][j]
        return cum

    def at(self, cum, x, z):
        i = max(0, min(self.nx - 1, int((x - self.x0) / CELL)))
        j = max(0, min(self.nz - 1, int((z - self.z0) / CELL)))
        return cum[i][j]


def strands(path, min_tris=9, min_height=100.0, max_aspect=0.5, min_aspect=0.16):
    """The loose strands of a vine or moss model: (vertex list, triangle list) each, in the model's own space."""
    out = []
    for q in Nif(path).shapes():
        for part in loose_parts(q):
            ids = sorted({i for t in part for i in t})
            at = {v: n for n, v in enumerate(ids)}
            verts = [q["verts"][i] for i in ids]
            height = max(v[2] for v in verts) - min(v[2] for v in verts)
            width = max(v[0] for v in verts) - min(v[0] for v in verts)
            # a hanging strand: tall, and narrow beside its height (wide flat strips and diagonal pieces are left out)
            if len(part) >= min_tris and height >= min_height and min_aspect * height <= width <= max_aspect * height:
                out.append((verts, [tuple(at[i] for i in t) for t in part]))
    return out


def hang(strand, env, cum, ax, z_top, length, tone, mirror=1.0, margin=1.2, depth=0.6, cap=None, tuck=0.0, tuck_len=6.0, pull=None):
    """One strand scaled to `length`, its top at (ax, z_top), draped outside the suit's surface."""
    verts, tris = strand
    top = max(v[2] for v in verts)
    s = length / (top - min(v[2] for v in verts))
    cx = (max(v[0] for v in verts) + min(v[0] for v in verts)) / 2
    cy = sum(v[1] for v in verts) / len(verts)
    out = []
    for lx, ly, lz in verts:
        x = ax + (lx - cx) * s * mirror
        z = z_top - (top - lz) * s
        base = env.at(cum, x, z)
        if cap is not None:                            # cloth may stand off the surface by `cap` at most (a tighter fit)
            near = env.at(env.grid, x, z)
            if env.sign * (base - near) > cap:
                base = near + env.sign * cap
        y = base + env.sign * margin + (ly - cy) * s * depth
        if env.sign * (y - base) < margin:
            y = base + env.sign * margin
        y -= env.sign * tuck * max(0.0, min(1.0, (z - (z_top - tuck_len)) / tuck_len))    # the flat top sinks into the body
        if pull:                                       # the sides bend in toward the body: (x where it starts, depth at |x|=15)
            y -= env.sign * pull[1] * max(0.0, min(1.0, (abs(x) - pull[0]) / (15.0 - pull[0]))) ** 1.5
        out.append((x, y, z))
    shape = {"verts": out, "tris": tris, "weights": [], "bones": []}
    return (tone, (shape, tris))


def zone(env, files, xs, z_top, length, tones, seed, jitter=0.25, margin=1.2, cap=None, tuck=0.0, pull=None):
    """A row of strands across the suit: one per x, cycling through the source files, lengths varied."""
    import random
    rnd = random.Random(seed)
    pool = [(f, s) for f in files for s in strands(f)]
    cum = env.cloth(max(z_top(x) for x in xs) if callable(z_top) else z_top)
    items = []
    for n, x in enumerate(xs):
        f, st = pool[rnd.randrange(len(pool))]
        L = (length(x) if callable(length) else length) * (1 + rnd.uniform(-jitter, jitter))
        items.append(hang(st, env, cum, x, (z_top(x) if callable(z_top) else z_top) + rnd.uniform(-1.0, 1.0), L, tones[n % len(tones)], rnd.choice((-1.0, 1.0)),
                          margin=margin, cap=cap, tuck=tuck, pull=pull))
    return items


ELBOW_Z = 102.0            # where the side and back drapes end: the bottom of the upper-arm plate (the forearm bone is at 106.5)
DTH = 3.0                  # degrees per bin in the shoulder's polar height map


def dense(shapes):
    """Every vertex plus the centre of each triangle: a denser point cloud of the surface for a height map."""
    pts = []
    for q in shapes:
        v = q["verts"]
        pts += v
        pts += [tuple((v[a][k] + v[b][k] + v[c][k]) / 3 for k in range(3)) for a, b, c in q["tris"]]
    return pts


class Shoulder:
    """The area around one shoulder in polar coordinates about its centre (looking from above): the outermost radius
    of the arm and pauldron by angle and height, and the pauldron's lower rim by angle. Built for the wearer's LEFT
    (outward is -x); the right arm is built mirrored and flipped back."""
    def __init__(self, arm, core, centre, pauldron_z=120.0, rim_fn=None):
        self.c = centre
        self.nb = int(360 / DTH)
        pts = dense(arm) + [p for p in dense(core) if math.dist((p[0], p[1]), centre) < 42 and p[2] > 95]
        self.z0 = min(p[2] for p in pts)
        self.nz = int((max(p[2] for p in pts) - self.z0) / CELL) + 1
        grid = [[None] * self.nz for _ in range(self.nb)]
        for x, y, z in pts:
            r = math.hypot(x - centre[0], y - centre[1])
            if r < 2.0:
                continue
            b = int((math.degrees(math.atan2(y - centre[1], x - centre[0])) % 360) / DTH) % self.nb
            j = int((z - self.z0) / CELL)
            if grid[b][j] is None or r > grid[b][j]:
                grid[b][j] = r
        # the pauldron: the arm's loose parts that sit wholly above pauldron_z; its lowest point by angle is the rim
        rim = [None] * self.nb
        for q in arm:
            for part in loose_parts(q):
                vs = [q["verts"][i] for i in {i for t in part for i in t}]
                if min(v[2] for v in vs) < pauldron_z:
                    continue
                for x, y, z in vs + [tuple((q["verts"][a][k] + q["verts"][b2][k] + q["verts"][c][k]) / 3 for k in range(3))
                                      for a, b2, c in part]:
                    b = int((math.degrees(math.atan2(y - centre[1], x - centre[0])) % 360) / DTH) % self.nb
                    for bb in (b - 1, b, (b + 1) % self.nb):
                        if rim[bb % self.nb] is None or z < rim[bb % self.nb]:
                            rim[bb % self.nb] = z
        for b in range(self.nb):                      # fill angles the pauldron does not reach from the nearest ones
            if rim[b] is None:
                rim[b] = next((rim[(b + d) % self.nb] for d in range(1, self.nb) for d in (d, -d) if rim[(b + d) % self.nb] is not None), 125.0)
        if rim_fn:
            rim = [rim_fn(b * DTH + DTH / 2) for b in range(self.nb)]
        self.rim = rim
        self.grid = grid
        # per angle: the outermost radius going down from the rim (cloth hangs off the pauldron's edge, not inside what is above it)
        self.cum = []
        for b in range(self.nb):
            col = [None] * self.nz
            run = 0.0
            j_rim = int((rim[b] - self.z0) / CELL)
            for j in range(self.nz - 1, -1, -1):
                for bb in (b - 1, b, (b + 1) % self.nb):
                    g = grid[bb % self.nb][j]
                    if g is not None and j <= j_rim + 2 and g > run:
                        run = g
                col[j] = run
            self.cum.append(col)

    def at(self, theta, z):
        b = int((theta % 360) / DTH) % self.nb
        j = max(0, min(self.nz - 1, int((z - self.z0) / CELL)))
        return self.cum[b][j]

    def rim_z(self, theta):
        return self.rim[int((theta % 360) / DTH) % self.nb]


def mirrored(shapes):
    return [{"verts": [(-x, y, z) for x, y, z in q["verts"]], "tris": q["tris"], "weights": [], "bones": []} for q in shapes]


def polar_strand(sh, st, theta, top_z, length, mir, r_ref, margin, tuck, flip, depth=0.6, max_deg=None):
    """One strand hung from height top_z at angle theta about the polar centre, draped outside the surface, its top tucked in."""
    verts, tris = st
    top = max(v[2] for v in verts)
    s = length / (top - min(v[2] for v in verts))
    cx = (max(v[0] for v in verts) + min(v[0] for v in verts)) / 2
    cy = sum(v[1] for v in verts) / len(verts)
    out = []
    span = math.degrees((max(v[0] for v in verts) - min(v[0] for v in verts)) * s / r_ref)
    k = min(1.0, max_deg / span) if max_deg and span > 0 else 1.0     # a cap on how far one strand fans round
    for lx, ly, lz in verts:
        th = theta + math.degrees((lx - cx) * s * mir / r_ref) * k
        z = top_z - (top - lz) * s
        base = sh.at(th, z)
        r = max(base + margin + (ly - cy) * s * depth, base + margin)
        r -= tuck * max(0.0, min(1.0, (z - (top_z - 8.0)) / 8.0))          # the top goes up under what is above
        x = sh.c[0] + r * math.cos(math.radians(th))
        out.append((-x if flip else x, sh.c[1] + r * math.sin(math.radians(th)), z))
    return {"verts": out, "tris": tris, "weights": [], "bones": []}


def shoulder_drape(sh, pool, tones, seed, flip, elbow=ELBOW_Z, step=11.0, sweep=(268.0, 80.0), tuck=5.0, margin=0.2, front_frac=0.5, lift=3.5):
    """Strands hung from the pauldron's lower rim, tucked a little up under it, longest (to the elbow) on the outer side
    and back and shorter at the front. `flip` mirrors the result for the right shoulder."""
    import random
    rnd = random.Random(seed)
    items = []
    theta = sweep[0]
    while theta >= sweep[1]:
        st = pool[rnd.randrange(len(pool))]
        inner = theta > 280.0 or theta < 100.0
        for _ in range(30):                                # toward the neck only narrow strands: wide cards come out as flaps
            w = max(v[0] for v in st[0]) - min(v[0] for v in st[0])
            h = max(v[2] for v in st[0]) - min(v[2] for v in st[0])
            if not inner or w <= 0.3 * h:
                break
            st = pool[rnd.randrange(len(pool))]
        rim_z = sh.rim_z(theta)
        reach = 0.0 if theta >= 270 else min(1.0, (270.0 - theta) / 50.0)
        if theta < 105.0:                                  # the inner back, toward the neck: tapering shorter
            reach *= 0.6 + 0.4 * max(0.0, (theta - sweep[1]) / (105.0 - sweep[1]))
        length = (rim_z + lift - elbow) * (front_frac + (1.0 - front_frac) * reach) * (1 + rnd.uniform(-0.18, 0.18))
        r_ref = max(14.0, sh.at(theta, rim_z))       # a floor on the radius: close to the joint an arc would fan out
        shape = polar_strand(sh, st, theta, rim_z + lift, length, rnd.choice((-1.0, 1.0)), r_ref, margin, tuck, flip)
        items.append((tones[len(items) % len(tones)], (shape, shape["tris"])))
        theta -= step * rnd.uniform(0.85, 1.15)
    return items


HEAD_C = (0.0, -1.5)       # the helmet's centre seen from above (its front, the mask, is -y)


def hood_drape(helmet, pool, tones, seed, layers=(147.0, 144.0, 141.0, 138.0), bottom=124.0, open_front=55.0, step=7.0, face=90.0):
    """A hood of shingled strands round the helmet: each layer hangs from a lower ring than the one above, from the crown
    to the neck, and the face (the mask side, 270 degrees) is left open `open_front` degrees each way."""
    import random
    rnd = random.Random(seed)
    sh = Shoulder(helmet, [], HEAD_C, rim_fn=lambda th: layers[0] + 2.0)
    items = []
    for k, z_top in enumerate(layers):
        theta = face + open_front + rnd.uniform(0, step) + (step / 2 if k % 2 else 0.0)
        while theta < face + 360.0 - open_front:
            st = pool[rnd.randrange(len(pool))]
            r_ref = max(6.0, sh.at(theta, z_top))
            length = (z_top + 2.5 - bottom) * (1 + rnd.uniform(-0.2, 0.15))
            shape = polar_strand(sh, st, theta, z_top + 2.5, length, rnd.choice((-1.0, 1.0)), r_ref, 0.4, 2.5, False, max_deg=step * 0.9)
            items.append((tones[len(items) % len(tones)], (shape, shape["tris"])))
            theta += step * rnd.uniform(0.8, 1.2)
    return items


def hood_crown(pool, tones, seed, centre=HEAD_C, face=90.0, gap=40.0, z0=155.0, reach=10.5, count=34):
    """Strands lying outward from the middle of the helmet's open top, like a parting in hair, so the top reads as a mass
    of green; none over the face sector."""
    import random, math as m
    rnd = random.Random(seed)
    items = []
    for i in range(count):
        th = face + gap + (360.0 - 2 * gap) * (i + rnd.uniform(-0.3, 0.3)) / count
        verts, tris = pool[rnd.randrange(len(pool))]
        top = max(v[2] for v in verts); bot = min(v[2] for v in verts)
        cx = (max(v[0] for v in verts) + min(v[0] for v in verts)) / 2
        ln = reach * rnd.uniform(0.85, 1.25)
        s = ln / (top - bot)
        wmax = max(abs(v[0] - cx) for v in verts) * s
        ws = min(1.0, 2.2 / wmax) if wmax else 1.0
        c, sn = m.cos(m.radians(th)), m.sin(m.radians(th))
        out = []
        for lx, ly, lz in verts:
            t = (top - lz) * s
            w = (lx - cx) * s * ws
            out.append((centre[0] + t * c - w * sn, centre[1] + t * sn + w * c, z0 - 0.35 * t + 0.3 * ly * s * 0.1))
        shape = {"verts": out, "tris": tris, "weights": [], "bones": []}
        items.append((tones[len(items) % len(tones)], (shape, shape["tris"])))
    return items


def hood_sweep(pool, tones, seed, front=(5.0, 151.0), half_width=8.0, count=17, side_count=5, back=-1.5):
    """Hair, not a starburst: strands start along a line across the top of the forehead and are pushed back over the crown
    (fanning slightly), then a few from each side of the crown run out and down over the sides of the head."""
    import random, math as m
    rnd = random.Random(seed)
    items = []

    def lay(start, heading_deg, length, drop, tone_i, lift=0.0):
        verts, tris = pool[rnd.randrange(len(pool))]
        top = max(v[2] for v in verts); bot = min(v[2] for v in verts)
        cx = (max(v[0] for v in verts) + min(v[0] for v in verts)) / 2
        s_ = length * rnd.uniform(0.85, 1.2) / (top - bot)
        wmax = max(abs(v[0] - cx) for v in verts) * s_
        ws = min(1.0, 2.0 / wmax) if wmax else 1.0
        c, sn = m.cos(m.radians(heading_deg)), m.sin(m.radians(heading_deg))
        out = []
        for lx, ly, lz in verts:
            t = (top - lz) * s_
            w = (lx - cx) * s_ * ws
            out.append((start[0] + t * c - w * sn, start[1] + t * sn + w * c, start[2] + lift * t - drop * t + 0.03 * ly * s_))
        shape = {"verts": out, "tris": tris, "weights": [], "bones": []}
        items.append((tones[tone_i % len(tones)], (shape, tris)))

    for i in range(count):                       # the forehead line, pushed back (heading 270 = toward the back, -y)
        x = -half_width + 2 * half_width * (i + rnd.uniform(-0.25, 0.25)) / (count - 1)
        lay((x, front[0] - 0.015 * x * x, front[1] + rnd.uniform(-0.4, 0.4)), 270.0 + 2.6 * x + rnd.uniform(-6, 6),
            rnd.uniform(11.0, 15.0), 0.10, i)
    for side in (1.0, -1.0):                      # over the sides: out and down, a little to the back
        for i in range(side_count):
            y = 2.0 - 10.0 * (i + rnd.uniform(-0.2, 0.2)) / max(1, side_count - 1)
            heading = (0.0 if side > 0 else 180.0) + side * -1.0 * (20.0 + 6.0 * i) * (1 if side > 0 else -1) * -1
            lay((side * 8.2, y, 150.6), (-25.0 - 6.0 * i) if side > 0 else (205.0 + 6.0 * i),
                rnd.uniform(7.0, 10.0), 0.75, i + 2)
    return items


def hood_fur(helmet, pool, tones, seed, density=30.0, size=(5.0, 8.0), lift=0.5, tilt=18.0, centre=(0.0, -2.0, 141.0),
             heading=(0.0, -0.6, -1.0)):
    """The head covered the way the Pack Pouncer's fur covers its arms (mockup_bearowl.scatter): many small vine and moss cards
    sampled over the helmet's own triangles (random points, weighted by area), each lying on the surface a little above it,
    its top at the point and its length running down the surface (back over the crown, down the sides), tilted off it.
    `density` is cards per 100 square units. The face (the front, below the brow) stays bare."""
    import random, math as m
    rnd = random.Random(seed)

    def sub(a, b): return tuple(x - y for x, y in zip(a, b))
    def add(a, b): return tuple(x + y for x, y in zip(a, b))
    def mul(a, k): return tuple(x * k for x in a)
    def dot(a, b): return sum(x * y for x, y in zip(a, b))
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    def norm(a):
        n = m.sqrt(dot(a, a)) or 1.0
        return tuple(x / n for x in a)

    tris_, areas, normals = [], [], []
    for q in helmet:
        v = q["verts"]
        for a, b, c in q["tris"]:
            pa, pb, pc = v[a], v[b], v[c]
            mid = tuple((pa[k] + pb[k] + pc[k]) / 3 for k in range(3))
            cr = cross(sub(pb, pa), sub(pc, pa))
            n = norm(cr)
            if dot(n, sub(mid, centre)) < 0:
                n = mul(n, -1.0)
            if mid[2] < 134.0 or (mid[1] > 2.0 and mid[2] < 147.0):          # below the rim, or the face: bare
                continue
            tris_.append((pa, pb, pc)); areas.append(m.sqrt(dot(cr, cr)) / 2); normals.append(n)
    total = sum(areas)
    items = []
    for _ in range(int(total * density / 100.0)):
        r, acc = rnd.uniform(0, total), 0.0
        for i, ar in enumerate(areas):
            acc += ar
            if acc >= r:
                break
        pa, pb, pc = tris_[i]
        u, w_ = rnd.random(), rnd.random()
        if u + w_ > 1:
            u, w_ = 1 - u, 1 - w_
        pt = add(pa, add(mul(sub(pb, pa), u), mul(sub(pc, pa), w_)))
        N = normals[i]
        down = sub(heading, mul(N, dot(N, heading)))
        if dot(down, down) < 0.05:
            down = (m.cos(rnd.uniform(0, 6.3)), m.sin(rnd.uniform(0, 6.3)), 0.0)
        A = norm(down)
        tl = m.radians(tilt)
        A = norm(add(mul(A, m.cos(tl)), mul(N, m.sin(tl))))
        side = norm(cross(A, N))
        verts, tris = pool[rnd.randrange(len(pool))]
        tp = max(v_[2] for v_ in verts); bt = min(v_[2] for v_ in verts)
        cx = (max(v_[0] for v_ in verts) + min(v_[0] for v_ in verts)) / 2
        cy = sum(v_[1] for v_ in verts) / len(verts)
        s_ = rnd.uniform(*size) / (tp - bt)
        wmax = max(abs(v_[0] - cx) for v_ in verts) * s_
        ws = min(1.0, 3.5 / wmax) if wmax else 1.0
        flip = rnd.choice((-1.0, 1.0))
        base = add(pt, mul(N, lift))
        out = []
        for lx, ly, lz in verts:
            t = (tp - lz) * s_
            p = add(add(base, mul(A, t)), add(mul(side, (lx - cx) * s_ * ws * flip), mul(N, (ly - cy) * s_ * 0.5)))
            out.append(p)
        shape = {"verts": out, "tris": tris, "weights": [], "bones": []}
        items.append((tones[len(items) % len(tones)], (shape, tris)))
    return items


def hood_shell(helmet, offset=1.8, centre=(0.0, -2.0, 141.0), hem=-64.0, open_phi=52.0, open_lo=-38.0, open_hi=30.0):
    """A hood draped over the helmet: a smooth cloth dome, not the helmet's own lumps. The helmet's outer reach along each
    direction from `centre` (azimuth phi from the front, +y; elevation theta) is read into a grid, filled and blurred smooth,
    pushed out by `offset`, and let fall below the helmet's rim in a flared cowl down to elevation `hem`. The face is open:
    the front within `open_phi` degrees across and between `open_lo` and `open_hi` degrees up, with a rolled edge."""
    import math as m
    NP, NT = 48, 24                      # azimuth bins (7.5 degrees), elevation rings
    th0, th1 = hem, 90.0
    pts = []
    for q in helmet:
        v = q["verts"]
        pts += v + [tuple((v[a][k] + v[b][k] + v[c][k]) / 3 for k in range(3)) for a, b, c in q["tris"]]
    reach = [[None] * (NT + 1) for _ in range(NP)]
    for x, y, z in pts:
        dx, dy, dz = x - centre[0], y - centre[1], z - centre[2]
        r = m.sqrt(dx * dx + dy * dy + dz * dz)
        phi = m.degrees(m.atan2(dx, dy)) % 360.0
        th = m.degrees(m.asin(dz / r))
        if th < th0:
            continue
        i, j = int(phi / 360.0 * NP) % NP, int(round((th - th0) / (th1 - th0) * NT))
        if reach[i][j] is None or r > reach[i][j]:
            reach[i][j] = r
    for j in range(NT + 1):              # the pole: one value
        col = [reach[i][j] for i in range(NP) if reach[i][j] is not None]
        if j == NT:
            for i in range(NP):
                reach[i][j] = max(col) if col else 12.0
    for _ in range(60):                  # fill the gaps from their neighbours
        changed = False
        for i in range(NP):
            for j in range(NT + 1):
                if reach[i][j] is None:
                    nb = [reach[(i + di) % NP][j + dj] for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
                          if 0 <= j + dj <= NT and reach[(i + di) % NP][j + dj] is not None]
                    if nb:
                        reach[i][j] = sum(nb) / len(nb)
                        changed = True
        if not changed:
            break
    for i in range(NP):
        for j in range(NT + 1):
            if reach[i][j] is None:
                reach[i][j] = 12.0
    reach = [[max(reach[(i + di) % NP][min(NT, max(0, j + dj))] for di in (-1, 0, 1) for dj in (-1, 0, 1)) for j in range(NT + 1)]
             for i in range(NP)]         # swell by one cell so the blur does not cut into the helmet
    for _ in range(4):                   # blur: cloth, not a cast
        reach = [[(reach[i][j] * 2 + reach[(i + 1) % NP][j] + reach[(i - 1) % NP][j]
                   + reach[i][max(0, j - 1)] + reach[i][min(NT, j + 1)]) / 6.0 for j in range(NT + 1)] for i in range(NP)]
    verts, ring = [], []
    for j in range(NT + 1):
        th = th0 + (th1 - th0) * j / NT
        row = []
        for i in range(NP):
            phi = 360.0 * i / NP
            r = reach[i][j] + offset
            if th < -20.0:               # below the helmet's rim the cloth flares out to the shoulders, more at the back
                back = 0.5 - 0.5 * m.cos(m.radians(phi))
                r += (-20.0 - th) * (0.10 + 0.14 * back)
            r += 0.35 * m.sin(m.radians(phi * 5.0 + th * 2.0))      # a little drape
            t, p_ = m.radians(th), m.radians(phi)
            row.append(len(verts))
            verts.append((centre[0] + r * m.cos(t) * m.sin(p_), centre[1] + r * m.cos(t) * m.cos(p_), centre[2] + r * m.sin(t)))
        ring.append(row)
    tris = []
    for j in range(NT):
        for i in range(NP):
            i2 = (i + 1) % NP
            a, b, c, d = ring[j][i], ring[j][i2], ring[j + 1][i2], ring[j + 1][i]
            ph = (360.0 * (i + 0.5) / NP + 180.0) % 360.0 - 180.0
            th = th0 + (th1 - th0) * (j + 0.5) / NT
            if abs(ph) < open_phi and open_lo < th < open_hi and ((ph / open_phi) ** 2 + ((th - (open_lo + open_hi) / 2) / ((open_hi - open_lo) / 2)) ** 2) < 1.0:
                continue
            tris += [(a, c, b), (a, d, c)]      # wound so the outside faces out (the cloth is one-sided in game)
    used = sorted({i for t in tris for i in t})
    remap = {o: n for n, o in enumerate(used)}
    shape = {"verts": [verts[i] for i in used], "tris": [tuple(remap[i] for i in t) for t in tris], "weights": [], "bones": []}
    return [(GREEN, (shape, shape["tris"]))]


HORN_SRC = {}        # id(tris) -> (model path, which horn): the writer reads each horn's own vertices back from its source


def horns_on_shoulders(wh, at, out, curl, length, thick, sink=1.0):
    """The Brahmiluff horn pair, each rooted flush on the round spot on the front of the pauldron (`at`, the right side's
    point; the left mirrors it). `out` is the spot's outward direction (x outward): the horn grows along it, then curls
    toward `curl` (up and back). `sink` pushes the root a little into the plate so it sits flush."""
    items = []
    for side in (1.0, -1.0):
        n = wh["norm"]((side * out[0], out[1], out[2]))
        base = (side * at[0] - n[0] * sink, at[1] - n[1] * sink, at[2] - n[2] * sink)
        v, t = wh["horn_on"](wh["BRAHMILUFF"], "horn%d" % (0 if side > 0 else 1), base, n,
                             wh["norm"]((side * curl[0], curl[1], curl[2])), length, thick)
        HORN_SRC[id(t)] = (wh["BRAHMILUFF"], "horn%d" % (0 if side > 0 else 1))
        items.append((BONE, ({"verts": v, "tris": t, "weights": [], "bones": []}, t)))
    return items


class Tagged(list):
    """A list of drape items that remembers which group (front, back, tails, L, R, helmet, horns) each was added under."""
    tag = ""

    def __init__(self):
        super().__init__()
        self.labels = []

    def __iadd__(self, items):
        self.extend(items)
        self.labels += [self.tag] * len(items)
        return self


def layout(args, pieces, frame):
    """All the drape items (colour, (shape, tris)), with `.labels` naming each one's group."""
    drape = Tagged()
    if not args.suit_only:
        core = [q for n in ("body", "lleg", "rleg") for q in pieces[n]] + frame
        front, back = Envelope(core, -1), Envelope(core, +1)
        hangers = [PLANTS + "vinehanging%02d.nif" % n for n in (3, 5, 7, 9, 11)] + [PLANTS + "vinehanginglarge0%d.nif" % n for n in (1, 2, 3)]
        moss = [PLANTS + "smarshmoss0%d.nif" % n for n in (1, 3, 4)]
        dead = [PLANTS + "blastedforestvineshanging0%d.nif" % n for n in (1, 2)] + [DLC + "blastedforestvineshanging03.nif"]
        row = lambda n, step: [(k - (n - 1) / 2) * step for k in range(n)]
        # tighter envelopes for the waistcloths: a small window and a cap on how far cloth stands off the suit
        front_t, back_t = Envelope(core, -1, window=1), Envelope(core, +1, window=1)
        half = 16.0
        # front waistcloth: a V hung from the bottom of the chest plates (tucked under them), its tip at the groin (mid thigh at most)
        v_end = lambda x: args.vtip + (args.hip_end - args.vtip) * min(1.0, abs(x) / half)
        drape.tag = 'front'; drape += zone(front_t, hangers + moss, row(13, 2.5), args.front_top, lambda x: args.front_top - v_end(x),
                      [BLACK, GREEN, BROWN, MOSS], args.seed + 3, margin=0.2, cap=2.5, tuck=5.0, pull=(args.pull_from, args.pull))
        # back waistcloth: hung along the ring's lower arc (the ring is centred at z 121, radius 12.8), ending at the hips
        ring = lambda x: min(args.back_cap, 121.0 - math.sqrt(max(0.0, 12.8 ** 2 - x * x))) + 5.0
        drape.tag = 'back'; drape += zone(back_t, moss + dead, row(13, 2.5), ring, lambda x: ring(x) - args.back_end,
                      [MOSS, BROWN, BLACK, TAN], args.seed + 5, margin=0.7, cap=2.5, tuck=3.0)
        # shoulders: drapes under the pauldron rim, a different mix on each side
        mixes = {"L": hangers + moss + dead, "R": dead + moss + hangers[:3]}
        pools = {k: [x for f in v for x in strands(f)] for k, v in mixes.items()}
        for side, sign, seed in (("L", 1.0, args.seed + 11), ("R", -1.0, args.seed + 12)):
            arm = pieces["larm" if side == "L" else "rarm"]
            arm_l = arm if side == "L" else mirrored(arm)
            core_l = core if side == "L" else mirrored(core)
            sh = Shoulder(arm_l, core_l, (-22.5, -4.0))
            drape.tag = side; drape += shoulder_drape(sh, pools[side], [GREEN, BROWN, BLACK, MOSS, TAN], seed, flip=(side == "R"), elbow=args.elbow)
    if args.head_vines and not args.suit_only and not args.no_hood:
        pool = [x for f in hangers + moss for x in strands(f, max_aspect=0.4)] + [x for f in dead for x in strands(f, max_aspect=0.3)]
        allp = [q for n in pieces for q in pieces[n]] + frame      # hood tails over the back: draped over everything below
        env_all = Envelope(allp, -1)
        drape.tag = 'tails'
        if not args.no_tails: drape += zone(env_all, hangers + dead, row(7, 3.2), 141.0, lambda x: 33.0 - 1.5 * abs(x),
                      [BLACK, GREEN, BROWN, MOSS], args.seed + 31, margin=0.8)
        if 0: print('tails', [(round(min(v[1] for v in it[1][0]['verts']),1),round(max(v[1] for v in it[1][0]['verts']),1),round(min(v[2] for v in it[1][0]['verts'])),round(max(v[2] for v in it[1][0]['verts']))) for it in drape[-7:]], file=sys.stderr)
        drape.tag = 'helmet'
        if args.green_hood: drape += hood_shell(pieces["helmet"], args.hood_offset)
        # the head's cover: the leafy vine creeper sprigs (broad cards, not the hanging strips), like the Pack's fur cards
        leaf = [x for n in ("vinecreepersmall01", "vinecreepersmall02", "vinecreepersmall03", "vinecreeperxsmall01", "vinecreeperxsmall02",
                            "vinecreepermed01", "vinecreepermed02") for x in strands(PLANTS + n + ".nif", min_tris=3, min_height=60.0, max_aspect=1.6, min_aspect=0.45)]
        if not args.no_hair: drape += hood_fur(pieces["helmet"], leaf, [BLACK, GREEN, BROWN, MOSS], args.seed + 22, density=args.fur_density)
        drape += hood_drape(pieces["helmet"], pool, [BLACK, GREEN, BROWN, MOSS], args.seed + 21)
    if not args.suit_only and not args.no_horns:
        wh = runpy.run_path(os.path.join(HERE, "mockup_whisperer.py"))
        f3 = lambda t: tuple(float(n) for n in t.split(","))
        drape.tag = 'horns'; drape += horns_on_shoulders(wh, f3(args.horn_at), f3(args.horn_out), f3(args.horn_curl), args.horn_len, args.horn_thick)
    return drape


def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suit-only", action="store_true")
    ap.add_argument("--tag", default="")
    ap.add_argument("--size", type=int, default=420)
    ap.add_argument("--head", action="store_true", help="draw the head and shoulders only, close up")
    ap.add_argument("--only", default="", help="draw only these views, by name (comma separated)")
    ap.add_argument("--no-tails", action="store_true")
    ap.add_argument("--mark", default="", help="debug: x,y,z points (right side; mirrored) to mark with small octahedra")
    ap.add_argument("--probe", default="", help="debug: view,px,py;... prints the world point under each pixel")
    ap.add_argument("--no-hair", action="store_true", help="leave the head bare")
    ap.add_argument("--fur-density", type=float, default=30.0, help="small vine cards on the head, per 100 square units of helmet")
    ap.add_argument("--green-hood", action="store_true", help="a green hood over the whole helmet (its own shell pushed out, face cut away)")
    ap.add_argument("--hood-offset", type=float, default=1.1, help="how far the green hood stands off the helmet")
    ap.add_argument("--head-vines", action="store_true", help="the head and its tails (parked 2026-12-15: nothing worked yet; the mockup draws them with this)")
    ap.add_argument("--no-hood", action="store_true")
    ap.add_argument("--no-horns", action="store_true")
    ap.add_argument("--horn-at", default="25.8,-2.0,138.0", help="x,y,z of the horn root on the right pauldron's outer face (the left mirrors it)")
    ap.add_argument("--horn-out", default="0.55,0.45,0.75", help="the direction the horn grows from its root (x outward, y forward, z up): up and out first, tilted forward 15 degrees")
    ap.add_argument("--horn-len", type=float, default=23.2, help="the horn's reach; 23.2 is the original Brahmiluff horn's own size")
    ap.add_argument("--horn-thick", type=float, default=1.0)
    ap.add_argument("--horn-curl", default="-0.45,0.17,0.9", help="where the tip ends up (x outward,y,z): the curve rolls over the top, only a little inward")
    ap.add_argument("--close", action="store_true", help="draw the torso and thighs only, close up")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--elbow", type=float, default=ELBOW_Z, help="z where the side and back shoulder drapes end")
    ap.add_argument("--front-top", type=float, default=110.0, help="z of the chest plates' bottom edge: the front waistcloth hangs from here, tucked under")
    ap.add_argument("--pull", type=float, default=4.0, help="how far the wheel cloth's outer edges bend in toward the body")
    ap.add_argument("--pull-from", type=float, default=5.0, help="|x| where that bend starts")
    ap.add_argument("--vtip", type=float, default=75.5, help="z of the front waistcloth's V tip (the groin)")
    ap.add_argument("--hip-end", type=float, default=88.5, help="z where the front waistcloth ends at the hips")
    ap.add_argument("--back-cap", type=float, default=112.0, help="highest z the back waistcloth starts at (beside the ring)")
    ap.add_argument("--back-end", type=float, default=73.0, help="z where the back waistcloth ends")
    return ap


def main():
    args = parser().parse_args()
    COLOURS[:] = TONES
    bones = place["skeleton"](PA + "skeleton.nif")
    pieces = {n: place["posed"](PA + "mods/pa_x1_%s.nif" % n, bones) for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg")}
    suit = [(SUIT, (q, q["tris"])) for n in pieces for q in pieces[n]]
    frame = place["posed"](PA + "frame.nif", bones)
    suit += [(FRAME, (q, q["tris"])) for q in frame]
    drape = layout(args, pieces, frame)
    for tok in (args.mark.split(";") if args.mark else []):
        mx, my, mz = (float(n) for n in tok.split(","))
        for sx in (1.0, -1.0):
            c = (sx * mx, my, mz); r = 2.2
            vv = [(c[0] + r, c[1], c[2]), (c[0] - r, c[1], c[2]), (c[0], c[1] + r, c[2]), (c[0], c[1] - r, c[2]), (c[0], c[1], c[2] + r), (c[0], c[1], c[2] - r)]
            tt = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
            drape.append((BONE, ({"verts": vv, "tris": tt, "weights": [], "bones": []}, tt)))
    nifpreview["VIEWS"][:] = [("front", (0, -1, 0), (0, 0, 1)), ("back", (0, 1, 0), (0, 0, 1)),
                              ("left side", (1, 0, 0), (0, 0, 1)), ("right side", (-1, 0, 0), (0, 0, 1)),
                              ("front left", (1, -1, -0.2), (0, 0, 1)), ("back right", (-1, 1, -0.2), (0, 0, 1))]
    if args.head:
        nifpreview["VIEWS"][:] = [("front", (0, -1, 0), (0, 0, 1)), ("front left", (1, -1, -0.15), (0, 0, 1)),
                                  ("left side", (1, 0, 0), (0, 0, 1)), ("back", (0, 1, 0), (0, 0, 1)),
                                  ("back right", (-1, 1, -0.15), (0, 0, 1)), ("top", (0, 0, -1), (0, 1, 0))]
    if args.only:
        nifpreview["VIEWS"][:] = [v for v in nifpreview["VIEWS"] if v[0] in args.only.split(",")]
    out = os.path.join(REPO, "work/renders/vines")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "drape_x1%s.png" % args.tag)
    if args.head:
        keep = lambda items: [(c, (q, [t for t in q["tris"] if all(q["verts"][i][2] > 105 for i in t)])) for c, (q, _) in items]
        suit, drape = keep(suit), keep(drape)
        path = path.replace(".png", "_head.png")
    elif args.close:
        suit = [(c, (q, [t for t in q["tris"] if all(q["verts"][i][2] > 55 for i in t)])) for c, (q, _) in suit]
        drape = [(c, (q, [t for t in q["tris"] if all(q["verts"][i][2] > 55 for i in t)])) for c, (q, _) in drape]
        path = path.replace(".png", "_close.png")
    if args.probe:                                     # debug: world point under a pixel (big-image pixels, as the renderer draws them)
        parts = suit + drape
        used = [sh["verts"][i] for _, (sh, tr) in parts for t in tr for i in t]
        ctr = tuple((min(p[a] for p in used) + max(p[a] for p in used)) / 2 for a in range(3))
        rad = max(math.dist(p, ctr) for p in used) or 1
        big = args.size * 2
        sc = big * 0.47 / rad
        for tok in args.probe.split(";"):
            v, ppx, ppy = (int(n) for n in tok.split(","))
            _, fwd, upv = nifpreview["VIEWS"][v]
            bs = nifpreview["view_basis"](fwd, upv)
            ox, oy = (v % 3) * big, (v // 3) * big
            best = None
            for _, (sh, tr) in parts:
                for t in tr:
                    pts = []
                    for i in t:
                        q = [sh["verts"][i][a] - ctr[a] for a in range(3)]
                        pts.append((ox + big / 2 + sum(q[a] * bs[0][a] for a in range(3)) * sc, oy + big / 2 - sum(q[a] * bs[1][a] for a in range(3)) * sc, sum(q[a] * bs[2][a] for a in range(3))))
                    (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = pts
                    ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
                    if abs(ar) < 1e-9:
                        continue
                    b1 = ((ppx - x0) * (y2 - y0) - (x2 - x0) * (ppy - y0)) / ar
                    b2 = ((x1 - x0) * (ppy - y0) - (ppx - x0) * (y1 - y0)) / ar
                    if b1 < 0 or b2 < 0 or b1 + b2 > 1:
                        continue
                    z = z0 + b1 * (z1 - z0) + b2 * (z2 - z0)
                    if best is None or z < best[0]:
                        best = (z, (ox + big / 2, oy + big / 2))
            if best:
                z = best[0]
                x = (ppx - ox - big / 2) / sc
                y = -(ppy - oy - big / 2) / sc
                w = tuple(ctr[a] + x * bs[0][a] + y * bs[1][a] + z * bs[2][a] for a in range(3))
                print("probe", tok, [round(c, 1) for c in w])
            else:
                print("probe", tok, "nothing")
    render(suit + drape, args.size, path)
    print("drew", path, "strands:", len(drape))


if __name__ == "__main__":
    main()
