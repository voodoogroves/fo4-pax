#!/usr/bin/env python3
"""Mock up the Raider set's second round of junk. Standard library only.

  python3 -I placeextras.py MESHES OUTDIR

An alarm clock and a baseball glove behind the right shoulder's wire fence, a dog food bowl and a
lunchbox behind the left one, a pot lid and a chained toaster on the backs of the calves, a "Dead
End" road sign on the left thigh, and the street sign moved from that thigh to strap the Power Fist cuff to the left forearm. MESHES holds what placeharness.py,
placerack.py, placehelm.py and placeram.py ask for, plus props/{dogbowl, baseballglove,
prewar_toaster}.nif, setdressing/alarmclock/alarmclock.nif,
setdressing/lunchboxkids/lunchboxkids01.nif, setdressing/signage/roadsigns/signroad_deadend_nopost01.nif and
setdressing/playerhouse/playerhouse_potssaucelarge01lid.nif. Writes extras_<view>.png. The wire
fence is drawn as lines so that what sits behind it shows. Model coordinates: X to the wearer's
right, Y forward, Z up. Previews only: no game model is written. The pictures are derived from game
files: keep them out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
harness, rack, helm, ram = (runpy.run_path(os.path.join(HERE, "place%s.py" % n))
                            for n in ("harness", "rack", "helm", "ram"))
place, nifpreview, render, model = (harness[n] for n in ("place", "nifpreview", "render", "model"))
unit, cross, segment = harness["unit"], harness["cross"], harness["segment"]

# Preview colours (nifpreview part numbers): new items bright, today's junk muted.
# placeharness.fit() subdivides and beats to the surface anything in its sign colours (1 and 7), so
# NEW must be neither: with 7 each calf item became hundreds of thousands of triangles.
NEW, NEW_SIGN, OLD, WIRE, SUIT = 8, 4, 9, 2, 10
if NEW in (harness["SIGN"], harness["STREET"]):
    raise SystemExit("NEW must not be one of the harness's sign colours")

FENCE_PART, PLATE_PART = 4, 0       # which loose part of each arm is the wire fence, and the plate
# Behind the fences: arm, model, the model's facing and up axes, size, which spot of the gap (0 is
# the roomiest, 1 the next roomiest well away from it, 2 the roomiest low enough to be seen through
# the side of the fence), how far it has slid down from there, and how crooked it sits (degrees).
SHOULDER = (
    ("rarm", "setdressing/alarmclock/alarmclock", (0, -1, 0), (0, 0, 1), 11.0, 0, 4.0, 24.0),
    ("rarm", "props/baseballglove", (-1, 0, 0), (0, 0, 1), 9.5, 1, 5.0, -38.0),
    ("larm", "props/dogbowl", (0, 0, 1), (0, 1, 0), 14.5, 2, 3.0, -21.0),
    ("larm", "setdressing/lunchboxkids/lunchboxkids01", (0, -1, 0), (0, 0, 1), 8.5, 0, 7.5, 31.0),
)
# The alarm clock lies on the plate. A pillow sits further down the shoulder, under the fence: model,
# its facing and up axes, size, the spot it lies at, and how crooked; then how deep the clock is.
PILLOW = ("setdressing/mattress/pillowstatic01", (0, 0, 1), (0, 1, 0), 14.0, (33.5, -5.0, 135.0), 74.0)
CLOCK_DEEP, PILLOW_FLAT = 3.9, 0.8
# Shoulder items bent to the plate: how much each flattens, and the spot it lies at.
MOULDED = {"baseballglove": (0.75, (31.0, 1.5, 141.5)),
           "dogbowl": (1.0, (-36.0, -3.0, 133.5))}
# On the calves, as placeharness.PIECES entries: slid out backwards from inside each leg.
CALVES = (
    (NEW, "setdressing/playerhouse/playerhouse_potssaucelarge01lid", (0, 0, 1), (0, 1, 0),
     (15.0, -4.0, 31.0), (0.25, -0.93, 0.27), (0.0, 0.0, 1.0), 15.0, -0.1, ((0.0, 0.0),), (), None),
    (NEW, "props/prewar_toaster", (1, 0, 0), (0, 0, 1),
     (-15.0, -4.0, 39.0), (-0.2, -0.98, 0.0), (0.42, 0.0, 1.0), 15.0, 1.5, (), (), "chain"),   # high and tipped
)
CUTS = {"DEADEND": 4, "STRAP": 3}      # times each triangle of a bent sheet is cut in four
# On the left upper thigh: a road sign wrapped onto the leg. Model, size across, the height of its
# middle, the way it faces (degrees from straight ahead toward the wearer's left), and how crooked.
THIGH = ("setdressing/signage/roadsigns/signroad_deadend_nopost01", 19.0, 75.0, 22.0, 20.0)
CUTS = {"DEADEND": 4, "STRAP": 3}      # times each triangle of a bent sheet is cut in four
SIGN_AT, SIGN_SIZE = 12.0, 34.0       # along the left forearm (the cuff's place), and length
LOW_SPOT = 141.0                      # height under which a shoulder item shows from the side


def sub(a, b):
    return tuple(a[k] - b[k] for k in range(3))


def dot(a, b):
    return sum(a[k] * b[k] for k in range(3))


def samples(q, tris, n=4):
    out = []
    for t in tris:
        a, b, c = (q["verts"][i] for i in t)
        out += [tuple(a[k] + (b[k] - a[k]) * i / n + (c[k] - a[k]) * j / n for k in range(3))
                for i in range(n + 1) for j in range(n + 1 - i)]
    return out


def gaps(shape):
    """Spots between the fence and the plate: (room, middle, way out), the roomiest first."""
    groups = nifpreview["loose_parts"](shape)
    plate = samples(shape, groups[PLATE_PART])
    spots = []
    for f in samples(shape, groups[FENCE_PART], 3):
        near = min(plate, key=lambda p: math.dist(p, f))
        room = math.dist(near, f)
        if room > 1.0:
            spots.append((room, tuple((f[k] + near[k]) / 2 for k in range(3)), unit(sub(f, near))))
    first = max(spots)
    apart = [s for s in spots if math.dist(s[1], first[1]) > 9.0]
    return first, max(apart), max(s for s in spots if s[1][2] < LOW_SPOT)


def basis(out, crooked):
    """Right and up for something facing `out`, rolled `crooked` degrees from upright."""
    u = unit(tuple((0.0, 0.0, 1.0)[k] - out[k] * out[2] for k in range(3)))
    r = cross(u, out)
    c, s = math.cos(math.radians(crooked)), math.sin(math.radians(crooked))
    return tuple(r[k] * c + u[k] * s for k in range(3)), tuple(u[k] * c - r[k] * s for k in range(3))


def solve(rows, wanted):
    """Least squares: the weights that best make each row's sum equal its wanted value."""
    n = len(rows[0])
    table = [[sum(q[i] * q[j] for q in rows) for j in range(n)] + [sum(q[i] * w for q, w in zip(rows, wanted))]
             for i in range(n)]
    for i in range(n):
        best = max(range(i, n), key=lambda k: abs(table[k][i]))
        table[i], table[best] = table[best], table[i]
        for k in range(n):
            if k != i:
                f = table[k][i] / table[i][i]
                table[k] = [a - f * b for a, b in zip(table[k], table[i])]
    return [table[i][n] / table[i][i] for i in range(n)]


def moulded(shape, shapes, world, centre, out, crooked, size, squash):
    """`world` bent so the item's back lies along the plate under it, flattened by `squash`."""
    r, u = basis(out, crooked)
    local = lambda p: tuple(dot(sub(p, centre), axis) for axis in (r, u, out))
    plate = [local(p) for p in samples(shape, nifpreview["loose_parts"](shape)[PLATE_PART], 6)]
    plate = [p for p in plate if math.hypot(p[0], p[1]) < size * 0.7 and -9.0 < p[2] < 4.0]
    terms = lambda x, y: (1.0, x, y, x * x, x * y, y * y)      # a smooth dish fitted to the plate
    weights = solve([terms(x, y) for x, y, _ in plate], [z for _, _, z in plate])
    span = [(min(p[k] for p in plate), max(p[k] for p in plate)) for k in (0, 1, 2)]

    def high(x, y):                       # never carried past the plate that was measured
        x, y = max(span[0][0], min(span[0][1], x)), max(span[1][0], min(span[1][1], y))
        return max(span[2][0], min(span[2][1], sum(w * t for w, t in zip(weights, terms(x, y)))))
    misses = sorted(z - high(x, y) for x, y, z in plate)
    above = misses[int((len(misses) - 1) * 0.9)]              # clear of all but the sharpest bumps
    back = min(local(world(v))[2] for q in shapes for v in q["verts"])

    def bent(v):
        x, y, z = local(world(v))
        h = high(x, y) + above + (z - back) * squash
        return tuple(centre[k] + r[k] * x + u[k] * y + out[k] * h for k in range(3))
    return bent


def stand(meshes, path, face, up, size, centre, out, crooked=0.0):
    """A model sized to `size` across, its face turned `out` at `centre`, rolled `crooked` degrees
    from upright."""
    shapes = model(meshes, path)
    used = [s["verts"][i] for s in shapes for t in s["tris"] for i in t]
    low = [min(v[k] for v in used) for k in range(3)]
    high = [max(v[k] for v in used) for k in range(3)]
    middle = [(a + b) / 2 for a, b in zip(low, high)]
    scale = size / max(high[k] - low[k] for k in range(3))
    across = cross(up, face)
    r, u = basis(out, crooked)

    def world(v):
        d = sub(v, middle)
        x, y, z = (scale * dot(d, axis) for axis in (across, up, face))
        return tuple(centre[k] + r[k] * x + u[k] * y + out[k] * z for k in range(3))
    return shapes, world


def wrapping(points, gap, window=3):
    """A smooth way round a limb. `points` are (across, out) from its axis. Returns a function of
    the distance round from straight out (positive toward across): the angle there, and how far
    from the axis a sheet lies, `gap` clear of what is under it."""
    step = math.radians(4)
    reach = {}
    for a, o in points:
        k = round(math.atan2(a, o) / step)
        reach[k] = max(reach.get(k, 0.0), math.hypot(a, o))

    def radius(angle):
        def widest(at):                         # the farthest point within `window` steps either side
            near = [reach[k] for k in range(round(at / step) - window, round(at / step) + window + 1)
                    if k in reach]
            return max(near) if near else None
        found = [w for w in (widest(angle + n * step) for n in range(-window, window + 1)) if w is not None]
        if not found:                           # nothing that way: as far out as the nearest side
            found = [reach[min(reach, key=lambda k: abs(k - angle / step))]]
        return sum(found) / len(found) + gap

    def at(distance):
        angle, left, way = 0.0, abs(distance), 1.0 if distance >= 0 else -1.0
        while left > 0:
            move = min(left, 0.5)
            angle += way * move / radius(angle)
            left -= move
        return angle, radius(angle)
    return at


def thigh_sign(meshes, bones):
    """The road sign wrapped onto the upper left thigh: shapes, placing, and its two bolts."""
    path, size, height, facing, crooked = THIGH
    pa = os.path.join(meshes, "actors/powerarmor/characterassets/mods/pa_raider_lleg.nif")
    near = []
    for q in place["posed"](pa, bones):
        near += [p for p in samples(q, q["tris"], 5) if abs(p[2] - height) < size * 0.6]
    low, high = [min(p[k] for p in near) for k in (0, 1)], [max(p[k] for p in near) for k in (0, 1)]
    axis = ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2)
    heading = math.radians(facing)              # from +Y toward the wearer's left (-X)

    def turned(p):                              # (across, out) as seen from the facing direction
        dx, dy = p[0] - axis[0], p[1] - axis[1]
        return (-dx * math.cos(heading) - dy * math.sin(heading),
                -dx * math.sin(heading) + dy * math.cos(heading))
    # One way round for each height band, so the sheet follows the leg's taper.
    bands = {}
    for z in range(int(height - size), int(height + size) + 1, 3):
        pts = [turned(p) for p in near if abs(p[2] - z) < 3.0]
        if pts:
            bands[z] = wrapping(pts, 0.5)
    shapes = model(meshes, path)
    used = [v for q in shapes for v in q["verts"]]
    middle = [(min(v[k] for v in used) + max(v[k] for v in used)) / 2 for k in range(3)]
    scale = size / max(max(v[k] for v in used) - min(v[k] for v in used) for k in (0, 1))
    c, n = math.cos(math.radians(crooked)), math.sin(math.radians(crooked))

    def world(v):
        x, y = (v[0] - middle[0]) * scale, (v[1] - middle[1]) * scale
        x, y = x * c - y * n, x * n + y * c
        z = height + y
        low_z, high_z = max([k for k in bands if k <= z] or [min(bands)]), min([k for k in bands if k >= z] or [max(bands)])
        t = (z - low_z) / (high_z - low_z) if high_z > low_z else 0.0
        (a0, r0), (a1, r1) = bands[low_z](x), bands[high_z](x)
        angle, r = a0 + (a1 - a0) * t, r0 + (r1 - r0) * t + (v[2] - middle[2]) * scale
        across, out = r * math.sin(angle), r * math.cos(angle)
        return (axis[0] - across * math.cos(heading) - out * math.sin(heading),
                axis[1] - across * math.sin(heading) + out * math.cos(heading), z)
    bolts = []
    reach = max(v[1] for v in used) - middle[1]
    for end in (-0.72, 0.72):
        at = (middle[0], middle[1] + reach * end, middle[2])
        spot, higher = world(at), world((at[0], at[1], at[2] + 1.0 / scale))
        bolts.append(harness["prism"](spot, unit(sub(higher, spot)), 1.0, 0.9))
    return shapes, world, bolts


def settle(shape, centre, drop):
    """The spot `drop` lower than `centre`, back in the gap there: (middle, way out)."""
    groups = nifpreview["loose_parts"](shape)
    want = (centre[0], centre[1], centre[2] - drop)
    f = min(samples(shape, groups[FENCE_PART], 3), key=lambda p: math.dist(p, want))
    near = min(samples(shape, groups[PLATE_PART]), key=lambda p: math.dist(p, f))
    return tuple(f[k] + (near[k] - f[k]) * 0.55 for k in range(3)), unit(sub(f, near))


def strap_sign(meshes, bones):
    """The street sign bent over the left forearm across the cuff: the ram it holds down, the sign's
    model path and shapes, and where each model point goes."""
    points = ram["arm"](meshes, bones, "L")[1]
    parts = ram["ram"](meshes, points)
    near = list(points)
    for _, q in parts:
        near += samples(q, q["tris"], 3)
    piece = next(p for p in harness["PIECES"] if p[0] == harness["STREET"])
    shape = model(meshes, piece[1])[0]
    verts, tris = [tuple(v) for v in shape["verts"]], list(shape["tris"])
    for _ in range(3):
        mids, cut = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in mids:
                mids[key] = len(verts)
                verts.append(tuple((verts[a][k] + verts[b][k]) / 2 for k in range(3)))
            return mids[key]
        for a, b, c in tris:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            cut += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        tris = cut
    used = [verts[i] for t in tris for i in t]
    middle = [(min(v[k] for v in used) + max(v[k] for v in used)) / 2 for k in range(3)]
    face = min(v[1] for v in used)              # the lettered face, turned outward
    scale = SIGN_SIZE / (max(v[0] for v in used) - min(v[0] for v in used))
    width = (max(v[2] for v in used) - min(v[2] for v in used)) * scale
    slab = [(p[1], -p[2]) for p in near    # the ram rides the -Z side
             if abs(p[0] - SIGN_AT) < width / 2 + 0.5]
    way = wrapping(slab, 0.0, window=1)

    def world(v):                       # forearm coordinates; the ram rides the -Z side
        across, along = (v[0] - middle[0]) * scale, (v[2] - middle[2]) * scale
        angle, r = way(across)
        r += (max(u[1] for u in used) - v[1]) * scale      # the board keeps its thickness
        return (SIGN_AT + along, r * math.sin(angle), -r * math.cos(angle))
    to_suit = lambda q: dict(q, verts=[place["to_model"](bones["LArm_ForeArm1"], v) for v in q["verts"]])
    ram_parts = [(OLD, to_suit(q)) for _, q in parts]
    whole = model(meshes, piece[1])
    return ram_parts, piece[1], whole, lambda v: place["to_model"](bones["LArm_ForeArm1"], world(v))


def finer(shapes, times):
    """The shapes with every triangle cut in four `times` over, so a sheet can bend."""
    out = []
    for shape in shapes:
        verts, tris = [tuple(v) for v in shape["verts"]], list(shape["tris"])
        for _ in range(times):
            mids, cut = {}, []

            def mid(a, b):
                key = (min(a, b), max(a, b))
                if key not in mids:
                    mids[key] = len(verts)
                    verts.append(tuple((verts[a][k] + verts[b][k]) / 2 for k in range(3)))
                return mids[key]
            for a, b, c in tris:
                ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
                cut += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
            tris = cut
        out.append(dict(shape, verts=verts, tris=tris))
    return out


def build(meshes, bones):
    """Everything new, by the armor piece that carries it ("left" and "right" legs, "bladed" and
    "brick" arms): {"jobs": [(label, bone, model path, shapes, where each model point goes)],
    "metal": {bone: [generated solids]}}. The model writer and the preview both use this."""
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    out = {piece: {"jobs": [], "metal": {}} for piece in ("left", "right", "bladed", "brick")}
    arms = {arm: place["posed"](os.path.join(pa, "mods/pa_raider_%s.nif" % arm), bones)[0]
            for arm in ("larm", "rarm")}
    spots = {arm: gaps(q) for arm, q in arms.items()}
    for arm, path, face, up, size, which, drop, crooked in SHOULDER:
        centre, way = settle(arms[arm], spots[arm][which][1], drop)
        shapes, world = stand(meshes, path, face, up, size, centre, way, crooked)
        piece, bone = ("bladed", "R_Pauldron") if arm == "rarm" else ("brick", "L_Pauldron")
        name = os.path.basename(path)
        groups = nifpreview["loose_parts"](arms[arm])

        def gap_at(spot):                       # the fence there, the plate under it, and the way out
            fence = min(samples(arms[arm], groups[FENCE_PART], 3), key=lambda p: math.dist(p, spot))
            plate = min(samples(arms[arm], groups[PLATE_PART]), key=lambda p: math.dist(p, fence))
            return plate, unit(sub(fence, plate))
        if name in MOULDED:
            squash, spot = MOULDED[name]
            plate, way = gap_at(spot)
            lying = tuple(plate[k] + way[k] * 1.5 for k in range(3))
            shapes, world = stand(meshes, path, face, up, size, lying, way, crooked)
            world = moulded(arms[arm], shapes, world, lying, way, crooked, size, squash)
            reach = [world(v) for q in shapes for v in q["verts"]]
            print(name, "spans %s to %s" % ([round(min(v[k] for v in reach)) for k in range(3)],
                                           [round(max(v[k] for v in reach)) for k in range(3)]))
        if name == "alarmclock":
            plate, way = gap_at(centre)
            lying = tuple(plate[k] + way[k] * (CLOCK_DEEP * 0.5 + 0.3) for k in range(3))
            shapes, world = stand(meshes, path, face, up, size, lying, way, crooked)
            soft, soft_face, soft_up, soft_size, spot, soft_roll = PILLOW
            plate, way = gap_at(spot)
            resting = tuple(plate[k] + way[k] * 1.2 for k in range(3))
            soft_shapes, soft_world = stand(meshes, soft, soft_face, soft_up, soft_size, resting, way, soft_roll)
            soft_world = moulded(arms[arm], soft_shapes, soft_world, resting, way, soft_roll, soft_size, PILLOW_FLAT)
            out[piece]["jobs"].append(("PILLOW", bone, soft, soft_shapes, soft_world))
            reach = [soft_world(v) for q in soft_shapes for v in q["verts"]]
            print("pillow spans %s to %s" % ([round(min(v[k] for v in reach)) for k in range(3)],
                                             [round(max(v[k] for v in reach)) for k in range(3)]))
        out[piece]["jobs"].append((os.path.basename(path).upper(), bone, path, shapes, world))
    leg_surface = harness["build"](meshes, bones)[0]
    surface = [p for _, (q, tris) in leg_surface for p in samples(q, tris, 3) if p[2] < 90]
    for entry, piece, bone in ((CALVES[0], "right", "RLeg_Calf"), (CALVES[1], "left", "LLeg_Calf")):
        mapping = []
        fitted = harness["fit"](entry, meshes, surface, mapping)
        solids = [q for c, q in fitted if c == harness["BOLT"]]
        if entry[11]:
            own = [p for p in fitted if p[0] == entry[0]]
            solids += [q for c, q in harness["wrap"](entry, own, surface) if c == harness["CHAIN"]]
        name = os.path.basename(entry[1]).upper()
        out[piece]["jobs"].append((name, bone, entry[1], model(meshes, entry[1]), mapping[0]))
        for _, q in (p for p in fitted if p[0] == entry[0]):
            out[piece].setdefault("over", []).extend(samples(q, q["tris"], 5))
        if solids:
            out[piece]["metal"][bone] = out[piece]["metal"].get(bone, []) + solids
    shapes, world, bolts = thigh_sign(meshes, bones)
    out["left"]["jobs"].append(("DEADEND", "LLeg_Thigh", THIGH[0], shapes, world))
    out["left"]["metal"]["LLeg_Thigh"] = bolts
    _, path, shapes, world = strap_sign(meshes, bones)
    out["brick"]["jobs"].append(("STRAP", "LArm_ForeArm1", path, shapes, world))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("outdir")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    # The suit, with each arm's wire fence turned into lines.
    suit = []
    for name in ("frame.nif",) + tuple("mods/pa_raider_%s.nif" % n for n in
                                       ("body", "helmet", "larm", "rarm", "lleg", "rleg")):
        for q in place["posed"](os.path.join(pa, name), bones):
            if not name.endswith(("_larm.nif", "_rarm.nif")):
                suit.append((SUIT, q))
                continue
            groups = nifpreview["loose_parts"](q)
            suit.append((SUIT, dict(q, tris=[t for i, g in enumerate(groups) if i != FENCE_PART for t in g])))
            edges = {tuple(sorted((t[i], t[(i + 1) % 3]))) for t in groups[FENCE_PART] for i in range(3)}
            suit += [(WIRE, segment(q["verts"][a], q["verts"][b], 0.18)) for a, b in edges
                     if math.dist(q["verts"][a], q["verts"][b]) > 0.05]
    junk = harness["build"](meshes, bones)[1]
    # Today's junk, without the street sign (and its bolts) on the thigh.
    kept = [(OLD, q) for c, q in junk if c != harness["STREET"]
            and not (c == harness["BOLT"] and all(v[0] < -6 and 50 < v[2] < 85 for v in q["verts"]))]
    kept += [(OLD, q) for _, q in rack["build"](meshes, bones)]
    new = [(OLD, q) for _, q in strap_sign(meshes, bones)[0]]
    for piece in build(meshes, bones).values():
        for label, _, _, shapes, world in piece["jobs"]:
            colour = NEW_SIGN if label == "STRAP" else NEW
            shapes = finer(shapes, CUTS.get(label, 0))
            new += [(colour, dict(q, verts=[world(v) for v in q["verts"]])) for q in shapes]
        new += [(harness["BOLT"], q) for solids in piece["metal"].values() for q in solids]
    helmet = helm["sign"](meshes, helm["shell_of"](meshes, bones))
    parts = suit + kept + new + [(OLD, pair[0]) for _, pair in helmet]
    os.makedirs(args.outdir, exist_ok=True)

    def view(name, keep):
        out = []
        for colour, q in parts:
            tris = [t for t in q["tris"] if all(keep(q["verts"][i]) for i in t)]
            if tris:
                out.append((colour, (q, tris)))
        render(out, 600, os.path.join(args.outdir, "extras_%s.png" % name))
        print("drawn", name, flush=True)

    view("suit", lambda v: True)
    view("rshoulder", lambda v: v[0] > 12 and v[2] > 112)
    view("lshoulder", lambda v: v[0] < -12 and v[2] > 112)
    view("larm", lambda v: v[0] < -14 and 72 < v[2] < 118)
    view("calves", lambda v: v[2] < 50)
    view("thigh", lambda v: v[0] < -1 and 45 < v[2] < 90)


if __name__ == "__main__":
    main()
