#!/usr/bin/env python3
"""Mock up the buddy suit (docs/buddy/notes.md) with the game's own textures; no game model is written. Standard library plus ffmpeg.

  python3 -I mockup_buddy.py NAME [knob=value ...]      # knobs: the dict `o` below

Raider frame under a construction Protectron's shell, a tractor's rear fenders for shoulders, Automatron's eyebot helmet, tires round both shins
(first tried on Kaiju's left leg), Protectron leg guards in yellow on knees and toes, a Fusion Flea's small tires round the forearms, the tractor's headlamps on shoulders and chest
and two with orange lenses on the backs of the fenders (they took the place of a lantern: lantern=.75 tail=0 brings that back).
Maintained, not rusty (owner, 2026-12-27): the raider's rust is turned to bare steel, the tractor's red to the shell's work yellow.
Sources are unpacked in the main checkout: work/buddy/src and work/kaiju/src (tires). Pictures go to work/renders/buddy: keep them out of every repo.
models/writebuddy.py makes the game models from this file (dry=1: nothing is drawn): every part says which bone it rides on ("on") and how it is painted ("how").
Coordinates: X to the wearer's right, Y forward, Z up.
"""
import math, os, runpy, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.dirname(HERE).split("/work/wt-")[0]
L = runpy.run_path(HERE + "/juggernaut_scratch/lib.py")
T = runpy.run_path(HERE + "/texfast.py")
SRC, KAIJU = MAIN + "/work/buddy/src", MAIN + "/work/kaiju/src"
PA, place, loose = L["PA"], L["place"], L["loose_parts"]
BRUSH = T["paint"]([SRC, KAIJU, os.path.expanduser("~/Games/pax-build/extracted")])
Nif = L["Nif"]
for reader in (Nif, place["Nif"]):
    T["coat"](reader, BRUSH)
o = dict(dry=0, res=0, thigh=1, work=0, headl=.95, headx=0, headz=119, hatch=-9, tuck=.83, cuffup=5, cuffout=3, size=520, close=0, shell=1.12, shelly=-5, shellz=12.5, lean=0, posts=0, head=0, helm=1.3, helmy=1, helmz=147, whip=.4,
         fender=.38, fx=31, fy=-6, fz=129, ftilt=14, fswap=1, tire=.64, tires=3, gaunt=0, wheel=.62, wheels=2, wt=9, wstep=9.5, wu=2, wv=2, knee=.97, kneez=60, toe=.92, toey=9, toez=9, mirror=1, claw=3, vice=.75, vt=15, vu=8, vv=.5, lantern=0, lamp=1.25, lampx=27.5, lampz=131, low=.95, lowx=15, lowz=101, tail=.8, tailx=29, tailz=132.5, lx=0, lz=108, cap=0, capz=61, chest=0)
name = sys.argv[1]
if "head=1" not in sys.argv:
    o["shellz"], o["chest"] = 19, 1                                        # the eyebot has no dome to line up: the shell rides higher and closes up to the chin
o.update({k: float(v) for k, v in (a.split("=") for a in sys.argv[2:])})
kit, made = [], {}
if o["res"]:                                                # the game's textures are painted finer than the picture's
    BRUSH.read.__func__.__globals__["pixels"] = lambda path, size=int(o["res"]), height=None, plain=BRUSH.read.__func__.__globals__["pixels"]: plain(path, size, height)


def tint(tex, how):
    """A texture repainted pixel by pixel; `how` takes and gives (r, g, b)."""
    if not isinstance(tex, (bytes, bytearray)):
        return tex
    key = (id(tex), how)
    if key not in made:
        seen, out = {}, bytearray(len(tex))
        for i in range(0, len(tex), 3):
            p = bytes(tex[i:i + 3])
            if p not in seen:
                seen[p] = bytes(max(0, min(255, int(c))) for c in how(*p))
            out[i:i + 3] = seen[p]
        made[key] = (bytes(out), tex)                       # tex is kept so its id stays its own
    return made[key][0]


def steel(r, g, b):
    """Rust and dirt to clean bare metal; a little of the light and dark is kept."""
    l = 62 + .75 * (.3 * r + .59 * g + .11 * b)
    return l, l * .99, l * .95


def leather(r, g, b):
    l = .55 + (.3 * r + .59 * g + .11 * b) / 200
    return 112 * l, 74 * l, 44 * l


def yellow(r, g, b):
    """The tractor's red paint to work yellow; what is not red stays, a little cleaner."""
    if r > 1.35 * g and r > 45:
        l = .62 + r / 330
        return 214 * l, 164 * l, 74 * l
    return steel(r, g, b)


def clean(r, g, b):
    """Most of the rust runs on the yellow shell painted over."""
    l = .3 * r + .59 * g + .11 * b
    if r > 1.3 * b and l < 150:
        k = .7 + l / 500
        return 214 * k, 164 * k, 74 * k
    return r * .95, g * .92, b * .86


def work(r, g, b):
    """Any paint to the shell's yellow, light and dark kept."""
    l = .6 + (.3 * r + .59 * g + .11 * b) / 330
    return 214 * l, 164 * l, 74 * l


def enamel():
    """Plain worn yellow for the dome's hood: its texture places fit none of the Protectron's sheets (tried in game: it showed the robot's insides)."""
    n, noise = int(o["res"]) or 512, runpy.run_path(HERE + "/kaijupaint.py")["noise"]
    noise.__globals__["N"] = n
    big, fine = noise(45, ((6, 1), (13, .6), (29, .35))), noise(7, ((37, 1), (83, .8), (190, .6)))
    low, high, a, b = min(big), max(big), min(fine), max(fine)
    out = bytearray()
    for p, q in zip(big, fine):
        p, q = (p - low) / (high - low), (q - a) / (b - a)
        l = .84 + .16 * p + .06 * q
        out += bytes((112, 108, 100)) if p < .3 and q > .74 else bytes((int(232 * l), int(182 * l), int(84 * l)))
    return bytes(out)


def put(q, tris, move, how=None, flat=None, on="Chest"):
    s = dict(q, verts=[move(p) for p in q["verts"]], ids=range(len(q["verts"])), on=on, how=how.__name__ if how else "", lit=flat)
    if "paint" in s and how:
        s["paint"] = tint(s["paint"], how)
    if flat:
        s.pop("paint", None)
    if tris:
        kit.append((flat or 1, (s, tris)))


def box(q, tris):
    vs = [q["verts"][i] for t in tris for i in t]
    return [(min(v[a] for v in vs), max(v[a] for v in vs)) for a in range(3)]


def limb(side, name):
    return "LR"[side > 0] + name


def bone(q, tris):
    tally = {}
    for i in {i for t in tris for i in t}:
        for b, w in q["weights"][i]:
            tally[q["bones"][b]] = tally.get(q["bones"][b], 0) + w
    return max(tally, key=tally.get)


# the suit under it: the raider's, without his shoulder fans, neck cage and calf plates
bones = place["skeleton"](PA + "skeleton.nif")
same = lambda p: p
plates = (leather, work, steel)[int(o["thigh"])]              # the raider's plates behind the thighs and on the upper arms
for n in ("body", "larm", "rarm", "lleg", "rleg"):
    if n == "rleg" and o["mirror"]:                       # his two legs differ: the left one is used on both sides
        continue
    for q in place["posed"](PA + "mods/pa_raider_%s.nif" % n, bones):
        for g in loose(q):
            b = bone(q, g)
            top = box(q, g)[2][1]
            if "Pauldron" in b or "Calf_Armor" in b or "ForeArm_Armor" in b or (b == "Chest" and (len(g) < 400 or not o["chest"])) or (b == "Tank_Armor" and top > 146) or ("Toe" in b and len(g) < 100) or (b == "Pelvis" and box(q, g)[1][1] > 20):
                continue
            if b == "Chest":                                # behind the shell's collar, cut level under the chin
                put(q, [t for t in g if max(q["verts"][i][2] for i in t) < 134], lambda p: (p[0], p[1] - 9, p[2]), steel, on=b)
                continue
            put(q, g, same, plates if "Thigh_Armor" in b or "UpperArm_Armor" in b else steel, on=b)
            if n == "lleg" and o["mirror"]:
                put(q, [(t[0], t[2], t[1]) for t in g], lambda p: (-p[0], p[1], p[2]), plates if "Thigh_Armor" in b else steel, on="R" + b[1:])
for q in place["posed"](PA + "frame.nif", bones):
    for g in loose(q):
        if o["claw"] != 1 or not any(w in bone(q, g) for w in ("Hand", "Finger", "Thumb")):
            put(q, g, same, on=None)                         # the frame: the game draws it itself
suit = list(kit)

# the shell and, made to sit in it, the dome: both take the same move
def shell(p):
    k = o["shell"]
    return p[0] * k, p[1] * k + o["shelly"], (p[2] - 106) * k + 100 + o["shellz"]


def tucked(p):
    """The back of the shell pulled in toward the wearer, so that the frame's valve wheel stands clear of it."""
    x, y, z = shell(p)
    return x, y if y > o["hatch"] else o["hatch"] + (y - o["hatch"]) * o["tuck"], z


ROBOT, GLASS = SRC + "/meshes/actors/robot/parts/", []
for q in Nif(ROBOT + "frontarmorprotectronconstruction.nif").shapes():
    for g in loose(q):
        if not o["work"] and len(g) in (60, 42) and min(abs(c) for c in box(q, g)[0]) * o["shell"] > 20:      # its own two small work lights, half behind the fenders: the headlamps sit there
            continue
        if o["posts"] or len(g) not in (332, 20):              # its two roll bars, hips to shoulders, and their clips: they would cross the way in
            if len(g) == 104:                                # its two side flaps clipped the arms (in game): each is an elbow cuff on its own forearm now
                side = 1 if sum(box(q, g)[0]) > 0 else -1
                up = o["cuffup"]
                put(q, g, lambda p: tuple(a + b for a, b in zip(shell(p), (side * (o["cuffout"] - .4236 * up), -.2898 * up, .8583 * up))), clean, on=limb(side, "Arm_ForeArm1"))
                continue
            back = [t for t in g if sum(shell(q["verts"][i])[1] for i in t) / 3 < o["hatch"]]      # opens with the frame's hatch, as the raider's back plate does
            put(q, [t for t in g if t not in back], tucked, clean)
            put(q, back, tucked, clean, on="Tank_Armor")
if o["head"]:
    # version 2: the hollowed-out Protectron dome, the wearer's own head behind its glass
    for q in Nif(SRC + "/meshes/actors/protectron/protectron.nif").shapes():
        if q["name"] == "ProtectronHead":
            hood, g = sorted(loose(q), key=len, reverse=True)[:2]      # the construction robot's own hood is a closed cone: this is the plain one's
            put(q, hood, shell, None, on="dome")
            kit[-1][1][0].update(paint=enamel(), how="enamel")
            print("glass", [[round(c, 1) for c in r] for r in box(q, g)])
            put(q, g, shell, None, 2, on="dome")
            GLASS.append(len(kit) - 1)
    for q in Nif(SRC + "/meshes/basemalehead.nif").shapes():
        put(q, q["tris"], lambda p: (p[0], p[1] - 1.5, p[2] + 140.65), None, 3, on=None)
        print("head", [[round(c, 1) for c in r] for r in box(*kit[-1][1])])
else:
    # version 1: the eyebot helmet, its long aerials drawn in toward their roots
    for q in Nif(SRC + "/meshes/dlc01/armor/roboarmor/roboarmoreyebothelmet.nif").shapes():
        if "Cowl" in q["name"]:
            continue
        for g in loose(q):
            ids = sorted({i for t in g for i in t})
            root = min((q["verts"][i] for i in ids), key=lambda p: math.dist(p, (0, 2, 4)))
            far = max(math.dist(q["verts"][i], root) for i in ids)
            s = o["whip"] if far > 17 and len(g) < 100 else 1
            k = o["helm"]
            put(q, g, lambda p: tuple(k * (r + s * (c - r)) + a for c, r, a in zip(p, root, (0, o["helmy"], o["helmz"]))), steel, on="dome")

# the shoulders
for q in Nif(SRC + "/meshes/setdressing/vehicles/tractor/tractor01.nif").shapes():
    if not q["name"].startswith("Tractor01:1"):
        continue
    for g in sorted(loose(q), key=len, reverse=True)[1:3]:
        (x0, x1), (y0, y1), (z0, z1) = box(q, g)
        side = 1 if y0 + y1 < 0 else -1
        turn = -1 if o["fswap"] else 1
        a = math.radians(o["ftilt"])

        def move(p):
            u, v, w = ((p[0] - (x0 + x1) / 2), (p[1] - (y0 + y1) / 2) * side, p[2] - (z0 + z1) / 2)
            u, v, w = u * o["fender"], -v * turn * o["fender"], w * o["fender"]          # v now points away from the body
            v, w = v * math.cos(a) + w * math.sin(a), w * math.cos(a) - v * math.sin(a)
            return side * (o["fx"] + v), o["fy"] + u, o["fz"] + w
        put(q, g, move, yellow, on=limb(side, "_Pauldron"))

# tires round both shins, as Kaiju's first left leg had them
for q in Nif(KAIJU + "/meshes/setdressing/tires/tire01.nif").shapes():
    for z, k in ((14.5, 1.0), (25.3, 1.04), (36.0, .97))[:int(o["tires"])]:
        for side in (-1, 1):
            f = o["tire"] * k
            put(q, q["tris"], lambda p: (side * (17.0 + p[0] * f), -3.5 + p[1] * f * 1.22, z + p[2] * f * 1.19), on=limb(side, "Leg_Calf"))


def ray(parts, x, z):
    return L["front"](parts, x + .013, z + .013)


# the Protectron's upper leg guard, a half dome with an arch through it: yellow knee caps, and toe caps on the boots
legs = [p for p in suit if "Leg" in p[1][0]["name"]]
for q in Nif(SRC + "/meshes/actors/robot/parts/legleftarmorprotectronupper.nif").shapes():
    b = box(q, q["tris"])
    for side in (-1, 1):
        if o["knee"]:
            k = o["knee"]
            y = max(ray(legs, side * (15 + d), o["kneez"] + e) or -9 for d in (-3, 0, 3) for e in (-3, 0, 3))
            put(q, q["tris"], lambda p: (side * (15 + (p[1] - sum(b[1]) / 2) * k), y + 2 + (p[2] - b[2][1]) * k, o["kneez"] + (p[0] - sum(b[0]) / 2) * k), work, on=limb(side, "Leg_Calf"))
        if o["toe"]:
            k = o["toe"]
            put(q, q["tris"], lambda p: (side * (18 + (p[1] - sum(b[1]) / 2) * k), o["toey"] + (p[0] - sum(b[0]) / 2) * k, o["toez"] + (p[2] - b[2][1]) * k), work, on=limb(side, "Leg_Toe1"))

# hubcaps for knees (turned down by the owner; cap=1 brings them back)
for q in Nif(SRC + "/meshes/vehicles/automotive/automotivehubcap01.nif").shapes() if o["cap"] else ():
    b = box(q, q["tris"])
    thin = min(range(3), key=lambda a: b[a][1] - b[a][0])
    A, B = [a for a in range(3) if a != thin]
    wide = b[A][1] - b[A][0]
    print("hubcap", [[round(c, 1) for c in r] for r in b])
    for side in (-1, 1):
        y = max(ray(legs, side * (15 + d), o["capz"] + e) or -9 for d in (-3, 0, 3) for e in (-3, 0, 3))
        f = 14 * o["cap"] / wide
        put(q, q["tris"], lambda p: (side * 15 + (p[A] - sum(b[A]) / 2) * f, y - .5 + (p[thin] - b[thin][0]) * f, o["capz"] + (p[B] - sum(b[B]) / 2) * f), steel, on=limb(side, "Leg_Calf"))

# gauntlets: the Protectron's shin guard along the forearm, its flare toward the hand
elbow, along, out, fore = (-23.8, -8.8, 106.5), (-.4236, .2898, -.8583), (-.8967, 0, .4425), (.1283, .9571, .2599)
for q in Nif(SRC + "/meshes/actors/robot/parts/legleftarmorprotectronlow.nif").shapes() if o["gaunt"] else ():
    b = box(q, q["tris"])
    for side in (-1, 1):
        def move(p):
            k = o["gaunt"]
            t, u, v = (b[2][1] - p[2]) * k, (p[0] - sum(b[0]) / 2) * k, (p[1] - sum(b[1]) / 2) * k
            x, y, z = (elbow[a] + along[a] * (t + 2) + out[a] * (u + 3) + fore[a] * (v + 3) for a in range(3))
            return (x if side < 0 else -x), y, z
        put(q, q["tris"], move, steel, on=limb(side, "Arm_ForeArm1"))

def ball(at, r, colour, n=10):
    v = [(at[0] + r * math.sin(math.pi * i / n) * math.cos(2 * math.pi * j / n), at[1] + r * math.sin(math.pi * i / n) * math.sin(2 * math.pi * j / n), at[2] + 1.5 * r * math.cos(math.pi * i / n)) for i in range(n + 1) for j in range(n)]
    t = [x for i in range(n) for j in range(n) for a, b in [(i * n + j, i * n + (j + 1) % n)] for x in ((a, b, b + n), (a, b + n, a + n))]
    kit.append((colour, ({"verts": v, "tris": t, "name": ""}, t)))


# the Fusion Flea's own small tires round the forearms, their hubs taken out
for q in Nif(SRC + "/meshes/vehicles/automotive/fusionflea01.nif").shapes():
    if not q["name"].startswith("FusionFlea01:0"):
        continue
    g = sorted(loose(q), key=len, reverse=True)[1]
    b = box(q, g)
    mid, k = [sum(r) / 2 for r in b], o["wheel"]
    g = [t for t in g if max(math.hypot(q["verts"][i][0] - mid[0], q["verts"][i][2] - mid[2]) for i in t) > 10.5]
    for n in range(int(o["wheels"])):
        for side in (-1, 1):
            def move(p):
                t, u, v = (p[1] - mid[1]) * k + o["wt"] + n * o["wstep"], (p[0] - mid[0]) * k + o["wu"], (p[2] - mid[2]) * k + o["wv"]
                x, y, z = (elbow[a] + along[a] * t + out[a] * u + fore[a] * v for a in range(3))
                return (x if side < 0 else -x), y, z
            put(q, g, move, on=limb(side, "Arm_ForeArm1"))

# lift-assist: the construction Protectron's vice grip on the back of the wrist, its two blades either side of the wearer's own hand
if o["claw"] == 3:
    k = o["vice"]
    for q in Nif(SRC + "/meshes/actors/dlc01/robot/parts/protectron/dlc01handleftprotectronconstruct.nif").shapes():
        for g in loose(q):
            if len(g) < 20:                                 # cut hoses
                continue
            for side in (-1, 1):
                def move(p):
                    t, u, v = (p[2] + 26.4) * k + o["vt"], (p[1] - 7.5) * k + o["vu"], (p[0] - 78) * k + o["vv"]
                    x, y, z = (elbow[a] + along[a] * t + out[a] * u + fore[a] * v for a in range(3))
                    return (x if side < 0 else -x), y, z
                put(q, g, move, work if len(g) in (184, 56) else steel, on=limb(side, "Arm_ForeArm1"))

# turned down, they cover or crowd the hands. Lifter claws, the Protectron's own: claw=1 in place of the hands, claw=2 on the outside of the forearms with the hands free
if o["claw"] in (1, 2):
    k, start, off = (1.0, 24, 1) if o["claw"] == 1 else (.95, 13, 15)
    for q in Nif(SRC + "/meshes/actors/robot/parts/handleftprotectronclaw.nif").shapes():
        for g in loose(q):
            if len(g) < 40:                                 # cut hoses
                continue
            for side in (-1, 1):
                def move(p):
                    t, u, v = (p[2] + 26.4) * k + start, (p[0] - 78.3) * k + off, (p[1] - 7.5) * k + 1
                    x, y, z = (elbow[a] + along[a] * t + out[a] * u + fore[a] * v for a in range(3))
                    return (x if side < 0 else -x), y, z
                put(q, g, move, work if len(g) > 300 else steel, on=limb(side, "Arm_ForeArm1"))

# the lights
behind = [(c, (dict(s, verts=[(x, -y, z) for x, y, z in s["verts"]]), t)) for c, (s, t) in kit]
ahead = list(kit)


def headlamp(x, z, k, lens, back=False, on="Chest", sunk=0):
    """One of the tractor's headlamps, set on whatever is there, or sunk that deep into its middle height; its lens is drawn lit."""
    y = sorted(ray(behind if back else ahead, x + d, z + e) or -99 for d in (-3, 0, 3) for e in (-3, 0, 3))
    y = y[4] - sunk if sunk else y[-1]
    way = -1 if back else 1
    for q in Nif(SRC + "/meshes/setdressing/vehicles/tractor/tractor01.nif").shapes():
        if not q["name"].startswith("Tractor01:1"):
            continue
        g = sorted(loose(q), key=len, reverse=True)[5]
        b = box(q, g)
        glass = [t for t in g if min(q["verts"][i][0] for i in t) > 47.8]
        def move(p):
            return x - way * (p[1] - sum(b[1]) / 2) * k, way * (y - 1.5 + (p[0] - b[0][0]) * k), z + (p[2] - sum(b[2]) / 2) * k
        put(q, [t for t in g if t not in glass], move, steel, on=on)
        put(q, glass, move, None, lens, on=on)
    print("lamp x %.0f y %.1f z %.0f" % (x, way * y, z))


for side in (-1, 1):
    if o["lamp"]:
        headlamp(side * o["lampx"], o["lampz"], o["lamp"], 6, on=limb(side, "_Pauldron"), sunk=1)
    if o["low"]:
        headlamp(side * o["lowx"], o["lowz"], o["low"], 6)
if o["headl"]:                                              # the helmet light, on the center line below the glass (owner, 2026-12-27; the glass runs over the top): the real beam's lamp hides in it (LAMP in writebuddy.py)
    headlamp(o["headx"], o["headz"], o["headl"], 6, on="dome")
if o["tail"]:                                               # never on the middle of the back: the frame's entry valve is there (x +-7, z 102 to 116)
    for side in (-1, 1):
        headlamp(side * o["tailx"], o["tailz"], o["tail"], 7, True, limb(side, "_Pauldron"), sunk=1)

if o["lantern"]:                                            # hung on the back on a bracket, with its flame and hook
    behind = [(c, (dict(s, verts=[(x, -y, z) for x, y, z in s["verts"]]), t)) for c, (s, t) in kit]
    y = -max(ray(behind, o["lx"] + d, o["lz"] + e) or 0 for d in (-4, 0, 4) for e in (0, 8, 16)) - 6.4 * o["lantern"]
    for q in Nif(SRC + "/meshes/setdressing/lightfixtures/lantern01.nif").shapes():
        k = o["lantern"]
        put(q, q["tris"], lambda p: (o["lx"] + p[0] * k, y + p[1] * k, o["lz"] + p[2] * k), None, 4)
    ball((o["lx"], y, o["lz"] + 9 * o["lantern"]), 5.6 * o["lantern"], 5)
    for i in range(12):
        a = math.pi * i / 11
        ball((o["lx"], y + 5 + 5 * math.cos(a + math.pi), o["lz"] + 27 * o["lantern"] + 4 * math.sin(a)), .8, 4, 6)
    print("lantern y %.1f" % y)

def draw():
    parts = kit
    if o["close"]:
        parts = [(c, (s, [t for t in tr if min(s["verts"][i][2] for i in t) > 88])) for c, (s, tr) in kit]
        parts = [p for p in parts if p[1][1]]
    V = T["render"].__globals__["VIEWS"]
    up = (0, 0, 1)
    V[:] = [("front", (0, -1, 0), up), ("wearer's right", (-1, 0, 0), up), ("front right", (-1, -1.2, -.25), up),
            ("back", (0, 1, 0), up), ("wearer's left", (1, 0, 0), up), ("back left", (1, 1.2, -.25), up)]
    os.makedirs(MAIN + "/work/renders/buddy", exist_ok=True)
    path = MAIN + "/work/renders/buddy/%s.png" % name
    COLS = [(0, c) for c in ((150, 150, 146), (196, 226, 226), (196, 146, 116), (58, 56, 52), (110, 235, 90), (255, 240, 185), (255, 140, 20))]
    if GLASS:                                                  # the renderer has no see-through: one picture with the glass, one without, mixed
        glass = {id(kit[i][1][0]) for i in GLASS}
        T["render"](parts, int(o["size"]), path + ".a.png", COLS)
        T["render"]([(c, (s, [(t[0],) * 3 for t in tr] if id(s) in glass else tr)) for c, (s, tr) in parts], int(o["size"]), path + ".b.png", COLS)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path + ".a.png", "-i", path + ".b.png", "-filter_complex", "blend=all_expr=A*.28+B*.72", path], check=True)
        os.remove(path + ".a.png"), os.remove(path + ".b.png")
    else:
        T["render"](parts, int(o["size"]), path, COLS)
    print(path)


if not o["dry"]:
    draw()
