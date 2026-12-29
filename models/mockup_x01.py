#!/usr/bin/env python3
"""Mock up the energy X-01 (docs/x01/notes.md) with the game's own textures; no game model is written. Standard library plus ffmpeg.

  python3 -I mockup_x01.py NAME [knob=value ...]      # knobs: the dict `o` below

rig=0: shoulder pods, couplings and voltaic cables only. rig=1: also Voltaic spools (back, elbows, knees, breastbone).
paint=1 the white Institute paint, 0 the plain X-01. No plating is added (owner, 2026-12-29).
Pods are the small ceiling turret without its base ring; spools and couplings are Automatron's Voltaic parts, their yellow turned to dark steel
or copper. The cables are made here and laid on the suit's real surface. Sources are unpacked in the main checkout's work/x01/src; pictures go to
work/renders/x01-energy: keep both out of every repo. Coordinates: X to the wearer's right, Y forward, Z up.
"""
import math, os, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.dirname(HERE).split("/work/wt-")[0]
SRC = MAIN + "/work/x01/src"
L = runpy.run_path(HERE + "/juggernaut_scratch/lib.py")
T = runpy.run_path(HERE + "/texfast.py")
W = runpy.run_path(HERE + "/mockup_bearowl.py")
Nif, PA, place, loose = L["Nif"], L["PA"], L["place"], L["loose_parts"]
add, sub, mul, dot, cross, norm = (W[k] for k in ("add", "sub", "mul", "dot", "cross", "norm"))
BRUSH = T["paint"]([SRC, os.path.expanduser("~/Games/pax-build/extracted")])
for reader in (Nif, place["Nif"]):
    T["coat"](reader, BRUSH)
o = dict(rig=0, paint=1, size=520, close=0, pod=.44, podx=26, pody=-7, sink=2.0, cable=1.05, plug=.75, spool=.62, coil=.62)
name = sys.argv[1]
o.update({k: float(v) for k, v in (a.split("=") for a in sys.argv[2:])})
if o["paint"]:
    for n in ("arm", "leg", "body", "helmet"):
        BRUSH.files["materials/actors/powerarmor/x1%s01.bgsm" % n] = SRC + "/materials/actors/powerarmor/x01%sinst.bgsm" % n
GLOW, HOT, RUBBER, COPPER = 1, 2, 3, 4
COLS = [(0, c) for c in ((70, 175, 255), (205, 240, 255), (44, 46, 50), (178, 104, 58))]
kit, made = [], {}


def tint(tex, how):
    key = (id(tex), how)
    if key not in made:
        seen, out = {}, bytearray(len(tex))
        for i in range(0, len(tex), 3):
            p = bytes(tex[i:i + 3])
            if p not in seen:
                seen[p] = bytes(max(0, min(255, int(c))) for c in how(*p))
            out[i:i + 3] = seen[p]
        made[key] = (bytes(out), tex)
    return made[key][0]


def steel(r, g, b):
    l = 34 + .5 * (.3 * r + .59 * g + .11 * b)
    return l * .95, l, l * 1.07


def copper(r, g, b):
    l = .55 + (.3 * r + .59 * g + .11 * b) / 230
    return 168 * l, 96 * l, 54 * l


def white(r, g, b):
    l = 105 + .95 * (.3 * r + .59 * g + .11 * b)
    return l, l * .985, l * .95


def put(q, tris, move, how=None, flat=None, twice=True):
    for side in (1, -1) if twice else (1,):
        vs = [move(p) for p in q["verts"]]
        s = dict(q, verts=[(x * side, y, z) for x, y, z in vs])
        if flat:
            s.pop("paint", None)
        elif how and isinstance(s.get("paint"), (bytes, bytearray)):
            s["paint"] = tint(s["paint"], how)
        kit.append((flat or 1, (s, tris if side > 0 else [(a, c, b) for a, b, c in tris])))


# ---- the suit
bones = place["skeleton"](PA + "skeleton.nif")
for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg"):
    for q in place["posed"](PA + "mods/pa_x1_%s.nif" % n, bones):
        kit.append((1, (q, q["tris"])))
faces = lambda *names: [tuple(q["verts"][i] for i in t) for _, (q, tr) in kit if any(n in q["name"] for n in names) for t in tr]
armor, LEG, TRUNK = faces("PA_X1"), faces("Leg"), faces("Body")
for q in place["posed"](PA + "frame.nif", bones):
    kit.append((3, (q, q["tris"])))
SUIT = len(kit)


def hit(a, d, on=None):
    """The first point of the armor met from `a` along `d`."""
    d, best = norm(d), None
    for p, q, r in on or armor:
        e, f = sub(q, p), sub(r, p)
        h = cross(d, f)
        k = dot(e, h)
        if abs(k) < 1e-9:
            continue
        s = sub(a, p)
        u = dot(s, h) / k
        if u < 0 or u > 1:
            continue
        g = cross(s, e)
        v = dot(d, g) / k
        if v < 0 or u + v > 1:
            continue
        t = dot(f, g) / k
        if t > 0 and (best is None or t < best):
            best = t
    if best is None:
        raise SystemExit("no armor from %s along %s" % (a, d))
    return add(a, mul(d, best))


# ---- cables and couplings
def smooth(pts, n=5):
    """A smooth line through the points."""
    P, out = [pts[0]] + pts + [pts[-1]], []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(3)))
    return out + [pts[-1]]


def tube(line, r, colour, sides=8):
    verts, tris = [], []
    u = None
    for i, p in enumerate(line):
        d = norm(sub(line[min(i + 1, len(line) - 1)], line[max(i - 1, 0)]))
        u = norm(sub(u, mul(d, dot(u, d)))) if u else norm(cross(d, (.31, .5, .2)))
        v = cross(d, u)
        verts += [add(p, add(mul(u, r * math.cos(2 * math.pi * k / sides)), mul(v, r * math.sin(2 * math.pi * k / sides)))) for k in range(sides)]
    for i in range(len(line) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            tris += [(a, b, b + sides), (a, b + sides, a + sides)]
    for e in (0, (len(line) - 1) * sides):
        tris += [(e, e + k, e + k + 1) for k in range(1, sides - 1)]
    put({"verts": verts, "tris": tris, "name": ""}, tris, lambda p: p, flat=colour)


def parts_of(path, shape):
    for q in Nif(SRC + "/meshes/actors/" + path).shapes():
        if q["name"].startswith(shape):
            return q, sorted(loose(q), key=len, reverse=True)
    raise SystemExit("no shape " + shape)


BOT = "dlc01/robot/parts/"
ARM = parts_of(BOT + "assaultron/assaultronconstructionarmrightarmor_09.nif", "AssaultronConstructionArmRightArmor_09:")
REEL = parts_of(BOT + "assaultron/assaultronconstructionfrontarmor_09.nif", "AssaultronConstructionFrontArmor_09:")
TURRET = parts_of("turret/characterassets/turretbubbleloadscreen.nif", "TurretBubble")


def middle(q, g):
    vs = [q["verts"][i] for i in {i for t in g for i in t}]
    return tuple((min(v[a] for v in vs) + max(v[a] for v in vs)) / 2 for a in range(3)), vs


def long_axis(vs, c):
    m = [[sum((v[a] - c[a]) * (v[b] - c[b]) for v in vs) for b in range(3)] for a in range(3)]
    d = (.5, .6, .62)
    for _ in range(60):
        d = norm(tuple(sum(m[a][b] * d[b] for b in range(3)) for a in range(3)))
    return d


def basis(d):
    u = norm(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    return d, u, cross(d, u)


def turned(q, g, at, way, k, axis, how):
    """One loose part with its `axis` turned along `way` and its middle at `at`."""
    c, _ = middle(q, g)
    A, B = basis(norm(axis)), basis(norm(way))
    put(q, g, lambda p: add(at, tuple(k * sum(dot(sub(p, c), A[i]) * B[i][a] for i in range(3)) for a in range(3))), how)


def plug(at, way, k=1.0):
    q, g = ARM[0], ARM[1][0]
    c, vs = middle(q, g)
    turned(q, g, at, way, o["plug"] * k, long_axis(vs, c), copper)


def cable(pts, r=1.0, ends=(1, 1), clamps=True):
    line = smooth(pts)
    r *= o["cable"]
    tube(line, r, GLOW)
    if ends[0]:
        plug(line[0], sub(line[1], line[0]), r)
    if ends[1]:
        plug(line[-1], sub(line[-2], line[-1]), r)
    if clamps:
        run = 0
        for a, b in zip(line, line[1:]):
            run += math.dist(a, b)
            if run > 6.5 and math.dist(b, line[-1]) > 4:
                d = norm(sub(b, a))
                tube([sub(b, mul(d, .7)), add(b, mul(d, .7))], r * 1.35, RUBBER)
                run = 0


def lay(spots, d, lift=.7, on=None):
    """Points on the armor seen from `spots` along `d`, lifted off it by `lift`."""
    return [sub(hit(s, d, on), mul(norm(d), lift)) for s in spots]


# ---- pods
def pod():
    q, g = TURRET
    k, x, y = o["pod"], o["podx"], o["pody"]
    z = hit((x, y, 200), (0, 0, -1))[2] - o["sink"]
    for i, p in enumerate(g):
        if len(p) == 210:                                      # the base ring stays off: that is what makes it small
            continue
        shell = len(p) in (1186, 762)
        put(q, p, lambda v: (x + v[0] * k, y + v[1] * k, z + v[2] * k), white if shell and o["paint"] else steel)
    lens = (x, y + 18.2 * k, z + 24.4 * k)
    tube([lens, add(lens, (0, .5, 0))], 2.1 * k, HOT, 12)      # the lens
    tube([(x, y + 6 * k, z + 24.4 * k), (x, y + 17 * k, z + 24.4 * k)], 1.5 * k, GLOW)
    print("pod", x, y, round(z, 1), "to", round(z + 35 * k, 1))
    return x, y, z, k


px, py, pz, pk = pod()
for dx, r in ((-3.2, .95), (1.6, .95)):                        # from the pod's back, over the collar, down beside the valve
    a = (px + dx, py - 17 * pk, pz + 11 * pk)
    down = lay([(19 + dx * .8, -70, 132), (15.6 + dx * .7, -70, 124), (13.2 + dx * .6, -70, 117)], (0, 1, 0), 1.0, TRUNK)
    cable([a, add(a, (-.6, -5.5, .6))] + down, r)

# ---- chest: two runs from the collarbones to the waist
for dx in (0, 3.0):
    cable(lay([(9.5 + dx, 60, 127 - dx * .5), (10.5 + dx, 60, 119), (9.5 + dx * .9, 60, 110), (7.5 + dx * .9, 60, 101)], (0, -1, 0), .8, TRUNK), .8)

# ---- forearms: two runs, elbow to wrist, on the outside
cuff = [q for q in (kit[i][1][0] for i in range(SUIT)) if "RArm" in q["name"]][0]
low = max((g for g in loose(cuff) if max(cuff["verts"][i][2] for t in g for i in t) < 112), key=len)      # the X-01's own forearm sleeve
E0, vs = middle(cuff, low)
AL = long_axis(vs, E0)
AL = AL if AL[2] < 0 else mul(AL, -1)
HALF = max(dot(sub(v, E0), AL) for v in vs)
OUT = norm(sub((1, 0, 0), mul(AL, AL[0])))
FORE = cross(AL, OUT)
FORE = FORE if FORE[1] > 0 else mul(FORE, -1)
SLEEVE = [tuple(cuff["verts"][i] for i in t) for t in low]
print("sleeve", len(low), [round(c, 1) for c in E0], [round(c, 2) for c in AL], round(HALF, 1))


def fore(t, deg, far=25):
    d = add(mul(OUT, math.cos(math.radians(deg))), mul(FORE, math.sin(math.radians(deg))))
    c = add(E0, mul(AL, t))
    return sub(hit(add(c, mul(d, far)), mul(d, -1), SLEEVE), mul(d, -.8))


for deg in (-24, 24):
    cable([fore(t, deg) for t in (-.62 * HALF, -.2 * HALF, .2 * HALF, .6 * HALF)], .95)

# ---- legs: thigh to knee, knee to ankle, on the outside
for y in (-4.5, .5):
    cable(lay([(55, y + 1, 90), (55, y, 83), (55, y - .5, 74)], (-1, 0, 0), .8, LEG), .95)
for y in (-6.5, -2):
    cable(lay([(55, y + 1, 49), (55, y, 42), (55, y, 34), (55, y + .5, 26)], (-1, 0, 0), .8, LEG), .95)


# ---- the rig: spools and coil
def reel(at, way, k=1.0):
    q, g = REEL[0], REEL[1][0]
    turned(q, g, at, way, o["spool"] * k, (1, 0, 0), copper)
    way = norm(way)
    tube([sub(at, mul(way, .9 * k)), add(at, mul(way, .9 * k))], 7.6 * o["spool"] * k, GLOW, 18)


if o["rig"]:
    s = hit((8.5, -70, 134), (0, 1, 0), TRUNK)
    reel(add(s, (0, -2.0, 1)), (1, 0, 0), 1.25)
    reel(add(hit((55, -2, 62.4), (-1, 0, 0), LEG), (.5, 0, 0)), (1, 0, 0), .8)      # on the X-01's own knee disc
    reel(add(fore(-.1 * HALF, 0), mul(OUT, .6)), OUT, .7)
    if o["coil"]:                                              # one spool flat on the breastbone, between the cables
        reel(add(hit((0, 60, 118), (0, -1, 0), TRUNK), (0, .6, 0)), (0, 1, 0), o["coil"])

V, up = T["render"].__globals__["VIEWS"], (0, 0, 1)
V[:] = [("front", (0, -1, 0), up), ("wearer's right", (-1, 0, 0), up), ("front right", (-1, -1.2, -.25), up),
        ("back", (0, 1, 0), up), ("wearer's left", (1, 0, 0), up), ("back left", (1, 1.2, -.25), up)]
parts = kit
if o["close"]:
    parts = [(c, (s, [t for t in tr if min(s["verts"][i][2] for i in t) > 88])) for c, (s, tr) in kit]
    parts = [p for p in parts if p[1][1]]
os.makedirs(MAIN + "/work/renders/x01-energy", exist_ok=True)
path = MAIN + "/work/renders/x01-energy/%s.png" % name
T["render"](parts, int(o["size"]), path, COLS)
print(path, sum(len(tr) for _, (_, tr) in kit[SUIT:]), "added triangles")
