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
WRIST, ELBOW = -25.0, -1.0                               # the forearm shell along the arm, as in broadsider_frame
ARMOR, SCOPE, REFLEX, FRAME, LENS = 1, 2, 3, 4, 5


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


def mount(name, colour, scale, t, roll, side, c, axis, solid, sink=0.3, thick=1.0):
    """One sight, its middle at t along the forearm (WRIST to ELBOW), roll degrees from straight outside toward the
    front, seated on the highest point of `solid` (triangles) under it. thick: times wider and taller, same length."""
    out0 = (float(side), 0.0, 0.0)
    out0 = norm(sub(out0, tuple(dot(out0, axis) * a for a in axis)))
    fwd = cross(axis, out0)
    fwd = fwd if fwd[1] > 0 else tuple(-x for x in fwd)
    a = math.radians(roll)
    n = tuple(math.cos(a) * out0[k] + math.sin(a) * fwd[k] for k in range(3))
    hand = tuple(-x for x in axis)
    across = cross(hand, n)
    parts = all_parts(Nif(S + SIGHTS[name]))
    vs = [s["verts"][i] for s, ts in parts for tr in ts for i in tr]
    lo, hi = [min(v[k] for v in vs) for k in range(3)], [max(v[k] for v in vs) for k in range(3)]
    ymid, half = (lo[1] + hi[1]) / 2, (hi[1] - lo[1]) / 2 * scale
    foot = []
    for shape, tris in solid:                            # sample each triangle finely enough to meet the narrow foot
        for tr in tris:
            p = [sub(shape["verts"][i], c) for i in tr]
            for i in range(9):
                for j in range(9 - i):
                    q = tuple((p[0][k] * i + p[1][k] * j + p[2][k] * (8 - i - j)) / 8 for k in range(3))
                    if abs(dot(q, axis) - t) < half * 0.6 and abs(dot(q, across)) < 1.2 and dot(q, n) > 0:
                        foot.append(dot(q, n))
    seat = max(foot) - sink
    at = tuple(c[k] + axis[k] * t + n[k] * seat for k in range(3))
    print("%-8s scale %.2f  %.1f long  t %.1f  roll %.0f  seated %.1f from the arm's centre, top at %.1f" % (name, scale, 2 * half, t, roll, seat, seat + (hi[2] - lo[2]) * scale * thick))
    return [put(p, colour, across, hand, n, (scale * thick, scale, scale * thick), at, anchor=(0.0, ymid, lo[2])) for p in parts]


def scopes(side, c, axis, solid, long_="manwell", thick=1.5):
    """The sights of one forearm: the recon scope on the left; the long scope and the reflex sight on the right."""
    if side < 0:
        return mount("recon", SCOPE, 1.35, -13.0, 0, side, c, axis, solid)
    k = {"manwell": 0.6, "hunting": 0.85, "lever": 1.25}[long_]
    return (mount(long_, SCOPE, k, -13.0, -14, side, c, axis, solid, thick=thick)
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
    cb["COLOURS"][:] = [("armor", (150, 112, 62)), ("scope", (60, 62, 68)), ("reflex", (70, 190, 160)), ("frame", (205, 200, 185)), ("lens", (90, 200, 255))]
    near = lambda q, tr: all(-32 < dot(sub(q["verts"][i], c), axis) < 8 for i in tr)
    arm = [(col, (q, [tr for tr in ts if near(q, tr)])) for col, (q, ts) in arm]
    s = float(side)
    down = tuple(-x for x in axis)
    cb["nifpreview"]["VIEWS"][:] = [("outside", (-s, 0, 0), axis), ("front", (0, -1, 0), axis), ("outside front", (-s, -1, -0.2), axis),
                                    ("back", (0, 1, 0), axis), ("from the elbow", down, (s, 0.01, 0)), ("wearer's look, from above and behind", (-0.75 * s, 0.6, -0.8), axis)]
    render(arm + extra, args.size, os.path.join(args.outdir, name + ".png"))


if __name__ == "__main__":
    main()
