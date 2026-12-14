#!/usr/bin/env python3
"""Mock up the Sapper's one Mr. Handy saw arm on a T-51 torso (flat colours; no game model is written).

  python3 -I mockup_sapper.py [OUTDIR] [--flip x|y] [--scale 0.9] [--at X,Y,Z] [--yaw DEG] [--name NAME]

Reads the T-51 pieces from the build's extracted folder (~/Games/pax-build/extracted, made by
build/build.sh) and Mr. Handy (`actors/robot/characterassets/mrhandy.nif`) from work/sapper/meshes
(extract it with baunpack from "Fallout4 - Meshes.ba2"). Draws sapper_<name>.png (six views).
Coordinates: X to the wearer's right, Y forward, Z up. The pictures are derived from game files:
keep them out of every repo.

The arm is Mr. Handy's own left arm (every loose part of shapes Arms:0 and Arms:1 whose first vertex is
skinned to a LArm bone, the saw disc included), turned upside down so it rises from the mount and the
saw hangs over the shoulder (the swan neck). `--flip x` turns it half a turn about the X axis (the saw
ends up in front of the wearer, or behind, depending on the model); `--flip y` about the Y axis.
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

PA = os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/powerarmor/characterassets/")
HANDY = os.path.join(REPO, "work/sapper/meshes/actors/robot/characterassets/mrhandy.nif")

SUIT, FRAME, ARM, SAW, BRACKET = 1, 2, 3, 4, 5


def handy_arm(side="L"):
    """The Handy's `side` arm as a list of (colour, (shape, tris)) in the model's own space."""
    nif = Nif(HANDY)
    out = []
    for q in nif.shapes():
        if not q["name"].startswith("Arms"):
            continue
        for g in loose_parts(q):
            v0 = g[0][0]
            bone = q["bones"][max(q["weights"][v0], key=lambda bw: bw[1])[0]]
            if not bone.startswith(side + "Arm"):
                continue
            colour = SAW if bone.endswith("Palm") else ARM
            out.append((colour, q, g))
    return out


def turned(parts, flip, scale, yaw, at, pivot):
    """Move the parts: scale about the pivot, half a turn about X or Y, yaw about Z, then to `at`."""
    t = math.radians(yaw)
    objs = []
    for colour, q, g in parts:
        vs = []
        for v in q["verts"]:
            x, y, z = ((v[k] - pivot[k]) * scale for k in range(3))
            if flip == "x":
                y, z = -y, -z
            else:
                x, z = -x, -z
            x, y = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)
            vs.append((x + at[0], y + at[1], z + at[2]))
        shape = {"verts": vs, "tris": g, "weights": [], "bones": []}
        objs.append((colour, (shape, g)))
    return objs


def bracket(at, w=9.0, h=12.0, d=2.0):
    """A flat plate on the upper back, centred at `at`, lying against the back (normal along Y)."""
    x0, x1, z0, z1, y0, y1 = at[0] - w / 2, at[0] + w / 2, at[2] - h / 2, at[2] + h / 2, at[1] - d, at[1]
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    tris = []
    for a, b, c, e in quads:
        tris += [(a, b, c), (a, c, e)]
    return (BRACKET, ({"verts": vs, "tris": tris, "weights": [], "bones": []}, tris))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/sapper"))
    ap.add_argument("--flip", default="x", choices=("x", "y"))
    ap.add_argument("--scale", type=float, default=0.9)
    ap.add_argument("--at", default="-8,-26,112", help="where the arm's base lands (suit space)")
    ap.add_argument("--yaw", type=float, default=0.0)
    ap.add_argument("--name", default="arm")
    ap.add_argument("--size", type=int, default=560)
    ap.add_argument("--arm-only", action="store_true", help="draw the arm and bracket without the suit")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    COLOURS[:] = [("suit", (96, 112, 120)), ("frame", (70, 70, 72)), ("arm", (225, 160, 40)),
                  ("saw", (205, 210, 216)), ("bracket", (50, 50, 52)), ("z", (0, 0, 0))]
    bones = place["skeleton"](PA + "skeleton.nif")
    suit = []
    for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg"):
        suit += [(SUIT, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % n, bones)]
    suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    parts = handy_arm("L")
    vs = [q["verts"][i] for _, q, g in parts for t in g for i in t]
    top = max(vs, key=lambda v: v[2])                       # the shoulder end, before the turn
    pivot = (top[0], top[1], top[2])
    at = tuple(float(c) for c in args.at.split(","))
    arm = turned(parts, args.flip, args.scale, args.yaw, at, pivot)
    print("arm parts", len(arm), "pivot", tuple(round(c, 1) for c in pivot))
    render(([] if args.arm_only else suit) + arm + [bracket(at)], args.size, os.path.join(args.outdir, "sapper_%s.png" % args.name))


if __name__ == "__main__":
    main()
