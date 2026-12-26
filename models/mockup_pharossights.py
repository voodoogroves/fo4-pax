#!/usr/bin/env python3
"""Mock up scopes on Pharos's forearms (flat colours; no game model is written). Standard library only.

  python3 -I mockup_pharossights.py left|right [OUTDIR] [--long manwell|hunting|lever] [--thick 1.5] [--frame]

Left: the recon scope from a pistol, on the outside of the forearm. Right: the pipe gun's glow reflex sight and a
long rifle scope side by side (--frame: over the Broadsider frame of mockup_pharos.py, dropped 2026-12-25). All point from the elbow to the hand.
Models are extracted by hand into work/pharos/sights (baunpack; paths in SIGHTS below).
The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ph = runpy.run_path(os.path.join(HERE, "mockup_pharos.py"))
cb = ph["cb"]
norm, cross, put, Nif, all_parts, loose_parts = (ph[k] if k in ph else cb[k] for k in ("norm", "cross", "put", "Nif", "all_parts", "loose_parts"))
place, PA, render = cb["place"], cb["PA"], cb["render"]
S = os.path.join(REPO, "work/pharos/sights/meshes/")
SIGHTS = {"recon": "weapons/reconscope/recon_pistol_scope.nif", "reflex": "weapons/handmade/scopes/pipereflexgow.nif",
          "hunting": "weapons/huntingrifle/huntingriflescope.nif", "lever": "dlc03/weapons/levergun/4570scope.nif",
          "manwell": "creationclub/ccsbjfo4002/manwellrifle/scope_1.nif"}   # Creation Club, in MO2's overwrite folder
RECON_ROLL = 14                                          # toward the gauges (owner, 2026-12-25)
WRIST, ELBOW = -25.0, -1.0                               # the forearm shell along the arm, as in broadsider_frame
ARMOR, SCOPE, REFLEX, FRAME, LENS, FOOT = 1, 2, 3, 4, 5, 6


def dot(a, b): return sum(x * y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))


def forearm(side, bones):
    """The posed T-51 arm, its forearm's centre line (a point at t = 0 and the direction to the elbow) and the diver cuff."""
    word = "larm" if side < 0 else "rarm"
    arm = [(ARMOR, (q, [t for g in loose_parts(q) if len(g) != 28 for t in g])) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % word, bones)]
    cuff = next(q for b, n, q in ph["outfit"](bones) if b.startswith("%sArm_ForeArm" % ("L" if side < 0 else "R")) and n == 704)
    pts, c = ph["span"](cuff)
    zs = sorted(p[2] for p in pts)
    mean = lambda ps: tuple(sum(p[k] for p in ps) / len(ps) for k in range(3))
    up = norm(sub(mean([p for p in pts if p[2] > zs[-len(zs) // 5]]), mean([p for p in pts if p[2] < zs[len(zs) // 5]])))
    shell = [v for _, (q, _t) in arm for v in q["verts"] if WRIST <= dot(sub(v, c), up) <= ELBOW]
    e1 = norm(cross(up, (0.0, 1.0, 0.0)))
    e2 = cross(up, e1)
    ends, half = [], (WRIST + ELBOW) / 2
    for low in (True, False):
        ps = [p for p in shell if (dot(sub(p, c), up) < half) == low]
        m = []
        for e in (e1, e2):
            v = sorted(dot(sub(p, c), e) for p in ps)
            m.append((v[len(v) // 20] + v[-1 - len(v) // 20]) / 2)
        t = sum(dot(sub(p, c), up) for p in ps) / len(ps)
        ends.append(tuple(c[k] + up[k] * t + e1[k] * m[0] + e2[k] * m[1] for k in range(3)))
    axis = norm(sub(ends[1], ends[0]))
    c = tuple(ends[0][k] + axis[k] * dot(sub(c, ends[0]), axis) for k in range(3))
    return arm, cuff, c, axis


FEET = {"manwell": ((-10.0, 1.7, 0.655, 1.4), (19.5, 1.7, 0.655, 1.4)),      # rings round the tube: where along the scope, the tube's middle height and radius (its own units), length
        "recon": ((-4.0, 0.75, 0.0, 1.9), (0.9, 0.75, 0.0, 1.9))}           # plain blocks under the body, up to that height


def foot(place, half, radius, middle, down, length):
    """A mounting foot: a block from `down` (inside the arm) up to `middle`, and with a radius a ring round the tube there. place(x, y, z): across the
    sight, along it toward the hand, up from the arm, in game units. "made" as in mockup_pharos.gauge: it wears the pole's copper, as the gauges' rims do."""
    o = place(0.0, 0.0, 0.0)
    way = lambda x, y, z: norm(sub(place(x, y, z), o))
    pts, tris = [], []

    def quad(corners, n):
        k = len(pts)
        for (x, y, z), uv in zip(corners, ((.03, .05), (.14, .05), (.14, .15), (.03, .15))):
            pts.append((place(x, y, z), uv, way(*n)))
        tris.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    a, wide = length / 2, half * 1.35
    top = middle - radius * 0.6 if radius else middle
    quad([(-wide, -a, down), (-wide, a, down), (-half, a, top), (-half, -a, top)], (-1, 0, 0))
    quad([(wide, -a, down), (wide, a, down), (half, a, top), (half, -a, top)], (1, 0, 0))
    for e in (-a, a):
        quad([(-wide, e, down), (wide, e, down), (half, e, top), (-half, e, top)], (0, e, 0))
    quad([(-half, -a, top), (half, -a, top), (half, a, top), (-half, a, top)], (0, 0, 1))
    if radius:
        r, sides = radius * 1.3, 20
        turn = [(math.cos(2 * math.pi * s / sides), math.sin(2 * math.pi * s / sides)) for s in range(sides + 1)]
        for (c0, s0), (c1, s1) in zip(turn, turn[1:]):
            k = len(pts)                                   # the band, smooth, then its two end faces
            pts.extend((place(x * r, y, middle + z * r), uv, way(x, 0, z)) for x, z, y, uv in
                       ((c0, s0, -a, (.03, .05)), (c0, s0, a, (.03, .15)), (c1, s1, a, (.05, .15)), (c1, s1, -a, (.05, .05))))
            tris.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
            for e in (-a, a):
                quad([(c0 * r, e, middle + s0 * r), (c1 * r, e, middle + s1 * r), (c1 * radius * .9, e, middle + s1 * radius * .9), (c0 * radius * .9, e, middle + s0 * radius * .9)], (0, e, 0))
    return {"verts": [p[0] for p in pts], "tris": tris, "weights": [], "bones": [],
            "made": ((ph["POLE"], "FogCondensorMesh:0"), [p[1] for p in pts], [p[2] for p in pts])}, tris


def mount(name, colour, scale, t, roll, side, c, axis, solid, sink=0.3, thick=1.0, base=None):
    """One sight, its middle at t along the forearm (WRIST to ELBOW), roll degrees from straight outside toward the
    front, tilted to follow the arm (which narrows to the wrist) and seated on it. thick: times wider and taller, same length.
    base: the height of the sight's own that rests on the arm (default its lowest point). Its feet (FEET) are colour FOOT."""
    out0 = (float(side), 0.0, 0.0)
    out0 = norm(sub(out0, tuple(dot(out0, axis) * a for a in axis)))
    fwd = cross(axis, out0)
    fwd = fwd if fwd[1] > 0 else tuple(-x for x in fwd)
    a = math.radians(roll)
    n = tuple(math.cos(a) * out0[k] + math.sin(a) * fwd[k] for k in range(3))
    hand = tuple(-x for x in axis)
    across = cross(hand, n)                               # tilting turns about this one
    parts = all_parts(Nif(S + SIGHTS[name]))
    vs = [s["verts"][i] for s, ts in parts for tr in ts for i in tr]
    lo, hi = [min(v[k] for v in vs) for k in range(3)], [max(v[k] for v in vs) for k in range(3)]
    ymid, half = (lo[1] + hi[1]) / 2, (hi[1] - lo[1]) / 2 * scale
    under = []
    for shape, tris in solid:                            # sample each triangle finely enough to meet the narrow foot
        for tr in tris:
            p = [sub(shape["verts"][i], c) for i in tr]
            for i in range(9):
                for j in range(9 - i):
                    q = tuple((p[0][k] * i + p[1][k] * j + p[2][k] * (8 - i - j)) / 8 for k in range(3))
                    if WRIST + 3 < dot(q, axis) < ELBOW and abs(dot(q, axis) - t) < half + 1 and abs(dot(q, across)) < 1.2 and dot(q, n) > 0:
                        under.append((dot(q, axis) - t, dot(q, n)))
    ends = [max((h, x) for x, h in under if (x < 0) == low and abs(x) > half * 0.35) for low in (True, False)]
    slope = (ends[1][0] - ends[0][0]) / (ends[1][1] - ends[0][1])
    seat = max(h - slope * x for x, h in under) - sink
    at = tuple(c[k] + axis[k] * t + n[k] * seat for k in range(3))
    hand = norm(tuple(hand[k] - slope * n[k] for k in range(3)))
    n = cross(across, hand)
    n = n if dot(n, at) > dot(n, c) else tuple(-x for x in n)
    low = lo[2] if base is None else base
    spot = lambda x, y, z: tuple(at[k] + across[k] * x + hand[k] * y + n[k] * z for k in range(3))
    print("%-8s scale %.2f  %.1f long  t %.1f  roll %.0f  tilted %.1f  seated %.1f from the arm's centre" % (name, scale, 2 * half, t, roll, math.degrees(math.atan(slope)), seat))
    feet = []
    for y, z, radius, length in FEET.get(name, ()):
        go = (y - ymid) * scale
        feet.append((FOOT, foot(lambda x, v, h, go=go: spot(x, go + v, h), 0.62 if radius else 1.7, radius * scale * thick, (z - low) * scale * thick, -1.2, length)))
    return [put(p, colour, across, hand, n, (scale * thick, scale, scale * thick), at, anchor=(0.0, ymid, low)) for p in parts] + feet


def scopes(side, c, axis, solid, long_="manwell", thick=1.5):
    """The sights of one forearm: the recon scope on the left; the long scope and the reflex sight on the right."""
    if side < 0:
        return mount("recon", SCOPE, 1.35, -13.0, RECON_ROLL, side, c, axis, solid, base=0.52)
    k = {"manwell": 0.6, "hunting": 0.85, "lever": 1.25}[long_]
    return (mount(long_, SCOPE, k, -12.0, 2, side, c, axis, solid, thick=thick)
            + mount("reflex", REFLEX, 1.15, -15.0, 26, side, c, axis, solid))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm", choices=("left", "right"))
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/pharos/sights"))
    ap.add_argument("--long", default="manwell", choices=("manwell", "hunting", "lever"))
    ap.add_argument("--frame", action="store_true")
    ap.add_argument("--thick", type=float, default=1.5, help="how much thicker the long scope is than its shrunk self")
    ap.add_argument("--size", type=int, default=420)
    args = ap.parse_args()
    side = -1 if args.arm == "left" else 1
    bones = place["skeleton"](PA + "skeleton.nif")
    arm, cuff, c, axis = forearm(side, bones)
    solid = [p for _, p in arm]
    extra = []
    if side < 0:
        extra += scopes(side, c, axis, solid)
        name = "left"
    else:
        if args.frame:
            frame = ph["broadsider_frame"](cuff, [v for q, _ in solid for v in q["verts"]], pistons=True)
            extra += [(FRAME, p) for _, p in frame]
            solid = solid + [p for _, p in frame]
        extra += scopes(side, c, axis, solid, args.long, args.thick)
        name = "right_%s%s" % (args.long, "_frame" if args.frame else "")
    cb["COLOURS"][:] = [("armor", (150, 112, 62)), ("scope", (60, 62, 68)), ("reflex", (70, 190, 160)), ("frame", (205, 200, 185)), ("lens", (90, 200, 255)), ("foot", (190, 120, 60))]
    near = lambda q, tr: all(-32 < dot(sub(q["verts"][i], c), axis) < 8 for i in tr)
    arm = [(col, (q, [tr for tr in ts if near(q, tr)])) for col, (q, ts) in arm]
    s = float(side)
    down = tuple(-x for x in axis)
    cb["nifpreview"]["VIEWS"][:] = [("outside", (-s, 0, 0), axis), ("front", (0, -1, 0), axis), ("outside front", (-s, -1, -0.2), axis),
                                    ("back", (0, 1, 0), axis), ("from the elbow", down, (s, 0.01, 0)), ("wearer's look, from above and behind", (-0.75 * s, 0.6, -0.8), axis)]
    render(arm + extra, args.size, os.path.join(args.outdir, name + ".png"))


if __name__ == "__main__":
    main()
