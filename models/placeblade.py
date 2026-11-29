#!/usr/bin/env python3
"""Mock up the Scrappy bladed right arm: one ritual blade over heavy raider armor's bladed plate.

  python3 -I placeblade.py MESHES OUTDIR

MESHES holds these, extracted with baunpack from "Fallout4 - Meshes.ba2" (paths start meshes/ or
at the folders below):
  actors/powerarmor/characterassets/{skeleton.nif, frame.nif, mods/pa_raider_rarm.nif}
  actors/character/characterassets/skeleton.nif
  armor/raiderheavy02/heavyarmsr_2.nif
  weapons/machete/sacrificalblade.nif

The plate with its two blades and bolts is carried from the human right forearm to the power
armor's, enlarged and set on the back of the arm; one ritual blade runs down the middle past the
knuckles, standing on the plate and bolted flat to the big fin; a single turn of chain binds the
plate to the arm. Writes blade_arm.png. Right forearm coordinates: X
toward the hand (hand joint 27), Y across the knuckles, Z out of the back of the hand. Previews
only: no game model is written. The picture is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ram = runpy.run_path(os.path.join(HERE, "placeram.py"))
harness = runpy.run_path(os.path.join(HERE, "placeharness.py"))
claws, place, nifpreview = ram["claws"], ram["place"], ram["nifpreview"]
Nif, render, moved, top_of = ram["Nif"], ram["render"], ram["moved"], ram["top_of"]

# Preview colours (nifpreview part numbers).
TOOTH, PLATE, FIN, BOLT, CHAIN, SUIT = 1, 3, 5, 9, 7, 10
ROLL = 13.0                    # degrees round the arm to the right hand's knuckle line
PLATE_SHAPE = "ArmsHeavy_R_2:0"
PLATE_BOX = (2.5, 24.0, 2.8)   # a loose part belongs to the forearm assembly: x from, to, lowest z
GROW, START, SINK = 1.34, 3.0, 1.0     # plate size, where it begins along the arm, how deep it sits
BLADE_SIZE, TIP, PITCH = 1.0, 51.0, 8.0   # the Tooth: size, where its tip ends, droop past the plate
CHAIN_AT, CHAIN_LEAN = 21.0, 2.0
# First person, where the arm fills the view and its vanilla model is only a slim forearm ending
# before the wrist: everything is fitted to that model; a smaller plate, a smaller blade ending about
# at the knuckles, the plate's tall fins cut down (heights above FIN_FROM, in the human arm's units,
# are squeezed) and no chain.
FIRST = {"BLADE_SIZE": 0.62, "TIP": 38.0, "PITCH": 10.0, "GROW": 1.0, "START": 1.0, "GAP_END": 19}
GAP_END = 28                   # how far along the arm there is armor to rest the plate on
FIN_FROM, FIN_KEEP = 9.6, 0.4
BOLTS_AT, BOLT_UP = (13.0, 18.0), 2.2  # the blade's two bolts: along the arm, and above the plate


def plate(meshes, human, top, info):
    """The bladed plate's loose parts, in the mount's level forearm coordinates."""
    shape = next(s for s in place["posed"](os.path.join(meshes, "armor/raiderheavy02/heavyarmsr_2.nif"), human)
                 if s["name"] == PLATE_SHAPE)
    local = [place["to_bone"](human["RArm_ForeArm1"], v) for v in shape["verts"]]
    groups = []
    for g in nifpreview["loose_parts"](shape):
        own = [local[i] for t in g for i in t]
        if (min(p[0] for p in own) >= PLATE_BOX[0] and max(p[0] for p in own) <= PLATE_BOX[1]
                and min(p[2] for p in own) >= PLATE_BOX[2]):
            xs = max(p[0] for p in own) - min(p[0] for p in own)
            high = max(p[2] for p in own)
            kind = BOLT if len(g) < 30 else FIN if high > 9.5 or (xs > 14 and len(own) < 240 and
                                                                  max(p[1] for p in own) - min(p[1] for p in own) < 3.0) else PLATE
            groups.append((kind, g, own))
    if not any(k == PLATE for k, _, _ in groups):
        raise SystemExit("FAIL: no plate found on the heavy raider arm")
    keep = FIN_KEEP if info.get("first") else 1.0
    low_fin = lambda z: z if z <= FIN_FROM else FIN_FROM + (z - FIN_FROM) * keep
    grow = lambda p: (START + (p[0] - PLATE_BOX[0]) * GROW, p[1] * GROW, low_fin(p[2]) * GROW)
    # Drop the plate until its middle strip rests on the arm.
    base = [grow(p) for kind, _, own in groups if kind == PLATE for p in own]
    gaps = []
    for x in range(int(min(p[0] for p in base)) + 2, GAP_END, 2):
        under = [p[2] for p in base if abs(p[0] - x) < 2.0 and abs(p[1]) < 4.0]
        if under:
            gaps.append((x, top(x) - min(under)))
    # Tilted as well as lowered: the straight line that best fits the gaps along the arm.
    n = len(gaps)
    mx, mg = sum(x for x, _ in gaps) / n, sum(g for _, g in gaps) / n
    tilt = sum((x - mx) * (g - mg) for x, g in gaps) / sum((x - mx) ** 2 for x, _ in gaps)
    lift = lambda x: mg + tilt * (x - mx) - SINK
    index = {i: local[i] for i in range(len(local))}

    def fn(p):
        q = grow(p)
        return (q[0], q[1], q[2] + lift(q[0]))
    posed = dict(shape, verts=[index[i] for i in range(len(local))])
    # For a model writer: the plate's triangles and where a posed model point of it ends up.
    info["plate"] = ([t for _, g, _ in groups for t in g],
                     lambda v: fn(place["to_bone"](human["RArm_ForeArm1"], v)))
    return [(kind, moved(posed, g, fn)) for kind, g, _ in groups]


def line_fit(points):
    n = len(points)
    mx, my = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    slope = sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)
    return lambda x: my + slope * (x - mx)


def samples(q, cuts=6):
    """Points spread over a part's triangles."""
    out = []
    for t in q["tris"]:
        a, b, c = (q["verts"][i] for i in t)
        out += [tuple(a[k] + (b[k] - a[k]) * i / cuts + (c[k] - a[k]) * j / cuts for k in range(3))
                for i in range(cuts + 1) for j in range(cuts + 1 - i)]
    return out


def tooth(meshes, surface, mounted, info):
    """The ritual blade standing on the plate, flat against the big fin and bolted through it."""
    shape = claws["shape_of"](os.path.join(meshes, "weapons/machete/sacrificalblade.nif"), "SacrificalBlade:0")
    ys = [v[1] for v in shape["verts"]]
    start = TIP - BLADE_SIZE * (max(ys) - min(ys))
    near = [v for v in shape["verts"] if v[1] < min(ys) + 6]
    middle = (min(v[0] for v in near) + max(v[0] for v in near)) / 2
    thick = BLADE_SIZE * (max(v[2] for v in shape["verts"]) - min(v[2] for v in shape["verts"]))
    plates = [p for k, q in mounted if k == PLATE for p in samples(q)]
    tall = max((q for k, q in mounted if k == FIN), key=lambda q: max(v[2] for v in q["verts"]))
    fin = samples(tall, 10)
    # The plate's top along the middle, as a straight line the blade lies along.
    tops = []
    for x in range(int(min(p[0] for p in plates)) + 1, int(max(p[0] for p in plates)), 2):
        under = [p[2] for p in plates if abs(p[0] - x) < 1.2 and abs(p[1]) < 3.0]
        if under:
            tops.append((x, max(under)))
    deck = line_fit(tops)

    def flat(p):
        return (start + BLADE_SIZE * (p[1] - min(ys)), BLADE_SIZE * p[2], BLADE_SIZE * (p[0] - middle))
    low = min(flat(v)[2] for v in near)

    def height(x):                 # the lower edge's root rests on the plate, then runs on past it
        return deck(x) - low - 0.4
    # No lower over the hand than clears it.
    short = max([top_of(surface, x - 1.5, x + 1.5, 4.0) + 0.6 - (z + height(x))
                 for x, _, z in map(flat, shape["verts"]) if 27.0 <= x <= 42.0] + [0.0])
    # Against the big fin's inner face, where the two overlap.
    side = 1.0 if sum(p[1] for p in fin) / len(fin) < 0 else -1.0
    bolt_x = [x for x in BOLTS_AT]
    face = []
    for x in bolt_x:
        at = [p[1] for p in fin if abs(p[0] - x) < 1.5 and abs(p[2] - (deck(x) + BOLT_UP)) < 1.8]
        if not at:
            raise SystemExit("FAIL: the big fin does not reach a blade bolt at %.0f" % x)
        face.append(max(at) if side > 0 else min(at))
    along_y = line_fit(list(zip(bolt_x, face)))

    def fn(p):
        x, y, z = flat(p)
        lean = along_y(min(max(x, bolt_x[0]), bolt_x[-1]))
        return (x, lean + side * thick / 2 + y, z + height(x) + short * min(1.0, max(0.0, x - 22.0) / 6.0))
    info["tooth"] = (shape["tris"], fn)
    info["bolts"] = []
    out = [(TOOTH, moved(shape, shape["tris"], fn))]
    for x in bolt_x:
        spot = (x, along_y(x) + side * (thick - 0.2), deck(x) + BOLT_UP)
        info["bolts"].append(harness["prism"](spot, (0.0, side, 0.0), 1.1, 0.9))
        out.append((BOLT, info["bolts"][-1]))
    return out


def chain(solid):
    """One turn of chain, slightly slanted, drawn tight round the arm and the plate."""
    line = harness["loop"]([(p[1], p[2]) for p in solid if abs(p[0] - CHAIN_AT) < 1.4])
    cy = sum(y for y, _ in line) / len(line)
    cz = sum(z for _, z in line) / len(line)
    path = []
    for y, z in line:
        r = math.hypot(y - cy, z - cz) or 1.0
        path.append((CHAIN_AT + CHAIN_LEAN * (y - cy) / r, y + 0.25 * (y - cy) / r, z + 0.25 * (z - cz) / r))
    out = []
    for n, (point, d) in enumerate(harness["along"](path, 2.3)):
        out += [(CHAIN, q) for q in harness["link"](point, d, n % 2 == 0)]
    return out


def build(meshes, info=None):
    """The suit arm's shapes and the weapon's parts, in right forearm coordinates. info, if given,
    is filled for a model writer: "plate" and "tooth" (triangles, placing), "bolts" and "chain"
    (generated solids), all before the final roll, and "roll"."""
    info = {} if info is None else info
    globals().update(FIRST if info.get("first") else {})      # one build per process
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    human = place["skeleton"](os.path.join(meshes, "actors/character/characterassets/skeleton.nif"))
    if info.get("first"):
        arm = place["posed"](os.path.join(pa, "mods/pa_raider_rarm_1st.nif"), bones)
        arm = [moved(q, q["tris"], lambda p: place["to_bone"](bones["RArm_ForeArm1"], p)) for q in arm]
        points = [p for q in arm for p in samples(q, 4)]
    else:
        arm, points = ram["arm"](meshes, bones, "R")
    c, s = math.cos(math.radians(ROLL)), math.sin(math.radians(ROLL))
    level = [(x, y * c + z * s, z * c - y * s) for x, y, z in points]
    top = lambda x: top_of(level, x - 1.2, x + 1.2, 5.0)
    parts = plate(meshes, human, top, info)
    # The chain is drawn over the arm and plate only, so it passes through the fins and under the blade.
    solid = list(level)
    for k, q in parts:
        if k == PLATE:
            solid += samples(q, 3)
    parts += tooth(meshes, level, parts, info)
    links = [] if info.get("first") else chain(solid)
    info["chain"] = [q for _, q in links]
    parts += links
    roll = lambda p: (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)
    info["roll"] = roll
    return arm, [(k, moved(q, q["tris"], roll)) for k, q in parts]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("outdir")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    arm, parts = build(meshes)
    os.makedirs(args.outdir, exist_ok=True)
    render([(SUIT, (q, q["tris"])) for q in arm] + [(k, (q, q["tris"])) for k, q in parts], 600,
           os.path.join(args.outdir, "blade_arm.png"))
    tip = max(p[0] for k, q in parts if k == TOOTH for p in q["verts"])
    print("drawn: %d plate pieces, tooth tip %.1f along the arm (fingertips about 41)"
          % (sum(k in (PLATE, FIN, BOLT) for k, _ in parts), tip))


if __name__ == "__main__":
    main()
