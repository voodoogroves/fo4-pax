#!/usr/bin/env python3
"""Mock up the Pharos back on the T-51 (flat colours; no game model is written). Standard library only.

  python3 -I mockup_pharos.py [OUTDIR] [--scales 0.30,0.35,0.45] [--rise 115]

The two sentry launcher tubes as on Cherry Bomb (`mockup_cherrybomb.shoulder_launchers`) with the Far Harbor
Fog Condenser (`dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif`, extracted by hand into
work/pharos/src) standing between them as the beacon. The launchers stand upright, so the pole stands upright.
Draws pharos_back_<scale>.png (six views). Coordinates: X to the wearer's right, Y forward, Z up.
The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
cb = runpy.run_path(os.path.join(HERE, "mockup_cherrybomb.py"))
Nif, render, all_parts, COLOURS, place, PA, put = (cb[k] for k in ("Nif", "render", "all_parts", "COLOURS", "place", "PA", "put"))
BODY, CHROME, FRAME, LAMP = cb["BODY"], cb["CHROME"], cb["FRAME"], cb["LAMP"]
TANK_Y, TANK_TOP = cb["TANK_Y"], cb["TANK_TOP"]
BRONZE, FLAME, VANE = 7, 8, 9

POLE = os.path.join(REPO, "work/pharos/src/meshes/dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif")
SKIP = {21, 27}          # the water and glow decals at the foot


def pole(scale, base_z, y):
    """The whole pole, upright between the tubes: its foot (local z 0) at (0, y, base_z)."""
    out = []
    ident = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    for n, part in enumerate(all_parts(Nif(POLE)), 1):
        if n in SKIP:
            continue
        shape, tris = part
        zs = [shape["verts"][i][2] for t in tris for i in t]
        zmid = (min(zs) + max(zs)) / 2
        colour = FLAME if zmid > 253 else VANE if n == 7 else BRONZE
        out.append(put(part, colour, *ident, (scale,) * 3, (0.0, y, base_z), anchor=(0.0, 0.0, 0.0)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/pharos"))
    ap.add_argument("--scales", default="0.30,0.35,0.45")
    ap.add_argument("--rise", type=float, default=21.0, help="launcher rise, as Cherry Bomb")
    ap.add_argument("--foot", type=float, default=112.0, help="height of the pole's foot")
    ap.add_argument("--size", type=int, default=560)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    COLOURS[:] = [("body", (170, 24, 34)), ("chrome", (205, 210, 216)), ("frame", (70, 70, 72)),
                  ("lamp", (250, 190, 60)), ("lens", (255, 80, 80)), ("brake", (255, 30, 30)),
                  ("bronze", (150, 112, 62)), ("flame", (255, 225, 90)), ("vane", (70, 170, 150)), ("z", (0, 0, 0))]
    bones = place["skeleton"](PA + "skeleton.nif")
    suit = []
    for n in ("body", "helmet", "larm", "rarm"):
        suit += [(BODY, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % n, bones)]
    suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    tubes = cb["shoulder_launchers"](rise=args.rise)
    y = TANK_Y + 5.0          # the launchers' own forward shift
    for s in [float(x) for x in args.scales.split(",")]:
        head = args.foot + 290.0 * s
        render(suit + tubes + pole(s, args.foot, y), args.size, os.path.join(args.outdir, "pharos_back_%s.png" % s))
        print("scale", s, "flame top at z %.0f (helmet top 156.8)" % head, flush=True)


if __name__ == "__main__":
    main()
