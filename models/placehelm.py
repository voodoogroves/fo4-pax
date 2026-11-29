#!/usr/bin/env python3
"""Mock up toppers for the Raider helmet: a road sign bent over the crown, or a hat. Standard library only.

  python3 -I placehelm.py MESHES OUTDIR

MESHES holds what placeharness.py asks for under actors/powerarmor/characterassets/, plus
  setdressing/signage/roadsigns/signroad_onewayr_nopost01.nif, clothes/hats/gohardhat.nif,
  clothes/hats/gohistoricnavyhat.nif, setdressing/construction/trafficcone01.nif
Writes helm_<name>.png (head, six views) for the sign and each hat. Model coordinates: X to the
wearer's right, Y forward, Z up. Previews only: no game model is written. The pictures are
derived from game files: keep them out of every repo.
"""
import argparse
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
harness = runpy.run_path(os.path.join(HERE, "placeharness.py"))
place, nifpreview, Nif, render = (harness[n] for n in ("place", "nifpreview", "Nif", "render"))
model, prism, unit = harness["model"], harness["prism"], harness["unit"]

# Preview colours (nifpreview part numbers).
TOPPER, TRIM, BOLT, SUIT = 7, 4, 5, 10

# The sign: size, how far back its middle line runs, clearance over the helmet, and its slant
# (degrees round the up axis, for a crooked fit).
SIGN = dict(path="setdressing/signage/roadsigns/signroad_onewayr_nopost01", scale=0.84, y=-1.0,
            gap=0.7, slant=7.0)
# Each hat: model, scale, where the middle of its underside sits, lean to the side and backward
# tip in degrees.
HATS = {
    "hardhat": dict(path="clothes/hats/gohardhat", scale=1.5, at=(0.8, -1.5, 150.5), lean=9.0, tip=6.0),
    "navyhat": dict(path="clothes/hats/gohistoricnavyhat", scale=1.3, at=(0.0, -1.5, 150.0), lean=6.0, tip=4.0),
    "cone": dict(path="setdressing/construction/trafficcone01", scale=0.55, at=(1.5, -2.5, 153.8), lean=13.0, tip=8.0),
}


def shape_of(colour, verts, tris):
    return (colour, ({"verts": verts, "tris": tris, "weights": [], "bones": []}, tris))


def outline(points):
    """The upper convex line over (x, z) points, left to right. Below its widest points it follows
    the helmet's sides inward, so a sheet's ends are bent in against them."""
    line = []
    for p in sorted(set(points)):
        while len(line) > 1 and ((line[-1][0] - line[-2][0]) * (p[1] - line[-2][1])
                                 - (line[-1][1] - line[-2][1]) * (p[0] - line[-2][0])) >= 0:
            line.pop()
        line.append(p)
    def side(end, sign):                      # down one side of the helmet, a step at a time
        out, x = [], end[0]
        for step in range(1, 16):
            z = end[1] - 2.0 * step
            near = [sign * p[0] for p in points if abs(p[1] - z) < 2.5 and sign * p[0] > 0]
            if near:
                x = sign * min(sign * x, max(near))     # inward only
            out.append((x, z))
        return out
    left = min(range(len(line)), key=lambda i: line[i][0])
    right = max(range(len(line)), key=lambda i: line[i][0])
    line = line[left:right + 1]
    return side(line[0], -1)[::-1] + line + side(line[-1], 1)


def shell_of(meshes, bones):
    """The helmet's shell on the skeleton, without its spikes and hoses."""
    path = os.path.join(meshes, "actors/powerarmor/characterassets/mods/pa_raider_helmet.nif")
    shape = max(place["posed"](path, bones), key=lambda q: len(q["tris"]))
    out = []                                   # points all over each face, not only its corners
    for t in nifpreview["loose_parts"](shape)[0]:
        a, b, c = (shape["verts"][i] for i in t)
        out += [tuple(a[k] + (b[k] - a[k]) * i / 8 + (c[k] - a[k]) * j / 8 for k in range(3))
                for i in range(9) for j in range(9 - i)]
    return out


def sign(meshes, shell, mapping=None):
    """The sheet bent over the helmet from ear to ear, bolted near each end. Its lettering reads
    from in front of the wearer."""
    shape = model(meshes, SIGN["path"])[0]
    verts, tris = [tuple(v) for v in shape["verts"]], list(shape["tris"])
    for _ in range(4):                          # many small triangles, so it can bend
        mids, split = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in mids:
                mids[key] = len(verts)
                verts.append(tuple((verts[a][k] + verts[b][k]) / 2 for k in range(3)))
            return mids[key]
        for a, b, c in tris:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            split += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        tris = split
    scale, gap = SIGN["scale"], SIGN["gap"]
    half_w = max(abs(v[1]) for v in verts) * scale
    slab = [(p[0], p[2]) for p in shell if abs(p[1] - SIGN["y"]) < half_w + 1.0]
    line = outline(slab)
    lengths = [math.dist(a, b) for a, b in zip(line, line[1:])]
    top = max(range(len(line)), key=lambda i: (line[i][1], -abs(line[i][0])))
    middle = sum(lengths[:top]) - line[top][0]      # arc length at x = 0

    def on_line(s):
        for (a, b), n in zip(zip(line, line[1:]), lengths):
            if s <= n:
                break
            s -= n
        d = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
        return (a[0] + d[0] * s, a[1] + d[1] * s), (-d[1], d[0])

    def normal(s):                               # averaged, so corners bend and do not fold
        near = [on_line(s + o)[1] for o in (-2.0, -1.0, 0.0, 1.0, 2.0)]
        return unit((sum(n[0] for n in near), sum(n[1] for n in near), 0.0))

    face = verts[0][2]                          # the sheet is flat, both its faces in one place

    def world(v, lift=0.0):
        x, y = -v[0] * scale, -v[1] * scale     # turned half round, to read from the front
        lift += (v[2] - face) * scale
        s = middle + x
        (px, pz), _ = on_line(s)
        n = normal(s)
        up = gap + lift
        return (px + n[0] * up, SIGN["y"] + y + x * math.tan(math.radians(SIGN["slant"])), pz + n[1] * up)
    if mapping is not None:                     # for a model writer: where a model point ends up
        mapping.append(world)
    out = [shape_of(TOPPER, [world(v) for v in verts], tris)]
    uses = {}                                    # rim edges belong to one triangle only
    faces = {}                                   # the model has both faces in one place: count once
    for t in tris:
        faces[frozenset(tuple(round(n, 2) for n in verts[i]) for i in t)] = t
    for a, b, c in faces.values():
        for i, j in ((a, b), (b, c), (c, a)):
            key = tuple(sorted((tuple(round(n, 2) for n in verts[i]), tuple(round(n, 2) for n in verts[j]))))
            uses.setdefault(key, []).append((i, j))
    for found in uses.values():                  # a rim gives the thin sheet a visible edge
        if len(found) == 1:
            a, b = (verts[i] for i in found[0])
            out.append(shape_of(TRIM, [world(a), world(b), world(b, 0.5), world(a, 0.5)],
                                [(0, 1, 2), (0, 2, 3)]))
    end = max(abs(v[0]) for v in verts)
    for x in (-end + 3.0, end - 3.0):
        spot = world((x, 0.0, face))
        n = normal(middle - x * scale)
        q = prism(spot, (n[0], 0.0, n[1]), 1.1, 1.0)
        out.append(shape_of(BOLT, q["verts"], q["tris"]))
    print("sign: %.0f long over the head, %.0f wide" % (2 * end * scale, 2 * half_w))
    return out


def hat(meshes, spec):
    shapes = model(meshes, spec["path"])
    points = [s["verts"][i] for s in shapes for t in s["tris"] for i in t]
    low = [min(p[k] for p in points) for k in range(3)]
    high = [max(p[k] for p in points) for k in range(3)]
    base = ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2])
    c, s = math.cos(math.radians(spec["lean"])), math.sin(math.radians(spec["lean"]))
    d, t = math.cos(math.radians(spec["tip"])), math.sin(math.radians(spec["tip"]))

    def world(v):
        x, y, z = ((v[k] - base[k]) * spec["scale"] for k in range(3))
        x, z = x * c + z * s, -x * s + z * c      # lean toward the wearer's right
        y, z = y * d - z * t, y * t + z * d       # tipped back
        return tuple(p + q for p, q in zip((x, y, z), spec["at"]))
    return [shape_of(TOPPER if n == 0 else TRIM, [world(v) for v in q["verts"]], q["tris"])
            for n, q in enumerate(shapes)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("outdir")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    pa = os.path.join(meshes, "actors/powerarmor/characterassets")
    bones = place["skeleton"](os.path.join(pa, "skeleton.nif"))
    head = [(SUIT, (q, q["tris"])) for q in place["posed"](os.path.join(pa, "mods/pa_raider_helmet.nif"), bones)]
    shell = shell_of(meshes, bones)
    os.makedirs(args.outdir, exist_ok=True)
    toppers = {"sign": sign(meshes, shell)}
    toppers.update((name, hat(meshes, spec)) for name, spec in HATS.items())
    for name, parts in toppers.items():
        render(head + parts, 500, os.path.join(args.outdir, "helm_%s.png" % name))
        print("drawn", name)


if __name__ == "__main__":
    main()
