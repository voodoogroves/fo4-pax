#!/usr/bin/env python3
"""Mock up the King in Yellow's crown, hood and mask on the T-60, with the game's own textures; no game model is written. Standard library plus ffmpeg.

  python3 -I mockup_kingcrown.py bone|iron|gold OUT.png [knob=value ...]     # knobs: the dict `o` below; alone=1 the crown by itself, suit=1 on the whole T-60,
bars and fbars the number of bars at the back and front (bars=0: two; fbars=-1: one of wood on bone, none on iron, where the hoop does it),
studs the number of short spikes round the iron hoop

Four points: two tall at the back, two short in front and slightly wider on an oval hoop (docs/king/crown.md). bone = a shin bone, a radstag antler, snapped
thigh bones and woven branches; iron = railroad spikes, two of
the Gorgon's curved blades, the heavy metal arm's ring and serrated blade, and other Automatron scrap (mixed=0: spikes only); gold = the same spikes in tarnished yellow metal. The head is the Disciples' heavy helmet, enlarged (head=: see HEADS for the others).
The mask (eyes=0 round holes, 1 slits) and the lashings are made here. Sources are unpacked in work/king-crown/src (the list is in
crown.md); pictures go in work/renders/king-crown: keep both out of every repo. X to the wearer's right, Y forward, Z up. Skeleton space.
"""
import math, os, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC = REPO + "/work/king-crown/src"
L = runpy.run_path(HERE + "/juggernaut_scratch/lib.py")
T = runpy.run_path(HERE + "/texfast.py")
Nif, PA, place, loose = L["Nif"], L["PA"], L["place"], L["loose_parts"]
BRUSH = T["paint"]([SRC, os.path.expanduser("~/Games/pax-build/extracted")])
for reader in (Nif, place["Nif"]):
    T["coat"](reader, BRUSH)
kind, out = sys.argv[1:3]
o = dict(size=560, alone=0, suit=0, tall=178, short=165, flare=2.4, rx=0, ry=0, egg=-1, hoop=150.6, band=1.55, studs=7, skewer=1.2, sroll=0, sflip=0, froll=0, blade=1.3, broll=40, drop=9, bars=0, fbars=-1, antler=.85, aroll=0, twigs=1.0, mask=1, thick=1.0, mixed=1, head=4, hs=1.3, bust=0, lift=5.5, lift2=4, veil=0, cs=0, eyes=0, near=5.6, reach=10, root=3.5, fit=.75, dry=0)      # dry=1: no picture, for the model writer
o.update({k: float(v) for k, v in (a.split("=") for a in sys.argv[3:])})
for k_, fit_, old_ in (("rx", 10.5, 11.2), ("ry", 12.5, 12.9), ("egg", .15, 0)):        # the hoop: fitted to the hood (head=4), rounder on the others
    if o[k_] <= (0 if k_ != "egg" else -1):
        o[k_] = fit_ if o["head"] == 4 and kind != "bone" else old_
FLAT = [(0, c) for c in ((60, 60, 62), (112, 88, 56), (58, 54, 50), (14, 13, 13))]
HULL, ROPE, WIRE, DARK = 1, 2, 3, 4
kit, made = [], {}
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
add = lambda a, b: tuple(x + y for x, y in zip(a, b))
mul = lambda a, k: tuple(x * k for x in a)
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
norm = lambda a: mul(a, 1 / (math.sqrt(dot(a, a)) or 1))
lum = lambda r, g, b: .3 * r + .59 * g + .11 * b


def tint(tex, how):
    key = (id(tex), how)
    if key not in made:
        seen, img = {}, bytearray(len(tex))
        for i in range(0, len(tex), 3):
            p = bytes(tex[i:i + 3])
            if p not in seen:
                seen[p] = bytes(max(0, min(255, int(c))) for c in how(*p))
            img[i:i + 3] = seen[p]
        made[key] = (bytes(img), tex)
    return made[key][0]


def scaled(k, base=0, tone=(1, 1, 1)):
    return lambda r, g, b: tuple((base + k * lum(r, g, b)) * t for t in tone)


ash = scaled(.62, 58, (1.0, .99, .96))
pale = scaled(.55, 108, (1.0, .97, .89))
HOOD = 40.3                                                # how bright the hood's own texture is on average, where the hood shows it
cloth = lambda r, g, b: tuple(c * (.45 + .55 * lum(r, g, b) / HOOD) for c in (115, 84, 29))      # the robe's yellow: the average of the tent cloth in mockup_kingcloth.py's YELLOW
stone_ = scaled(1.0, 72, (1, .99, .96))
linen = scaled(1.0, 104, (1.04, 1.0, .9))
rim = lambda r, g, b: tuple(.62 * c for c in cloth(r, g, b))
HOW = {"enamel": scaled(2.3, 58, (1.03, 1.0, .92)), "iron": lambda r, g, b: (r * 1.5 + 14, g * 1.45 + 13, b * 1.4 + 13), "brass": scaled(1.9, 34, (1.14, .9, .42)), None: ash, "rim": rim, "cloth": cloth, "face": linen, "stone": stone_}
gold = scaled(1.35, 42, (1.12, .86, .36))
ivory = lambda r, g, b: (r * 1.25 + 18, g * 1.22 + 16, b * 1.15 + 10)
plain = lambda r, g, b: (r, g, b)
iron = lambda r, g, b: (r * 1.35 + 8, g * 1.3 + 7, b * 1.3 + 7)


# ---- parts from the game, each turned from its own long axis onto a line
def part(path, k):
    nif = Nif(SRC + "/meshes/" + path + ".nif")
    found = sorted(((dict(s, of=(nif, s["name"])), g) for s in nif.shapes() for g in loose(s)), key=lambda p: -len(p[1]))
    s, g = found[k] if isinstance(k, int) else (found[k[0]][0], [t for j in k for t in found[j][1]])
    ids = sorted({i for t in g for i in t})
    V = [s["verts"][i] for i in ids]
    c = tuple((min(v[a] for v in V) + max(v[a] for v in V)) / 2 for a in range(3))
    m = [[sum((v[a] - c[a]) * (v[b] - c[b]) for v in V) for b in range(3)] for a in range(3)]
    d = (.5, .6, .62)
    for _ in range(80):
        d = norm(tuple(sum(m[a][b] * d[b] for b in range(3)) for a in range(3)))
    u = norm(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    w = cross(d, u)
    P = [(dot(sub(v, c), u), dot(sub(v, c), w), dot(sub(v, c), d)) for v in V]
    lo, hi = min(p[2] for p in P), max(p[2] for p in P)
    n = {i: j for j, i in enumerate(ids)}
    return dict(s, verts=[(x, y, z - lo) for x, y, z in P], uv=[s["uv"][i] for i in ids], tris=[tuple(n[i] for i in t) for t in g], long=hi - lo)


def seams(q):
    """The shape's triangles in groups that share vertices: it comes apart where its texture has seams."""
    par = list(range(len(q["verts"])))

    def root(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for t in q["tris"]:
        par[root(t[0])] = root(t[1])
        par[root(t[1])] = root(t[2])
    groups = {}
    for t in q["tris"]:
        groups.setdefault(root(t[0]), []).append(t)
    return list(groups.values())


def lay(q, a, b, girth, how, roll=0, flip=False):
    """The part from a to b; girth is its thickness times the true scale at that length... 1 keeps its proportions."""
    d = norm(sub(b, a))
    k = math.dist(a, b) / q["long"]
    u = norm(cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)))
    w = cross(d, u)
    r = math.radians(roll)
    u, w = add(mul(u, math.cos(r)), mul(w, math.sin(r))), add(mul(w, math.cos(r)), mul(u, -math.sin(r)))
    vs = []
    for x, y, z in q["verts"]:
        if flip:
            y, z = -y, q["long"] - z
        vs.append(add(a, add(mul(u, x * k * girth), add(mul(w, y * k * girth), mul(d, z * k)))))
    kit.append((1, (dict(q, verts=vs, paint=tint(q["paint"], how)), q["tris"])))


def wrap(at, along, r, turns, thin, colour, tilt=.35):
    """A few turns of cord round a line at a joint."""
    d = norm(along)
    u = norm(cross(d, (.2, 1, .1)))
    w = cross(d, u)
    pts = []
    for i in range(int(turns * 12) + 1):
        t = i / 12
        f = 2 * math.pi * t
        pts.append(add(at, add(mul(d, (t - turns / 2) * thin * 1.9 + r * tilt * math.sin(f)), add(mul(u, r * math.cos(f)), mul(w, r * math.sin(f))))))
    vs, ts = [], []
    for i, p in enumerate(pts):
        e = norm(sub(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)]))
        s = norm(sub(sub(p, at), mul(d, dot(sub(p, at), d))))
        v = cross(e, s)
        vs += [add(p, add(mul(s, thin * math.cos(math.pi * k / 2.5)), mul(v, thin * math.sin(math.pi * k / 2.5)))) for k in range(5)]
    for i in range(len(pts) - 1):
        for k in range(5):
            a, b = i * 5 + k, i * 5 + (k + 1) % 5
            ts += [(a, b, b + 5), (a, b + 5, a + 5)]
    kit.append((colour, ({"verts": vs, "tris": ts, "name": "cord"}, ts)))


# ---- the crown: an oval hoop, tipped up in front, with the points standing on it
def finer(q, step):
    """The part with every edge longer than `step` along its length cut in two, so that it can bend."""
    vs, uv, todo, ts, mid = list(q["verts"]), list(q["uv"]), list(q["tris"]), [], {}
    while todo:
        t = todo.pop()
        dz, a, b, c = max((abs(vs[t[k]][2] - vs[t[(k + 1) % 3]][2]), t[k], t[(k + 1) % 3], t[(k + 2) % 3]) for k in range(3))
        if dz <= step:
            ts.append(t)
            continue
        e = (min(a, b), max(a, b))
        if e not in mid:
            mid[e] = len(vs)
            vs.append(mul(add(vs[a], vs[b]), .5))
            uv.append(mul(add(uv[a], uv[b]), .5))
        todo += [(a, mid[e], c), (mid[e], b, c)]
    return dict(q, verts=vs, uv=uv, tris=ts)


def oval(deg, grow=0.0, up=0.0):
    """A point on the hoop: 0 is the front, 90 the wearer's right. `egg` makes it narrower in front than behind."""
    a = math.radians(deg)
    y = -2.0 + (o["ry"] + grow) * math.cos(a)
    return ((o["rx"] + grow) * math.sin(a) * (1 - o["egg"] * math.cos(a)), y, o["hoop"] + .15 * y + up)


def ring(q, a0, a1, girth, how, grow=0.0, up=0.0, wave=0.0, phase=0.0, spin=0, flip=False):
    """The part bent along the hoop from angle a0 to a1; `wave` makes it weave in and out."""
    q = finer(q, q["long"] / 14)
    k = math.radians(abs(a1 - a0)) * (o["rx"] + o["ry"]) / 2 / q["long"]
    r, vs = math.radians(spin), []
    for x, y, z in q["verts"]:
        t = z / q["long"]
        if flip:
            t, y = 1 - t, -y
        x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
        d = a0 + (a1 - a0) * t
        w = math.radians(d) * 3 + phase
        vs.append(oval(d, grow + x * k * girth + wave * math.sin(w), up + y * k * girth + wave * math.cos(w)))
    kit.append((1, (dict(q, verts=vs, paint=tint(q["paint"], how)), q["tris"])))


def stand(deg, foot, tip):
    """A line from just under the hoop at `deg` to the tip."""
    a = oval(deg, .5, -foot)
    return a, tip


on = lambda a, b, z: add(a, mul(sub(b, a), (z - a[2]) / (b[2] - a[2])))
g, H, S, w = o["thick"], o["tall"], o["short"], o["flare"]
bx = 7.6 if kind == "bone" or not o["mixed"] else o["near"]          # the mixed crown's tall points stand closer together
bd = 180 - math.degrees(math.asin(min(1, bx * .82 / o["rx"])))
BL, BR = stand(-bd, 2.5, (-bx - w, -14 - w, H - 1.2)), stand(bd, 2.5, (bx + w, -14 - w, H + 1.2))
FL, FR = stand(-50, 2.5, (-.8 * o["rx"] - w, 7.5 + w * .6, S - .8)), stand(50, 2.5, (.8 * o["rx"] + w, 7.5 + w * .6, S + .8))
nb, nf = int(o["bars"]) or 2, max(0, int(o["fbars"]) + (2 if kind == "bone" else 0))
back = [H - 9.5 - 6.8 * i for i in range(nb)] if kind == "bone" or not o["mixed"] else [H - 7.5, H - 17.5]
front = [S - (o["drop"] if kind != "bone" else 6.5) - 4.5 * i for i in range(nf)]
if kind == "bone":
    SK, TR = "setdressing/skeletons/", "landscape/trees/"
    tibia, snap = part(SK + "tibia", 0), part(SK + "femursnapped01", 0)
    twig, stick = part(TR + "treebranchgs01", 1), part(TR + "treefallenbranch02", 0)
    bent, fork = part(TR + "blastedforestburntbranchpile02", 2), part(TR + "blastedforestburntbranchpile02", 0)
    grey = part(TR + "treebranchpile01", 0)
    wood, char = scaled(1.0, 14, (1.03, .95, .84)), scaled(1.15, 26, (1.04, .96, .86))

    def antler():
        """One antler of the radstag: three islands of the body's texture, cut off at the skull and stood on its base."""
        s = max(Nif(SRC + "/meshes/actors/radstag/characterassets/static.nif").shapes(), key=lambda q: len(q["tris"]))
        V, par = s["verts"], list(range(len(s["verts"])))

        def root(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        for t in s["tris"]:
            par[root(t[0])] = root(t[1])
            par[root(t[1])] = root(t[2])
        isles = {}
        for t in s["tris"]:
            isles.setdefault(root(t[0]), []).append(t)
        keep = []
        for ts in isles.values():
            ids = {i for t in ts for i in t}
            if len(ts) > 50 and min(V[i][2] for i in ids) > 127 and max(V[i][0] for i in ids) < -20:
                keep += ts
        ids = sorted({i for t in keep for i in t})
        P = [V[i] for i in ids]
        tip = max(P, key=lambda v: v[2])
        low = [v for v in P if v[2] < min(p[2] for p in P) + 3 and v[1] > 60]
        foot = mul(tuple(sum(v[a] for v in low) for a in range(3)), 1 / len(low))
        d = norm(sub(tip, foot))
        u = norm(cross(d, (1, 0, 0)))
        x = cross(u, d)
        n = {i: j for j, i in enumerate(ids)}
        return dict(s, verts=[(dot(sub(v, foot), x), dot(sub(v, foot), u), dot(sub(v, foot), d)) for v in P], uv=[s["uv"][i] for i in ids],
                    tris=[tuple(n[i] for i in t) for t in keep], long=math.dist(tip, foot))

    # the hoop: branches woven round each other
    ring(stick, -75, 85, .75, wood, 0, 0, .8, 0)
    ring(twig, 70, 200, .95, wood, .3, .2, .8, 2)
    ring(stick, 165, 300, .7, wood, 0, 0, .8, 4, 90, True)
    ring(twig, -160, -20, .9, wood, .5, .7, .9, 3.2, 40, True)
    ring(bent, 5, 135, .55, char, .5, .5, .9, 1.2)
    ring(bent, 130, 265, .55, char, .4, .3, .9, 5, 70, True)
    ring(grey, -110, 20, .4, wood, .5, .2, .9, 5.4, 30)
    # the points
    lay(antler(), *BR, o["antler"], scaled(1.25, 22, (1.06, .97, .84)), o["aroll"])
    horn = kit[-1][1][0]["verts"]

    def beam(z):
        """The middle of the antler's main beam at height z: it curves away from the straight line."""
        near = [v for v in horn if abs(v[2] - z) < 2]
        c = min(near, key=lambda v: math.dist(v, on(*BR, z)))
        near = [v for v in near if math.dist(v, c) < 3]
        return mul(tuple(sum(v[a] for v in near) for a in range(3)), 1 / len(near))
    lay(tibia, *BL, .85 * g, ivory, 20, True)
    lay(snap, *FL, .58 * g, ivory, 0, True)
    lay(snap, *FR, .58 * g, ivory, 180, True)
    # forked twigs, lower than the points, leaning out
    for deg, high, lean, roll, f in ((-100, 11, 5, 20, .7), (-78, 8, 6, 100, .7), (92, 12, 5, 200, .7), (72, 7, 5, 60, .7), (172, 10, 4, 0, .65), (-168, 8, 5, 130, .65), (-28, 5.5, 2.5, 80, .6), (24, 6.5, 2.5, 10, .6)):
        a = oval(deg, .3, -1.6)
        lay(fork, a, add(oval(deg + 7, lean, 0), (0, 0, high)), f * o["twigs"], char, roll)
    for i, z in enumerate(back):
        a, b = on(*BL, z + (.9, -1.1, .6)[i]), beam(z + (-.9, 1.0, -.7)[i])
        d = norm(sub(b, a))
        lay((bent, twig, stick)[i], add(sub(a, mul(d, 4.0)), (0, 1.3, 0)), add(add(b, mul(d, 4.0)), (0, 1.3, 0)), (.75, 1.1, 1.1)[i] * g, (char, wood, wood)[i], 40 * i, i % 2 == 1)
        for p, m in ((a, BL), (b, BR)):
            wrap(add(p, (0, .5, 0)), sub(m[1], m[0]), 1.9, 2, .26, ROPE)
    for i, z in enumerate(front):
        a, b = on(*FL, z + .7), on(*FR, z - .7)
        d = norm(sub(b, a))
        lay((twig, bent)[i], add(sub(a, mul(d, 3.2)), (0, 1.2, 0)), add(add(b, mul(d, 3.4)), (0, 1.2, 0)), .95 * g, wood, 70 * i)
        for p, m in ((a, FL), (b, FR)):
            wrap(add(p, (0, .5, 0)), sub(m[1], m[0]), 1.8, 2, .26, ROPE)
    for m, deg in ((BL, -146), (BR, 146), (FL, -50), (FR, 50)):
        wrap(oval(deg, .4, .2), sub(m[1], m[0]), 2.2, 3, .28, ROPE, .5)
else:
    how = iron if kind == "iron" else gold
    nail = part("weapons/railwayrifle/railwayriflespikeprojectile", 0)
    short = part("ammo/railwayspikes/railwayriflespikes", 0)
    for deg in (-50, 50, 146, 214):                                 # the hoop: four spikes hammered round, each point running under the next one's head
        ring(nail, deg - 3, deg + {-50: 104, 50: 100, 146: 72, 214: 100}[deg], o["band"] * {146: 1.35}.get(deg, 1), how, 0, 0, 0, 0, 0)
    if o["mixed"]:
        BOT, ARM = "actors/dlc01/robot/parts/assaultron/assaultronwasteland", "armor/metal/farmr_heavy_1"
        blade, skewer = part(BOT + "reararmor_08", 0), part(ARM, (6, 27, 8))
        fang, wedge, sliver = part(BOT + "armleftarmor_08", 5), part(BOT + "reararmor_07", 9), part(BOT + "armleftarmor_08", 10)
        dark, rust = scaled(1.25, 16, (1.05, .97, .88)), (lambda r, g, b: tuple(.45 * c + .75 * lum(r, g, b) * t + 14 for c, t in zip((r, g, b), (1.05, .93, .82))))
        steel = scaled(.75, 38, (1.05, .97, .88))
        lay(nail, *BL, .85 * g, how, 0)
        lay(skewer, *BR, o["skewer"], rust, o["sroll"], o["sflip"] > 0)
        lay(short, *FL, .9 * g, how, 0)
        lay(fang, *FR, 1.05, dark, o["froll"], True)
        for i, z in enumerate(back):                               # the Gorgon's curved blades, both swept up; the upper reaches out to his left, the lower to his right
            a, b = on(*BL, z), on(*BR, z)
            if i:
                a, b = b, a
            d, up_ = norm(sub(b, a)), o["lift"] if i else o["lift2"]      # how far each point is raised
            a, b = add(sub(a, mul(d, o["reach"])), (0, 1.0, up_)), add(add(b, mul(d, o["root"])), (0, 1.0, -.25 * up_))
            lay(blade, a, b, o["blade"], steel, o["broll"] + 180 * i)
        for deg, high, q, f, h in ((-116, 9.5, wedge, .8, dark), (-84, 7, sliver, 1.5, steel), (84, 7.5, short, 1.0, how), (116, 10, fang, 1.0, dark), (180, 9, short, 1.0, how),
                                   (-19, 5.5, sliver, 1.5, steel), (17, 7, wedge, .8, dark)):
            lay(q, oval(deg, .5, -2.2), add(oval(deg + 3, 2.2, 0), (0, 0, high)), f, h, deg, q is not short)
    else:
        for deg, high in ((-114, 9), (-82, 7), (82, 7), (114, 9), (180, 10), (-17, 6), (17, 6))[:int(o["studs"])]:      # short spikes between the points
            lay(short, oval(deg, .5, -2.2), add(oval(deg, 2.2, 0), (0, 0, high)), 1.0, how, deg)
        lay(nail, *BL, .85 * g, how, 0)
        lay(nail, *BR, .85 * g, how, 180)
        lay(short, *FL, .9 * g, how, 0)
        lay(short, *FR, .9 * g, how, 180)
        for i, z in enumerate(back):
            a, b = on(*BL, z + (.5, -.5, .3)[i]), on(*BR, z + (-.5, .6, -.3)[i])
            d = norm(sub(b, a))
            a, b = add(sub(a, mul(d, 2.6)), (0, .9, 0)), add(add(b, mul(d, 2.8)), (0, .9, 0))
            lay(nail, *((a, b) if i % 2 == 0 else (b, a)), .75 * g, how, 90)
        for i, z in enumerate(front):
            a, b = on(*FL, z), on(*FR, z + .4)
            d = norm(sub(b, a))
            a, b = add(sub(a, mul(d, 2.4)), (0, .9, 0)), add(add(b, mul(d, 2.6)), (0, .9, 0))
            lay(nail, *((a, b) if i else (b, a)), .6 * g, how, 90)


CROWN = len(kit)
if not o["cs"]:
    o["cs"] = 1.22 if int(o["head"]) == 4 else 1
if o["cs"] != 1:                                                   # the big hood needs a bigger crown: the whole of it scaled about the hoop, and lifted onto the cloth
    c = o["cs"]
    kit[:] = [(n, (dict(q, verts=[(x * c, (y + 2) * c - 1.4, (z - 150.6) * c + 158.2) for x, y, z in q["verts"]]), t)) for n, (q, t) in kit]


# ---- the mask: an egg-shaped shell over the front, with a faint brow and nose, eye holes and no mouth
HEADS = {0: None, 1: ["dlc01/armor/roboarmor/roboarmorsentryhelmet"], 2: ["dlc04/armor/disciples/dlc04_armor_disciples_lite01_helmet_m"], 3: ["dlc04/armor/disciples/dlc04_armor_disciples_lite01_helmet_m"],
         4: ["dlc04/armor/disciples/dlc04_armor_disciples_heavy01_helmet_m"], 5: ["dlc01/armor/roboarmor/roboarmorassaultronhelmet", "dlc01/armor/roboarmor/roboarmoassaulthelmplatesf"],
         6: ["dlc04/armor/disciples/dlc04_faceless_killer_set_helmet_a_m"]}      # 0 the T-60's; 2 the draped hood with its cloth face, 3 with our mask in it, 4 the wrapped hood, 5 the Assaultron helmet, 6 the taped cloth
head = int(o["head"])
if head == 4 and o["veil"] != 2:                                   # veil: the hood's own face of metal plates, 0 pale worn enamel, 1 bare iron, 3 tarnished yellow; 2 our oval mask in their place
    o["mask"] = 0
if head in (2, 5, 6):
    o["mask"] = 0
MZ, MH, MW, MY, MD = {0: (140.5, 14.0, 12.4, -1.5, 18.0), 3: (139.6, 11.2, 8.0, -4.0, 14.6), 4: (140.5, 13.6, 9.0, -5.0, 21.0)}.get(head, (139.0, 14.0, 10.6, -4.0, 18.6))
EYE = MW / 10.6


def width(v):
    """Half the mask's width at height v (-1 chin, 1 brow): a plain oval, a little narrower below."""
    return MW * (1 - .13 * max(0, -v) ** 1.5) * max(0, 1 - abs(v) ** 2.3) ** .5


def face(x, z):
    v = (z - MZ) / MH
    if abs(v) >= 1 or abs(x) > width(v):
        return None
    u = x / MW
    return MY + MD * math.sqrt(max(0, 1 - .80 * u * u - .62 * abs(v) ** 2.4))


def eyes():
    """The two eye holes, dark, lying on the mask. eyes=0 small and round, 1 narrow slits that fall away outward."""
    vs, ts = [], []
    cx, cz, rx, rz, drop = (4.3 * EYE, MZ + 2.5, 1.25 * EYE, 1.35 * EYE, 0) if not o["eyes"] else (4.7 * EYE, MZ + 2.3, 2.5 * EYE, .62, -.22)
    for side in (-1, 1):
        for ring_ in range(5):
            for k in range(32):
                f = 2 * math.pi * k / 32
                x = cx + rx * ring_ / 4 * math.cos(f)
                z = cz + drop * (x - cx) + rz * ring_ / 4 * math.sin(f)
                vs.append((side * x, face(x, z) + .12, z))
        at = len(vs) - 160
        for ring_ in range(4):
            for k in range(32):
                a, b = at + ring_ * 32 + k, at + ring_ * 32 + (k + 1) % 32
                ts += [(a, b, b + 32), (a, b + 32, a + 32)]
    return vs, ts


def shell(back=0.0):
    N, M = 72, 92
    vs, uv, ids, ts = [], [], {}, []
    for j in range(M + 1):
        v = -math.cos(math.pi * j / M)
        z = MZ + MH * v
        half = width(v) * .999
        for i in range(N + 1):
            x = half * math.sin(math.pi * (i / N - .5))
            y = face(x, z)
            ids[i, j] = len(vs)
            vs.append((x, (y if y is not None else 0) - back, z))
            uv.append((.5 + x * .021, .5 - z * .021))
    for j in range(M):
        for i in range(N):
            a, b, c, d = ids[i, j], ids[i + 1, j], ids[i + 1, j + 1], ids[i, j + 1]
            ts += [(a, b, c), (a, c, d)]
    return vs, uv, ts


if not o["alone"]:
    bones = place["skeleton"](PA + "skeleton.nif")
    names = ("helmet",) + (("body",) if o["bust"] else ()) + (("body", "larm", "rarm", "lleg", "rleg") if o["suit"] else ())
    for n in names:
        if n == "helmet" and head:                                 # a helmet or hood made to fit a person, enlarged
            k, shapes = o["hs"], []
            for f in HEADS[head]:
                nif = Nif(SRC + "/meshes/" + f + ".nif")
                for q in nif.shapes():
                    q = dict(q, of=(nif, q["name"]))
                    if not q["tris"]:
                        continue
                    vs = q["verts"]
                    if "plates" in f:                              # the four face panels are stored apart: brought together and narrowed to the helmet
                        vs = [((x + 2.6 if x > -3 else x + 3.7) * .74, y * .95 - .6, z * 1.12 + 1.6) for x, y, z in vs]
                    vs = [(x * k, y * k - 4.0, z * k + 136.6) for x, y, z in vs]
                    if head == 4:                                  # sized as if a power armor helmet were inside it; split at the texture seams into hood, rim and face
                        vs = [(x * 1.7, y * 1.7 - 2.0, z * 1.7 + 137.5) for x, y, z in q["verts"]]
                        for g_ in seams(q):
                            g_ = [t for t in g_ if max(vs[i][2] for i in t) > 118]      # the tail of the hood goes inside the chest
                            if not g_:
                                continue
                            P = [q["verts"][i] for t in g_ for i in t]
                            side, low = max(abs(v[0]) for v in P), min(v[2] for v in P)
                            part_ = "hood" if side > 6 else "face" if low > -5 else "rim"
                            if part_ == "face" and o["veil"] == 2:
                                continue
                            shapes.append(dict(q, verts=vs, tris=g_, how={"hood": "cloth", "rim": "rim", "face": ("enamel", "iron", "", "brass")[int(o["veil"])]}[part_]))
                        continue
                    groups = sorted(loose(q), key=len, reverse=True)
                    if head in (2, 3):
                        shapes.append(dict(q, verts=vs, tris=groups[0], how="cloth"))
                        if head == 2:
                            shapes.append(dict(q, verts=vs, tris=groups[1], how="face"))
                    elif head == 6:
                        shapes.append(dict(q, verts=vs, tris=groups[0], how="cloth"))
                        shapes += [dict(q, verts=vs, tris=t, how="face") for t in groups[1:]]
                    else:
                        shapes.append(dict(q, verts=vs, how="cloth" if head == 4 else "face" if "plates" in f else "stone"))
        else:
            shapes = place["posed"](PA + "mods/pa_t60_%s.nif" % n, bones)
        for q in shapes:
            tris = q["tris"]
            if n == "helmet" and o["mask"] and head < 2:                        # the trim: nothing of the helmet stands in front of the mask
                def pokes(t):
                    x, y, z = mul(add(add(*(q["verts"][i] for i in t[:2])), q["verts"][t[2]]), 1 / 3)
                    f = face(x, z)
                    return f is not None and y > f - 1.4
                tris = [t for t in tris if not pokes(t)]
                print(q["name"], "trimmed", len(q["tris"]) - len(tris), "of", len(q["tris"]))
            q = dict(q)
            if isinstance(q.get("paint"), (bytes, bytearray)):
                q["paint"] = tint(q["paint"], HOW[q.get("how")])
            if n == "body" and o["bust"]:
                tris = [t for t in tris if min(q["verts"][i][2] for i in t) > 106]
            kit.append((HULL, (q, tris)))
    if o["suit"]:
        for q in place["posed"](PA + "frame.nif", bones):
            kit.append((HULL, (dict({k: v for k, v in q.items() if k != "paint"}), q["tris"])))
    if o["mask"]:
        stone = T["P"]["pixels"](SRC + "/textures/architecture/buildings/plaster01_d.dds")
        vs, uv, ts = shell()
        kit.append((1, ({"verts": vs, "uv": uv, "paint": tint(stone, pale), "name": "mask"}, ts)))
        vs, uv, ts = shell(1.0)
        kit.append((DARK, ({"verts": vs, "name": "inside"}, ts)))
        vs, ts = eyes()
        kit.append((DARK, ({"verts": vs, "name": "eyes"}, ts)))

# ---- fit: hood, face and crown together, down from a hood that goes round the T-60's helmet to one in its place (owner, 2027-01-01, after seeing it in the game).
# About a point just under the chin, so the face stays on the collar and the top of the hood comes to the height of the T-60's own. The hood's tail keeps
# its width where it goes into the chest, or the opening round the neck would show.
NECK = (0.0, -1.0, 126.6)


def fitted(v, k, tail):
    t = max(0.0, min(1.0, (130.0 - v[2]) / 10.0)) if tail else 0.0
    wide = k + (1 - k) * t * t * (3 - 2 * t)
    return NECK[0] + (v[0] - NECK[0]) * wide, NECK[1] + (v[1] - NECK[1]) * wide, NECK[2] + (v[2] - NECK[2]) * k


if head == 4 and kind != "bone" and o["fit"] != 1:
    for i, (n, (q, t)) in enumerate(kit):
        if i < CROWN or q.get("how") in ("cloth", "rim", "enamel", "iron", "brass"):
            kit[i] = (n, (dict(q, verts=[fitted(v, o["fit"], q.get("how") in ("cloth", "rim")) for v in q["verts"]]), t))

V, up = T["render"].__globals__["VIEWS"], (0, 0, 1)
V[:] = [("front", (0, -1, 0), up), ("front right", (-1, -1.3, -.12), up), ("from below", (.45, -1, .45), up),
        ("back", (0, 1, 0), up), ("wearer's right", (-1, 0, 0), up), ("above", (.6, -1, -.75), up)]
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
if not o["dry"]:
    T["render"](kit, int(o["size"]), out, FLAT)
pts = [v for _, (q, _) in kit[:CROWN] for v in q["verts"]]
print(out, "crown triangles", sum(len(t) for _, (_, t) in kit[:CROWN]), "size", ["%.1f..%.1f" % (min(p[a] for p in pts), max(p[a] for p in pts)) for a in range(3)])
