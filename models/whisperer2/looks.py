"""Dark Whisperer, second look: every part of the look, placed on the X-01. models/writewhisperer2.py makes the game models from `kit()`; run alone it draws.

  python3 -I models/whisperer2/looks.py [close|back|turn]

Pictures: work/renders/whisperer2 in the main checkout. X the wearer's right, Y forward, Z up. The open side of the X-01 helmet is the wearer's left (-X).
"""
import ctypes, math, os, random, runpy, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = runpy.run_path(HERE + "/scene.py")
load, picture, loose = R["load"], R["picture"], R["NP"]["loose_parts"]
add = lambda a, b, k=1: tuple(x + k * y for x, y in zip(a, b))
mul = lambda a, k: tuple(x * k for x in a)
sub = lambda a, b: add(a, b, -1)
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
norm = lambda a: mul(a, 1 / (math.sqrt(dot(a, a)) or 1))
mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
flipx = lambda p: (-p[0], p[1], p[2])
SUIT = R["suit"](col=(34, 35, 30), fcol=(45, 42, 40))
WHALE = "dlc03/setdressing/whalebones/dlc03whalebones"


# ---- sources ----
def cut(p, tris):
    """The part made of these triangles only."""
    ids = sorted({i for t in tris for i in t}); at = {v: n for n, v in enumerate(ids)}
    return dict(p, verts=[p["verts"][i] for i in ids], uv=[p["uv"][i] for i in ids], tris=[tuple(at[i] for i in t) for t in tris])


def pieces(p):
    return [cut(p, g) for g in sorted(loose(p), key=len, reverse=True)]


_C = {}
def once(f):
    return lambda *a: _C.setdefault((f.__name__, a), None) or _C.update({(f.__name__, a): f(*a)}) or _C[f.__name__, a]


@once
def bits(name):
    """Every loose part of a model, largest first."""
    return [q for p in load(name) if p["tex"] for q in pieces(p)]


@once
def whole(name):
    """A model as one part per texture."""
    return [p for p in load(name) if p["tex"] and p["tris"]]


@once
def antler():
    """The taxidermy stag's large antler, whole: cut off just above the skull, without the ear beside it."""
    p = next(q for q in load("setdressing/taxidermy/taxidermyradstag01") if "radstag" in q["tex"]); head = pieces(p)[0]
    at = lambda t, k: sum(head["verts"][i][k] for i in t) / 3
    return pieces(cut(head, [t for t in head["tris"] if at(t, 2) > 20.5 and at(t, 0) < -19 and not (at(t, 2) < 32 and at(t, 1) < 24 and at(t, 0) < -28)]))[0]


@once
def rib(n):
    r = [q for q in bits(WHALE + "vertebrae01") if max(max(v[k] for v in q["verts"]) - min(v[k] for v in q["verts"]) for k in range(3)) > 80]
    return r[n % len(r)]


@once
def tooth(n):
    """One of the beached dolphin's teeth: white patches of its mouth."""
    p = load("setdressing/whale/dolphinbeached01")[0]
    w, h, px = R["TEX"][p["tex"]]
    def white(t):
        got = 0
        for k in t:
            u, v = p["uv"][k]; i = (int(v % 1 * h) * w + int(u % 1 * w)) * 4; c = px[i:i + 3]
            got += min(c) > 150 and max(c) - min(c) < 45
        return got >= 1 and all(p["verts"][k][0] > 105 for k in t)
    g = [q for q in pieces(cut(p, [t for t in p["tris"] if white(t)])) if len(q["tris"]) >= 4]
    return g[n % len(g)] if n >= 0 else g


DARK = (24, 20, 17)


# ---- finding the armor's surface ----
LIB, SETS = None, {}
def hits(where, rays):
    """Nearest hit of each (origin, unit direction) on the named pieces, or None."""
    global LIB
    if LIB is None:
        so = R["MAIN"] + "/work/whisperer2/hit-%d.so" % os.stat(HERE + "/hit.c").st_mtime
        if not os.path.exists(so):
            subprocess.run(["cc", "-O3", "-march=native", "-shared", "-fPIC", "-fopenmp", "-o", so + ".%d" % os.getpid(), HERE + "/hit.c"], check=True); os.replace(so + ".%d" % os.getpid(), so)
        LIB = ctypes.CDLL(so)
    where = tuple(where)
    if where not in SETS:
        f = [c for q in SUIT if q["piece"] in where for t in q["tris"] for i in t for c in q["verts"][i]]; SETS[where] = ((ctypes.c_float * len(f))(*f), len(f) // 9)
    t, n = SETS[where]; m = len(rays); out = (ctypes.c_float * m)()
    LIB.hits(t, n, (ctypes.c_float * (6 * m))(*[c for o, d in rays for c in (*o, *d)]), m, out)
    return [add(o, d, x) if x >= 0 else None for (o, d), x in zip(rays, out)]


def surface(name, parts):
    """Name a set of parts, so hits() can be asked about it as a piece."""
    f = [c for q in parts for t in q["tris"] for i in t for c in q["verts"][i]]; SETS[(name,)] = ((ctypes.c_float * len(f))(*f), len(f) // 9)


@once
def by_bone(piece):
    """The piece's triangles by the bone that moves them: each becomes a surface called piece:bone. Returns the bones."""
    got = {}
    for q in R["place"]["posed"](R["PA"] + "mods/pa_x1_%s.nif" % piece, R["place"]["skeleton"](R["PA"] + "skeleton.nif")):
        lead = [q["bones"][max(w, key=lambda e: e[1])[0]] for w in q["weights"]]
        for t in q["tris"]:
            if len({lead[i] for i in t}) == 1: got.setdefault(lead[t[0]], []).append(dict(verts=q["verts"], tris=[t]))
    for b, ps in got.items(): surface(piece + ":" + b, ps)
    return tuple(got)


def hit(where, origin, d):
    return hits(where, [(origin, norm(d))])[0]


def onto(where, centre, d, off=0.0, far=70):
    """The armor's outside as seen from far away in direction d from centre, lifted by off."""
    d = norm(d); p = hit(where, add(centre, d, far), mul(d, -1))
    return add(p, d, off) if p else None


LIMB = {"rarm": ((23.8, -8.8, 106.5), (35.2, -1, 83.4)), "rupper": ((14.1, -7.3, 123.4), (23.8, -8.8, 106.5)), "rshin": ((13.5, -3, 58), (19, -3.4, 14)), "rthigh": ((9.5, -4, 92), (12, -2.8, 62))}
def joint(bone):
    return R["place"]["to_model"](R["place"]["skeleton"](R["PA"] + "skeleton.nif")[bone], (0, 0, 0))


LIMB["rfemur"] = joint("RLeg_Thigh"), joint("RLeg_Calf")      # the leg bone itself, hip to knee
LIMB.update({"l" + k[1:]: tuple(flipx(p) for p in v) for k, v in list(LIMB.items())})


def limb(name, t, deg, off=0.0):
    """A point on a limb: t from its top (0) to its end (1), deg round it (0 outward from the body, 90 forward). Returns (point, outward)."""
    a, b = LIMB[name]; side = 1 if name[0] == "r" else -1
    ax = norm(sub(b, a)); out = (side, 0, 0); out = norm(sub(out, mul(ax, dot(out, ax)))); fw = (0, 1, 0); fw = sub(fw, mul(ax, dot(fw, ax))); fw = norm(sub(fw, mul(out, dot(fw, out))))
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); d = add(mul(out, c), mul(fw, s))
    m = mix(a, b, t); piece = name[0] + ("arm" if name[1:] in ("arm", "upper") else "leg")
    p = hit((piece,), add(m, d, 30), mul(d, -1)) or add(m, d, 7)
    return add(p, d, off), d


# ---- placing ----
def rot(axis, deg, v):
    axis = norm(axis); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return add(add(mul(v, c), mul(cross(axis, v), s)), mul(axis, dot(axis, v) * (1 - c)))


def ends(p):
    """(centre line start, end) of a long part, by its principal axis; start is the thicker end."""
    V = p["verts"]; c = mul(tuple(sum(v[k] for v in V) for k in range(3)), 1 / len(V)); a = norm((1, .3, .2))
    for _ in range(40):
        s = (0, 0, 0)
        for v in V:
            d = sub(v, c); s = add(s, d, dot(d, a))
        a = norm(s)
    t = [dot(sub(v, c), a) for v in V]; lo, hi = min(t), max(t)
    def end(low):
        q = [v for v, u in zip(V, t) if (u - lo < .1 * (hi - lo) if low else hi - u < .1 * (hi - lo))]
        m = mul(tuple(sum(v[k] for v in q) for k in range(3)), 1 / len(q)); return m, sum(math.dist(v, m) for v in q) / len(q)
    (p0, w0), (p1, w1) = end(True), end(False)
    return (p0, p1) if w0 >= w1 else (p1, p0)


def look(p, **kw):
    return dict(p, **{k: v for k, v in kw.items() if v is not None})


def stand(p, base, d, length, roll=0, root=None, tip=None, sink=.5, col=None, thick=1, flat=None):
    """A stiff part grown from `base` along `d`, `length` from root to tip. flat: a direction its widest side faces."""
    r, t = (root, tip) if root else ends(p); a = norm(sub(t, r)); d = norm(d); s = length / math.dist(r, t)
    v, c = cross(a, d), dot(a, d)
    turn = (lambda x: x) if c > .99999 else (lambda x: rot(v, math.degrees(math.atan2(math.sqrt(dot(v, v)), c)), x)) if dot(v, v) > 1e-9 else (lambda x: mul(x, -1))
    out = [turn(sub(q, r)) for q in p["verts"]]
    if flat:                                                   # turn the bow (the part furthest off the axis) toward `flat`
        bow = max((sub(q, mul(d, dot(q, d))) for q in out), key=lambda q: dot(q, q)); w = norm(sub(flat, mul(d, dot(flat, d))))
        roll += math.degrees(math.atan2(dot(cross(norm(bow), w), d), dot(norm(bow), w)))
    def fin(q):
        q = rot(d, roll, q); al = dot(q, d); return add(add(base, d, al * s - sink), sub(q, mul(d, al)), s * thick)
    return look(p, verts=[fin(q) for q in out], col=col)


def smooth(path, n=40):
    """Catmull-Rom through the points, n even steps."""
    P = [add(path[0], sub(path[0], path[1]))] + list(path) + [add(path[-1], sub(path[-1], path[-2]))]; out = []
    for i in range(1, len(P) - 2):
        for j in range(16):
            t = j / 16; a, b, c, d = P[i-1:i+3]
            out.append(tuple(.5 * (2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in range(3)))
    out.append(tuple(path[-1])); L = [0]
    for a, b in zip(out, out[1:]): L.append(L[-1] + math.dist(a, b))
    got, i = [], 0
    for k in range(n + 1):
        w = L[-1] * k / n
        while i < len(L) - 2 and L[i + 1] < w: i += 1
        got.append(mix(out[i], out[i + 1], (w - L[i]) / ((L[i + 1] - L[i]) or 1)))
    return got, L[-1]


def bend(p, path, centre, thick=1.0, roll=0, flip=False, col=None, width=None):
    """A long part bent to lie along `path`; its bow is taken out first, then its own cross-sections follow the path. centre: a point (or line of x=y) the path goes round, for "outward"."""
    a, b = ends(p)
    if flip: a, b = b, a
    ax = norm(sub(b, a)); V = p["verts"]; t = [dot(sub(v, a), ax) for v in V]; lo, hi = min(t), max(t); N = 14
    def fit(k):                                                # least squares cubic: slices of a coarse model wobble
        A = [[0.0] * 5 for _ in range(4)]
        for v, u in zip(V, t):
            w = (u - lo) / (hi - lo); q = (1, w, w * w, w ** 3)
            for i in range(4):
                for j in range(4): A[i][j] += q[i] * q[j]
                A[i][4] += q[i] * v[k]
        for i in range(4):
            j = max(range(i, 4), key=lambda r: abs(A[r][i])); A[i], A[j] = A[j], A[i]
            for r in range(4):
                if r != i:
                    g = A[r][i] / (A[i][i] or 1e-9); A[r] = [x - g * y for x, y in zip(A[r], A[i])]
        return [A[i][4] / (A[i][i] or 1e-9) for i in range(4)]
    K = [fit(k) for k in range(3)]; line = [tuple(c[0] + c[1] * w + c[2] * w * w + c[3] * w ** 3 for c in K) for w in (i / N for i in range(N + 1))]
    size = sum(math.dist(x, y) for x, y in zip(line, line[1:])); pts, L = smooth(path); s = (width or L / size) * thick; M = len(pts) - 1
    ref = norm(cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (0, 1, 0))); out = []
    for v, u in zip(V, t):
        f = (u - lo) / (hi - lo); k = min(N - 1, int(f * N)); o = sub(v, mix(line[k], line[k + 1], f * N - k))
        T = norm(sub(line[k + 1], line[k])); n0 = norm(sub(ref, mul(T, dot(ref, T)))); b0 = cross(T, n0); x, y, z = dot(o, n0), dot(o, b0), dot(o, T)
        g = f * M; j = min(M - 1, int(g)); q = mix(pts[j], pts[j + 1], g - j); T = norm(sub(pts[min(M, j + 2)], pts[max(0, j - 1)]))
        c = centre(q) if callable(centre) else centre; n1 = sub(q, c); n1 = norm(sub(n1, mul(T, dot(n1, T)))); b1 = cross(T, n1); r = math.radians(roll)
        x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
        out.append(add(add(add(q, n1, x * s), b1, y * s), T, z * s))
    return look(p, verts=out, col=col)


def taut(pts, centre, rounds=3):
    """The path pulled off the armor's hollows, as a stiff thing would span them."""
    P = [tuple(p) for p in pts]
    for _ in range(rounds):
        Q = list(P)
        for i in range(1, len(P) - 1):
            c = centre(P[i]) if callable(centre) else centre; m = mix(P[i-1], P[i+1], .5); d = norm(sub(P[i], c)); g = dot(sub(m, P[i]), d)
            Q[i] = add(P[i], d, g if g > 0 else g * .25)
        P = Q
    return P


def lay(p, where, c, d, up, scale, off=.0, axis=None, start=.5, col=None, flat=1.0, up_is=None):
    """A branching part pressed onto the armor so it grips it. c: a point inside; d: from there to where the part's middle (start = share along its length from the root) lies;
    up: which way along the armor it grows; axis: a limb's axis, to go round the limb and not a ball."""
    a, b = up_is or ends(p); V = p["verts"]; zlo = min(v[2] for v in V); fw = norm((b[0]-a[0], b[1]-a[1], 0)); sd = (-fw[1], fw[0], 0); L = math.dist(a[:2], b[:2]); o = add(a, fw, L * start)
    d = norm(d); up = norm(sub(up, mul(d, dot(up, d)))); left = cross(d, up); r0 = math.dist(onto(where, c, d) or add(c, d, 12), c); spots = []
    for v in V:
        q = sub(v, o); u, w, h = dot(q, fw) * scale, dot(q, sd) * scale, (v[2] - zlo) * scale * flat; m = add(mul(up, u), left, w); e = d; k = c
        if axis:
            al = dot(m, axis); k = add(c, axis, al); m = sub(m, mul(axis, al))
        n = math.sqrt(dot(m, m)); g = n / r0
        if n > 1e-6: e = add(mul(d, math.cos(g)), m, math.sin(g) / n)
        spots.append((k, norm(e), h))
    rays = []
    for k, e, h in spots:                                      # the farthest of five near rays, so a branch bridges a step in the armor
        s1 = norm(cross(e, (0, 0, 1) if abs(e[2]) < .9 else (1, 0, 0))); s2 = cross(e, s1)
        for x, y in ((0, 0), (.09, 0), (-.09, 0), (0, .09), (0, -.09)):
            q = norm(add(add(e, s1, x), s2, y)); rays.append((add(k, q, 60), mul(q, -1)))
    got = hits(where, rays); out = []
    for i, (k, e, h) in enumerate(spots):
        r = sorted((math.dist(x, k) for x in got[5*i:5*i+5] if x), reverse=True); r = sum(r[:3]) / len(r[:3]) if r else r0
        out.append(add(k, e, min(r, r0 * 1.7) + h + off))
    return look(p, verts=out, col=col)


def curtain(name, path, centre, tall, deep=.5, lean=0, col=None, lo=0.0, hi=1.0):
    """A hanging plant's X laid along `path`; it hangs `tall` down and leans out by `lean` at its foot."""
    ps = whole(name); V = [v for p in ps for v in p["verts"]]; a, b = ([f(v[k] for v in V) for k in range(3)] for f in (min, max)); pts, L = smooth(path); M = len(pts) - 1; s = tall / (b[2] - a[2]); out = []
    for p in ps:
        got = []
        for v in p["verts"]:
            f = (v[0] - a[0]) / (b[0] - a[0]); g = f * M; j = min(M - 1, int(g)); q = mix(pts[j], pts[j + 1], g - j)
            n = sub(q, centre); n = norm((n[0], n[1], 0)); h = (b[2] - v[2]) * s
            out_by = (v[1] - (a[1] + b[1]) / 2) * s * deep
            got.append(add(add(q, n, out_by + lean * h), (0, 0, 1), -h))
        out.append(look(p, verts=got, col=col))
    return out


def arc(where, centre, d0, d1, n=9, off=.8, via=None):
    """Points on the armor from direction d0 to d1 round `centre`."""
    got = []
    for i in range(n):
        t = i / (n - 1); d = mix(norm(d0), norm(d1), t) if via is None else (mix(norm(d0), norm(via), t * 2) if t < .5 else mix(norm(via), norm(d1), t * 2 - 1))
        p = onto(where, centre, d, off)
        if p: got.append(p)
    return got


def mirror(ps):
    return [dict(p, verts=[flipx(v) for v in p["verts"]], tris=[(a, c, b) for a, b, c in p["tris"]]) for p in ps]


# ---- the things the three share ----
BONE, OLD, BARK, MOSS, DRY = (232, 222, 200), (196, 182, 156), (165, 148, 128), (92, 100, 66), (118, 104, 74)
TR, PL = "landscape/trees/", "landscape/plants/"
PINE = "dlc03/landscape/trees/treepineroots0"
SHOULDER = lambda side: ("rarm" if side > 0 else "larm", (side * 20, -6, 119))


def SUIT_HELMET():
    return next(q for q in SUIT if q["piece"] == "helmet" and len(q["tris"]) > 2000)


def crown(length=46, d=(-.42, -.06, .9), at=(0, 149), horn=9, hornd=(.80, .22, .56), col=BONE):
    """The stag's antler out of the open side of the helmet, one small plain horn on the hose side. at: where on the side (y, z)."""
    a = antler(); zlo = min(v[2] for v in a["verts"]); r = [v for v in a["verts"] if v[2] < zlo + 1.5]
    root = mul(tuple(sum(v[k] for v in r) for k in range(3)), 1 / len(r)); p = hit(("helmet",), (-40, *at), (1, 0, 0)); surface("skull", [max(pieces(SUIT_HELMET()), key=lambda g: len(g["tris"]))]); q = hit(("skull",), (40, 5.4, 147.2), (-1, 0, 0))
    return [stand(a, p, d, length, 0, root, add(root, (0, 0, 43)), 1.5, col),
            stand(bits("setdressing/brahminskull/brahmincranium")[1], q, hornd, horn, 0, sink=2.6, flat=(1, 0, -.6), col=(205, 190, 165))]


def solid(points, uv):
    """The convex hull of a few points, as (triangles, facing out)."""
    P, T = [], []; at = {}
    for i, p in enumerate(points): at.setdefault(tuple(round(c, 2) for c in p), i)
    I = list(at.values()); m = mul(tuple(sum(points[i][k] for i in I) for k in range(3)), 1 / len(I))
    for x in range(len(I)):
        for y in range(x + 1, len(I)):
            for z in range(y + 1, len(I)):
                a, b, c = points[I[x]], points[I[y]], points[I[z]]; n = cross(sub(b, a), sub(c, a)); l = math.sqrt(dot(n, n))
                if l < 1e-4: continue
                n = mul(n, 1 / l); h = [dot(sub(points[i], a), n) for i in I]
                if max(h) < 1e-3 or min(h) > -1e-3: T.append((I[x], I[y], I[z]) if dot(sub(a, m), n) > 0 else (I[x], I[z], I[y]))
    return T


def teeth_arm(name="rarm", rows=((-58, .8), (-34, 1.1), (-8, 1.35), (18, 1.35), (44, 1.1), (68, .8)), count=8, seed=3, size=6.2):
    """Dolphin teeth in rows down a forearm like a shark's jaw, tips raked toward the elbow. Each is closed at the back, its root sunk into the armor, and rides on the very bone
    that moves the plate under it; none sits over the elbow, where two plates slide."""
    rnd, out = random.Random(seed), []; a, b = LIMB[name]; ax = norm(sub(b, a)); g = sorted(tooth(-1), key=lambda q: -len(q["tris"])); g = [g[1], g[1], g[2]]; plates = [(name + ":" + k,) for k in by_bone(name) if "ForeArm" in k]
    for n, (deg, s) in enumerate(rows):
        for i in range(count):
            t = (i + .5 * (n % 2)) / count + rnd.uniform(-.015, .015); _, d = limb(name, t, deg); m = mix(a, b, t); got = [(math.dist(h, m), h, w) for w in plates for h in [hit(w, add(m, d, 30), mul(d, -1))] if h and dot(sub(h, m), d) > 0]
            lean, big, roll, pick = -.55 + rnd.uniform(-.12, .12), size * s * rnd.uniform(.85, 1.12), rnd.uniform(0, 360), rnd.choice(g)
            if not got: continue
            _, p, w = max(got); up = norm(add(d, ax, lean)); q = stand(pick, p, up, big, roll, sink=.9, col=(228, 214, 178), thick=1.15); V, UV = list(q["verts"]), list(q["uv"])
            for v, u in list(zip(V, UV)):
                if dot(sub(v, p), up) > .4 * big: continue
                h = hit(w, add(v, d, 8), mul(d, -1)); foot = add(h, d, -.7) if h and math.dist(h, v) < 5 else None
                if foot is None: foot = add(p, d, -1.2)     # past the plate's edge: the root goes to the middle instead
                V.append(foot); UV.append(u)
            low = [k for k, v in enumerate(V[:len(q["verts"])]) if not (h := hit(w, add(v, d, 8), mul(d, -1))) and dot(sub(v, p), up) < .3 * big]
            keep = [k for k in range(len(V)) if k not in low]; V, UV = [V[k] for k in keep], [UV[k] for k in keep]
            out.append(dict(q, verts=V, uv=UV, tris=solid(V, UV), on=(name, w[0].split(":")[1])))
    return out


def moss_shoulder(side, tall=30, col=MOSS, lean=.04):
    """Moss from under the rim of one pauldron, all the way round its outside: a full layer and a longer thin one."""
    arm, c = "rarm" if side > 0 else "larm", (side * 20, -5, 128); pts = []
    for a in range(-140, 141, 20):
        r = math.radians(a); p = onto((arm,), c, (side * math.cos(r), math.sin(r), -.16), -.8)
        if p and p[2] > 112: pts.append(p)
    return curtain(PL + "vinehanging10", pts, c, tall * .75, .35, lean, col) + curtain(PL + "vinehanging11", pts[::-1], c, tall, .3, lean * 1.6, mul(col, .8)) + curtain(PL + "vinehanging01", pts, c, tall * 1.35, .25, lean * 1.5, DRY)


def shoulder_ribs(side, angles=(-62, -30, 2, 34), thick=2.0, col=BONE, tip=9, first=0):
    """Whale ribs over one pauldron: rooted by the collar, over the top, tips hooked past the rim. All on the pauldron, so they lift with it."""
    arm, c = SHOULDER(side); out = []
    for i, a in enumerate(angles):
        r = math.radians(a); o = (side * math.cos(r), math.sin(r)); pts = []
        for up in (100, 85, 70, 55, 40, 26, 14):
            u = math.radians(up); p = onto((arm,), c, (o[0] * math.cos(u), o[1] * math.cos(u), math.sin(u)), 1.0)
            if p and (not pts or math.dist(p, pts[-1]) < 14): pts.append(p)
        if len(pts) < 4: continue
        pts = taut(pts, c); e = pts[-1]; pts += [add(e, (o[0] * 2.2, o[1] * 2.2, -tip * .55)), add(e, (o[0] * .8, o[1] * .8, -tip * 1.15))]
        out.append(bend(rib(i + first), pts, c, thick * (1 - .06 * i), col=col))
    return out


def chest_ribs(rows=(131, 124, 117, 110), thick=2.1, col=BONE):
    """A rib cage worn on the outside: from under the arms, sagging round to the breastbone."""
    out = []
    for n, z in enumerate(rows):
        for side in (1, -1):
            c = (0, -6, z); pts = [onto(("body",), (0, -6, z + dz), (side * math.sin(math.radians(a)), math.cos(math.radians(a)), 0), 1.0) for a, dz in ((84, 6), (70, 5), (56, 3), (42, .6), (29, -1.5), (17, -2.6), (7, -2.2))]
            pts = [p for p in pts if p]
            if len(pts) > 3: out.append(bend(rib(n + (side < 0) * 4), taut(pts, c), c, thick * (1 - .07 * n), col=col))
    return out


def tusk_blade(name="larm", col=BONE, length=42, deg=-4):
    """The whale's straight tusk as a scythe along the outside of the forearm, point out past the elbow."""
    q = bits(WHALE + "tuskr")[1]; a, d = limb(name, .98, deg, -.6); b, _ = limb(name, .25, deg, -.6)
    return [stand(q, a, add(norm(sub(b, a)), d, .1), length, sink=1.6, col=col)]


def grip(side, n, k, d, up, scale=.17, col=BARK, off=-.2, start=.35):
    """Pine roots clutching a pauldron."""
    arm, c = SHOULDER(side); return [lay(bits(PINE + str(n))[k], (arm,), c, (side * d[0], d[1], d[2]), (side * up[0], up[1], up[2]), scale, off, col=col, start=start)]


def creep(name, n, k, t, deg, scale=.17, col=BARK, down=True, start=.4, src=PINE):
    """Roots crawling along a limb."""
    a, b = LIMB[name]; ax = norm(sub(b, a)); _, d = limb(name, t, deg); where = (name[0] + ("arm" if name[1:] in ("arm", "upper") else "leg"),)
    return [lay(bits(src + (str(n) if n else ""))[k], where, mix(a, b, t), d, ax if down else mul(ax, -1), scale, -.2, axis=ax, col=col, start=start)]


def chest_roots(d, up, n, k, scale=.17, col=BARK, start=.35, c=(0, -6, 118), where=("body",)):
    return [lay(bits(PINE + str(n))[k], where, c, d, up, scale, -.2, col=col, start=start)]


def round_hips(front, back, col):
    c = (0, -6, 96); at = lambda a, z, k: onto(("body",), (0, -6, z), (math.sin(math.radians(a)), math.cos(math.radians(a)), 0), k)
    f = [p for p in (at(a, 105.5, 1.0) for a in range(-48, 49, 12)) if p and p[1] > 0]; b = [p for p in (at(a, 101, .5) for a in range(105, 256, 15)) if p]      # the front hangs from under the chest plates
    return ((curtain(PL + "vinehanging11", f, c, front, .3, .1, col) + curtain(PL + "vinehanging01", f, c, front * 1.25, .25, .1, DRY)),
            (curtain(PL + "vinehanging11", b, c, back, .3, .03, col) + curtain(PL + "vinehanging03", b, c, back * 1.3, .25, .03, DRY)))


def back_moss(tall, col=MOSS):
    pts = [p for p in (onto(("body", "larm", "rarm"), (0, -8, 128), (math.sin(math.radians(a)), -math.cos(math.radians(a)), .62), .6) for a in range(-78, 79, 13)) if p]
    return curtain(PL + "vinehanging10", pts, (0, 5, 130), tall * .8, .3, .12, col) + curtain(PL + "vinehanging02", pts, (0, 5, 130), tall, .3, .12, DRY)


def tree(big=48):
    """Burnt branches growing out from behind the left shoulder."""
    q = bits(TR + "blastedforestburntbranch01")[0]; p = onto(("larm", "body"), (-17, -14, 126), (-.35, -.6, .75))
    return [stand(q, p, d, l, r, sink=4, col=(175, 162, 148)) for d, l, r in (((-.45, -.35, .82), big, 0), ((-.85, -.3, .42), big * .72, 120), ((-.1, -.7, .7), big * .75, 220))]


def skull_yoke(col=OLD, scale=.40, at=(0, -19, 134), tilt=-28):
    """The whale's skull lying over the shoulders from behind."""
    out = []
    for q in pieces(load(WHALE + "skull01")[0]):
        out.append(dict(q, col=col, verts=[add(rot((1, 0, 0), tilt, (v[0] * scale, -v[1] * scale * .85, v[2] * scale)), at) for v in q["verts"]]))
    return out


def silver(q, gain=1.5, warm=(1.0, .985, .95)):
    """The same part with its texture bleached to weathered grey wood, as Fallout 76's cultist totems have it."""
    k = q["tex"] + "#silver%.2f" % gain
    if k not in R["TEX"]:
        w, h, px = R["TEX"][q["tex"]]; out = bytearray(px); tab = [bytes(min(255, int((16 + v * gain) * c)) for c in warm) for v in range(256)]
        for i in range(0, len(px), 4): out[i:i+3] = tab[(px[i] * 3 + px[i+1] * 5 + px[i+2] * 2) // 10]
        R["TEX"][k] = (w, h, bytes(out))
    return dict(q, tex=k, col=(205, 205, 205))


def root(path, r0, r1, seed=0, shoots=3, tex="dlc03/landscape/trees/redpinebark01_d.dds", centre=None, sides=7):
    """A gnarled root of our own along the path: r0 thick at the start, r1 at the end, with kinks, knuckles and side shoots."""
    rnd = random.Random(seed); R["texture"](tex); pts, L = smooth(path, max(8, int(sum(math.dist(x, y) for x, y in zip(path, path[1:])) / 2.2))); M = len(pts) - 1; w = r0 * .45
    pts = [pts[0]] + [add(q, (rnd.uniform(-w, w), rnd.uniform(-w, w), rnd.uniform(-w, w))) for q in pts[1:-1]] + [pts[-1]]; V, UV, T, out = [], [], [], []; n = None; knot = [rnd.uniform(.84, 1.12) + (.28 if rnd.random() < .14 else 0) for _ in pts]
    for i, q in enumerate(pts):
        t = norm(sub(pts[min(M, i + 1)], pts[max(0, i - 1)])); n = norm(sub(n, mul(t, dot(n, t)))) if n else norm(cross(t, (.31, .9, .2))); b = cross(t, n); f = i / M; r = (r0 + (r1 - r0) * f ** 1.2) * knot[i]
        for k in range(sides + 1):
            g = 2 * math.pi * k / sides + .12 * i; rr = r * (1 + .2 * math.sin(3 * g + seed)); V.append(add(add(q, n, rr * math.cos(g)), b, rr * math.sin(g))); UV.append((k / sides * .5, L * f / 40))
    for i in range(M):
        for k in range(sides):
            x = i * (sides + 1) + k; y = x + sides + 1; T += [(x, x + 1, y), (x + 1, y + 1, y)]
    for e, q in ((0, pts[0]), (M, pts[-1])):
        V.append(q); UV.append((.25, 0)); z = len(V) - 1; T += [(z, e * (sides + 1) + k + 1, e * (sides + 1) + k) for k in range(sides)]
    out.append(dict(verts=V, uv=UV, tris=T, tex=tex, col=BARK, glow=0, name="root"))
    for j in range(shoots):
        i = int(M * (.2 + .65 * (j + rnd.random()) / max(1, shoots))); q = pts[i]; t = norm(sub(pts[min(M, i + 1)], pts[max(0, i - 1)])); o = norm(sub(q, centre(q) if callable(centre) else centre)) if centre else (0, 0, 1)
        sd = mul(cross(t, o), rnd.choice((-1, 1))); d = norm(add(add(mul(t, .8), sd, .8), o, rnd.uniform(-.1, .5))); l = rnd.uniform(5, 11); r = (r0 + (r1 - r0) * i / M) * .55
        e = add(q, d, l * .5); out += root([q, add(e, o, rnd.uniform(-.4, .8)), add(add(q, d, l), t, rnd.uniform(-1, 4))], r, .12, seed * 7 + j + 1, 0, tex, None, 5)
    return out


def hug(where, c, pts, r0=1.7, r1=.6, seed=0, shoots=3):
    """A thick root arching over the armor: pts are (direction, how far it stands off[, own centre])."""
    got = [p for p in (onto(where, c if len(q) < 3 else q[2], q[0], q[1]) for q in pts) if p]
    return root(taut(got, c, 2), r0, r1, seed, shoots, centre=c)


def chest_cage():
    """Thick roots that close round the chest without touching it everywhere."""
    B, c = ("body",), (0, -6, 118); at = lambda z: (0, -6, z)
    out = hug(B, c, [((-.55, 1, 0), .5, at(133)), ((-.45, 1, 0), 2.2, at(127)), ((-.12, 1, 0), 2.6, at(120)), ((.3, 1, 0), 2.4, at(114)), ((.75, .7, 0), 1.6, at(110)), ((1, .1, 0), .5, at(107))], 1.9, .7, 1, 4)
    out += hug(B, c, [((.6, .9, 0), .5, at(131)), ((.42, 1, 0), 2, at(125)), ((.1, 1, 0), 3.4, at(117)), ((-.35, 1, 0), 2.4, at(110)), ((-.9, .5, 0), .8, at(106))], 1.4, .5, 2, 3)
    out += hug(B, c, [((-.8, .7, 0), .5, at(124)), ((-.6, .95, 0), 1.6, at(117)), ((-.3, 1, 0), 2, at(111)), ((-.1, 1, 0), 1.4, at(106))], 1.1, .3, 3, 2)
    return out


def shoulder_cage():
    LA, l = ("larm",), (-20, -6, 119)
    out = hug(LA, l, [((.3, -.9, .5), .3), ((.1, -.5, 1), 2.2), ((-.2, .1, 1), 3.2), ((-.55, .55, .75), 3), ((-.8, .75, .2), 2), ((-.8, .6, -.1), 1)], 2.1, .7, 4, 4)
    out += hug(LA, l, [((-.1, -1, .4), .3), ((-.5, -.6, .85), 2.6), ((-.85, -.1, .6), 3.2), ((-1, .15, .1), 2), ((-1, .3, -.15), 1)], 1.8, .6, 5, 3)
    return out


CREEPERS = {"lthigh": ((-150, .02, 210, 1.7), (60, .05, -190, 1.3)), "lshin": ((-60, .02, 270, 1.8), (130, .02, 230, 1.5), (30, .1, -160, 1.2)), "rshin": ((20, .02, -260, 1.7), (160, .05, -170, 1.2)), "larm": ((-90, .02, 240, 1.4),)}


def limb_cage(name):
    """Roots winding down one limb."""
    A, Z = LIMB[name]; ax = norm(sub(Z, A)); mid = lambda x: add(A, ax, dot(sub(x, A), ax)); out = []
    for n, (start, t0, turn, th) in enumerate(CREEPERS[name]):
        pts = [limb(name, t0 + (.97 - t0) * i / 10, start + turn * i / 10, 1.0 + .7 * math.sin(i + n))[0] for i in range(11)]
        out += root(taut(pts, mid, 2), th, .5, len(name) * 10 + n, 3, centre=mid)
    return out


def turned(ps, deg, nod=0):
    """The helmet and what is on it, turned (and nodded) about the neck."""
    c = (0, -6.6, 134); f = lambda v: add(rot((0, 0, 1), deg, rot((1, 0, 0), nod, sub(v, c))), c)
    return [dict(p, verts=[f(v) for v in p["verts"]]) for p in ps]


V = dict(centre=(0, -4, 94), half=101)
HEADS = [((1, -.2, -.25), dict(centre=(-6, -2, 149), half=13, persp=260)), ((.35, -1, -.15), dict(centre=(0, 0, 152), half=24, persp=260)), ((-1, -.25, -.12), dict(centre=(8, -2, 152), half=19, persp=260)), ((-.5, 1, -.3), dict(centre=(4, -4, 151), half=24, persp=260)), ((.5, .55, -1), dict(centre=(-8, -10, 143), half=17, persp=260)), ((0, 1, -.25), dict(centre=(0, -10, 142), half=27, persp=260))]
VIEWS = [((0, -1, 0), V), ((-.75, -1, -.08), V), ((.75, -1, -.08), V), ((0, 1, 0), V), ((1, 0, 0), V), ((.8, 1, -.2), V)]
CLOSE = [((-.25, -1, .12), dict(centre=(0, 0, 140), half=44, persp=260)), ((.6, -1, -.1), dict(centre=(-8, 0, 140), half=44, persp=260)), ((-.2, 1, -.35), dict(centre=(0, 0, 130), half=46, persp=260))]


def bleach(q, gain=1.3, col=(238, 236, 228)):
    """Bone left out in the weather: the same part, pale and nearly grey."""
    return dict(silver(q, gain, (1.0, .975, .92)), col=col)


def seat(parts, at, face, up, scale, back=False, foot=0.0, mid=None):
    """A whole prop set down: its front (+Y, or -Y with back) looks along face, its top along up. foot: which height share of it sits on the spot."""
    V = [v for p in parts for v in p["verts"]]; lo, hi = ([f(v[k] for v in V) for k in range(3)] for f in (min, max)); o = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2 if mid is None else mid, lo[2] + (hi[2] - lo[2]) * foot)
    u = norm(up); f = norm(sub(face, mul(u, dot(face, u)))); r = cross(f, u); k = -1 if back else 1
    return [dict(p, verts=[add(add(add(at, r, (v[0] - o[0]) * scale * k), f, (v[1] - o[1]) * scale * k), u, (v[2] - o[2]) * scale) for v in p["verts"]]) for p in parts]


SK = "setdressing/skeletons/"


def candle(at, tall=7, wide=2.2, seed=0, puddle=True):
    """A lit wax candle, always upright, with its spilled wax and a flame."""
    rnd = random.Random(seed); wax = whole("setdressing/railroad/waxcandle0%doff" % (1 + seed % 2)); V = [v for p in wax for v in p["verts"]]; z0, z1 = min(v[2] for v in V), max(v[2] for v in V); s = wide / 4; out = []
    a = rnd.uniform(0, 6.3); c, n = math.cos(a), math.sin(a)
    for p in wax: out.append(dict(p, col=WAX, glow=0, verts=[add(at, ((v[0] * c - v[1] * n) * s, (v[0] * n + v[1] * c) * s, (v[2] - z0) / (z1 - z0) * (tall + 1) - 1)) for v in p["verts"]]))
    if puddle: out += [dict(p, col=WAX) for p in seat(whole("setdressing/railroad/waxcandlepuddle0%d" % (1 + seed % 2)), add(at, (0, 0, -.7)), (c, n, 0), (0, 0, 1), wide / 6.5)]
    for w, h, col, g in ((.52, 2.9, (255, 150, 45), 1.6), (.27, 1.7, (255, 235, 170), 3.0)):
        P = [(0, 0)] + [(w * wide / 2 * r, h * z) for z, r in ((.12, .7), (.3, 1), (.55, .7), (.8, .28))] + [(0, h)]; V, T = [], []; t = add(at, (0, 0, tall + .15))
        for r, z in P: V += [add(t, (r * math.cos(k * math.pi / 4), r * math.sin(k * math.pi / 4), z)) for k in range(8)]
        for i in range(len(P) - 1):
            for k in range(8): x, y = i * 8 + k, i * 8 + (k + 1) % 8; T += [(x, y, x + 8), (y, y + 8, x + 8)]
        out.append(dict(verts=V, tris=T, uv=[(0, 0)] * len(V), tex=None, col=col, glow=g, name="flame"))
    return out


def band(path, centre, width=1.7, thick=.35, col=(58, 40, 27), closed=False):
    """A flat leather strap along points, facing away from centre."""
    V, T, n = [], [], len(path)
    for i, q in enumerate(path):
        t = norm(sub(path[(i + 1) % n if closed else min(n - 1, i + 1)], path[i - 1 if closed or i else 0])); c = centre(q) if callable(centre) else centre; o = sub(q, c); o = norm(sub(o, mul(t, dot(o, t)))); w = cross(t, o)
        V += [add(add(q, w, a * width / 2), o, b * thick) for a, b in ((-1, 0), (-1, 1), (1, 1), (1, 0))]
    for i in range(n if closed else n - 1):
        for k in range(4): a, b = i * 4 + k, i * 4 + (k + 1) % 4; c, d = (i + 1) % n * 4 + k, (i + 1) % n * 4 + (k + 1) % 4; T += [(a, b, c), (b, d, c)]
    return dict(verts=V, tris=T, uv=[(0, 0)] * len(V), tex=None, col=col, glow=0, name="strap")


def bandolier(name="rfemur", high=75.0, low=67.5, degs=(-70, -52, -34, -16, 2, 20, 38, 56, 74, 92)):
    """Bones carried like cartridges: they lie along the wearer's own leg bone, held by two straps that pass over them. high, low: the straps' heights at the outside of the thigh."""
    a, b = LIMB[name]; ax = norm(sub(b, a)); L = math.dist(a, b); mid = lambda x: add(a, ax, dot(sub(x, a), ax)); out = []; rnd = random.Random(5); far = {}; t0, t1 = ((a[2] - z) / (a[2] - b[2]) for z in (high, low)); gap = t1 - t0
    for g in range(-180, 180, 6):                              # one even radius over the whole height, so steps in the armor do not tilt the bones
        q = [limb(name, t0 + gap * k, g) for k in (-.2, 0, .3, .6, 1, 1.2)]; far[g] = (sorted(math.dist(p, mid(p)) for p, _ in q)[2], q[0][1])
    def r(g): w = [far[(int(g // 6) * 6 + k + 180) % 360 - 180][0] for k in (-18, -12, -6, 0, 6, 12, 18)]; return (sum(w) / 7 + w[3]) / 2
    def at(t, g, off): _, d = limb(name, t, g); return add(add(a, ax, t * L), d, r(g) + off)
    for t in (t0, t1):
        ring = [at(t, g, 2.05) if degs[0] - 8 < g < degs[-1] + 8 else limb(name, t, g, .4)[0] for g in range(-180, 180, 8)]      # over the bones, and tight on the leg elsewhere
        out.append(band(taut(ring, mid, 1), mid, 1.4, col=(84, 58, 38), closed=True))
    for i, g in enumerate(degs):
        q = bits(SK + ("femur", "tibia", "femursnapped01", "tibia", "femursnapped02")[i % 5])[0]; short = "snapped" in q["of"]
        x, y = at(t0 - gap * rnd.uniform(.3, .5), g, .85), at(t1 + gap * (rnd.uniform(.15, .25) if short else rnd.uniform(.35, .55)), g, .85); x, y = (y, x) if i % 2 else (x, y)
        out.append(bleach(stand(q, x, sub(y, x), math.dist(x, y), rnd.uniform(0, 360), sink=0, thick=.95 if short else 1.0), rnd.choice((1.1, 1.3))))
    return out


def beast_skull(scale=.6):
    """A brahmin's skull as the mask of the left pauldron, nose down, the dead tree growing up behind it."""
    d = (-.5, .78, .5); p = onto(("larm",), (-20, -6, 122), d, -1.5); return [bleach(q, 1.12) for q in seat(whole("setdressing/brahminskull/brahmincranium"), p, (-.28, .3, -.9), d, scale, True)]


def hip_skull():
    """A skull hung on a root from under the left chest plate."""
    top = onto(("body",), (0, -6, 108), (-.62, .8, 0), .4); p = add(top, (-.8, 1.6, -11.5))
    return [bleach(q) for q in seat(whole(SK + "bonesskull"), p, (-.45, .9, -.1), (.14, .1, 1), .6, foot=.5)] + root([top, add(top, (-.6, 1.6, -3)), add(p, (0, 0, 4.5))], .45, .35, 9, 0)


def knee_skull():
    q, d = limb("lshin", .22, 62, .8); return [bleach(x) for x in seat(whole(SK + "bonesupperskull"), q, add(d, (0, 0, -.25)), (0, 0, 1), .5, foot=.5)]


def hand():
    """A skeleton's hand holding on to the left thigh from behind, wrapped to the armor."""
    a, b = LIMB["lthigh"]; _, d = limb("lthigh", .42, 25)
    return [bleach(lay(bits(SK + "boneshandleft")[0], ("lleg",), mix(a, b, .42), d, (.55, .8, .1), .72, -.45, axis=norm(sub(b, a)), start=.5, flat=.7, up_is=((-1.2, -10.2, 0), (-1.2, 10.3, 0))))]


WAX = (204, 188, 156)


def drip(az, start, stop, r=.6, seed=0, where=("body",)):
    """Wax that ran down the back plate and set: az round the body (180 = straight back), start and stop = how high the line is seen from the middle of the chest, in degrees."""
    rnd = random.Random(seed); c, pts = (0, -8, 124), []; tex = whole("setdressing/railroad/waxcandle01off")[0]["tex"]; n = max(6, int((start - stop) / 4)); wob = rnd.uniform(0, 6)
    for i in range(n + 1):
        e = math.radians(start + (stop - start) * i / n); a = math.radians(az + 1.6 * math.sin(wob + i * .7)); q = onto(where, c, (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)), .1)
        if q: pts.append(q)
    if len(pts) < 3: return []
    pts, L = smooth(taut(pts, c, 1), 22); V, T, S = [], [], 8
    for i, q in enumerate(pts):
        f = i / 22; t = norm(sub(pts[min(22, i + 1)], pts[max(0, i - 1)])); o = sub(q, c); o = norm(sub(o, mul(t, dot(o, t)))); w = cross(t, o); k = r * (1.5 - 1.0 * min(1, f * 2.2) + (.55 * math.exp(-((f - .93) / .05) ** 2)) + .1 * math.sin(i * 1.3 + wob)) * (1 if i < 22 else .3)
        V += [add(add(q, w, k * math.cos(j * math.pi / 4)), o, k * .75 * math.sin(j * math.pi / 4)) for j in range(S)]
    for i in range(22):
        for j in range(S): a, b = i * S + j, i * S + (j + 1) % S; T += [(a, b, a + S), (b, b + S, a + S)]
    return [dict(verts=V, tris=T, uv=[(.1 + .3 * (i % S) / S, i // S / 23) for i in range(len(V))], tex=tex, col=WAX, glow=0, name="wax")]


def pool(p, size, seed=0, thick=.8, where=("body",), c=(0, -8, 124), soft=0):
    """Wax spread over the armor round the foot of a candle, longer downhill, with a rounded edge. Neighbours run together. c = the point it is wrapped round; soft = how often its bumps are evened out."""
    rnd = random.Random(seed + 70); d = norm(sub(p, c)); far = math.dist(p, c); down = norm(sub((0, 0, -1), mul(d, -d[2]))); side = cross(d, down); S, N = 28, 7; a1, a2 = rnd.uniform(0, 6), rnd.uniform(0, 6); rays, high = [], []
    for i in range(N + 1):
        for k in range(S):
            g = 2 * math.pi * k / S; f = i / N; r = size * f * (1 + .2 * math.sin(3 * g + a1) + .13 * math.sin(5 * g + a2) + .45 * max(0, math.cos(g)) ** 2)
            q = norm(sub(add(add(p, down, r * math.cos(g)), side, r * math.sin(g)), c)); rays.append((add(c, q, 70), mul(q, -1))); high.append(thick * math.sqrt(max(0, 1 - f ** 3)) + (.7 * max(0, 1 - f * 2.2)) + (.75 if f < .95 else -.12))
    got = hits(where, rays); V = []
    at = [math.dist(q, c) if q and abs(dot(sub(q, p), d)) < size * .9 else far for q in got]; low = at
    for _ in range(soft):      # wax bridges the hollows, and nothing it lies on pokes through
        at = [(at[j] * 2 + at[i * S + (k + 1) % S] + at[i * S + (k - 1) % S] + at[max(0, i - 1) * S + k] + at[min(N, i + 1) * S + k]) / 6 for i in range(N + 1) for k in range(S) for j in (i * S + k,)]
        at = [sum(at[:S]) / S] * S + at[S:]
    if soft: at = [max(a, min(b, a + .5) - .3) for a, b in zip(at, low)]
    V = [add(c, d1, -(a + h)) for (o, d1), h, a in zip(rays, high, at)]
    T = [t for i in range(N) for k in range(S) for a, b in ((i * S + k, i * S + (k + 1) % S),) for t in ((a, a + S, b), (b, a + S, b + S))]
    return [dict(verts=V, tris=T, uv=[(.15 + .1 * math.cos(6.283 * (n % S) / S), .3 + .1 * math.sin(6.283 * (n % S) / S)) for n in range(len(V))], tex=whole("setdressing/railroad/waxcandle01off")[0]["tex"], col=WAX, glow=0, name="wax")]


def back_candles():
    """Behind the head: crowded and half melted on the wearer's right, two stragglers on the left. (angle, distance from the neck, height, width)"""
    out = []; ray = lambda a, r: hit(("body",), (r * math.sin(math.radians(a)), -6.6 + r * math.cos(math.radians(a)), 170), (0, 0, -1))
    row = ((133, 19.5, 6.5, 2.4), (143, 19.5, 11, 2.5), (141, 23.2, 3.2, 3.0), (151, 21.8, 7.6, 2.7), (156, 18.8, 4.2, 2.5), (161, 23, 2.0, 3.3), (166, 20.3, 5.4, 2.2), (194, 21.5, 4.6, 2.5), (211, 22.0, 2.4, 2.8))
    for n, (a, r, tall, w) in enumerate(row):
        p = ray(a, r)
        if not p: continue
        out += candle(p, tall, w, n, False) + pool(p, w * (1.15 if a < 170 else .95), n)
    high = lambda az: max((math.degrees(math.asin((q[2] - 124) / math.dist(q, (0, -8, 124)))), -abs(a - az)) for a, r, *_ in row for q in [ray(a, r)] if q and abs(a - az) <= min(abs(e[0] - az) for e in row) + .1)[0]      # a drip starts at the foot of the candle nearest it
    for n, (az, hi, lo, r) in enumerate(((139, 50, 12, .7), (145, 52, -6, .8), (150, 50, 20, .6), (155, 50, 2, .75), (161, 48, 16, .85), (167, 50, 27, .55), (195, 48, 18, .6), (211, 45, 30, .5))): out += drip(az, min(hi, high(az)), lo, r, n)
    return out


def neck_candles():
    """On the collar rim in front of the helmet, which turns inside them. Their wax lies over the rim and the root that starts there, and has run down the front."""
    surface("rim", [q for q in SUIT if q["piece"] == "body"] + chest_cage()); out = []
    for n, (a, r, tall, w) in enumerate(((34, 21.8, 5.5, 2.3), (24, 22.3, 3.8, 2.1))):
        o = (math.sin(math.radians(a)), math.cos(math.radians(a)), 0); p = hit(("rim",), add((0, -6.6, 170), o, r), (0, 0, -1))
        if p: out += candle(p, tall, w, n, False) + pool(p, w * 1.05, n + 20, .5, ("rim",), add(add(p, o, -9), (0, 0, -16)), 6)
    for n, (az, hi, lo, r) in enumerate(((37, 19, -2, .6), (32.5, 19, -12, .75), (27, 17, 0, .6), (22.5, 17, -8, .7))): out += drip(az, hi, lo, r, n + 30, ("rim",))
    return out + candle(hit(("body",), (-2, 16.1, 170), (0, 0, -1)), 4.4, 2.3, 1, False)      # in the open slot between the two canisters


def shoulder_candle():
    """In a skull sawn open, on the right pauldron."""
    a = math.radians(74); p = hit(("rarm",), (25 * math.sin(a), -6.6 + 25 * math.cos(a), 170), (0, 0, -1))
    return [bleach(q) for q in seat(whole("dlc03/setdressing/childrenofatom/dlc03skullbowl01empty"), add(p, (0, 0, -.8)), (.45, .9, 0), (.12, .1, 1), .68)] + candle(add(p, (0, 0, 1.2)), 6.5, 2.7, 1, False)


HOSE = 118                                                 # the triangles of the helmet's thin hose on the open side; the antler grows where it ran


def is_hose(q):
    return len(q["tris"]) == HOSE and max(v[0] for v in q["verts"]) < -5


@once
def hose_line():
    """The hose's new middle line: out of its front fitting, low across the outside of the antler's root, above the low tine, and down behind to its own rear fitting (owner's sketch, 2026-12-30)."""
    surface("under hose", [g for q in SUIT if q["piece"] == "helmet" for g in pieces(q) if not is_hose(g)] + crown()[:1]); pts = []
    for y, z in ((2.4, 149.9), (1.2, 150.4), (0, 150.7), (-1.2, 150.7), (-2.4, 150.3), (-3.4, 149.4), (-4.2, 148.0), (-4.9, 146.4)):
        near = [h for dy, dz in ((0, 0), (.7, 0), (-.7, 0), (0, .7), (0, -.7)) for h in [hit(("under hose",), (-40, y + dy, z + dz), (1, 0, 0))] if h and h[0] > -14]
        if near: pts.append((min(h[0] for h in near) - .8, y, z))
    pts = [(-6.4, 3.3, 149.6)] + pts + [(-7.7, -7.1, 142.0)]
    for _ in range(6):                                         # an even bow: every point as far out as its neighbours need, never less than the antler asks
        pts = [pts[0]] + [(min(q[0], (a[0] + b[0]) / 2), q[1], q[2]) for a, q, b in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
    return smooth([(-6.0, 3.9, 148.9)] + pts + [(-7.7, -7.4, 141.2)], 40)[0]


def hose():
    """That hose again, led over the antler's root instead of through it: same ends, same thickness, bent round a longer line."""
    pts = hose_line(); V, UV, T, n = [], [], [], None
    for i, q in enumerate(pts):
        t = norm(sub(pts[min(40, i + 1)], pts[max(0, i - 1)])); n = norm(sub(n, mul(t, dot(n, t)))) if n else norm(cross(t, (1, 0, 0))); b = cross(t, n)
        for k in range(9): g = k * math.pi / 4; V.append(add(add(q, n, .85 * math.cos(g)), b, .85 * math.sin(g))); UV.append((.700 + .090 * k / 8, .06 + .20 * i / 40))
    for i in range(40):
        for k in range(8): x = i * 9 + k; T += [(x, x + 1, x + 9), (x + 1, x + 10, x + 9)]
    return [dict(verts=V, uv=UV, tris=T, tex="actors/powerarmor/x1helmet01_d.dds", col=DARK, glow=0, name="hose")]


def goat_horn(line=((3.3, 4.4, 146.4), (3.8, 6.4, 149.2), (5.0, 7.8, 152.8), (6.8, 6.8, 157.2), (8.8, 3.2, 161.0), (10.8, -1.8, 162.8), (12.8, -6.8, 162.4), (14.8, -10.6, 160.4)), r0=2.35, r1=.3, ridges=17):
    """A goat's horn of our own, there is none in the game: thick, ridged and keeled in front, from the brow over the right eye up and back over the big hose. It wears the brahmin horn's texture."""
    src = bits("setdressing/brahminskull/brahmincranium")[1]; us, vs = [u for u, _ in src["uv"]], [v for _, v in src["uv"]]; u0, u1, v0, v1 = (min(us) * .8 + max(us) * .2, min(us) * .2 + max(us) * .8, min(vs) * .85 + max(vs) * .15, min(vs) * .15 + max(vs) * .85)
    M, S = ridges * 5, 12; pts, L = smooth(line, M); V, UV, T = [], [], []; rnd = random.Random(4); swell = [rnd.uniform(.7, 1.25) for _ in range(ridges + 1)]
    for i, q in enumerate(pts):
        f = i / M; t = norm(sub(pts[min(M, i + 1)], pts[max(0, i - 1)])); side = norm(sub((1, 0, 0), mul(t, t[0]))); front = cross(t, side); front = front if front[1] + front[2] > 0 else mul(front, -1); step = i % 5 / 5
        r = r0 + (r1 - r0) * f ** 1.15; r *= 1 + (.15 * swell[i // 5] * (1 - step) ** 1.4 - .03) * (1 - f ** 5)      # each ring swells sharply and falls off toward the tip
        for k in range(S + 1):
            g = 2 * math.pi * k / S; x, y = math.cos(g), math.sin(g); keel = 1 + .16 * max(0, y) ** 6
            V.append(add(add(q, side, r * .82 * x), front, r * 1.08 * y * keel)); w = 1 - abs(2 * k / S - 1); UV.append((u0 + (u1 - u0) * w, v0 + (v1 - v0) * f))
    for i in range(M):
        for k in range(S): x = i * (S + 1) + k; T += [(x, x + 1, x + S + 1), (x + 1, x + S + 2, x + S + 1)]
    V.append(add(pts[-1], norm(sub(pts[-1], pts[-2])), .5)); UV.append((u0, v1)); T += [(M * (S + 1) + k, M * (S + 1) + k + 1, len(V) - 1) for k in range(S)]
    return [dict(verts=V, uv=UV, tris=T, tex=src["tex"], col=OLD, glow=0, name="horn")]


def wound(a, base, d, upto=17, turns=2.5):
    """A root wound up the antler's stem: it holds it to the helmet and hides where it was cut."""
    c, line = base, []
    for i in range(int(upto) + 1):
        near = [v for v in a["verts"] if abs(dot(sub(v, base), d) - i) < 2.2 and math.dist(v, add(c, d, 1)) < 4.5]
        c = mul(tuple(sum(v[k] for v in near) for k in range(3)), 1 / len(near)) if near else add(c, d, 1); line.append((c, max([1.2] + [math.dist(sub(v, mul(d, dot(sub(v, c), d))), c) for v in near])))
    n = norm(cross(d, (0, 0, 1))); b = cross(d, n); out = []; run = hose_line()
    for k, (r0, ph) in enumerate(((.95, 0), (.7, 2.4))):
        pts = [add(add(q, n, min(3.2, r + .25) * math.cos(ph + i / upto * turns * 6.28)), b, min(3.2, r + .25) * math.sin(ph + i / upto * turns * 6.28)) for i, (q, r) in enumerate(line)]
        pts, _ = smooth(pts, 70)
        for _ in range(12):                                    # where the hose runs, the root lies over it and pins it
            pts = [add(p, norm(sub(p, line[min(len(line) - 1, max(0, round(dot(sub(p, base), d))))][0])), .3) if min(math.dist(p, h) for h in run) < r0 + 1.15 else p for p in pts]
        pts = [mix(p, mix(pts[max(0, i - 1)], pts[min(70, i + 1)], .5), .5) for i, p in enumerate(pts)]
        out += root(pts[::2], r0, .3, 40 + k, 0, centre=line[8][0])
    return out


def ties(name="larm", ts=(.36, .66, .9)):
    """Roots wrapped round the forearm and over the tusk, so they hold it."""
    a, b = LIMB[name]; ax = norm(sub(b, a)); mid = lambda x: add(a, ax, dot(sub(x, a), ax)); blade = tusk_blade(name)[0]["verts"]; out = []
    for n, t in enumerate(ts):
        pts = []
        for g in range(-150, 211, 20):
            tt = t + .05 * math.sin(math.radians(g * 1.5)); p, d = limb(name, tt, g, .5); m = mix(a, b, tt)
            far = [dot(sub(v, m), d) for v in blade if abs(dot(sub(v, m), ax)) < 4 and dot(sub(v, m), d) > 0 and dot(norm(sub(sub(v, m), mul(ax, dot(sub(v, m), ax)))), d) > .9]
            pts.append(max([p] + [add(m, d, x + .6) for x in far], key=lambda q: dot(sub(q, m), d)))
        out += root(taut(pts, mid, 2), 1.15 - .15 * n, .5, 60 + n, 2, centre=mid)
    return out


def kit():
    """Every part of the look, each with `on` = (armor piece, bone it rides on). Near-black brown armor, silver wood, bleached bone (owner, 2026-12-30)."""
    a = crown()[:1] + goat_horn(); a0 = a[0]; r = hit(("helmet",), (-40, 0, 149), (1, 0, 0)); LP, RP, LF, RF = ("larm", "L_Pauldron"), ("rarm", "R_Pauldron"), ("larm", "LArm_ForeArm1"), ("rarm", "RArm_ForeArm1")
    C, T, LT, RT, LS, RS = ("body", "Chest"), ("body", "Tank_Armor"), ("lleg", "LLeg_Thigh_Armor"), ("rleg", "RLeg_Thigh_Armor"), ("lleg", "LLeg_Calf"), ("rleg", "RLeg_Calf")
    front, back = round_hips(27, 40, MOSS)
    coil = wound(a0, r, norm((-.42, -.06, .9)))
    rows = ((("helmet", "HEAD"), a + coil + hose()),
            (LP, tree() + grip(-1, 2, 0, (.4, .3, .85), (.3, .8, -.4), .2) + grip(-1, 3, 0, (.5, -.5, .7), (.8, .2, -.5), .19) + shoulder_cage() + beast_skull() + moss_shoulder(-1, 32)),
            (RP, shoulder_ribs(1, (-70, -42, -14, 14, 42), 1.9) + shoulder_candle() + moss_shoulder(1, 32)),
            (LF, tusk_blade() + ties() + creep("larm", 2, 0, .4, 40, .15) + limb_cage("larm")), (RF, teeth_arm()),
            (C, chest_roots((-.75, .7, .35), (1, .3, -.5), 5, 0, .20) + chest_roots((-.5, .8, -.05), (1, .1, .15), 3, 0, .15) + chest_cage() + neck_candles() + hip_skull() + front),
            (T, back_moss(46) + back_candles() + back),
            (LT, creep("lthigh", 5, 0, .5, 60, .17) + creep("lthigh", 3, 0, .5, 0, .16) + limb_cage("lthigh") + hand()), (RT, bandolier()),
            (LS, creep("lshin", 2, 0, .45, 40, .2) + creep("lshin", 5, 1, .4, 100, .18) + creep("lshin", 3, 0, .5, 200, .18) + limb_cage("lshin") + knee_skull()),
            (RS, creep("rshin", 3, 0, .45, 60, .19) + creep("rshin", 2, 0, .5, 220, .18) + limb_cage("rshin")))
    def paint(q):
        t = q.get("tex") or ""
        if not t or "#" in t: return q
        if "dolphin" in t or "setdressing/whale/" in t: return bleach(q, .95, (232, 224, 204))
        if any(w in t for w in ("whale", "radstag", "brahminskull")): return bleach(q, 1.2)
        if "burnt" in t: return silver(q, 1.0)
        return silver(q, 1.15) if any(w in t for w in ("redpinebark", "burnttree", "treesgs")) else q
    return [{"on": on, **paint(q)} for on, ps in rows for q in ps]


def armor():
    out = [dict(q, col=DARK) if q["piece"] != "frame" else q for q in SUIT]
    return [dict(q, tris=[t for g in loose(q) if len(g) != HOSE or max(q["verts"][i][0] for t in g for i in t) > -5 for t in g]) if q["piece"] == "helmet" else q for q in out]


if __name__ == "__main__":
    k, suit = kit(), armor(); x = [q for q in suit if q["piece"] != "helmet"] + [q for q in k if q["on"][0] != "helmet"]; y = [q for q in suit if q["piece"] == "helmet"] + [q for q in k if q["on"][0] == "helmet"]; how = sys.argv[1] if len(sys.argv) > 1 else ""
    if how == "turn":
        w = [((-.2, -1, -.05), dict(centre=(-6, 0, 146), half=46, persp=300))]
        for n, (a, b) in enumerate(((60, 0), (-60, 0), (0, 25), (0, -25))): picture(x + turned(y, a, b), "altar_turn%d.png" % n, w, (640, 720))
    elif how == "back": picture(x + y, "altar_back.png", [((0, 1, -.4), dict(centre=(0, -10, 138), half=30, persp=300)), ((-.7, 1, -.3), dict(centre=(6, -10, 136), half=30, persp=300)), ((.5, 1, -.2), dict(centre=(0, -10, 134), half=40, persp=300)), VIEWS[3]], (640, 720), 2)
    elif how == "fix": picture(x + y, "fix.png", HEADS, (640, 640))
    elif how == "close": picture(x + y, "altar_close.png", CLOSE + [((-.8, -1, -.15), dict(centre=(12, 0, 76), half=30, persp=300)), ((.7, -1, -.1), dict(centre=(-14, 0, 88), half=36, persp=300)), ((-1, -.1, -.1), dict(centre=(12, 0, 76), half=36, persp=300))], (640, 720))
    else: picture(x + y, "altar.png", VIEWS, (640, 800))
