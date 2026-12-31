#!/usr/bin/env python3
"""Write the Sapper's six pieces: the T-51 models in the Railroad's paint, with real tools strapped on. Standard library.

  python3 -I writesappersuit.py MESHES SRC OUTDIR [--only body,larm,...]

MESHES is the build's extracted folder, SRC the folder the tools' models were unpacked to (build/sapper-quick.sh). The torso starts from writesapper.py's
(the Handy's arm on the back plate), which has to be in OUTDIR/arm/SapperTorso.nif; the neck guard is added to it here.
Every strapped part is a line in `kit`: change a number there and the suit follows. A part is moved, turned and scaled by one number, never stretched, and
lies on the armor under it: `put` tilts it to the armor's own slope there, then lets it down until it touches, less `sink`. Straps (`strap`) are made here:
bands of the Operator strap's leather, pulled tight over whatever lies under them.
The mesh work (skinned shapes, each with the game's own material) is writejuggernaut.py's `write`. The paint is the game's Railroad paint for the T-51, named
in the model itself, so no other paint changes it and it asks for nothing.
Coordinates: X to the wearer's right, Y forward, Z up. The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import re
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
jugg = runpy.run_path(os.path.join(HERE, "writejuggernaut.py"))
write, place, Nif, unit, cross, dot = (jugg[k] for k in ("write", "place", "Nif", "unit", "cross", "dot"))
shape_data, in_bone, made_up = (jugg["write"].__globals__[k] for k in ("shape_data", "in_bone", "made_up"))
loose_parts = runpy.run_path(os.path.join(HERE, "nifpreview.py"))["loose_parts"]
PIECES = {"body": "Torso", "larm": "LeftArm", "rarm": "RightArm", "lleg": "LeftLeg", "rleg": "RightLeg", "helmet": "Helmet"}
LEFT_LEG = "dlc04/clothes/operators/operators_lightarmor_legleft_go.nif"      # its loose parts, largest first: plate, sledgehammer, pouch, strap
RIGHT_LEG = "dlc04/clothes/operators/operators_lightarmor_legright_go.nif"    # plate, wrench, strap, strap, its inner jaw
COLLAR = "armor/combatarmor/m_torso_heavy.nif"                                # the third is the neck protector
WRENCH, DRIVER = "props/garage/wrenchgarage02.nif", "props/garage/screwdrivergarage01.nif"
SIGHT = "weapons/railwayrifle/reflexsight.nif"
CUTTERS = "props/smithingtools/smithingtooltongs01.nif"                       # the game has no wire cutters; its smithing tongs, made small, pass for them
EXTINGUISHER = "setdressing/building/fireextinguisher/fireextinguisher01.nif"
SATCHELS = "actors/dlc01/robot/parts/"                                        # Automatron's robot bags, all in one canvas material (needs the DLC, as PAX does)
SATCHEL, SMALL = SATCHELS + "protectron/protectronsatchelwaistarmor_01.nif", SATCHELS + "handy/handysatchelfrontarmor.nif"      # 1: the satchel. 3 and 4: a medium and a small pouch
AMMO_BAG = "props/militaryammobag.nif"

# a model point as (side, up, out), where side is up x out, so nothing comes out as its own mirror image
AXES = {"y": lambda v: (v[0], v[1], v[2]), "collar": lambda v: (-v[0], v[2], v[1])}


def tilted(up, out):
    """For a part that lies at an angle in its own file: which way is up and out there (measured from its flat sides)."""
    out = unit(out)
    up = unit(tuple(u - dot(up, out) * o for u, o in zip(up, out)))
    side = cross(up, out)
    return lambda v: (dot(v, side), dot(v, up), dot(v, out))


AXES.update(satchel=tilted((0.96, 0.21, -0.2), (-0.2, 0.97, -0.1)), medium=tilted((0.21, -0.17, 0.96), (-0.98, 0.15, 0.16)), small=tilted((-0.13, -0.23, 0.97), (-0.8, 0.6, -0.05)))
LAMP, LAMP_BONE = (18.0, 7.5, 124.5), "R_Pauldron"                            # the headlamp's middle: sunk into the round hub at the front of the right shoulder (owner, 2026-12-27)

TANKS = ((88.5, 95.0), 0.45)                                                  # the extinguishers on the lower back: how high each, and their size


def railroad(strings):
    """The T-51's own materials, by the names of its Railroad paint (as in the game's mat_PA_T51_Railroad)."""
    return [re.sub(r"(?i)t51(body|arm|helmet|leg)g?01\.bgsm", lambda m: "T51%sRR.BGSM" % m[1], s).replace("PAXJuggernaut", "PAXSapperKit") for s in strings]


jugg["write"].__globals__.update(swap=railroad, PATCHES={})
jugg["first_person"].__globals__.update(swap=railroad)


def parts_of(src, name, which):
    """Some loose parts of a model (1 is the largest; None: all), as (shape, triangles), each knowing where it is from."""
    nif = Nif(os.path.join(src, name))
    parts = [(dict(s, of=(nif, s["name"])), t) for s in nif.shapes() for t in loose_parts(s)]
    parts.sort(key=lambda p: -len(p[1]))
    return [p for n, p in enumerate(parts, 1) if which is None or n in which]


def heights(shapes, at, side, up, out, points, low=-14, high=14):
    """How far out the surface is at each (side, up) point round `at`, or None where there is none."""
    reach = max(abs(c) for p in points for c in p) + 1
    flat = []
    for s in shapes:
        q = [tuple(dot(tuple(x - y for x, y in zip(v, at)), d) for d in (side, up, out)) for v in s["verts"]]
        for t in s["tris"]:
            v = [q[i] for i in t]
            if min(p[0] for p in v) < reach and max(p[0] for p in v) > -reach and min(p[1] for p in v) < reach and max(p[1] for p in v) > -reach:
                flat.append(v)
    found = []
    for x, y in points:
        best = None
        for a, b, c in flat:
            area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(area) < 1e-9:
                continue
            m = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / area
            n = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / area
            if m >= 0 and n >= 0 and m + n <= 1:
                z = a[2] + m * (b[2] - a[2]) + n * (c[2] - a[2])
                if low < z < high and (best is None or z > best):
                    best = z
        found.append(best)
    return found


def slope(points, z):
    """The flat sheet z = a + b*x + c*y closest to the points; b and c."""
    n = len(points)
    mx, my, mz = sum(p[0] for p in points) / n, sum(p[1] for p in points) / n, sum(z) / n
    xx = sum((p[0] - mx) ** 2 for p in points)
    yy = sum((p[1] - my) ** 2 for p in points)
    xy = sum((p[0] - mx) * (p[1] - my) for p in points)
    xz = sum((p[0] - mx) * (h - mz) for p, h in zip(points, z))
    yz = sum((p[1] - my) * (h - mz) for p, h in zip(points, z))
    d = xx * yy - xy * xy
    return ((xz * yy - yz * xy) / d, (yz * xx - xz * xy) / d) if d > 1e-6 else (0.0, 0.0)


def put(parts, at, up, out, scale, armor=None, sink=0.3, mirror=False, along="y", level=False, fit=True, rest=0.9):
    """Lay parts on the armor. `along` says which of the model's axes go to the side, up and out (AXES). With `armor` (posed shapes) only the direction of
    `at` counts for depth: the parts are tilted to the armor's slope (`fit`) and let down on it; `rest` is the share of the armor under them that they clear.
    `level`: the Operators' parts were made for a round leg, so turn the first one about its length until it lies flat, and the others with it."""
    pick = AXES[along]
    if level:
        own = [pick(parts[0][0]["verts"][i]) for t in parts[0][1] for i in t]
        turned = lambda v, a: (v[0] * math.cos(a) - v[2] * math.sin(a), v[1], v[0] * math.sin(a) + v[2] * math.cos(a))
        thick = lambda a: max(turned(v, a)[2] for v in own) - min(turned(v, a)[2] for v in own)
        lean = min((math.radians(d) for d in range(-60, 61)), key=thick)
        pick = lambda v, first=pick: turned(first(v), lean)
    pts = [pick(s["verts"][i]) for s, t in (parts[:1] if level else parts) for tri in t for i in tri]
    lo, hi = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
    mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])

    def frame():
        o = unit(out)
        u = unit(tuple(x - dot(up, o) * y for x, y in zip(up, o)))
        return cross(u, o), u, o
    side, high, out = frame()
    if armor:
        half = [scale * (hi[k] - lo[k]) / 2 * 0.9 for k in (0, 1)]
        grid = [(half[0] * x / 3, half[1] * y / 4) for x in range(-3, 4) for y in range(-4, 5)]
        for last in (False, False, True) if fit else (True,):
            found = [(p, z) for p, z in zip(grid, heights(armor, at, side, high, out, grid)) if z is not None]
            if len(found) < len(grid) / 3:
                raise SystemExit("FAIL: too little armor under a part at %s" % (at,))
            if not last:
                b, c = slope(*zip(*found))
                middle = min(found, key=lambda q: math.hypot(*q[0]))[1]      # onto the surface first, so tilting does not slide it sideways
                at = tuple(x + middle * o for x, o in zip(at, out))
                out = tuple(o - b * x - c * y for o, x, y in zip(out, side, high))
                side, high, out = frame()
        deep = sorted(z for _, z in found)
        at = tuple(x + (deep[int(rest * (len(deep) - 1))] - sink) * o for x, o in zip(at, out))
    flip = -1 if mirror else 1

    def move(v):
        x, y, z = (scale * (q - m) for q, m in zip(pick(v), mid))
        return tuple(at[k] + flip * x * side[k] + y * high[k] + z * out[k] for k in range(3))
    return [(3, (dict(s, verts=[move(v) for v in s["verts"]]), [(t[0], t[2], t[1]) for t in tris] if mirror else tris)) for s, tris in parts]


def strap(leather, under, at, up, out, half, width=2.2, thick=0.35, taut=None):
    """A band across the limb at `at`, `half` long each way, tight over everything in `under`. It wears the texture of `leather`, a game strap.
    `taut`: the band's own line instead, as (side, out) points from `at`, left to right as seen from outside."""
    out = unit(out)
    up = unit(tuple(u - dot(up, out) * o for u, o in zip(up, out)))
    side = cross(up, out)
    if taut is None:
        steps = [half * (n / 16 - 1) for n in range(33)]
        rows = [heights(under, at, side, up, out, [(x, y) for x in steps], low=-10) for y in (-width / 2, 0, width / 2)]
        line = [(x, max(z)) for x, *z in zip(steps, *rows) if None not in z]
        taut = []                                          # the outline seen from outside, hollows bridged
        for p in line:
            while len(taut) > 1 and (taut[-1][0] - taut[-2][0]) * (p[1] - taut[-2][1]) >= (taut[-1][1] - taut[-2][1]) * (p[0] - taut[-2][0]):
                taut.pop()
            taut.append(p)
    way = [0.0]
    for p, q in zip(taut, taut[1:]):
        way.append(way[-1] + math.dist(p, q))
    slant = [unit((p[1] - q[1], 0, q[0] - p[0])) for p, q in zip(taut, taut[1:])]
    lean = [unit(tuple(x + y for x, y in zip(slant[max(n - 1, 0)], slant[min(n, len(slant) - 1)]))) for n in range(len(taut))]
    suit = lambda x, y, z: tuple(at[k] + x * side[k] + y * up[k] + z * out[k] for k in range(3))
    turn = lambda x, y, z: tuple(x * side[k] + y * up[k] + z * out[k] for k in range(3))
    game, tris = leather
    data = shape_data(*game["of"])
    used = sorted({i for t in tris for i in t})
    uvs = {i: struct.unpack_from("<2e", data["vertices"][i], 8) for i in used}
    ends = [sorted(used, key=lambda i: game["verts"][i][k]) for k in (0, 1)]
    left, right = (tuple(sum(uvs[i][k] for i in pick) / 4 for k in (0, 1)) for pick in (ends[0][:4], ends[0][-4:]))
    long = 0 if abs(right[0] - left[0]) > abs(right[1] - left[1]) else 1      # which texture direction runs along the game's strap
    low, top = [min(q[k] for q in uvs.values()) for k in (0, 1)], [max(q[k] for q in uvs.values()) for k in (0, 1)]

    def cloth(n, across):
        q = [0, 0]
        q[long] = low[long] + (top[long] - low[long]) * (0.05 + 0.9 * way[n] / way[-1])
        q[1 - long] = low[1 - long] + (top[1 - long] - low[1 - long]) * (0.1 + 0.8 * across)
        return tuple(q)
    verts, more, faces = [], [], []

    def sheet(a, b, normal, ua, ub):
        """Two rows of points along the band and the faces between them."""
        start = len(verts)
        for n in range(len(taut)):
            for p, u in ((a(n), ua), (b(n), ub)):
                verts.append(suit(*p))
                more.append((cloth(n, u), turn(*normal(n)), turn(lean[n][2], 0, -lean[n][0])))
        for n in range(len(taut) - 1):
            i = start + 2 * n
            faces.extend([(i, i + 1, i + 2), (i + 1, i + 3, i + 2)])
    place_at = lambda y, z: lambda n: (taut[n][0] + z * lean[n][0], y, taut[n][1] + z * lean[n][2])
    w = width / 2
    sheet(place_at(-w, thick), place_at(w, thick), lambda n: lean[n], 0, 1)
    sheet(place_at(-w, -0.3), place_at(-w, thick), lambda n: (0, -1, 0), 0, 0.08)
    sheet(place_at(w, thick), place_at(w, -0.3), lambda n: (0, 1, 0), 0.92, 1)
    return (3, ({"verts": verts, "tris": faces, "strap": more, "like": (3, leather)}, faces))


def woven(shape, tris, chain):
    """A strap in its bone's frame, as made_up gives a bolt."""
    if "strap" not in shape:
        return made_up(shape, tris, chain)
    points = []
    for v, (uv, n, t) in zip(shape["verts"], shape["strap"]):
        q = in_bone(chain, v, n, t, cross(n, t))
        points.append((q[0], struct.pack("<2e", *uv)) + q[1:])
    faces = []
    for t in tris:
        a, b, c = (points[i][0] for i in t)
        f = cross(tuple(x - y for x, y in zip(b, a)), tuple(x - y for x, y in zip(c, a)))
        faces.append(t if dot(f, points[t[0]][2]) > 0 else (t[0], t[2], t[1]))
    return points, faces


jugg["write"].__globals__["made_up"] = woven


def limb(bones, upper, lower):
    """The direction up a limb, from its lower joint to its upper one."""
    top, end = [(0, 0, 0), (0, 0, 0)]
    for t in bones[upper]:
        top = place["apply"](t, top)
    for t in bones[lower]:
        end = place["apply"](t, end)
    return unit(tuple(a - b for a, b in zip(top, end)))


def kit(src, armor, bones):
    """Every strapped part: {piece: [(part, bone)]}. armor: {piece: posed T-51 shapes}. Tools on a limb lie along its bone."""
    on = {p: [] for p in PIECES}
    down = lambda v: tuple(-x for x in v)

    def add(piece, bone, *args, **more):
        on[piece] += [(q, bone) for q in put(*args, **more)]
    # torso: the neck guard, bomb-suit style, round the helmet and off it
    add("body", "Chest", parts_of(src, COLLAR, (3,)), (0, -23.0, 131), (0, 0, 1), (0, 1, 0), 1.55, along="collar")
    # two pouches at the bottom of the chest plate on the wearer's right, the Railroad's logo in sight (owner, 2026-12-27). The game's pouch has its flap at the low end: it goes on head down
    pouch = parts_of(src, LEFT_LEG, (3,))
    for x in (4.0, 10.6):
        add("body", "Chest", pouch, (x, 14, 118.5), (0, 0, -1), (x * 0.02, 1, 0), 0.85, armor["body"], sink=0.3, level=True, rest=0.5)
    # lower back: fire extinguishers lying across, valve to the right hand
    for z in TANKS[0]:
        add("body", "Pelvis_Armor", parts_of(src, EXTINGUISHER, None), (0, -16, z), (1, 0, 0), (0, -1, 0), TANKS[1], armor["body"], sink=0.6, along="collar", fit=False)
    leather = parts_of(src, LEFT_LEG, (4,))[0]

    def bind(piece, bone, at, up, out, half, below=None):
        """A strap over what is already on the piece. `below`: leave out armor higher than this."""
        under = [dict(s, tris=[t for t in s["tris"] if below is None or max(s["verts"][i][2] for i in t) < below]) for s in armor[piece]] + [{"verts": s["verts"], "tris": t} for (_, (s, t)), b in on[piece] if b == bone and "strap" not in s]
        on[piece].append((strap(leather, under, at, up, out, half), bone))
    for x in (-5.0, 4.5):
        bind("body", "Pelvis_Armor", (x, -16, sum(TANKS[0]) / len(TANKS[0])), (1, 0, 0), (0, -1, 0), 8.0, below=97.5)     # not onto the back plate, which moves on its own
    # the belt line: a leather belt, and on it a flat ammo bag on the wearer's left, a medium and a small pouch on the right
    bind("body", "Pelvis_Armor", (0, 14, 95.2), (0, 0, 1), (0, 1, 0), 11.0)
    for name, which, x, z, lean, size, along in ((AMMO_BAG, None, -5.8, 92.3, -0.05, 0.5, "y"), (SMALL, (3,), 3.2, 92.4, 0.0, 0.6, "medium"), (SMALL, (4,), 8.6, 93.0, 0.15, 0.6, "small")):
        add("body", "Pelvis_Armor", parts_of(src, name, which), (x, 14, z), (0, 0, 1), (lean, 1, 0), size, armor["body"], sink=0.1, along=along, rest=0.6)
    # on the wearer's right back tank: a satchel on end, held by two bands. Nothing may cover the round valve in the middle of the back (z 102 to 118): it is turned to open the suit
    add("body", "Tank_Armor", parts_of(src, SATCHEL, (1,)), (9.3, -28, 124), (-1, 0, 0), (0, -1, 0), 0.42, armor["body"], sink=0.8, along="satchel", fit=False)
    for z in (121.0, 127.0):
        bind("body", "Tank_Armor", (9.3, -30, z), (0, 0, 1), (0, -1, 0), 4.8)
    for side, s in ((-1, "L"), (1, "R")):
        leg, thigh, calf = s.lower() + "leg", s + "Leg_Thigh", s + "Leg_Calf"
        # thighs, between the front and the outside: a sledgehammer on the left, a pipe wrench on the right
        tool = parts_of(src, LEFT_LEG, (2, 4)) if side < 0 else parts_of(src, RIGHT_LEG, (2, 3, 4, 5))
        add(leg, thigh, tool, (side * 18, 7, 76), down(limb(bones, thigh, calf)), (side * 0.72, 0.7, 0), 1.15, armor[leg], sink=1.6 if side < 0 else 0.3, level=True)
        # calves: a pouch outside each
        add(leg, calf, pouch, (side * 22, -1, 42), down(limb(bones, calf, s + "Leg_Foot")), (side, 0.0, 0.05), 1.3, armor[leg], sink=0.3, mirror=side > 0, level=True, rest=0.5)
    # forearms: screwdriver and cutters on the left, a wrench on the right, all strapped down
    for side, s, tools in ((-1, "L", ((DRIVER, -1.5, 0.72), (CUTTERS, -7.5, 0.64))), (1, "R", ((WRENCH, -5.0, 0.72),))):
        arm, bone = s.lower() + "arm", s + "Arm_ForeArm1"
        fore, out = limb(bones, bone, s + "Arm_Hand"), (side * 0.94, 0.0, 0.33)
        for tool, y, size in tools:
            add(arm, bone, parts_of(src, tool, None), (side * 32, y, 94), fore, out, size, armor[arm], sink=0.0, rest=0.95)
        for far in (-4.5, 4.0):
            middle = tuple(m + far * f for m, f in zip((side * 32, sum(t[1] for t in tools) / len(tools), 94), fore))
            bind(arm, bone, middle, fore, out, 7.5 if len(tools) > 1 else 5.0)
    # helmet: the Railway Rifle's own sight over the right eye
    add("helmet", "HEAD", parts_of(src, SIGHT, None), (6.5, 1.5, 150.8), (0, 0, 1), (0, 1, 0), 1.5, along="collar")
    # the lamp's band, on the shoulder. It is part of the helmet, as the lamp is: the lamp hangs on a bone the helmet's model has to use
    on["helmet"].append((strap(leather, armor["rarm"], (LAMP[0], 7.5, LAMP[2]), (0, 0, 1), (0, 1, 0), 4.5), LAMP_BONE))
    return on


def shoulder_lamp(meshes, out, bones):
    """The T-51 helmet with the shoulder's bone added and the headlamp's point hung on it. The shoulder's bone is turned as the head's, so the lamp still faces forward."""
    helmet, arm = (Nif(os.path.join(meshes, "mods", "pa_t51_%s.nif" % p)) for p in ("helmet", "rarm"))
    block_of, names, strings = jugg["write"].__globals__["block_of"], [b[0] for b in helmet.blocks], list(helmet.strings)
    blocks = [bytes(block_of(helmet, i)) for i in range(len(names))]
    node = next(i for i, b in enumerate(arm.blocks) if b[0] == "NiNode" and arm.av_object(i)[0] == LAMP_BONE)
    if struct.unpack("<i", bytes(block_of(arm, node))[-4:])[0] != 0:
        raise SystemExit("FAIL: the shoulder's node has children")
    at = jugg["write"].__globals__["NODE_HEAD"] + 4 * struct.unpack_from("<I", blocks[0], 4)[0]
    count = struct.unpack_from("<I", blocks[0], at)[0]
    if len(blocks[0]) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the helmet's root is not laid out as expected")
    blocks[0] = blocks[0][:at] + struct.pack("<I", count + 1) + blocks[0][at + 4:] + struct.pack("<i", len(blocks))
    strings.append(LAMP_BONE)
    blocks.append(struct.pack("<i", len(strings) - 1) + bytes(block_of(arm, node))[4:])
    names.append("NiNode")
    bowl = jugg["write"].__globals__["bowl"]
    bowl["move_lamp"].__globals__["BONE"] = LAMP_BONE
    point = next(i for i, b in enumerate(blocks) if b"p-Headlamp" in b)
    blocks[point] = bowl["move_lamp"](blocks[point], place["to_bone"](bones[LAMP_BONE], LAMP))
    jugg["write"].__globals__["save"](helmet, blocks, names, strings, out)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("src")
    ap.add_argument("outdir")
    ap.add_argument("--only", default=",".join(PIECES))
    args = ap.parse_args()
    pa = os.path.join(args.meshes, "meshes/actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    model = lambda p: os.path.join(pa, "mods", "pa_t51_%s.nif" % p)
    on = kit(os.path.join(args.src, "meshes"), {p: place["posed"](model(p), bones) for p in PIECES}, bones)
    for piece in args.only.split(","):
        base = os.path.join(args.outdir, "arm", "SapperTorso.nif") if piece == "body" else shoulder_lamp(pa, os.path.join(args.outdir, "arm", "SapperHelmet.nif"), bones) if piece == "helmet" else model(piece)
        write("hat" if piece == "helmet" else piece, base, os.path.join(args.outdir, "Sapper%s.nif" % PIECES[piece]), on[piece], [], bones)
        if piece in ("larm", "rarm"):
            jugg["first_person"](os.path.join(pa, "mods", "pa_t51_%s_1st.nif" % piece), os.path.join(args.outdir, "Sapper%s_1st.nif" % PIECES[piece]))


if __name__ == "__main__":
    main()
