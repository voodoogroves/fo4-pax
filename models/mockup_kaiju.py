#!/usr/bin/env python3
"""Mock up Kaiju, the raider boss's T-45 (flat colours; no game model is written). Standard library only.

  python3 -I mockup_kaiju.py NAME [horn=24] [style=1] [lean=42] [gun=1.25] [size=600] [close=0]

style: horns 0 curl up, 1 forward and up (the owner's pick), 2 down.  fan: the size of the Gorgon's blades (1 = the game's own, 0 = off), line: how far from the middle their straight edge stands (the owner's
line), fanz its height, sweep the angle they stand off his back (0 flat, 90 straight back),
up=1 blades up, 0 down as the Gorgon wears them. line2, fanz2, sweep2, up2: the same for a second, outer pair (line2=0: none).  fins: size of the scrap fins beside them (0 = none: the owner dropped them for now, 2026-12-26).
The Gorgon is Automatron's Assaultron variant; her back plate is assaultronwastelandreararmor_08, two halves with three blades each.
Shoulders: the Hag's left arm (assaultronwastelandarmleftarmor_09) on his left, the Gorgon's (_10, mirrored) on his right; hag=, gorgon= and
tilt= set their sizes and how far they lean out. Calves: sentryrearlegwastelandarmor_01, one a leg, calf= its size.
Lower legs, forearms and belly: the sentry's Wasteland plates through Aegis's own fitting (writesentry.py leg_map and sleeve_map, lib.py
belly), which works because they share the factory plates' bones and coordinates. shell=, cuff=, front= pick the plate number (0 = none),
fin= the size of Carnage's left leg (plate 03, a half barrel with a studded fin over the knee; 0 = plate shell= on both legs), belt= the spiked
waist band's, barbs=1 adds plate 10's spikes to the chest. The robots, read in their records: Carnage chest 06, left leg 03; Ahab 10 all over;
the Butcher 05 to 08 (Berserker's source). cuffsize=, bellysize= the sizes, chestz= the chest plate's height, chestw= its width (.8 = Aegis's). With shell=0 the shins get a plate of their own:
the shin plates are from sentryarmleftwastelandarmor_09 (both: baunpack "DLCRobot - Main.ba2" into work/kaiju/src).  close=1 draws only what is above z 95, low=1 only the legs. tex=1 draws the game's own textures (texfast.py;
unpack them into work/kaiju/src first, the list is in docs/kaiju/notes.md); parts made up here stay flat. paint=1 is his
own paint (kaijupaint.py: rust= on the green T-45, crust= on the plates), 0 the game's.
tires=2: the left shin in the heavy trapper armor's own (1: a stack of tires with its blade; 0: Carnage's leg); thigh=1 tire lugs on the thighs (0: corrugated plates);
hornx= horny= hornz= where the horns' roots sit in the helmet; gunx= gunz= the guns' middle line, short= how much of the receiver's middle is left;
claws=1 the venom claws and jars (off after the first play, 2026-12-26);
collar=1 the same lugs under his chin, hips=1 the trapper's tread belt on the hips,
elbow= the size of the trapper's finned shell down the back of each upper arm (0: off), crest= the same on the back's two canisters and
a spiked plate between them, tail= the size of the stub of a tail on the lower back, roll=1 the bedroll there instead (use tail=0),
shin= the right shin's plate shrunk toward the knee so its tips clear the floor, shinturn= turned to the front, padturn= padout= the right shoulder's plate
turned back and moved out, clear of the gun, eyes=1 lit reptile eyes in the sockets.
dry=1 places everything and draws nothing: writekaiju.py reads `kit` and takes each part's bone from the `on(...)` before it. (Far Harbor's trapper armor, dlc03/armor/trappera.)
Gomora is the reference: crescent horns, a nose horn, two rows of spines. Needs the Whisperer's horn models in work/whisperer and
the pipe gun parts in work/kaiju/src (baunpack "Fallout4 - Meshes.ba2" -- the four names in GUN). Pictures go to work/renders/kaiju.
Coordinates: X to the wearer's right, Y forward, Z up. The spines, studs, claws and belly plate are generated here, not game parts.
"""
import math, os, random, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MAIN = REPO.split("/work/wt-")[0]                    # a worktree has no work/ of its own
L = runpy.run_path(os.path.join(HERE, "juggernaut_scratch/lib.py"))
F = runpy.run_path(os.path.join(HERE, "juggernaut_scratch/fast.py"))
W = runpy.run_path(os.path.join(HERE, "mockup_whisperer.py"))
Nif, PA, place, front = L["Nif"], L["PA"], L["place"], L["front"]
add, sub, mul, norm, cross = (W[k] for k in ("add", "sub", "mul", "norm", "cross"))
GUN = MAIN + "/work/kaiju/src/meshes/weapons/handmade/"
BIG = MAIN + "/work/whisperer/meshes/actors/dlc04/brahmiluff/lbrahmiluffhorns01.nif"
SMALL = MAIN + "/work/whisperer/meshes/actors/brahmin/characterassets/brahminhorns01l.nif"
SUIT, FRAME, HORN, SPINE, GUNC, DRUM, REBAR, PLATE, VENOM, CORE, BLADE, EYE, EYE_HOT, EYE_SLIT = range(1, 15)
COLS = [(0, c) for c in ((122, 104, 90), (62, 62, 66), (232, 220, 180), (176, 92, 48), (96, 116, 140), (196, 160, 50),
                         (150, 60, 40), (150, 140, 128), (90, 210, 70), (255, 220, 60), (170, 176, 186))]
COLS += [(0, (255, 230, 10)), (0, (255, 255, 128)), (0, (5, 3, 0))]                 # the eyes

o = dict(horn=24.0, style=1, lean=42.0, gun=1.25, size=600, close=0, fan=1.0, fins=0, line=8.3, fanz=123, sweep=55, up=1, line2=13, fanz2=131, sweep2=25, up2=1, hag=1.1, gorgon=1.2, tilt=38, calf=0.58, shell=10, legsize=1.0, cuff=10, cuffsize=1.0, front=6, bellysize=1.12, chestz=118, chestw=.74, barbs=1, fin=0.9, belt=0.8, low=0, tex=0, paint=1, rust=.12, crust=.8, tires=2, collar=1, thigh=1, claws=0, hornx=5.5, horny=-8.0, hornz=149.5, gunx=24.0, gunz=140.5, short=.35, hips=1, elbow=.88, crest=.8, roll=0, tail=1.0, shin=.88, shinturn=16, padturn=18, padout=2.0, eyes=1, dry=0)
name = sys.argv[1]
o.update({k: float(v) for k, v in (a.split("=") for a in sys.argv[2:])})
rnd = random.Random(45)
kit = []


if o["tex"]:
    T = runpy.run_path(os.path.join(HERE, "texfast.py"))
    BRUSH = T["paint"]([MAIN + "/work/kaiju/src", os.path.expanduser("~/Games/pax-build/extracted")])
    if o["paint"]:
        runpy.run_path(os.path.join(HERE, "kaijupaint.py"))["wear"](BRUSH, o["rust"], o["crust"])
    # the receiver names no material, and its bare texture is gray numbers that need the palette in the pipe rifle's own material
    BRUSH.made["textures\\weapons\\handmade\\piperifle\\piperifle_d.dds"] = BRUSH.read("materials/weapons/handmade/piperifle/piperifle.bgsm", None, -1)
    for reader in (Nif, place["Nif"], W["Nif"]):
        T["coat"](reader, BRUSH)


def skin(q, tris=None):
    """A shape's texture and coordinates, for put(); with tris, only their vertices, in the order refit() and the horns keep them."""
    ids = range(len(q["verts"])) if tris is None else sorted({i for t in tris for i in t})
    out = {"of": q["of"], "ids": list(ids)}                # where it came from, for writekaiju.py
    return dict(out, uv=[q["uv"][i] for i in ids], paint=q["paint"]) if "uv" in q else out


WHERE = [None]


def on(bone):
    """The bone the parts placed from here on ride (writekaiju.py's names; the side comes from where the part is)."""
    WHERE[0] = bone


def put(colour, verts, tris, coat={}):
    assert not coat or len(coat["ids"]) == len(verts)
    kit.append((colour, (dict({"on": WHERE[0], "verts": verts, "tris": tris, "name": "", "weights": [], "bones": []}, **coat), tris)))


def both(colour, verts, tris, coat={}):
    put(colour, verts, tris, coat)
    put(colour, [(-x, y, z) for x, y, z in verts], [(a, c, b) for a, b, c in tris], coat)


def tube(points, radii, sides=8):
    """A round bar along `points`, one radius per point; a radius near 0 makes a tip."""
    verts, tris = [], []
    for i, p in enumerate(points):
        d = norm(sub(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        u = norm(cross(d, (0.3, 1, 0.2) if abs(d[1]) < 0.9 else (1, 0, 0)))
        v = cross(d, u)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(add(p, add(mul(u, radii[i] * math.cos(a)), mul(v, radii[i] * math.sin(a)))))
    for i in range(len(points) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            tris += [(a, b, b + sides), (a, b + sides, a + sides)]
    for ring in (0, len(points) - 1):
        tris += [(ring * sides, ring * sides + k, ring * sides + k + 1) for k in range(1, sides - 1)]
    return verts, tris


def curve(a, mid, b, n=8):
    """Points on a bend from a to b that is pulled toward mid."""
    return [tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * mid[k] + t * t * b[k] for k in range(3)) for t in (i / n for i in range(n + 1))]


def spine(root, out, up, length, width, thick=0.7):
    """A cut-steel fin: a jagged blade with its base along `up`, growing along `out`."""
    side = norm(cross(out, up))
    edge = [(0, -.5), (0, .5), (.3, .46), (.34, .34), (.62, .34), (.66, .22), (1.0, .16), (.72, -.02), (.68, -.14), (.4, -.2), (.36, -.34)]
    edge = [(a + (rnd.uniform(-.03, .03) if 0 < a < 1 else 0), b) for a, b in edge]
    pts = [add(root, add(mul(out, a * length), mul(up, b * width))) for a, b in edge]
    n = len(pts)
    verts = [add(p, mul(side, thick / 2)) for p in pts] + [sub(p, mul(side, thick / 2)) for p in pts]
    mid = add(root, add(mul(out, .33 * length), mul(up, .02 * width)))
    verts += [add(mid, mul(side, thick / 2)), sub(mid, mul(side, thick / 2))]
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [(i, j, 2 * n), (n + j, n + i, 2 * n + 1), (i, n + i, n + j), (i, n + j, j)]
    return verts, tris


def part(path, at, scale, turn=lambda v: v, only=None, colour=GUNC, twice=True):
    for s in Nif(path).shapes():
        if only and not only(s["name"]):
            continue
        v = [add(at, mul(turn(p), scale)) for p in s["verts"]]
        (both if twice else put)(colour, v, s["tris"], skin(s))


bones = place["skeleton"](PA + "skeleton.nif")
suit = [(SUIT, (q, q["tris"])) for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg") for q in place["posed"](PA + "mods/pa_t45_%s.nif" % n, bones)]
suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
torso = [p for p in suit if "Body" in p[1][0]["name"]]
rear = [(c, (dict(s, verts=[(x, -y, z) for x, y, z in s["verts"]]), t)) for c, (s, t) in suit if "Body" in s["name"] or "Frame" in s["name"]]


def back(x, z):
    y = front(rear, x + .01, z + .01)
    return -y if y is not None else None


def pieces(path):
    q = next(iter(Nif(path).shapes()))
    return q, sorted(L["loose_parts"](q), key=len, reverse=True)


def middle(q, tris):
    ids = {i for t in tris for i in t}
    return tuple(sum(q["verts"][i][k] for i in ids) / len(ids) for k in range(3))


def refit(q, tris, pivot, src, dst, at, scale):
    """Turn tris from the frame src (two directions, the second squared up to the first) to the frame dst, pivot landing on at."""
    def square(a, b):
        a = norm(a); c = norm(cross(a, b)); return a, cross(c, a), c
    A, B = square(*src), square(*dst)
    ids = sorted({i for t in tris for i in t}); m = {v: n for n, v in enumerate(ids)}
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    verts = []
    for i in ids:
        d = sub(q["verts"][i], pivot); w = [dot(d, a) * scale for a in A]
        verts.append(add(at, tuple(sum(w[j] * B[j][k] for j in range(3)) for k in range(3))))
    return verts, [tuple(m[i] for i in t) for t in tris]


ROBOT = MAIN + "/work/kaiju/src/meshes/actors/dlc01/robot/parts/"

# 1. the crescent and the nose horn
def horn_skin(path):
    q, ps = pieces(path)
    return skin(q, ps[0])


on("HEAD")
style = int(o["style"])
out = [(1, -.05, .45), (1, .0, .55), (1, 0, .5)][style]
tip = [(0, -.1, 1), (0, 1, 1.15), (.2, .3, -1)][style]
v, t = W["horn_on"](BIG, "horn0", (o["hornx"], o["horny"], o["hornz"]), out, tip, o["horn"], 1.0)
both(HORN, v, t, horn_skin(BIG))
mask = [p for p in suit if "Helmet" in p[1][0]["name"]]
nose = (0, .72, .69)
for deep in range(40):                                     # into the brow until the whole root is under the mask (it floated off the front in the game)
    v, t = W["tusk"](SMALL, sub((0, 9.0, 144.5), mul(nose, .2 * deep)), nose, 10.0, "horn0", (0, 1, 0))
    root = sorted(v, key=lambda p: sum(a * b for a, b in zip(p, nose)))[:len(v) // 6]
    if all((front(mask, p[0] + .013, p[2] + .013) or -99) > p[1] + .2 for p in root):
        break
else:
    raise SystemExit("FAIL: no seat for the nose horn")
print("nose horn %.1f into the brow" % (.2 * deep))
put(HORN, v, t, horn_skin(SMALL))

# 2. two rows of spines, tallest at the shoulder blades, each leaning out
on("Tank_Armor")
lean = math.radians(o["lean"])
for z, length, width, x in ((139, 11, 8, 8.5), (131.5, 18, 10, 10), (122.5, 22, 11, 10.5), (113, 18.5, 10.5, 10), (104.5, 14, 9, 8.5), (97, 10, 7.5, 7), (90.5, 7, 6, 6)):
    if not o["fins"]:
        continue
    y = back(x, z)
    y = -24 if y is None else y
    rise = .55 if z > 100 else .2
    length *= o["fins"] if o["fan"] and z > 100 else 1
    o_ = norm((math.sin(lean), -math.cos(lean), rise))
    up = norm(sub((0, 0, 1), mul(o_, o_[2])))
    both(SPINE, *spine((x, y + 1.5, z), o_, up, length, width))
    both(REBAR, *tube([(x - 1.0, y + 1.5, z - width * .3), add((x - 1.0, y + 1.5, z - width * .3), mul(o_, length * .62))], [.55, .45]))

# 2b. the Gorgon's back plate, one half a side: loose parts 4, 5, 6 are the blades of one half, 13 its plate, 21 to 23 the clips
if o["fan"]:
    q, ps = pieces(ROBOT + "assaultron/assaultronwastelandreararmor_08.nif")
    half = [t for i in (3, 4, 5, 12, 20, 21, 22) for t in ps[i]]
    # each half is a quarter of a fan: the hub corner, the seam (30 long, where the halves meet) and the short straight side, read off the model
    hub, seam, short = (-920.8, 35.0, 652.3), (-932.5, 61.9, 652.8), (-922.0, 36.8, 676.2)
    def fan(label, line, mid_z, sweep, up, size):
        """One half a side. On the Gorgon the hub is on top and the blades go out and down, their tips curling forward; up=1 stands that on
        its head by mirroring it, so the tips still curl forward."""
        sw, way = math.radians(sweep), -1 if up else 1
        def place_(tris):
            v, t = refit(q, tris, hub, (sub(seam, hub), sub(short, hub)), ((0, 0, -1), (math.cos(sw), -math.sin(sw), 0)), (0, 0, 0), size)
            v = [(x + line, y, mid_z + way * (z + 14.7 * size)) for x, y, z in v]
            return v, t if way > 0 else [(i, k, j) for i, j, k in t]
        v, t = place_(half)
        pv, pt = place_(ps[12])
        gaps = []
        for tri in pt:                                            # all over the plate, not only its corners: it must not cut into the back
            A, B, C = (pv[i] for i in tri)
            for i in range(7):
                for j in range(7 - i):
                    y = tuple((A[k] * i + B[k] * j + C[k] * (6 - i - j)) / 6 for k in range(3))
                    b_ = back(y[0], y[2])
                    if b_ is not None:
                        gaps.append(b_ - y[1])
        dy = min(gaps) + 1.0                                      # its nearest point 1 deep, so it reads as welded on
        v = [(x, y + dy, z) for x, y, z in v]
        print("gorgon %s: seam z %.1f..%.1f at x %.1f; reach x %.1f, y %.1f..%.1f, z %.1f..%.1f" % ((label, mid_z - 14.7 * size, mid_z + 14.7 * size, line,
              max(p[0] for p in v)) + tuple(f(p[k] for p in v) for k in (1, 2) for f in (min, max))))
        both(BLADE, v, t, skin(q, half))

    fan("inner", o["line"], o["fanz"], o["sweep"], o["up"], o["fan"])
    if o["line2"]:
        fan("outer", o["line2"], o["fanz2"], o["sweep2"], o["up2"], o["fan"])

# 2c. spiked plates on the shins, corrugated plates on the thighs, chain link between them
on("Leg_Thigh")
legs = [p for p in suit if "Leg" in p[1][0]["name"]]
q, ps = pieces(ROBOT + "sentrybot/sentryarmleftwastelandarmor_09.nif")
plate = max((g for g in ps[1:5]), key=lambda g: -abs(len(g) - len(ps[3])))
c = middle(q, plate)
spikes = [g for g in ps if len(g) <= 12 and math.dist(middle(q, g), c) < 16]
n_ = (0, 0, 0)
for a, b, d in ([q["verts"][i] for i in t] for t in plate):          # both faces cancel, so add them all the same way round
    m_ = cross(sub(b, a), sub(d, a))
    n_ = add(n_, mul(m_, 1 if sum(x * y for x, y in zip(m_, n_)) >= 0 else -1))
if sum(x * y for x, y in zip(n_, sub(middle(q, [t for g in spikes for t in g]), c))) < 0:
    n_ = mul(n_, -1)
_, long = W["principal"]([q["verts"][i] for i in {i for t in plate for i in t}])
v, t = refit(q, plate + [t for g in spikes for t in g], c, (long, n_), ((.09, .05, 1), (.1, 1, 0)), (18.5, (front(legs, 18.5, 30) or 8) + 1.8, 31), .62)
if not o["shell"]:
    both(PLATE, v, t)
N, M = 33, 8
rows = [58 + 20.0 * j / (M - 1) for j in range(M)]
tops = [sorted(y for y in (front(legs, 12.5 + k, z) for k in range(10)) if y is not None)[-2] for z in rows]
slope = (tops[-1] - tops[0]) / 20.0
base = max(y - slope * (z - 58) for y, z in zip(tops, rows))
verts = [(x, base + slope * (z - 58) + .8 - .05 * (x - 17) ** 2 + .5 * math.cos(i * math.pi / 2), z)
         for z in rows for i in range(N) for x in [10.5 + 13.0 * i / (N - 1)]]
if not o["thigh"]:
    both(PLATE, verts, [q_ for j in range(M - 1) for i in range(N - 1) for a in [j * N + i] for q_ in ((a, a + 1, a + N + 1), (a, a + N + 1, a + N))])

# 2d. shoulders: the Hag's bands and blades on the left, the Gorgon's spiked plate on the right (part numbers less one)
on("Pauldron")


def shoulder(name, chosen, pivot, at, size, flip, back=0, out=0):
    """back: turned this many degrees toward the back round the shoulder, then moved `out` from the body."""
    q, ps = pieces(ROBOT + "assaultron/" + name)
    a = math.radians(o["tilt"])
    v, t = refit(q, [t for i in chosen for t in ps[i]], pivot, ((0, 0, 1), (1, 0, 0)), ((-math.sin(a), 0, math.cos(a)), (math.cos(a), 0, math.sin(a))), at, size)
    c, s = math.cos(math.radians(back)), math.sin(math.radians(back))
    v = [(-28 + (x + 28) * c - (y + 7) * s - out, -7 + (x + 28) * s + (y + 7) * c, z) for x, y, z in v]
    if flip:
        v, t = [(-x, y, z) for x, y, z in v], [(a, c, b) for a, b, c in t]
    put(BLADE, v, t, skin(q, [t for i in chosen for t in ps[i]]))


shoulder("assaultronwastelandarmleftarmor_09.nif", (1, 2, 8, 9, 10, 13, 14), (-33, -3.6, 107), (-33.5, -7, 131), o["hag"], False)
shoulder("assaultronwastelandarmleftarmor_10.nif", (1, 3, 6, 7, 8, 9, 11, 12, 13, 14), (-29, -1, 109), (-33.5, -7, 131), o["gorgon"], True, o["padturn"], o["padout"])      # its front rib went through the barrel

# 2e. the sentry's rear leg plates down the calves, stood upright
on("Leg_Calf")
q, ps = pieces(ROBOT + "sentrybot/sentryrearlegwastelandarmor_01.nif")
calf = [(c, (dict(s, verts=[(x, -y, z) for x, y, z in s["verts"]]), t)) for c, (s, t) in legs]
rear_y = max(y for y in (front(calf, 18 + dx, z) for dx in (-3, 0, 3) for z in (28, 34, 40, 46)) if y is not None)
v, t = refit(q, [t for g in ps for t in g], (0, -56, 43), ((0, 18, 24), (1, 0, 0)), ((0, .06, 1), (1, 0, 0)), (18.0, -rear_y + 1.0, 36), o["calf"])
(put if o["tires"] == 1 else both)(PLATE, v, t, skin(q, [t for g in ps for t in g]))       # the tires leave no room for the left one

# 2f. the sentry's Wasteland plates, fitted the way Aegis's factory ones are
S = runpy.run_path(os.path.join(HERE, "writesentry.py"))
G = S["sleeve_map"].__globals__
L["remember"](G["place"]["Nif"])
if o["tex"]:
    T["coat"](G["place"]["Nif"], BRUSH)
pl, meshes = G["place"], os.path.expanduser("~/Games/pax-build/extracted/meshes/")
sbones = pl["skeleton"](meshes + "actors/robot/characterassets/skeletonsentrybodypart.nif")
SENTRY = ROBOT + "sentrybot/"


def on_bone(sh, tris, word):
    """Whether a loose part rides mostly on a bone whose name holds `word`."""
    tally = {}
    for i in {i for t in tris for i in t}:
        for b, w in sh["weights"][i]:
            tally[sh["bones"][b]] = tally.get(sh["bones"][b], 0) + w
    return word.lower() in max(tally, key=tally.get).lower()


if o["shell"]:                                          # the lower legs: Aegis's fit tips these over, Berserker's (plate 05, swapped sides) does not
    K = runpy.run_path(os.path.join(HERE, "mockup_berserker.py"))
    for side, other, spin, roll, x in (("left", "right", 40.0, -4.5, -17.0), ("right", "left", -40.0, 4.5, 17.0)):
        if side == "left" and o["tires"]:
            continue                                        # 2g
        if side == "left" and o["fin"]:
            q, ps = pieces(SENTRY + "sentryleftlegwastelandarmor_03.nif")
            v, t = refit(q, [t for g in ps for t in g], (-43.5, 45.0, 24.0), ((.45, -.45, .77), (-.6, .6, .5)), ((.02, -.05, 1), (-.25, 1, 0)), (-18.5, 3.0, 32.0), o["fin"])
            put(BLADE, v, t, skin(q, [t for g in ps for t in g]))
            continue
        base = SENTRY + "sentry%slegwastelandarmor_05.nif" % other      # plates 08 and 10 are 05 with more welded on, in the same place
        wide = (.65, 1.0, .75)
        K["leg"](side, base, 1.0, spin, roll, 22.0, (x, 7.7, 38.0), 1.0, other, wide, "")
        move = K["M"]["moved"].last_move
        q0 = next(iter(Nif(base).shapes()))
        for sh in Nif(SENTRY + "sentry%slegwastelandarmor_%02d.nif" % (other, o["shell"])).shapes():
            lo, hi = ([f(p[k] for p in q0["verts"]) for k in range(3)] for f in (min, max))
            mid = [(l + h) / 2 for l, h in zip(lo, hi)]
            c_, s_ = math.cos(math.radians(o["shinturn"])), math.sin(math.radians(o["shinturn"]))      # then turned to the front: it pointed out past the foot
            turn_ = lambda p: (16 + (p[0] - 16) * c_ - (p[1] - 1) * s_, 1 + (p[0] - 16) * s_ + (p[1] - 1) * c_, p[2])
            knee = lambda p: turn_(tuple(c + o["shin"] * (x_ - c) for x_, c in zip(p, (14.0, 7.7, 60.6))))
            put(PLATE, [knee(move(tuple(mid[k] + wide_[k] * (p[k] - mid[k]) for k in range(3)))) for wide_ in [(wide[0], wide[2], wide[1])] for p in sh["verts"]], sh["tris"], skin(sh))
            print(side, "leg", [[round(c, 1) for c in q] for q in L["bounds"]([kit[-1]])])
def on_arm(p):
    """Aegis's fit leaves the Wasteland cuff beside the arm (the owner saw it in the game): its half tube drawn in round the forearm and 4 up from the hand."""
    left = p[0] < 0
    q = p if left else (-p[0], p[1], p[2])
    elbow, along, out_, front_ = (-23.8, -8.8, 106.5), (-.4236, .2898, -.8583), (-.8967, 0, .4425), (.1283, .9571, .2599)
    t_, u_, v_ = (sum(a * b for a, b in zip(sub(q, elbow), w)) for w in (along, out_, front_))
    t_, u_, v_ = t_ - 4, (u_ - 3.5) * .86 + 1.0, (v_ - 3.7) * .86
    q = add(elbow, add(mul(along, t_), add(mul(out_, u_), mul(front_, v_))))
    return q if left else (-q[0], q[1], q[2])


on("Arm_ForeArm1")
if o["cuff"]:
    G["SLEEVE_SHRINK"] = o["cuffsize"]
    G["ARMS"] = {k: (v[0].replace("t60", "t45"),) + v[1:] for k, v in G["ARMS"].items()}
    old = pl["posed"]
    pl["posed"] = lambda path, b: [max(old(path, b), key=lambda q: -min(v[2] for v in q["verts"]))]
    for word, piece in (("left", "larm"), ("right", "rarm")):
        fn, _, _, _ = G["sleeve_map"](meshes, bones, sbones, piece)
        tb = bones[G["ARMS"][piece][1] + "Arm_ForeArm1"]
        for sh in Nif(SENTRY + "sentryarm%swastelandarmor_%02d.nif" % (word, o["cuff"])).shapes():
            keep = [t for g in L["loose_parts"](sh) if on_bone(sh, g, "forearm") for t in g]
            put(BLADE, [on_arm(pl["to_model"](tb, fn(p))) for p in sh["verts"]], keep, skin(sh))
    pl["posed"] = old
on("Chest")
if o["front"]:
    L["belly"](o["bellysize"], o["chestw"], (0, 1.5, o["chestz"]))
    move = L["moved"].last_move
    print("torso front by height", [(z, round(front(torso, .01, z + .01) or 0, 1)) for z in range(84, 142, 4)])
    for n, chosen in ((o["front"], None), (10, range(19, 30)) if o["barbs"] else (0, None)):
        for sh in pl["posed"](SENTRY + "sentrywastelandfrontarmor_%02d.nif" % n, sbones) if n else ():
            v = [move(p) for p in sh["verts"]]          # plate 10's cage of ribs climbs over his face: keep what stays under the chin
            gs = sorted(L["loose_parts"](sh), key=len, reverse=True)      # plate 06's part 10 is a bar that would hold the tire collar off the chest
            put(BLADE, v, [t for k, g in enumerate(gs) if (chosen is None and not (o["collar"] and k == 10) or chosen and k in chosen and not (o["collar"] and sum(v[i][2] for t in g for i in t) / 3 / len(g) > 118)) and max(v[i][2] for t in g for i in t) < 22 + o["chestz"] for t in g], skin(sh))
            print("front %d" % n, [[round(c, 1) for c in q] for q in L["bounds"]([kit[-1]])])
on("Pelvis")
if o["belt"]:                                           # the waist band: one plate over each of the robot's three legs, of which only the front one suits hips
    q, ps = pieces(SENTRY + "sentrywaistwastelandarmor_03.nif")
    P = pl["posed"](SENTRY + "sentrywaistwastelandarmor_03.nif", sbones)[0]
    lo, hi = ([f(p[k] for p in P["verts"]) for k in range(3)] for f in (min, max))
    mid = [(l + h) / 2 for l, h in zip(lo, hi)]
    print("belt as posed", [[round(c) for c in q] for q in (lo, hi)])
    put(PLATE, [(o["belt"] * (x - mid[0]), 1.0 + o["belt"] * (y - mid[1]), 86 + o["belt"] * (z - mid[2])) for x, y, z in P["verts"]],
        [t for g in L["loose_parts"](P) if middle(P, g)[2] > mid[2] for t in g], skin(P))
    print("belt", [[round(c, 1) for c in q] for q in L["bounds"]([kit[-1]])])

# 2g. tires: Far Harbor's trapper armor, and the game's loose tire
def scrap(path, chosen, pivot, at, scale, yaw=0.0, pitch=0.0, flip=False):
    """Loose parts `chosen` (None: all) of a model, `pivot` landing on `at`; scale per axis, then pitched about X and turned about Z."""
    q, ps = pieces(path)
    tris = [t for i in (range(len(ps)) if chosen is None else chosen) for t in ps[i]]
    ids = sorted({i for t in tris for i in t})
    m = {v: n for n, v in enumerate(ids)}
    cy, sy, cp, sp = (f(math.radians(a)) for a in (yaw, pitch) for f in (math.cos, math.sin))
    verts = []
    for i in ids:
        x, y, z = (scale[k] * (q["verts"][i][k] - pivot[k]) for k in range(3))
        y, z = y * cp - z * sp, y * sp + z * cp
        x, y = x * cy - y * sy, x * sy + y * cy
        verts.append(((-1 if flip else 1) * (at[0] + x), at[1] + y, at[2] + z))
    put(BLADE, verts, [tuple(m[i] for i in (t[::-1] if flip else t)) for t in tris], skin(q, tris))


TRAP, TIRE = MAIN + "/work/kaiju/src/meshes/dlc03/armor/trappera/", MAIN + "/work/kaiju/src/meshes/setdressing/tires/tire01.nif"
LUGS, LUG_PIVOT = (2, 28, 30, 31, 32, 33), (.5, 17, -15)    # the torso's collar of tire lugs and the rebar through it; pivot at its front middle
on("Leg_Calf")


def lugs(x, z, scale, under, proud=1.8):
    """The collar of tire lugs laid over `under` with its middle at (x, z): its own bend is taken out and the surface's put in, so it lies on it all over.
    proud: how far the lugs' mean face stands off the surface's high points."""
    q, ps = pieces(TRAP + "moutift_torso.nif")
    px, _, pz = LUG_PIVOT
    # the rubber's own bend: its face as a + b x^2, by least squares over the points that face forward
    face = [(c - px, y) for c in [px + .5 * k for k in range(-26, 27)] for d in range(-7, 7) for y in [front([(BLADE, (q, ps[2]))], c + .013, pz + d + .013)] if y is not None]
    n, sx, sy, sxx, sxy = len(face), sum(c * c for c, _ in face), sum(y for _, y in face), sum(c ** 4 for c, _ in face), sum(c * c * y for c, y in face)
    bend = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    level = (sy - bend * sx) / n
    # the surface's high points, 3 around, then smoothed
    raw = {(i, k): front(under, x + i + .013, z + k + .013) for i in range(-28, 29) for k in range(-16, 17)}
    known = [y for y in raw.values() if y is not None]
    top = max(known)
    high = {c: max([y for i in range(-2, 3) for k in range(-3, 4) for y in [raw.get((c[0] + i, c[1] + k))] if y is not None and y > top - 14] or [None], key=lambda y: y or -99) for c in raw}
    last = {}
    for k in range(-16, 17):                               # past the surface's edge it goes on as at the edge
        row = [i for i in range(-28, 29) if high[i, k] is not None]
        for i in range(-28, 29):
            last[i, k] = high[min(row, key=lambda r: abs(r - i)), k] if row else None
    rows = [k for k in range(-16, 17) if last[0, k] is not None]
    full = {(i, k): last[i, min(rows, key=lambda r: abs(r - k))] for i in range(-28, 29) for k in range(-16, 17)}

    def ground(a, b):
        near = [full[i, k] for i in range(round(a) - 2, round(a) + 3) for k in range(round(b) - 2, round(b) + 3) if (i, k) in full]
        return sum(near) / len(near)
    tris = [t for k in LUGS for t in ps[k]]
    ids = sorted({i for t in tris for i in t})
    m = {v: k for k, v in enumerate(ids)}
    verts = []
    for i in ids:
        a, y, b = q["verts"][i]
        a, b, up = a - px, b - pz, y - level - bend * (a - px) ** 2
        a, b = a * scale[0], b * scale[2]
        verts.append((x + a, ground(a, b) + proud + scale[1] * up, z + b))
    put(BLADE, verts, [tuple(m[i] for i in t) for t in tris], skin(q, tris))
    rubber = [(BLADE, (kit[-1][1][0], [tuple(m[i] for i in t) for t in ps[2]]))]
    seen = [(front(rubber, x + i + .013, z + k + .013), raw[i, k]) for i, k in raw]
    seen = [c - u for c, u in seen if c is not None and u is not None]
    print("lugs at %.0f %.0f: the surface shows through at %d of %d spots; they stand %.1f off it on average" % (x, z, sum(d < 0 for d in seen), len(seen), sum(seen) / len(seen)))


if o["tires"] == 2:                                        # the heavy trapper leg from the knee down, widened to the T-45's shin; its own blade and bolts
    q, ps = pieces(TRAP + "moutift_leftleg.nif")
    low = [t for k in (0, 1, 5, 6, 7) + tuple(range(18, 30)) for t in ps[k] if k or max(q["verts"][i][2] for i in t) < -78]
    ids = sorted({i for t in low for i in t})
    m = {v: n for n, v in enumerate(ids)}
    deep = lambda y: -2.5 + 1.6 * (y + 3) if y < 4 else 8.7 + 1.1 * (y - 4)
    put(BLADE, [(-16.8 + 1.45 * (x + 12), deep(y), 9 + 1.08 * (z + 114)) for x, y, z in (q["verts"][i] for i in ids)], [tuple(m[i] for i in t) for t in low], skin(q, low))
if o["tires"] == 1:
    for z, size, dx, dy in ((14.5, 1.0, 0, 0), (25.3, 1.04, -.5, .5), (36.0, .97, .3, -.4)):
        scrap(TIRE, None, (0, 0, 0), (-17.0 + dx, -3.5 + dy, z), (.64 * size, .78 * size, .76))
    scrap(TRAP + "moutift_leftleg.nif", (1,), (-13.5, 8, -95), (-17.5, 17.0, 26.0), (1.15, 1.15, 1.1))
    scrap(TRAP + "moutift_torso.nif", LUGS, LUG_PIVOT, (-15.0, 18.5, 49.0), (.78, .8, .85))
on("Chest")
if o["collar"]:
    lugs(0, 126.0, (1.2, .7, .95), torso + [k_ for k_ in kit if "of" in k_[1][0] and "FrontArmor_06" in k_[1][0]["of"][1]])
on("Leg_Thigh")
if o["thigh"]:
    for x in (-15.5, 15.5):
        lugs(x, 68.0, (.72, .8, 1.1), legs)
on("Pelvis")
if o["hips"]:
    for flip in (False, True):
        scrap(TRAP + "moutift_torso.nif", (16,), (10, 2, -40), (19.5, -1.0, 84.0), (1.5, 1.6, 1.3), flip=flip)

def shell(plate, group, down, at, axis, normal, scale, under=None, flip=False):
    """A finned plate of the trapper's arm (loose part `plate`, with the parts `group` that go with it; `down` its length in the trapper's model): its length
    along `axis`, its hollow toward the suit and its bolts and blades toward `normal`. With `under`, slid along the normal until it rests on that surface.
    flip: mirrored to the other side."""
    q, ps = pieces(TRAP + "moutfit_leftarm.nif")
    base = middle(q, ps[plate])
    n_ = (-.7, 0, .7)                                       # away from the trapper's arm: measured, the plate's hollow faces the other way
    tris = [t for k in (plate,) + tuple(group) for t in ps[k]]
    v, t = refit(q, tris, base, (down, n_), (axis, normal), at, scale)
    a_, b_ = norm(axis), None
    n_ = norm(sub(normal, mul(a_, sum(x * y for x, y in zip(a_, normal)))))
    b_ = cross(a_, n_)
    look = lambda p, way: tuple(sum(x * y for x, y in zip(sub(p, at), w)) for w in (b_, mul(n_, way), a_))
    ids = {i: k for k, i in enumerate(sorted({i for t_ in tris for i in t_}))}
    mine = [(BLADE, ({"verts": [look(p, -1) for p in v]}, [tuple(ids[i] for i in t_) for t_ in ps[plate]]))]
    theirs = [] if under is None else [(c, ({"verts": [look(p, 1) for p in q_["verts"]]}, tr)) for c, (q_, tr) in under]
    gap = []
    for i in range(-3, 4):
        for k in range(-10, 11):
            low_, top_ = (None, None) if under is None else (front(mine, i * scale + .013, k * scale * .8 + .013), front(theirs, i * scale + .013, k * scale * .8 + .013))
            if low_ is not None and top_ is not None:
                gap.append(top_ + low_)                     # low_ is minus the plate's underside
    slide = sorted(gap)[int(len(gap) * .85)] if gap else 0                # let the sharpest bits of the surface bite in
    v = [add(p, mul(n_, slide)) for p in v]
    if flip:
        v, t = [(-x, y, z) for x, y, z in v], [(a, c, b) for a, b, c in t]
    put(BLADE, v, t, skin(q, tris))
    return v


UPPER = (0, (2, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18, 19, 20), (-12, 3, -21))
near = lambda v, others: min(math.dist(p, w) for p in v[::3] for w in others)
on("Arm_UpperArm")
if o["elbow"]:                                             # down the back of the upper arm, along its bone (owner: on the outside it met the shoulder)
    arm_ = [(c, (q, [t for t in tr if q["bones"][max(q["weights"][t[0]], key=lambda w: w[1])[0]].startswith("LArm")])) for c, (q, tr) in suit if "LArm" in q["name"]]
    for flip in (False, True):
        v = shell(*UPPER, (-24.9, -12.0, 107.7), (-9.7, -1.5, -16.9), (-.3, -1, 0), o["elbow"], arm_, flip)
        side = -1 if not flip else 1
        plates = [p for _, (q, tr) in kit if q["on"] == "Pauldron" for p in q["verts"] if p[0] * side > 0]
        fins = [p for _, (q, tr) in kit if q["on"] == "Tank_Armor" for p in q["verts"] if p[0] * side > 0]
        print("arm shell z %.0f..%.0f, y %.0f..%.0f; nearest shoulder plate %.1f, nearest back fin %.1f" % (min(p[2] for p in v), max(p[2] for p in v),
              min(p[1] for p in v), max(p[1] for p in v), near(v, plates), near(v, fins)))
on("Tank_Armor")
if o["crest"]:                                             # more spikes on the back (owner): the same blades on both canisters, a smaller one between them
    for flip in (False, True):
        shell(*UPPER, (-8.3, -23.0, 141.0), (0, -1, -.45), (-.25, -.4, 1), o["crest"], torso, flip)
    shell(*UPPER, (0, -28.0, 130.5), (0, .15, -1), (0, -1, -.15), o["crest"] * .85, torso)
on("Pelvis_Armor")                                        # the lower back swings out with this when the suit opens; the bedroll rode the hips and stayed behind
if o["tail"]:                                              # a stub of a tail (owner: a tail piece of trapper armor instead of the bedroll): lapped plates, spikes out
    for at_, axis_, size_ in (((0, -24.5, 87.0), (0, -.25, -1), 1.05), ((0, -29.5, 74.5), (0, -.5, -.87), .88), ((0, -37.0, 65.0), (0, -.8, -.6), .7)):
        v = shell(*UPPER, at_, axis_, (0, axis_[2], -axis_[1]), size_ * o["tail"])
        print("tail z %.0f..%.0f, y %.0f..%.0f, x %.0f..%.0f" % tuple(f(p[k] for p in v) for k in (2, 1, 0) for f in (min, max)))
if o["roll"]:
    scrap(TRAP + "moutift_torso.nif", (1,), (.5, -10, -12), (0, -17.5, 86.0), (1.0, 1.0, .9))

# 3. a pipe gun on each shoulder, in a rebar cradle, fed from a drum between the spine rows
on("Pauldron")
g, at = o["gun"], (o["gunx"], -15.0, o["gunz"])
lost = (23 - 5.2) * (1 - o["short"])                       # the wooden middle, squeezed: the owner found the guns long
squat = lambda p: (p[0], p[1] if p[1] < 5.2 else p[1] - lost if p[1] > 23 else 5.2 + (p[1] - 5.2) * o["short"], p[2])
part(GUN + "recievers/piperifle.nif", at, g, squat, lambda n: not any(w in n for w in ("BoxMag", "Casing", "Trigger", "Bullet")))
part(GUN + "barrels/piperiflefinnedbarrel.nif", add(at, (0, (26.38 - lost) * g, 1.02 * g)), g, lambda p: p)
for y in (-11.5, .5):                                    # two hoops a side, welded to the shoulder; the gun slides through them
    ring = [(at[0] + 5.0 * math.cos(k * math.pi / 8), y, at[2] + 5.0 * math.sin(k * math.pi / 8)) for k in range(17)]
    both(REBAR, *tube(ring, [.9] * 17))
# the drum on the outside of each gun, between the hoops, its round faces to the front and back as in the pipe rifle; no belts (they ran through the back fins)
part(GUN + "magazines/piperifledrummag.nif", (at[0] + 5.0, at[1] + 9.5, at[2] + .3), 1.0, lambda p: (.75 * (p[0] - 1.75), .8 * (p[1] - 1.3), .75 * (p[2] + 4.15)),
     lambda n: "DrumMag" in n, DRUM)

on("Pauldron")
top = [(c, (dict(s, verts=[(x, z, y) for x, y, z in s["verts"]]), t)) for c, (s, t) in suit if "Arm" in s["name"]]
for way in (1, -1):                                   # chain link: crossing wires laid over the shoulder plate
    for k in range(-14, 15):
        run = []
        for i in range(25):
            x, y = 22 + 16 * i / 24, -7 + way * (k * 2.6 + (i - 12) * .67)
            h = front(top, x, y + .01) if -17 < y < 3 else None
            if h is None or h < 118:
                if len(run) > 1: both(FRAME, *tube(run, [.22] * len(run), 4))
                run = []
            else:
                run.append((x, y, h + .7))
        if len(run) > 1: both(FRAME, *tube(run, [.22] * len(run), 4))

# 4. the core, left in plain sight between the rows
on("")                                                  # the frame has a real one
put(CORE, *tube([(0, -24, 111.7), (0, -32.5, 111.7)], [2.4, 2.4], 14))

on("Chest")
# 5. rough hide: a corrugated belly plate and rebar studs up the chest
N, M = 45, 9
verts = []
for j in range(M):
    z = 91 + 16.0 * j / (M - 1)
    for i in range(N):
        x = -11.5 + 23.0 * i / (N - 1)
        verts.append((x, 15.9 - .045 * x * x + .55 * math.cos(i * math.pi / 2), z))
if not o["front"]:
    put(PLATE, verts, [q for j in range(M - 1) for i in range(N - 1) for a in [j * N + i] for q in ((a, a + 1, a + N + 1), (a, a + N + 1, a + N))])
for z, xs in ((94, (3, 8)), (99, (0, 5.5, 10)), (104, (3, 8)), (112, (4, 8)), (118, (2.5, 7)), (124, (4.5, 8))):
    for x in xs if not o["front"] else ():
        y = 15.9 - .045 * x * x if z < 107 else front(torso, x + .01, z + .01) or 14
        both(REBAR, *tube([(x, y - .5, z), (x * 1.04, y + 2.8, z + .6)], [.9, .15], 6))

# 5b. lit eyes: a lens in each socket, a brighter middle and a reptile's upright slit in front of it; the socket's floor measured off the helmet, the rim stands proud of it
on("HEAD")
if o["eyes"]:
    floor_ = lambda x, z: 5.0 - .35 * (x - 2) - .0625 * (x - 2) * (x - 4) - .5 * (z - 145.2)
    for colour_, off, line_ in ((EYE, .3, ((1.7, 145.0, 145.7), (2.4, 144.8, 146.1), (3.4, 144.55, 146.4), (4.4, 144.5, 146.6), (5.4, 144.75, 146.8), (6.1, 145.2, 146.6))),
                                (EYE_HOT, .42, ((2.3, 145.25, 145.5), (3.2, 145.1, 145.85), (4.3, 145.15, 146.1), (5.2, 145.4, 146.25), (5.8, 145.75, 146.15)))):
        both(colour_, [(x, floor_(x, a + (b - a) * k / 3) + off, a + (b - a) * k / 3) for x, a, b in line_ for k in range(4)],
             [t for i in range(len(line_) - 1) for k in range(3) for n in [4 * i + k] for t in ((n, n + 1, n + 5), (n, n + 5, n + 4))])
    steps = [k / 8 for k in range(-8, 9)]                  # a little past the lens's edges at top and bottom, .7 wide in the middle
    slit = [(3.95 + side * .35 * (1 - t * t), 145.53 + 1.05 * t) for t in steps for side in (-1, 1)]
    both(EYE_SLIT, [(x, floor_(x, z) + .54, z) for x, z in slit], [t for k in range(len(steps) - 1) for n in [2 * k] for t in ((n, n + 1, n + 3), (n, n + 3, n + 2))])

# 6. venom claws: three bent rebar talons past each fist, fed by a jar on the forearm
on("Arm_ForeArm1")
if o["claws"]:
    for dx, dy in ((2.6, 4.6), (4.2, 0.6), (2.6, -3.4)):
        a, b = (36.0 + dx, -4.5 + dy, 96), (35.0 + dx * .5, 1.5 + dy, 69)
        both(REBAR, *tube(curve(a, (42.0 + dx, -1 + dy, 82), b), [1.1, 1.1, 1.05, 1.0, .9, .8, .6, .4, .08]))
        both(VENOM, *tube(curve((38.4 + dx * .75, 0.6 + dy, 77), (37.6 + dx * .6, 1.2 + dy, 73), b, 3), [.98, .8, .5, .1]))
    both(VENOM, *tube([(40.2, -9.5, 98), (37.4, -9.5, 107)], [2.3, 2.3], 12))
    both(FRAME, *tube([(40.6, -9.5, 96.6), (40.2, -9.5, 98)], [2.6, 2.6], 12))
    both(FRAME, *tube([(37.4, -9.5, 107), (37.0, -9.5, 108.4)], [2.6, 2.6], 12))

for label, c in (("horns", HORN), ("spines", SPINE), ("guns", GUNC), ("drums", DRUM)):
    if not any(p[0] == c for p in kit):
        continue
    b = L["bounds"]([p for p in kit if p[0] == c])
    print(label, "  ".join("%s %.1f..%.1f" % ("XYZ"[a], b[0][a] if len(b) == 2 else b[a][0], b[1][a] if len(b) == 2 else b[a][1]) for a in range(3)))
if not o["dry"]:
    parts = suit + kit
    if o["low"]:
        parts = [(c, (s, [t for t in tr if max(s["verts"][i][2] for i in t) < 80])) for c, (s, tr) in parts]
        parts = [p for p in parts if p[1][1]]
    if o["close"]:
        parts = [(c, (s, [t for t in tr if min(s["verts"][i][2] for i in t) > 95])) for c, (s, tr) in parts]
        parts = [p for p in parts if p[1][1]]
    if o["tex"]:                                            # beside real textures the parts made up here wear dull steel and rust
        F = T
        for c, rgb in ((REBAR, (104, 66, 46)), (PLATE, (104, 68, 48) if o["paint"] else (118, 104, 92)), (DRUM, (92, 78, 52)), (FRAME, (62, 60, 60)), (VENOM, (104, 170, 60)), (SPINE, (110, 80, 62))):
            COLS[c - 1] = (0, rgb)
    views = F["render"].__globals__["VIEWS"]
    views[2] = ("back left, above", (1, 1, -.45), (0, 0, 1))
    views[5] = ("front right, above", (-1, -1, -.3), (0, 0, 1))
    os.makedirs(MAIN + "/work/renders/kaiju", exist_ok=True)
    path = MAIN + "/work/renders/kaiju/%s.png" % name
    F["render"](parts, int(o["size"]), path, COLS)
    print(path)
