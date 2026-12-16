#!/usr/bin/env python3
"""Mock up the Dark Whisperer's plants on the X-01 (flat colours; no game model is written). Standard library.

  python3 -I mockup_plants.py [--tag T] [--only a,b] [--size N] [--focus name]

Draws work/renders/plants/plants_x1<tag>.png (suit grey, brain fungus pink, blight orange, glowing fungus cyan). With --focus the
view is close on one cluster by name (see plants.SPECS). Game-derived pictures: never commit them.
"""
import argparse
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
mv = runpy.run_path(os.path.join(HERE, "mockup_vines.py"))
pl = runpy.run_path(os.path.join(HERE, "plants.py"))
np_ = mv["nifpreview"]
np_["COLOURS"][:] = [("suit", (120, 124, 130)), ("frame", (70, 70, 72)), ("brain", (214, 120, 140)), ("blight", (220, 130, 40)), ("glow", (40, 230, 220)), ("flower", (240, 60, 200)), ("horn", (240, 230, 90))]
KIND = {"brain": 3, "blight": 4, "glow": 5, "flower": 6, "vine": 6, "horn": 7}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tag", default="")
    ap.add_argument("--size", type=int, default=420)
    ap.add_argument("--focus", default="")
    ap.add_argument("--views", default="")
    args = ap.parse_args()
    PA = mv["PA"]
    place = mv["place"]
    bones = place["skeleton"](PA + "skeleton.nif")
    pieces = {n: place["posed"](PA + "mods/pa_x1_%s.nif" % n, bones) for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg")}
    frame = place["posed"](PA + "frame.nif", bones)
    placed = pl["layout"](pieces, pl["SPECS"])
    suit = [(1, (q, q["tris"])) for n in pieces for q in pieces[n]] + [(2, (q, q["tris"])) for q in frame]
    items = [(KIND[p["kind"]], ({"verts": p["verts"], "tris": p["tris"], "weights": [], "bones": []}, p["tris"])) for p in placed]
    print("placed", len(placed), "parts:", {s["name"]: sum(1 for p in placed if p["name"] == s["name"]) for s in pl["SPECS"]})
    VIEWS = np_["VIEWS"]
    if args.focus:
        spec = next(s for s in pl["SPECS"] if s["name"] == args.focus)
        c, o = spec["at"], pl["unit"](spec["out"])
        near = lambda v: sum((a - b) ** 2 for a, b in zip(v, c)) < 34.0 ** 2
        keep = lambda its: [(k, (q, [t for t in tr if all(near(q["verts"][i]) for i in t)])) for k, (q, tr) in its]
        suit, items = keep(suit), keep(items)
        side = pl["cross"](o, (0, 0, 1)) if abs(o[2]) < 0.9 else (1, 0, 0)
        VIEWS[:] = [("face on", tuple(-x for x in o), (0, 0, 1) if abs(o[2]) < 0.9 else (0, 1, 0)),
                    ("from the side", side, (0, 0, 1)), ("from the other side", tuple(-x for x in side), (0, 0, 1)),
                    ("from above", (0, 0, -1), (0, 1, 0)), ("from below-ish", (o[0], o[1], 0.6) if abs(o[2]) < 0.9 else (0.7, 0.7, 0.6), (0, 0, 1)),
                    ("oblique", tuple(-x - y for x, y in zip(o, side)), (0, 0, 1))]
    else:
        VIEWS[:] = [("front", (0, -1, 0), (0, 0, 1)), ("back", (0, 1, 0), (0, 0, 1)), ("left side", (1, 0, 0), (0, 0, 1)),
                    ("right side", (-1, 0, 0), (0, 0, 1)), ("front left", (1, -1, -0.2), (0, 0, 1)), ("back right", (-1, 1, -0.2), (0, 0, 1))]
    out = os.path.join(REPO, "work/renders/plants")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "plants_x1%s%s.png" % ("_" + args.focus.replace(" ", "") if args.focus else "", args.tag))
    mv["render"](suit + items, args.size, path)
    print("drew", path)


if __name__ == "__main__":
    main()
