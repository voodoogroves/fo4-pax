#!/usr/bin/env python3
"""Pharos's second look: the lamp off center on the back, ship's lamps on the chest, no launchers and no scopes (flat colours; no game model is written).
writepharos.py and writepharossuit.py take B's placement, the clamps and the chest lamps from here, so a change here changes the real pieces.

  python3 -I mockup_pharoslamp.py A|B left|right [OUT.png] [--size 420]
  python3 -I mockup_pharoslamp.py --lantern             only print where the flame's middle is (X,Y,Z in suit space), for writebeacon.py

A: Far Harbor's hanging lantern (dlc03lightoillampon_hanging.nif, extracted by hand into work/pharos/lamps) on a short curved bracket.
B (owner's pick, 2026-12-30, left): today's pole and lantern room, leaning exactly as the canister it is clamped to. Both are clamped to the T-51's back canister on that side, clear of the entry valve
in the middle. Draft: docs/second-look.md, "Pharos". Coordinates: X to the wearer's right, Y forward, Z up.
The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import math
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
full = runpy.run_path(os.path.join(HERE, "mockup_pharosfull.py"))
N, PA, place, ph, cb, put, XYZ, Nif, all_parts = (full[k] for k in ("N", "PA", "place", "ph", "cb", "put", "XYZ", "Nif", "all_parts"))
norm, cross = cb["norm"], cb["cross"]
LANTERN = os.path.join(REPO, "work/pharos/lamps/meshes/dlc03/setdressing/dlc03lightoillampon_hanging.nif")
CAN = (8.4, -26.5, 5.0)                                  # the back canister: out from the middle, front to back, radius
HOOK, LANTERN_SCALE = (20.0, -30.0, 168.0), 0.62         # A: where the lantern hangs (out, y, z)
POLE_FOOT, POLE_SCALE = 92.0, 0.35                       # B
CAN_AT, CAN_LEAN = (8.4, -24.75, 128.0), 14.7            # the canister's middle, and its forward lean: circles fitted to its slices, z 122 to 134; no sideways lean
POLE_ROUND, POLE_GAP = 50.0, 7.6                         # the pole beside it: degrees round from straight out toward the back, and center to center
CHEST = ((8.5, 125.0, 1.35), (5.5, 116.0, 1.0))          # the chest lamps, one each side: out from the middle, z, size


SIDE = -1                                                # the wearer's left (owner, 2026-12-30)


def upright(side):
    """Where the pole stands before it leans: its (x, y)."""
    turn = math.radians(POLE_ROUND)
    return side * (CAN_AT[0] + POLE_GAP * math.cos(turn)), CAN_AT[1] - POLE_GAP * math.sin(turn)


def lean(v):
    """A point of the upright beacon, leaned with the canister."""
    c, n = math.cos(math.radians(CAN_LEAN)), math.sin(math.radians(CAN_LEAN))
    y, z = v[1] - CAN_AT[1], v[2] - CAN_AT[2]
    return v[0], CAN_AT[1] + y * c + z * n, CAN_AT[2] - y * n + z * c


def flame(side=SIDE):
    """The middle of the beacon's flame, in suit space."""
    return lean((*upright(side), POLE_FOOT + 95.0))


def ring(at, radius, thick, colour, sides=24, round_=8):
    """A clamp: a level round band about `at`, in the pole's copper ("made", as the gauges' rims)."""
    turn = lambda n, of: 2 * math.pi * n / of
    pts = [(at[0] + (radius + thick * math.cos(b)) * math.cos(a), at[1] + (radius + thick * math.cos(b)) * math.sin(a), at[2] + 2.0 * thick * math.sin(b))
           for a in (turn(i, sides) for i in range(sides + 1)) for b in (turn(j, round_) for j in range(round_ + 1))]
    ways = [norm((2 * math.cos(b) * math.cos(a), 2 * math.cos(b) * math.sin(a), math.sin(b))) for a in (turn(i, sides) for i in range(sides + 1)) for b in (turn(j, round_) for j in range(round_ + 1))]
    uvs = [(.02 + .13 * i / sides, .05 + .11 * j / round_) for i in range(sides + 1) for j in range(round_ + 1)]
    tris = []
    for i in range(sides):
        for j in range(round_):
            a = i * (round_ + 1) + j
            b, c, d = a + 1, a + round_ + 1, a + round_ + 2
            tris += [(a, b, c), (b, d, c)]
    return (colour, ({"verts": pts, "tris": tris, "weights": [], "bones": [], "made": ((ph["POLE"], "FogCondensorMesh:0"), uvs, ways)}, tris))


def lantern(side):
    out, (x, y, z) = [], HOOK
    x *= side
    for shape, tris in all_parts(Nif(LANTERN)):
        name = shape["name"]
        if name.startswith("GlowMesh"):                  # a halo card, not a part
            continue
        colour = "flame" if name.startswith(("flame", "LampGlow", "LampBody:1")) else "verdigris"
        out.append(put((shape, tris), N[colour], *XYZ, (LANTERN_SCALE,) * 3, (x, y, z), anchor=(0.0, 1.8, 0.0)))
    cx = side * CAN[0]
    foot = (cx, CAN[1] - CAN[2] - 0.8, 122.0)
    out.append(ph["tube"]([foot, (cx, foot[1] - 1.0, 156.0), (cx + side * 1.5, foot[1] - 1.0, 180.0), (x, y, z - 0.6)], 1.2, N["helmet"], steps=32))
    return out + [ring((cx, CAN[1], h), CAN[2] + 0.4, 0.7, N["helmet"]) for h in (125.0, 133.0)]


def beacon(side):
    x, y = upright(side)
    names = {ph["BRONZE"]: "helmet", ph["FLAME"]: "flame", ph["VANE"]: "verdigris"}
    out = []
    for c, (s, ts) in ph["pole"](POLE_SCALE, POLE_FOOT, y):
        if max(s["verts"][i][2] for t in ts for i in t) > full["POLE_END"]:
            pts = []
            for v in s["verts"]:                         # cut at the foot; what is pulled up to the cut also stays within the pole, or its wide base sticks out as a spike
                pull = min(1.0, 2.2 / (math.hypot(v[0], v[1] - y) or 1.0)) if v[2] < full["POLE_END"] else 1.0
                pts.append((x + v[0] * pull, y + (v[1] - y) * pull, max(v[2], full["POLE_END"])))
            out.append((N[names[c]], (dict(s, verts=pts), ts)))
    floor, k = POLE_FOOT + 86.0 * POLE_SCALE / 0.35, full["HOUSE_SCALE"]
    for n, part in enumerate(all_parts(Nif(full["HOUSE"]))):
        if n in full["HOUSE_PARTS"]:
            out.append(put(part, N["stone"], *XYZ, (k,) * 3, (x, y, floor - 1716 * k), anchor=(0.0, 0.0, 0.0)))
    return [(c, (dict(s, verts=[lean(v) for v in s["verts"]]), ts)) for c, (s, ts) in out] + clamps(side)      # built upright, then leaned as one piece with the canister


def clamps(side=SIDE):
    """The four bands that hold the pole to the canister, leaned."""
    (x, y), out = upright(side), []
    for h in (124.0, 132.0):
        for at, r in (((side * CAN_AT[0], CAN_AT[1], h), CAN[2] + 0.2), ((x, y, h), 2.4)):
            c, (s, ts) = ring(at, r, 0.7, N["helmet"])
            wears, uvs, ways = s["made"]
            zero = lean((0.0, 0.0, 0.0))
            ways = [tuple(a - b for a, b in zip(lean(w), zero)) for w in ways]
            out.append((c, (dict(s, verts=[lean(v) for v in s["verts"]], made=(wears, uvs, ways)), ts)))
    return out


def clearance(lamp, head, turns=range(-75, 76, 15)):
    """The smallest gap between the lamp and the helmet as the head turns, and at which turn."""
    part = [v for v in {q["verts"][i] for _, (q, ts) in lamp for t in ts for i in t} if v[2] < 164]
    best = (99.0, 0)
    for deg in turns:
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        cells = {}
        for v in {v for _, (q, _t) in head for v in q["verts"]}:
            p = (v[0] * c - (v[1] + 3.0) * s, v[0] * s + (v[1] + 3.0) * c - 3.0, v[2])
            if p[1] < -8.0:                              # only what faces the back can meet it
                cells.setdefault(tuple(int(k // 2) for k in p), p)
        best = min([best] + [(math.dist(a, b), deg) for a in part for b in cells.values()])
    return best


def chest_lamp(x, z, size, tris):
    """A round ship's lamp: a copper collar and a glowing dome standing square on the chest plate."""
    hits = []
    for a, b, c in tris:                                 # where a level line from the front meets the plate
        det = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(det) < 1e-9:
            continue
        m, n = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / det, ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / det
        if m >= 0 and n >= 0 and m + n <= 1:
            face = norm(cross([b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]))
            hits.append((a[1] + m * (b[1] - a[1]) + n * (c[1] - a[1]), tuple(k if face[1] > 0 else -k for k in face)))
    y, face = max(hits)
    out = norm((face[0], face[1] + 1.0, face[2]))        # halfway between the plate's slope and straight ahead
    up = (0.0, 0.0, 1.0)
    rim = ph["gauge"]("small", 2.6 * size, (x, y, z), up, out, height=1.6 * size)[1]
    right = norm(cross(up, out))
    top, sides, pts, faces, ways = cross(out, right), 20, [], [], []
    for i in range(6):
        c, n = math.cos(i * math.pi / 10), math.sin(i * math.pi / 10)
        r, h = 2.3 * size * math.cos(i * math.pi / 10), 1.4 * size + 1.3 * size * math.sin(i * math.pi / 10)
        for j in range(sides):
            a, b = r * math.cos(2 * math.pi * j / sides), r * math.sin(2 * math.pi * j / sides)
            pts.append(tuple((x, y, z)[k] + a * right[k] + b * top[k] + h * out[k] for k in range(3)))
            ways.append(norm(tuple(c * math.cos(2 * math.pi * j / sides) * right[k] + c * math.sin(2 * math.pi * j / sides) * top[k] + n * out[k] for k in range(3))))
    for i in range(0, 5 * sides, sides):
        for j in range(sides):
            a, b = i + j, i + (j + 1) % sides
            faces += [(a, b, a + sides), (b, b + sides, a + sides)]
    print("chest lamp at", (x, round(y, 1), z))
    return [(N["helmet"], rim), (N["flame"], ({"verts": pts, "tris": faces, "weights": [], "bones": [], "made": ((ph["POLE"], "BrightFilament:0"), [(0.5, 0.5)] * len(pts), ways)}, faces))]


def chest_lamps(body):
    """All four, on the posed T-51 body's shapes."""
    plate = [tuple(q["verts"][i] for i in t) for q in body for t in q["tris"]]
    return [p for x, z, size in CHEST for s in (-1, 1) for p in chest_lamp(s * x, z, size, plate)]


def main():
    if sys.argv[1:] == ["--lantern"]:
        return print("%.2f,%.2f,%.2f" % flame())
    ap = argparse.ArgumentParser()
    ap.add_argument("look", choices="AB")
    ap.add_argument("side", choices=("left", "right"))
    ap.add_argument("out", nargs="?")
    ap.add_argument("--size", type=int, default=420)
    ap.add_argument("--close", action="store_true", help="only the torso and the lamp")
    args = ap.parse_args()
    side = -1 if args.side == "left" else 1
    bones = place["skeleton"](PA + "skeleton.nif")
    body = place["posed"](PA + "mods/pa_t51_body.nif", bones)
    suit = [(N["bronze"], (q, q["tris"])) for q in body]
    for s in (-1, 1):
        arm, mounted = full["arm_parts"](s, bones, scopes=False)
        suit += [(N["bronze"], p) for p in arm] + mounted   # gauges and valve stay, scopes go
        suit += full["one_lamp"](s, bones, 1.0)
    for q in place["posed"](PA + "frame.nif", bones):    # from the hips up
        suit.append((N["frame"], (q, [t for t in q["tris"] if min(q["verts"][i][2] for i in t) > 72.0])))
    head, _ = full["diver_head"](bones)
    lamp = (lantern if args.look == "A" else beacon)(side)
    suit += head + [full["diver_tank"](bones)] + lamp
    suit += chest_lamps(body)
    reach = lambda v: math.hypot(v[0], v[1] + 3.0)       # from the line the head turns about
    low, high = min(v[2] for _, (q, _t) in head for v in q["verts"]), max(v[2] for _, (q, _t) in head for v in q["verts"])
    pts = [q["verts"][i] for _, (q, ts) in lamp for t in ts for i in t]
    print("lamp top z %.0f; helmet top %.0f, reaches %.1f from its turning line; nearest lamp part at that height %.1f" % (
        max(v[2] for v in pts), high, max(reach(v) for _, (q, _t) in head for v in q["verts"]), min((reach(v) for v in pts if low + 8 < v[2] < high), default=99)))
    print("nearest the helmet as the head turns: %.1f units, at %d degrees" % clearance(lamp[:-4] if args.look == "B" else lamp[:-2], head))      # without the clamps: they hug the canister, which sits as close itself
    if args.close:                                       # only the back plate and the lamp, large, to see whether they lean alike
        suit = [(N["bronze"], (q, q["tris"])) for q in body] + lamp
    cb["COLOURS"][:] = full["PALETTE"]
    up = (0, 0, 1)
    cb["nifpreview"]["VIEWS"][:] = [("front", (0, -1, 0), up), ("front left", (1, -1.1, -0.2), up), ("wearer's left", (1, 0, 0), up),
                                    ("back", (0, 1, 0), up), ("game camera", (-0.35, 1, -0.2), up), ("front right", (-1, -1.1, -0.2), up)]
    out = args.out or os.path.join(REPO, "work/renders/pharos-second/lamp_%s_%s%s.png" % (args.look, args.side, "_close" if args.close else ""))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    cb["render"](suit, args.size, out)


if __name__ == "__main__":
    main()
