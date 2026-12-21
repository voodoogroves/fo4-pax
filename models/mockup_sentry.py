#!/usr/bin/env python3
"""Mock up the Sentry set (a T-60 dressed in sentry bot armor) in flat colours; no game model is written.

  python3 -I mockup_sentry.py leg  [--side L|R] [--scale 0.85] [--yaw 0] [--pitch 0] [--roll 0] [--at X,Y,Z] [--name N]
  python3 -I mockup_sentry.py suit [--set chest=SCALE,YAW,PITCH,ROLL,X,Y,Z[,SIDEWAYS[,HORNS]] ...] [--only chest,arms,...] [--name N]
  python3 -I mockup_sentry.py list                      the T-60 pieces' places in suit space (for choosing --at)

Reads the T-60 pieces (posed on the power armor skeleton, as placeshield.py does) and the sentry bot's armor
(`actors/robot/parts/sentry*armor.nif`) from the build's extracted folder (~/Games/pax-build/extracted; the
sentry files are fetched by build/build.sh). Draws work/renders/sentry/sentry_<name>.png (six views).
Coordinates: X to the wearer's right, Y forward, Z up. Game-derived pictures: keep them out of every repo.

A sentry part is moved rigidly: centre on its own middle, turn (spin about its own upright, then pitch about X (negative leans the top forward), then roll about Y; degrees; `--yaw` is the spin), scale, then put the middle at --at. Only the skin-space mesh is used, bones are ignored.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
nifpreview = runpy.run_path(os.path.join(HERE, "nifpreview.py"))
Nif, render, loose_parts = nifpreview["Nif"], nifpreview["render"], nifpreview["loose_parts"]
COLOURS = nifpreview["COLOURS"]
place = runpy.run_path(os.path.join(HERE, "placeshield.py"))

EXTRACTED = os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/")
PA = EXTRACTED + "powerarmor/characterassets/"
SENTRY = EXTRACTED + "robot/parts/"
SUIT, FRAME, SENTRY_COLOUR, SIDE = 1, 2, 3, 4            # colour numbers: suit grey, frame dark, sentry orange, the other side


def t60(pieces=("body", "helmet", "larm", "rarm", "lleg", "rleg"), frame=True):
    """The T-60 pieces posed on the skeleton, as (colour, (shape, tris)) in suit space."""
    bones = place["skeleton"](PA + "skeleton.nif")
    out = []
    for n in pieces:
        out += [(SUIT, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t60_%s.nif" % n, bones)]
    if frame:
        out += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    return out


def bounds(parts):
    pts = [sh["verts"][i] for _, (sh, tris) in parts for t in tris for i in t]
    return [(min(p[a] for p in pts), max(p[a] for p in pts)) for a in range(3)]


def axis_of(pts):
    """The long axis of a point cloud (unit vector, pointing up), by power iteration on its covariance."""
    n = len(pts)
    c = [sum(p[a] for p in pts) / n for a in range(3)]
    cov = [[sum((p[i] - c[i]) * (p[j] - c[j]) for p in pts) / n for j in range(3)] for i in range(3)]
    v = [0.3, 0.3, 1.0]
    for _ in range(200):
        w = [sum(cov[i][j] * v[j] for j in range(3)) for i in range(3)]
        k = math.sqrt(sum(x * x for x in w))
        v = [x / k for x in w]
    return tuple(v if v[2] > 0 else [-x for x in v])


def turning(a, b, spin=0.0):
    """A function that turns vectors so that unit vector a lands on b, then spins them `spin` degrees about b."""
    cross = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    dot = sum(x * y for x, y in zip(a, b))

    def rodrigues(v, k, c, s_):
        kv = (k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0])
        kd = sum(x * y for x, y in zip(k, v))
        return tuple(v[i] * c + kv[i] * s_ + k[i] * kd * (1 - c) for i in range(3))

    sin = math.sqrt(sum(x * x for x in cross))
    k1 = tuple(x / sin for x in cross) if sin > 1e-9 else (0, 0, 1)
    c2, s2 = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    return lambda v: rodrigues(rodrigues(v, k1, dot, sin), b, c2, s2)


def moved(path, scale, yaw, pitch, roll, at, mirror=False, colour=SENTRY_COLOUR, align=None, sx=1.0, horn=1.0, prep=None):
    """A sentry model's shapes moved rigidly; `mirror` flips x first (a left part from a right one)."""
    nif = Nif(path)
    shapes = list(nif.shapes())
    if prep:
        shapes = prep(shapes)                                   # a hook that edits the shapes first (e.g. narrow one loose part)
    pts = [v for s in shapes for v in s["verts"]]
    centre = [(min(p[a] for p in pts) + max(p[a] for p in pts)) / 2 for a in range(3)]
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))

    zlo, zhi = min(p[2] for p in pts), max(p[2] for p in pts)
    knee = zlo + 0.45 * (zhi - zlo)                             # above this the part is "the horns" (a plate's shoulder tips)

    def move(v):
        x, y, z = (v[a] - centre[a] for a in range(3))
        if horn != 1.0 and v[2] > knee:
            z = (knee + (v[2] - knee) * horn) - centre[2]       # squash the upper part down toward the lower part
        x *= sx                                                 # narrow or widen side to side, before anything turns
        if mirror:
            x = -x
        if align:
            x, y, z = align((x, y, z))
        x, y = x * cy - y * sy, x * sy + y * cy                 # spin about the part's own upright, first
        y, z = y * cp - z * sp, y * sp + z * cp                 # then pitch about X (negative: the top leans forward)
        x, z = x * cr + z * sr, -x * sr + z * cr                # then roll about Y
        return (at[0] + x * scale, at[1] + y * scale, at[2] + z * scale)

    moved.last_move = move                                      # the placement as a function, for the model writers
    out = []
    for s in shapes:
        tris = [(t[0], t[2], t[1]) for t in s["tris"]] if mirror else s["tris"]
        out.append((colour, (dict(s, verts=[move(v) for v in s["verts"]]), tris)))
    return out


# name: (model file, mirror, scale, yaw, pitch, roll, at). First guesses; each is overridden with --set.
PARTS = {
    "chest": ("sentryfrontarmor.nif", False, 1.25, 0, 0, 0, (0, 8, 116)),
    "top": ("sentrytoparmor.nif", False, 1.25, 0, 0, 0, (0, -22, 136)),
    "back": ("sentryrearlegarmor.nif", False, 0.9, 0, 0, 0, (0, -30, 108)),
    "larm": ("armleftsentryarmor.nif", False, 1.2, 0, 0, 0, (-32, -4, 100)),
    "rarm": ("armrightsentryarmor.nif", False, 1.2, 0, 0, 0, (32, -4, 100)),
    "helmet": ("/home/deck/Games/pax-build/extracted/meshes/dlc01/armor/roboarmor/roboarmorsentryhelmet.nif", False, 1.5, 0, 0, 0, (0, -1.5, 146)),   # DLC01_Armor_Robot_Helmet_SentryBot (0100864E), absolute path: not under robot/parts
    "head1": ("headsentrytype1.nif", False, 1.0, 0, 0, 0, (0, -1.5, 141)),
    "head2": ("headsentrytype2.nif", False, 1.0, 0, 0, 0, (0, -1.5, 141)),
    "head1a": ("headsentrytype1armor.nif", False, 1.0, 0, 0, 0, (0, -1.5, 141)),
    "headh": ("headhumanoidsentry.nif", False, 1.0, 0, 0, 0, (0, -1.5, 141)),
    "lleg": ("sentryleftlegarmor.nif", False, 0.9, 0, 0, 0, (-16.5, 5, 42)),
    "rleg": ("sentryrightlegarmor.nif", False, 0.9, 0, 0, 0, (16.5, 5, 42)),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("leg", "suit", "list"))
    ap.add_argument("--side", default="L", choices=("L", "R"))
    ap.add_argument("--scale", type=float, default=0.85)
    ap.add_argument("--yaw", type=float, default=0.0)
    ap.add_argument("--pitch", type=float, default=0.0)
    ap.add_argument("--roll", type=float, default=0.0)
    ap.add_argument("--calf-axis", default="", help="leg only: X,Y,Z to use as the calf's axis instead of measuring it (the right leg uses the left's, mirrored, so the pair match)")
    ap.add_argument("--spin", type=float, default=None, help="leg only: line the shell's long axis up with the calf's, then spin it this many degrees about that line (+ = counter-clockwise seen from above); replaces --yaw/--pitch/--roll")
    ap.add_argument("--at", default="", help="X,Y,Z of the part's middle in suit space (default: the calf's middle)")
    ap.add_argument("--name", default="leg")
    ap.add_argument("--size", type=int, default=520)
    ap.add_argument("--set", action="append", default=[], help="override a part: NAME=SCALE,YAW,PITCH,ROLL,X,Y,Z[,SIDEWAYS[,HORNS]] (see PARTS; HORNS squashes the upper 55 percent downward, 0.7 = 30 percent shorter; SIDEWAYS scales x only, 0.85 = 15 percent narrower)")
    ap.add_argument("--only", default="", help="comma list of PARTS names to draw (default all)")
    ap.add_argument("--close", action="store_true", help="draw only the one leg, not the whole suit")
    ap.add_argument("--nohelmet", action="store_true", help="suit only: leave the T-60 helmet off (a sentry head replaces it)")
    ap.add_argument("--bare", action="store_true", help="suit only: draw just the sentry parts, no T-60")
    ap.add_argument("--outdir", default=os.path.join(REPO, "work/renders/sentry"))
    args = ap.parse_args()
    COLOURS[:] = [("suit", (110, 120, 128)), ("frame", (60, 60, 64)), ("sentry", (232, 140, 40)), ("other", (170, 175, 180))]
    pieces = ("lleg", "rleg") if args.what == "leg" and args.close else ("body", "helmet", "larm", "rarm", "lleg", "rleg")
    suit = t60(pieces, frame=not args.close)
    if args.what == "suit":
        table = dict(PARTS)
        for item in args.set:
            key, vals = item.split("=")
            v = [float(x) for x in vals.split(",")]
            f = table[key]
            table[key] = (f[0], f[1], v[0], v[1], v[2], v[3], tuple(v[4:7]), v[7] if len(v) > 7 else 1.0, v[8] if len(v) > 8 else 1.0)
        if args.close:
            suit = t60(("body", "larm", "rarm") if args.nohelmet else ("body", "helmet", "larm", "rarm"), frame=False)   # the upper body only, no legs or frame: quicker
        if args.bare:
            suit = []
        names = args.only.split(",") if args.only else [n for n in table if not n.startswith(("head", "helmet"))]
        parts = []
        for n in names:
            f = table[n]
            parts += moved(os.path.join(SENTRY, f[0]), f[2], f[3], f[4], f[5], f[6], f[1], sx=f[7] if len(f) > 7 else 1.0, horn=f[8] if len(f) > 8 else 1.0)
        os.makedirs(args.outdir, exist_ok=True)
        render(suit + parts, args.size, os.path.join(args.outdir, "sentry_%s.png" % args.name))
        return
    if args.what == "list":
        for n in ("lleg", "rleg", "larm", "rarm", "body", "helmet"):
            b = bounds(t60((n,), frame=False))
            print(n, "  ".join("%s %.1f..%.1f" % ("XYZ"[a], *b[a]) for a in range(3)))
        return
    left = args.side == "L"
    shin = max(t60(("lleg" if left else "rleg",), frame=False), key=lambda p: len(p[1][1]))[1][0]       # the leg model's biggest shape
    calf = [(SUIT, (shin, loose_parts(shin)[0]))]                                                          # its biggest loose part: the shin
    b = bounds(calf)
    at = tuple(float(c) for c in args.at.split(",")) if args.at else tuple((lo + hi) / 2 for lo, hi in b)
    name = "sentry%sleg%sarmor.nif" % ("left" if left else "right", "")
    align = None
    if args.spin is not None:
        mine = list(Nif(SENTRY + name).shapes())
        a = axis_of([v for sh in mine for v in sh["verts"]])
        c = axis_of([shin["verts"][i] for t in calf[0][1][1] for i in t])
        if args.calf_axis:
            c = tuple(float(x) for x in args.calf_axis.split(","))
        print("shell axis", tuple(round(x, 2) for x in a), "calf axis", tuple(round(x, 2) for x in c))
        align = turning(a, c, args.spin)
    part = moved(SENTRY + name, args.scale, args.yaw, args.pitch, args.roll, at, align=align)
    os.makedirs(args.outdir, exist_ok=True)
    if args.close:
        suit = [p for p in suit if p[0] == SUIT]
        keep = ("lleg" if left else "rleg")
        suit = t60((keep,), frame=False)
    render(suit + part, args.size, os.path.join(args.outdir, "sentry_%s.png" % args.name))
    print("armor middle at", tuple(round(c, 1) for c in at), "calf", [tuple(round(c, 1) for c in r) for r in b])


if __name__ == "__main__":
    main()
