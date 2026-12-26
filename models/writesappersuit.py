#!/usr/bin/env python3
"""Write the Sapper's six pieces: the T-51 models in the Railroad's paint, with real tools strapped on. Standard library.

  python3 -I writesappersuit.py MESHES SRC OUTDIR [--only body,larm,...]

MESHES is the build's extracted folder, SRC the folder the tools' models were unpacked to (build/sapper-quick.sh). The torso starts from writesapper.py's
(the Handy's arm on the back plate), which has to be in OUTDIR/arm/SapperTorso.nif; the neck guard is added to it here.
Every strapped part is a line in `kit`: change a number there and the suit follows. A part is moved, turned and scaled by one number, never stretched, and
rests on the armor under it (`put` finds the highest point below its middle), less `sink`.
The mesh work (skinned shapes, each with the game's own material) is writejuggernaut.py's `write`. The paint is the game's Railroad paint for the T-51, named
in the model itself, so no other paint changes it and it asks for nothing.
Coordinates: X to the wearer's right, Y forward, Z up. The output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import re
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
jugg = runpy.run_path(os.path.join(HERE, "writejuggernaut.py"))
write, place, Nif, unit, cross, dot = (jugg[k] for k in ("write", "place", "Nif", "unit", "cross", "dot"))
loose_parts = runpy.run_path(os.path.join(HERE, "nifpreview.py"))["loose_parts"]
PIECES = {"body": "Torso", "larm": "LeftArm", "rarm": "RightArm", "lleg": "LeftLeg", "rleg": "RightLeg", "helmet": "Helmet"}
LEFT_LEG = "dlc04/clothes/operators/operators_lightarmor_legleft_go.nif"      # its loose parts, largest first: plate, sledgehammer, pouch, strap
RIGHT_LEG = "dlc04/clothes/operators/operators_lightarmor_legright_go.nif"    # plate, wrench, strap, strap, its inner jaw
COLLAR = "armor/combatarmor/m_torso_heavy.nif"                                # the third is the neck protector
WRENCH, DRIVER = "props/garage/wrenchgarage02.nif", "props/garage/screwdrivergarage01.nif"
TORCH, SIGHT = "props/blowtorch.nif", "weapons/railwayrifle/reflexsight.nif"

# a model point as (side, up, out), where side is up x out, so nothing comes out as its own mirror image
AXES = {"y": lambda v: (v[0], v[1], v[2]), "collar": lambda v: (-v[0], v[2], v[1]), "torch": lambda v: (v[1], v[2], v[0])}


def railroad(strings):
    """The T-51's own materials, by the names of its Railroad paint (as in the game's mat_PA_T51_Railroad)."""
    return [re.sub(r"(?i)t51(body|arm|helmet|leg)g?01\.bgsm", lambda m: "T51%sRR.BGSM" % m[1], s).replace("PAXJuggernaut", "PAXSapperKit") for s in strings]


jugg["write"].__globals__.update(swap=railroad, PATCHES={})
jugg["first_person"].__globals__.update(swap=railroad)


def parts_of(src, name, which):
    """Some loose parts of a model (1 is the largest; None: all), as (shape, triangles), each knowing where it is from."""
    nif = Nif(os.path.join(src, name))
    parts = [(dict(s, of=(nif, s["name"])), t) for s in nif.shapes() for t in loose_parts(s)]
    parts.sort(key=lambda p: -len(p[1]))
    return [p for n, p in enumerate(parts, 1) if which is None or n in which]


def put(parts, at, up, out, scale, armor=None, sink=0.3, mirror=False, along="y", turn=0.0):
    """Lay parts on the armor. `along` says which of the model's axes go to the side, up and out (AXES); `turn` spins them about `out`.
    With `armor` (posed shapes) only the direction of `at` counts for depth: the parts come to rest on the surface under them."""
    out = unit(out)
    up = unit(tuple(u - dot(up, out) * o for u, o in zip(up, out)))
    side = cross(up, out)
    a = math.radians(turn)
    up, side = (tuple(math.cos(a) * u + math.sin(a) * s for u, s in zip(up, side)), tuple(math.cos(a) * s - math.sin(a) * u for u, s in zip(up, side)))
    pick = AXES[along]
    pts = [pick(s["verts"][i]) for s, t in parts for tri in t for i in tri]
    lo, hi = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
    mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
    if armor:
        half = [scale * (hi[k] - lo[k]) / 2 for k in (0, 1)]
        depth = []
        for s in armor:
            for tri in s["tris"]:
                p = [tuple(x - y for x, y in zip(s["verts"][i], at)) for i in tri]
                c = tuple(sum(q[k] for q in p) / 3 for k in range(3))
                if dot(c, out) > -14 and any(abs(dot(q, side)) < half[0] * 0.7 and abs(dot(q, up)) < half[1] * 0.8 for q in p + [c]):
                    depth.append(max(dot(q, out) for q in p + [c] if abs(dot(q, side)) < half[0] * 0.7 and abs(dot(q, up)) < half[1] * 0.8))
        if not depth:
            raise SystemExit("FAIL: no armor under a part at %s" % (at,))
        at = tuple(x + (max(depth) - sink) * o for x, o in zip(at, out))
    flip = -1 if mirror else 1

    def move(v):
        x, y, z = (scale * (q - m) for q, m in zip(pick(v), mid))
        return tuple(at[k] + flip * x * side[k] + y * up[k] + z * out[k] for k in range(3))
    return [(3, (dict(s, verts=[move(v) for v in s["verts"]]), [(t[0], t[2], t[1]) for t in tris] if mirror else tris)) for s, tris in parts]


def kit(src, armor):
    """Every strapped part: {piece: [(part, bone)]}. armor: {piece: posed T-51 shapes}."""
    on = {p: [] for p in PIECES}

    def add(piece, bone, *args, **more):
        on[piece] += [(q, bone) for q in put(*args, **more)]
    # torso: the neck guard, bomb-suit style, round the helmet and off it
    add("body", "Chest", parts_of(src, COLLAR, (3,)), (0, -23.0, 131), (0, 0, 1), (0, 1, 0), 1.55, along="collar")
    # thighs: front and a little outside, clear of the hands
    add("lleg", "LLeg_Thigh", parts_of(src, LEFT_LEG, (2, 4)), (-14.5, 8, 74), (0, 0, -1), (-0.45, 0.9, 0), 1.15, armor["lleg"], sink=4.0)
    add("rleg", "RLeg_Thigh", parts_of(src, RIGHT_LEG, (2, 3, 4, 5)), (14.5, 8, 74), (0, 0, -1), (0.45, 0.9, 0), 1.15, armor["rleg"], sink=2.0)
    # calves: a pouch outside each
    for side, piece, bone in ((-1, "lleg", "LLeg_Calf"), (1, "rleg", "RLeg_Calf")):
        add(piece, bone, parts_of(src, LEFT_LEG, (3,)), (side * 22, -1, 42), (0, 0, 1), (side, 0.0, 0.05), 1.3, armor[piece], sink=1.0, mirror=side > 0)
    # forearms: a wrench and a screwdriver on the left, a blowtorch on the right
    add("larm", "LArm_ForeArm1", parts_of(src, WRENCH, None), (-32, -2.5, 94), (0.33, -0.05, 0.94), (-0.94, 0.1, 0.33), 0.72, armor["larm"], sink=0.3)
    add("larm", "LArm_ForeArm1", parts_of(src, DRIVER, None), (-32, -8.5, 94), (0.33, -0.05, 0.94), (-0.94, -0.1, 0.33), 0.72, armor["larm"], sink=0.5)
    add("rarm", "RArm_ForeArm1", parts_of(src, TORCH, None), (32, -5, 95), (-0.33, -0.05, 0.94), (0.94, 0.0, 0.33), 0.6, armor["rarm"], sink=2.2, along="torch")
    # helmet: the Railway Rifle's own sight over the right eye
    add("helmet", "HEAD", parts_of(src, SIGHT, None), (6.5, 1.5, 150.8), (0, 0, 1), (0, 1, 0), 1.5, along="collar")
    return on


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("src")
    ap.add_argument("outdir")
    ap.add_argument("--only", default=",".join(PIECES))
    args = ap.parse_args()
    pa = os.path.join(args.meshes, "meshes/actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    model = lambda p: os.path.join(pa, "mods", "pa_t51_%s.nif" % p)
    on = kit(os.path.join(args.src, "meshes"), {p: place["posed"](model(p), bones) for p in PIECES})
    for piece in args.only.split(","):
        base = os.path.join(args.outdir, "arm", "SapperTorso.nif") if piece == "body" else model(piece)
        write("hat" if piece == "helmet" else piece, base, os.path.join(args.outdir, "Sapper%s.nif" % PIECES[piece]), on[piece], [], bones)
        if piece in ("larm", "rarm"):
            jugg["first_person"](os.path.join(pa, "mods", "pa_t51_%s_1st.nif" % piece), os.path.join(args.outdir, "Sapper%s_1st.nif" % PIECES[piece]))


if __name__ == "__main__":
    main()
