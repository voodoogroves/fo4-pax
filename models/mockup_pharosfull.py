#!/usr/bin/env python3
"""Mock up the whole Pharos suit (flat colours; no game model is written). Standard library only.

  python3 -I mockup_pharosfull.py [OUT.png] [--pole 0.35] [--rise -15] [--lean DEG] [--lamp 1.0] [--no-tank] [--size 480]

T-51 with the diver helmet, launcher tubes, the beacon (the Fog Condenser's pole with the lighthouse's lantern room),
diver tank and running lights of mockup_pharos.py, the scopes of mockup_pharossights.py and the legs of
mockup_pharoslegs.py. The beacon leans forward as the launcher tubes do
(measured from them; --lean overrides) and stands just clear of the helmet; --rise lowers (negative) or raises it.
One lamp a side and gauges on the left forearm (owner, 2026-12-25).
The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sights = runpy.run_path(os.path.join(HERE, "mockup_pharossights.py"))
legs = runpy.run_path(os.path.join(HERE, "mockup_pharoslegs.py"))
ph, cb = sights["ph"], sights["cb"]
place, PA, all_parts, Nif, put = (cb[k] for k in ("place", "PA", "all_parts", "Nif", "put"))
HOUSE = os.path.join(REPO, "work/pharos/housing/meshes/architecture/unique/lighthouse/lighthouse01.nif")
HOUSE_SCALE, HOUSE_PARTS = 0.038, (0, 1, 5)              # as writepharos.py, played 2026-12-23
POLE_END = 119.0                                         # the pole stops between the launcher housings
LAMP_AT, LAMP_SIZE = (26.0, -6.0), 1.0                    # the running lights: out from the middle and front to back, on top of the pad
XYZ = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
PALETTE = [("bronze", (150, 112, 62)), ("frame", (62, 62, 66)), ("helmet", (176, 134, 66)), ("verdigris", (88, 158, 138)),
           ("flame", (255, 214, 90)), ("port", (225, 40, 36)), ("starboard", (40, 200, 80)), ("iron", (52, 56, 62)),
           ("rope", (214, 190, 140)), ("buoy", (225, 95, 45)), ("stone", (196, 190, 176)), ("glow", (70, 200, 165))]
N = {name: i + 1 for i, (name, _) in enumerate(PALETTE)}


def recolour(parts, names):
    """Parts from another mockup, whose colour numbers mean something else there."""
    return [(N[names[c]], p) for c, p in parts]


def tube_lean(launchers):
    """How far the launcher tubes lean forward, in degrees: the mean direction of their long, nearly upright edges."""
    y = z = 0.0
    for c, (s, ts) in launchers:
        if c != ph["CHROME"]:
            continue
        vs = s["verts"]
        tall = max(vs[i][2] for t in ts for i in t) - min(vs[i][2] for t in ts for i in t)
        for t in ts:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                d = [vs[b][k] - vs[a][k] for k in range(3)]
                if abs(d[2]) > 0.4 * tall and abs(d[0]) < 1.0:   # along the tube, not a diagonal across a face
                    sign = 1 if d[2] > 0 else -1
                    y, z = y + sign * d[1], z + sign * d[2]
    return math.degrees(math.atan2(y, z))


def tilt(part, deg, y, z):
    """Lean a part forward about the level left-right line through (y, z)."""
    s, ts = part
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (dict(s, verts=[(v[0], y + (v[1] - y) * c + (v[2] - z) * n, z - (v[1] - y) * n + (v[2] - z) * c) for v in s["verts"]]), ts)


def one_lamp(side, bones, scale):
    """A running light: a small dome in the side's colour in a copper collar (as the gauges' rims), seated on top of the shoulder pad at its middle.
    The Tesla lamp it replaces stood off the end of the shoulder, forward (owner, 2026-12-25)."""
    norm, cross = cb["norm"], cb["cross"]
    x, y = side * LAMP_AT[0], LAMP_AT[1]
    hits = []                                              # where a plumb line through (x, y) meets the pad
    for q in place["posed"](PA + "mods/pa_t51_%s.nif" % ("larm" if side < 0 else "rarm"), bones):
        for t in q["tris"]:
            a, b, c = (q["verts"][i] for i in t)
            u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
            det = u[0] * v[1] - v[0] * u[1]
            if abs(det) > 1e-9:
                m, n = ((x - a[0]) * v[1] - v[0] * (y - a[1])) / det, (u[0] * (y - a[1]) - (x - a[0]) * u[1]) / det
                if m >= 0 and n >= 0 and m + n <= 1:
                    hits.append((a[2] + m * u[2] + n * v[2], cross(u, v)))
    top, face = max(hits)
    face = norm(tuple(k if face[2] > 0 else -k for k in face))
    out = norm((face[0], face[1], face[2] + 1.0))          # halfway between the pad's own slope and upright
    at = (x, y, top)
    collar = ph["gauge"]("small", 2.4 * scale, at, (0.0, 1.0, 0.0), out, height=1.2 * scale)[1]
    fore = norm(cross(out, (1.0, 0.0, 0.0)))
    left = cross(fore, out)
    sides, pts, normals, tris = 16, [], [], []
    for r, h, nr, nh in [(1.0, 0.0, 1.0, 0.0), (1.0, 0.8, 1.0, 0.0)] + [(math.cos(i * math.pi / 10), 0.8 + math.sin(i * math.pi / 10), math.cos(i * math.pi / 10), math.sin(i * math.pi / 10)) for i in range(1, 6)]:
        for i in range(sides):
            ca, sa = math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)
            way = lambda e, f: tuple(e * (ca * left[k] + sa * fore[k]) + f * out[k] for k in range(3))
            pts.append(tuple(at[k] + way(1.95 * scale * r, (0.9 + 1.95 * h) * scale)[k] for k in range(3)))
            normals.append(norm(way(nr, nh)))
    for i in range(0, len(pts) - sides, sides):
        for j in range(sides):
            a, b = i + j, i + (j + 1) % sides
            tris += [(a, b, a + sides), (b, b + sides, a + sides)]
    dome = {"verts": pts, "tris": tris, "weights": [], "bones": [], "made": ((ph["POLE"], "BrightFilament:0"), [(0.5, 0.5)] * len(pts), normals)}
    print("lamp", side, "on the pad at", (x, y, round(top, 1)), "its slope", round(math.degrees(math.acos(face[2]))))
    return [(N["iron"], collar), (N["port" if side < 0 else "starboard"], (dome, tris))]


def arm_parts(side, bones):
    """One forearm: the bare arm's parts, and what is mounted on it (gauges and recon scope left, long scope and reflex sight right)."""
    arm, cuff, c, axis = sights["forearm"](side, bones)
    solid = [p for _, p in arm]
    if side > 0:
        return solid, recolour(sights["scopes"](side, c, axis, solid), {sights["SCOPE"]: "iron", sights["REFLEX"]: "glow", sights["FOOT"]: "helmet"})
    big = ph["scaled"](cuff, 0, 1.3)[1]                  # gauges to the front, the scope beside them
    gauges = ph["arm_gauges"](big, 1.0, 1.0, 0.14, (-0.25, 1.0, 0.0), [v for q, _ in solid for v in q["verts"]])[0]
    return solid, (recolour(gauges, {ph["CHROME"]: "stone", ph["BRONZE"]: "helmet", ph["VANE"]: "verdigris"})
                   + recolour(sights["scopes"](side, c, axis, solid), {sights["SCOPE"]: "iron", sights["FOOT"]: "helmet"}))


def diver_head(bones, scale=1.35):
    """The diver helmet on the suit, grown about its middle: its parts, and that middle."""
    head = place["posed"](ph["DIVER"], bones)
    pts = [v for q in head for v in q["verts"]]
    mid = tuple(sum(v[k] for v in pts) / len(pts) for k in range(3))
    return [(N["helmet"], (dict(q, verts=[tuple(mid[k] + (p[k] - mid[k]) * scale for k in range(3)) for p in q["verts"]]), q["tris"])) for q in head], mid


def diver_tank(bones):
    """The diver outfit's tank, low on the back."""
    tank = next(q for b, n, q in ph["outfit"](bones) if b == "Chest_Rear_Skin" and n == 158)
    tp, _ = ph["span"](tank)
    trim = lambda a: (sorted(p[a] for p in tp)[len(tp) // 20], sorted(p[a] for p in tp)[-len(tp) // 20])
    half = (trim(2)[1] - trim(2)[0]) / 2
    return put(tank, N["helmet"], *XYZ, (1.0,) * 3, (0.0, -20.0, 95.5 - half), anchor=tuple(sum(trim(a)) / 2 for a in range(3)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=os.path.join(REPO, "work/renders/pharos/pharos_full.png"))
    ap.add_argument("--pole", type=float, default=0.35)
    ap.add_argument("--rise", type=float, default=-15.0)
    ap.add_argument("--lean", type=float)
    ap.add_argument("--no-tank", action="store_true")
    ap.add_argument("--lamp", type=float, default=LAMP_SIZE, help="size of the running lights")
    ap.add_argument("--size", type=int, default=480)
    args = ap.parse_args()
    bones = place["skeleton"](PA + "skeleton.nif")
    suit = []
    for word in ("body", "lleg", "rleg"):
        qs = place["posed"](PA + "mods/pa_t51_%s.nif" % word, bones)
        suit += [(N["bronze"], (q, q["tris"])) for q in qs]
        if word != "body":
            side = -1 if word[0] == "l" else 1
            tris = [tuple(q["verts"][i] for i in t) for q in qs for t in q["tris"]]
            suit += recolour(legs["gear"](side, tris), {legs["ROPE"]: "rope", legs["IRON"]: "iron", legs["BUOY_C"]: "buoy", legs["PIPE"]: "verdigris"})
    for side in (-1, 1):
        arm, mounted = arm_parts(side, bones)
        suit += [(N["bronze"], p) for p in arm] + mounted
    suit += [(N["frame"], (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    head, mid = diver_head(bones)
    suit += head
    y, foot = ph["TANK_Y"] + 5.0, 112.0 + args.rise
    base = {ph["BODY"]: "bronze", ph["CHROME"]: "verdigris", ph["FRAME"]: "frame", ph["LAMP"]: "flame", ph["BRONZE"]: "helmet",
            ph["FLAME"]: "flame", ph["VANE"]: "verdigris", ph["PORT"]: "port", ph["STARBOARD"]: "starboard"}
    launchers = cb["shoulder_launchers"](rise=21.0)
    suit += recolour(launchers, base)
    lean = tube_lean(launchers) if args.lean is None else args.lean
    slope = math.tan(math.radians(lean))
    dome = [v for _, (q, _) in head for v in q["verts"]]
    clear = min(v[1] - (v[2] - foot) * slope for v in dome if abs(v[0]) < 5.0) - 2.7      # the pole and its hose, 2.2, and a gap
    y = min(y, clear)
    beacon = [(c, (dict(q, verts=[(v[0], v[1], max(v[2], POLE_END)) for v in q["verts"]]), ts))      # cut short: the foot hung over the entry wheel
              for c, (q, ts) in recolour(ph["pole"](args.pole, foot, y), base) if max(q["verts"][i][2] for t in ts for i in t) > POLE_END]
    floor = foot + 86.0 * args.pole / 0.35               # the lantern room's floor, just under the flame
    for n, part in enumerate(all_parts(Nif(HOUSE))):
        if n in HOUSE_PARTS:
            beacon.append(put(part, N["stone"], *XYZ, (HOUSE_SCALE,) * 3, (0.0, y, floor - 1716 * HOUSE_SCALE), anchor=(0.0, 0.0, 0.0)))
    suit += [(c, tilt(p, lean, y, foot)) for c, p in beacon]
    print("beacon leans %.1f degrees, its foot at y %.1f z %.0f" % (lean, y, foot))
    for side in (-1, 1):
        suit += one_lamp(side, bones, args.lamp)
    if not args.no_tank:
        suit.append(diver_tank(bones))
    zs = [s["verts"][i][2] for _, (s, ts) in suit for t in ts for i in t]
    print("height %.0f, helmet top %.0f" % (max(zs), max(v[2] for v in dome)))
    cb["COLOURS"][:] = PALETTE
    up = (0, 0, 1)
    cb["nifpreview"]["VIEWS"][:] = [("front", (0, -1, 0), up), ("wearer's right", (-1, 0, 0), up), ("front right", (-1, -1.2, -0.25), up),
                                    ("back", (0, 1, 0), up), ("wearer's left", (1, 0, 0), up), ("back left", (1, 1.2, -0.25), up)]
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    cb["render"](suit, args.size, args.out)


if __name__ == "__main__":
    main()
