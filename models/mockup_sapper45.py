#!/usr/bin/env python3
"""Mock up Sapper's rebuild on a T-45, a bomb disposal suit (docs/second-look.md, "Sapper"). Real textures; no game model is written. Standard library.

  python3 -I mockup_sapper45.py NAME [pad=bag|cot|none] [tint=khaki|none|olive|soot] [body=.9] [sight=1] [thick=1.0] [collar=1.9] [neck=1] [upper=1] [size=620] [close=1] [dry=1] [belt=1]

pad: what covers the limbs. bag: the quilted sleeping bag, cot: the army cot's mattress, both wrapped round the limb over the armor and strapped
(heavy combat armor's limb plates, made larger, were tried and do not sit on a T-45). tint: the cloth's color. body: the row of the game's
power armor palette the T-45 wears (.9 is its Military paint, 0 bare steel). sight=1: the bomb sight over the left eye (the T-45's lamp is on the right). neck=1: a rolled pad under the chin, upper=1: pads on the upper arms. belt=1: the charge and wire spool on the belt, off since they cut into the legs, groin and pads in play (owner, 2026-12-31). thick: how thick the soft pads are. close=1: from the hips up.
The parts come from work/sapper/src (baunpack), the placing (`put`, `strap`) from writesappersuit.py. Every part names its bone (`on`), for writesapper45.py, which runs this with dry=1 (no picture). Straps are flat brown here. Pictures go to
work/renders/sapper. Coordinates: X to the wearer's right, Y forward, Z up.
"""
import math, os, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.dirname(HERE).split("/work/wt-")[0]
SRC = MAIN + "/work/sapper/src/meshes"
W = runpy.run_path(os.path.join(HERE, "writesappersuit.py"))
T = runpy.run_path(os.path.join(HERE, "texfast.py"))
put, strap, limb, parts_of, place, unit, cross, dot = (W[k] for k in ("put", "strap", "limb", "parts_of", "place", "unit", "cross", "dot"))
o = dict(pad="bag", tint="khaki", body=.9, sight=1, neck=1, upper=1, thick=1.0, collar=1.9, size=620, close=0, dry=0, belt=0)
name = sys.argv[1]
for a in sys.argv[2:]:
    k, v = a.split("=")
    if k not in o:
        raise SystemExit("no knob called " + k)
    o[k] = v if k in ("pad", "tint") else float(v)
BRUSH = T["paint"]([MAIN + "/work/sapper/src", os.path.expanduser("~/Games/pax-build/extracted"), MAIN + "/work/kaiju/src"])
plain_read, pixels = BRUSH.read, T["P"]["pixels"]


def painted(key, nif, textures):
    """The T-45's own materials in another row of the palette."""
    if o["body"] and "powerarmor/t45" in key and "decal" not in key:
        img = pixels(BRUSH.files["textures/actors/powerarmor/%s_d.dds" % os.path.basename(key)[:-5]])
        at = min(127, int(o["body"] * 128)) * 384
        row = pixels(BRUSH.files["textures/actors/powerarmor/pa_palette_d.dds"], 128, 128)[at:at + 384]
        return b"".join(row[(c >> 1) * 3:(c >> 1) * 3 + 3] for c in img[::3])
    return plain_read(key, nif, textures)


BRUSH.read = painted
for reader in (W["Nif"], place["Nif"]):
    T["coat"](reader, BRUSH)
PA = os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/powerarmor/characterassets/")
bones = place["skeleton"](PA + "skeleton.nif")
PIECES = ("body", "helmet", "larm", "rarm", "lleg", "rleg")
armor = {p: place["posed"](PA + "mods/pa_t45_%s.nif" % p, bones) for p in PIECES}
frame = place["posed"](PA + "frame.nif", bones)
kit = []
STRAP, BROWN = 3, (74, 54, 38)
plus = lambda a, b, k=1.0: tuple(x + k * y for x, y in zip(a, b))


TINT = {"none": (1, 1, 1), "khaki": (1.0, .98, .86), "olive": (.52, .60, .52), "soot": (.50, .50, .52)}[o["tint"]]
DYED = {}


def dyed(paint):
    if id(paint) not in DYED:
        fade = .5 if o["tint"] == "khaki" else 0            # the sleeping bag is an orange tan: half its color out
        gray = [sum(paint[n:n + 3]) / 3 for n in range(0, len(paint), 3)]
        DYED[id(paint)] = bytes(min(255, int((c + fade * (gray[n // 3] - c)) * TINT[n % 3])) for n, c in enumerate(paint))
    return DYED[id(paint)]


def joint(bone):
    p = (0, 0, 0)
    for t in bones[bone]:
        p = place["apply"](t, p)
    return p


def finer(points, uvs, tris, longest):
    """Split every edge longer than `longest`, so a flat thing can bend."""
    points, uvs, tris = list(points), list(uvs), list(tris)
    while True:
        cut, out = {}, []
        for t in tris:
            edges = [(math.dist(points[t[i]], points[t[(i + 1) % 3]]), i) for i in range(3)]
            far, i = max(edges)
            if far <= longest:
                out.append(t)
                continue
            a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
            key = (min(a, b), max(a, b))
            if key not in cut:
                cut[key] = len(points)
                points.append(tuple((x + y) / 2 for x, y in zip(points[a], points[b])))
                uvs.append(tuple((x + y) / 2 for x, y in zip(uvs[a], uvs[b])))
            m = cut[key]
            out += [(a, m, c), (m, b, c)]
        if not cut:
            return points, uvs, tris
        tris = out


class Ground:
    """How far a limb's armor reaches from its axis, by height along it and angle round it; hollows bridged."""
    def __init__(self, shapes, root, axis, out):
        self.root, self.axis = root, axis
        self.out = unit(plus(out, axis, -dot(out, axis)))
        self.side = cross(axis, self.out)
        far = {}
        for s in shapes:
            q = [self.polar(v) for v in s["verts"]]
            pts = s["verts"]
            for t in s["tris"]:
                for i, j, k in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.34, .33, .33), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)):
                    h, a, r = self.polar(tuple(i * x + j * y + k * z for x, y, z in zip(*(pts[n] for n in t))))
                    c = (round(h / 2.5), round(a / 12))
                    far[c] = max(far.get(c, 0), r)
        self.far = far

    def polar(self, v):
        d = plus(v, self.root, -1)
        x, y = dot(d, self.side), dot(d, self.out)
        return dot(d, self.axis), math.degrees(math.atan2(x, y)), math.hypot(x, y)

    def at(self, h, a):
        def cell(i, j):
            near = [self.far[i + p, j + q] for p in (-1, 0, 1) for q in (-1, 0, 1) if (i + p, j + q) in self.far]
            return max(near) if near else None
        i, j = round(h / 2.5), round(a / 12)
        found = [(r, 1 / (1 + math.hypot(h / 2.5 - i - p, a / 12 - j - q) ** 2)) for p in range(-2, 3) for q in range(-2, 3) for r in [cell(i + p, j + q)] if r]
        return sum(r * w for r, w in found) / sum(w for _, w in found) if found else 6.0


SOFT = {"bag": "furniture/sleepingbag01.nif", "cot": "furniture/militarycot/militarycot01mattress.nif"}


def pad(on, shapes, root, axis, out, low, high, wide, thick, straps=(), most=99):
    """A soft pad over the armor from height `low` to `high` on the limb, `wide` degrees round it, facing `out`. straps: heights of the bands over it. on: the bone it rides."""
    ground = Ground([dict(s, tris=[t for t in s["tris"]]) for s in shapes], root, axis, out)
    s, tris = max(parts_of(SRC, SOFT[o["pad"]] if o["pad"] in SOFT else SOFT["bag"], None), key=lambda p: len(p[1]))
    used = sorted({i for t in tris for i in t})
    m = {v: n for n, v in enumerate(used)}
    pts = [s["verts"][i] for i in used]
    lo, hi = ([f(p[k] for p in pts) for k in range(3)] for f in (min, max))
    pts = [tuple((p[k] - lo[k]) / (hi[k] - lo[k]) for k in range(3)) for p in pts]          # 0 to 1 each way
    real = [(x * 70, y * 135, z * 14) for x, y, z in pts]
    real, uv, tris = finer(real, [s["uv"][i] for i in used], [tuple(m[i] for i in t) for t in tris], 12)
    verts, tops = [], {}
    for x, y, z in real:
        a, h = wide * (x / 70 - .5), low + (high - low) * y / 135
        edge = min(1, 7 * min(x / 70, 1 - x / 70, y / 135 * 1.3, 1.3 - y / 135 * 1.3))      # thin at the hem
        squeeze = 1 - .45 * sum(math.exp(-((h - b) / 1.3) ** 2) for b in straps)
        r = min(ground.at(h, a), most) + .2 + thick * z / 14 * (.45 + .55 * edge) * squeeze
        t = math.radians(a)
        verts.append(plus(plus(plus(root, axis, h), ground.side, r * math.sin(t)), ground.out, r * math.cos(t)))
    kit.append((4, (dict(verts=verts, tris=tris, uv=uv, paint=dyed(s["paint"]), name="pad", on=on), tris)))
    for b in straps:
        band, faces, cloth = [], [], []
        steps = [wide * 1.08 * (n / 24 - .5) for n in range(25)]
        for a in steps:
            inside = abs(a) < wide / 2 * .97
            r = min(ground.at(b, a), most) + (.65 + thick * .55 if inside else .4)
            t = math.radians(a)
            for h, drop, across in ((b - 1.1, .6, 0), (b - 1.1, 0, .2), (b + 1.1, 0, .8), (b + 1.1, .6, 1)):      # a lip at each edge gives it a thickness
                band.append(plus(plus(plus(root, axis, h), ground.side, (r - drop) * math.sin(t)), ground.out, (r - drop) * math.cos(t)))
                cloth.append((t * r / 4, across))
        for n in range(24):
            for k in range(3):
                i = 4 * n + k
                faces += [(i, i + 4, i + 1), (i + 1, i + 4, i + 5)]
        kit.append((STRAP, (dict(verts=band, tris=faces, uv=cloth, name="strap", on=on), faces)))


def ride(on, *args, **more):
    """`put`, with the bone the parts hang on and their points' numbers in the game's own shape."""
    return [(c, (dict(q, on=on, ids=range(len(q["verts"]))), tris)) for c, (q, tris) in put(*args, **more)]


# the limbs
for side, s in ((-1, "L"), (1, "R")):
    leg, arm = armor[s.lower() + "leg"], armor[s.lower() + "arm"]
    hip, knee, foot = (joint(s + "Leg_" + b) for b in ("Thigh", "Calf", "Foot"))
    shoulder, elbow, hand = (joint(s + "Arm_" + b) for b in ("UpperArm", "ForeArm1", "Hand"))
    if side < 0:
        print("joints", [tuple(round(c, 1) for c in p) for p in (hip, knee, foot, shoulder, elbow, hand)])
    down, shin, fore = (unit(plus(a, b, -1)) for a, b in ((hip, knee), (knee, foot), (elbow, hand)))
    long = [math.dist(a, b) for a, b in ((hip, knee), (knee, foot), (elbow, hand))]
    weigh = lambda shapes, word: [dict(q, tris=[t for t in q["tris"] if word in q["bones"][max(q["weights"][t[0]], key=lambda w: w[1])[0]]]) for q in shapes]
    if o["pad"] in SOFT:
        pad(s + "Leg_Thigh", weigh(leg, "Thigh"), knee, down, (side * .55, .85, 0), .20 * long[0], .70 * long[0], 165, 4.0 * o["thick"], (.32 * long[0], .58 * long[0]))
        pad(s + "Leg_Calf", weigh(leg, "Calf"), foot, shin, (side * .45, .9, 0), .22 * long[1], .84 * long[1], 190, 3.8 * o["thick"], (.36 * long[1], .70 * long[1]))
        pad(s + "Arm_ForeArm1", weigh(arm, "ForeArm"), hand, fore, (side * .95, .1, .3), .20 * long[2], .82 * long[2], 200, 3.4 * o["thick"], (.36 * long[2], .66 * long[2]))
        if o["upper"]:
            up = unit(plus(shoulder, elbow, -1))
            pad(s + "Arm_UpperArm", weigh(arm, "UpperArm"), elbow, up, (side * .9, .45, 0), 1.5, 12, 170, 2.8 * o["thick"], (6.5,))

# the torso: an apron over the belly and chest, the collar, the belt
if o["pad"] != "none":
    pad("Chest", armor["body"], (0, 0, 80), (0, 0, 1), (0, 1, 0), 17, 45, 105, 3.6 * o["thick"], (22, 39), most=21)
    if o["neck"]:
        pad("Chest", armor["body"], (0, -4, 118), (0, 0, 1), (0, 1, 0), 8, 16, 170, 4.0 * o["thick"], most=13)
if o["collar"]:
    kit += ride("Chest", parts_of(SRC, "armor/combatarmor/m_torso_heavy.nif", (3,)), (0, -24.5 * o["collar"] / 1.55 + 3, 130), (0, 0, 1), (0, 1, 0), o["collar"], along="collar")
charge = parts_of(SRC, "props/quest/explosive01.nif", None)
spool = parts_of(SRC, "props/powercablespool.nif", None)
if o["sight"]:
    kit += ride("HEAD", parts_of(SRC, "weapons/railwayrifle/reflexsight.nif", None), (-4.2, 1.0, 147.6), (0, 0, 1), (0, 1, 0), 1.5, along="collar")
hips = armor["body"]
W["AXES"]["flat"] = lambda v: (v[0], v[1], v[2])
W["AXES"]["stand"] = lambda v: (-v[0], v[2], v[1])
if o["belt"]:
    kit += ride("Pelvis", charge, (-6.5, 14, 89), (0, 0, 1), (-.1, 1, 0), .62, hips, sink=.4, along="flat", rest=.5)
if o["belt"]:
    kit += ride("Pelvis", spool, (6.5, 14, 89), (1, 0, 0), (.1, 1, 0), .62, hips, sink=.4, along="stand", rest=.5)

if not o["dry"]:
    parts = [(1, (q, q["tris"])) for p in PIECES for q in armor[p]] + [(2, (q, q["tris"])) for q in frame] + kit
    if o["close"]:
        parts = [(c, (s, [t for t in tr if min(s["verts"][i][2] for i in t) > 84])) for c, (s, tr) in parts]
        parts = [p for p in parts if p[1][1]]
    print("added triangles", sum(len(tr) for _, (_, tr) in kit))
    views = T["F"]["render"].__globals__["VIEWS"]
    views[2] = ("back left, above", (1, 1, -.35), (0, 0, 1))
    views[5] = ("front right, above", (-1, -1, -.3), (0, 0, 1))
    path = MAIN + "/work/renders/sapper/%s.png" % name
    T["render"](parts, int(o["size"]), path, [(0, (120, 118, 110)), (0, (62, 60, 60)), (0, BROWN), (0, (150, 130, 95))])
    print(path)
