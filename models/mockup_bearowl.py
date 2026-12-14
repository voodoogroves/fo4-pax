#!/usr/bin/env python3
"""Mock up Pack Bear-Owl on the X-01 (flat colours; no game model is written). Standard library only.

  python3 -I mockup_bearowl.py [OUTDIR] [--only NAME]

Reads the X-01 pieces from the build's extracted folder (~/Games/pax-build/extracted, made by
build/build.sh) and the Pack meshes from the build's extracted folder (DLC04 armor/pack: the
underarmor 04 fur cards, the ultralight chest 02 feather necklace, the mask 02 bird mask).
Draws bearowl_<name>.png (six views). Coordinates: X to the wearer's right, Y forward, Z up.

Fur is scattered, not skinned: the 44 small fur cards from the Pack trousers are copied over the
chosen X-01 surfaces (many copies, each turned to lie on the surface with its long side down,
varied in size), which is how a build would stitch the cover from more than one fur skin.
Feathers: the necklace on the shoulder collar, and its cards hung from the blue dome down over
the orange band and from the purple elbow piece down over the green (owner, 2026-12-11).
Claws on the feet, which get no fur. The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import math
import os
import random
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
nifpreview = runpy.run_path(os.path.join(HERE, "nifpreview.py"))
Nif, render, loose_parts = nifpreview["Nif"], nifpreview["render"], nifpreview["loose_parts"]
COLOURS = nifpreview["COLOURS"]
place = runpy.run_path(os.path.join(HERE, "placeshield.py"))

PA = os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/powerarmor/characterassets/")
PACK = os.path.expanduser("~/Games/pax-build/extracted/meshes/dlc04/armor/pack/")     # build.sh extracts it from Nuka-World

# Preview colours (nifpreview part numbers; the palette is set in main).
SUIT, FUR, FRAME, MASK, BEAK = 1, 2, 3, 4, 5
FEATHERS = (6, 7, 8, 9, 10)


# ---- vector helpers ----------------------------------------------------------------------
def sub(a, b): return tuple(a[k] - b[k] for k in range(3))
def add(a, b): return tuple(a[k] + b[k] for k in range(3))
def mul(a, s): return tuple(c * s for c in a)
def dot(a, b): return sum(a[k] * b[k] for k in range(3))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return tuple(c / n for c in a)
def mean(vs): return tuple(sum(v[k] for v in vs) / len(vs) for k in range(3))


def shape_of(verts, tris):
    return {"verts": verts, "tris": tris, "weights": [], "bones": []}


def object_of(colour, verts, tris):
    return (colour, (shape_of(verts, tris), tris))


# ---- the suit ------------------------------------------------------------------------------
def suit_pieces(bones):
    """name -> list of (shape, loose parts) for each X-01 piece, in suit space."""
    out = {}
    for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg"):
        shapes = place["posed"](PA + "mods/pa_x1_%s.nif" % n, bones)
        out[n] = [(q, loose_parts(q)) for q in shapes]
    return out


def part_surface(pieces, name, part, shape=-1):
    """Triangles (as vertex triples) of one loose part (largest first) of a piece."""
    q, parts = pieces[name][shape]
    return [tuple(q["verts"][i] for i in t) for t in parts[part]]


def axis_of(tris):
    """A line through the middle of a roughly tube-shaped part: mean of its top and bottom fifth."""
    vs = [v for t in tris for v in t]
    vs.sort(key=lambda v: v[2])
    k = max(3, len(vs) // 5)
    return mean(vs[:k]), mean(vs[-k:])


def nearest_on(axis, p):
    a, b = axis
    d = sub(b, a)
    t = max(0.0, min(1.0, dot(sub(p, a), d) / (dot(d, d) or 1.0)))
    return add(a, mul(d, t))


# ---- the card libraries --------------------------------------------------------------------
def cards_of(path, shape_match, skip_largest=False):
    """Loose cards of one shape: (verts, tris, centre, long axis, normal, length), re-indexed."""
    nif = Nif(path)
    cards = []
    for q in nif.shapes():
        if shape_match not in q["name"]:
            continue
        for g in loose_parts(q)[1 if skip_largest else 0:]:
            ids = sorted({i for t in g for i in t})
            at = {v: n for n, v in enumerate(ids)}
            verts = [q["verts"][i] for i in ids]
            tris = [tuple(at[i] for i in t) for t in g]
            centre = mean(verts)
            # long axis: farthest vertex pair direction (cards are thin leaves)
            far = max(verts, key=lambda v: dot(sub(v, centre), sub(v, centre)))
            along = norm(sub(far, centre))
            far2 = max(verts, key=lambda v: abs(dot(sub(v, centre), along)))
            along = norm(mul(sub(far2, centre), 1.0 if dot(sub(far2, centre), along) > 0 else -1.0))
            area_n = (0.0, 0.0, 0.0)
            for t in tris:
                a, b, c = (verts[i] for i in t)
                area_n = add(area_n, cross(sub(b, a), sub(c, a)))
            if dot(area_n, area_n) < 1e-9:
                continue
            nrm = norm(area_n)
            along = norm(sub(along, mul(nrm, dot(along, nrm))))
            length = max(abs(dot(sub(v, centre), along)) for v in verts) * 2
            cards.append((verts, tris, centre, along, nrm, length))
    return cards


def lay(card, at, A, N, size, spin=0.0):
    """The card moved so its middle is at `at`, long axis along A, face along N, scaled by `size`."""
    verts, tris, centre, a, n, _ = card
    b = cross(n, a)
    if spin:
        c, s = math.cos(spin), math.sin(spin)
        A, B = norm(add(mul(A, c), mul(cross(N, A), s))), None
    else:
        B = None
    A = norm(sub(A, mul(N, dot(A, N))))
    B = cross(N, A)
    out = []
    for v in verts:
        d = sub(v, centre)
        x, y, z = dot(d, a), dot(d, b), dot(d, n)
        out.append(tuple(at[k] + size * (x * A[k] + y * B[k] + z * N[k]) for k in range(3)))
    return out, tris


# ---- scattering fur ------------------------------------------------------------------------
def scatter(cards, tris, axis, density, size, lift, rnd, keep=None, tilt=16.0, colour=FUR, spin=0.4,
            hang=False, heading=(0.0, 0.0, -1.0)):
    """Copies of the fur cards over a surface, long side down; density is cards per 100 square units."""
    areas, normals = [], []
    for a, b, c in tris:
        cr = cross(sub(b, a), sub(c, a))
        areas.append(math.sqrt(dot(cr, cr)) / 2)
        n = norm(cr)
        mid = mean((a, b, c))
        if dot(n, sub(mid, nearest_on(axis, mid))) < 0:
            n = mul(n, -1.0)
        normals.append(n)
    ok = [i for i in range(len(tris)) if not keep or keep(mean(tris[i]), normals[i])]
    total = sum(areas[i] for i in ok)
    count = int(total * density / 100.0)
    out = []
    for _ in range(count):
        r, acc = rnd.uniform(0, total), 0.0
        for i in ok:
            acc += areas[i]
            if acc >= r:
                break
        a, b, c = tris[i]
        u, v = rnd.random(), rnd.random()
        if u + v > 1:
            u, v = 1 - u, 1 - v
        pt = add(a, add(mul(sub(b, a), u), mul(sub(c, a), v)))
        N = normals[i]
        down = sub(heading, mul(N, dot(N, heading)))             # which way is down (or back) along the surface
        if dot(down, down) < 0.05:                              # facing up or down: any direction
            down = (math.cos(rnd.uniform(0, 6.3)), math.sin(rnd.uniform(0, 6.3)), 0.0)
        A = norm(down)
        t = math.radians(tilt)
        A = norm(add(mul(A, math.cos(t)), mul(N, math.sin(t))))
        N2 = norm(cross(cross(A, N), A)) if dot(cross(A, N), cross(A, N)) > 1e-6 else N
        N2 = mul(N2, 1.0 if dot(N2, N) > 0 else -1.0)
        card = rnd.choice(cards)
        grown = size * rnd.uniform(0.8, 1.35)
        at = add(pt, mul(N, lift))
        if hang:                                                # the point is the card's top end
            at = add(at, mul(A, grown * card[5] / 2))
        verts, ctris = lay(card, at, A, N2, grown, rnd.uniform(-spin, spin))
        out.append(object_of(rnd.choice(colour) if isinstance(colour, tuple) else colour, verts, ctris))
    return out


# ---- the pieces of the look ---------------------------------------------------------------
def fur_cover(pieces, cards, rnd, density=70.0, size=1.35):
    """Fur on the arms' red forearm, purple elbow and blue dome (parts 0, 4 and 1), the back plate
    and the red leg shells. The orange and green arm parts stay bare for the feathers; so do the feet."""
    out = []
    for side in ("larm", "rarm"):
        for part in (0, 4, 1):
            tris = part_surface(pieces, side, part)
            out += scatter(cards, tris, axis_of(tris), density, size, 0.5, rnd)
    back = part_surface(pieces, "body", 1)
    out += scatter(cards, back, ((0.0, -6.0, 96.0), (0.0, -6.0, 135.0)), density * 0.8, size, 0.5, rnd,
                   keep=lambda m, n: n[1] < -0.2)
    for side in ("lleg", "rleg"):
        leg = part_surface(pieces, side, 0)
        out += scatter(cards, leg, axis_of(leg), density, size, 0.5, rnd,
                       keep=lambda m, n: n[0] * (1 if m[0] > 0 else -1) > -0.3)
    return out


def claws(pieces, side, rnd, count=4, length=8.0, radius=1.3, inset=0.0):
    """Claws along the front of a foot (the blue foot block, part 1 of the leg): cones pointing
    forward and down, set on the foot's front edge."""
    foot = part_surface(pieces, side, 1)
    vs = [v for t in foot for v in t]
    lo, hi = min(v[0] for v in vs), max(v[0] for v in vs)
    lo, hi = lo + inset * (hi - lo), hi - inset * (hi - lo)     # inset pulls the outer claws in off the tapered edge
    out = []
    for n in range(count):
        x = lo + (hi - lo) * (n + 0.5) / count
        near = [v for v in vs if abs(v[0] - x) < (hi - lo) / count / 2 and v[2] < 12]
        if not near:                                   # none in the window: the nearest few
            near = sorted((v for v in vs if v[2] < 12), key=lambda v: abs(v[0] - x))[:6]
        tip = max(near, key=lambda v: v[1])
        tip = (x, tip[1], tip[2])                       # spread evenly even where the foot's vertices are few
        base = add(tip, (0.0, -1.0, 0.3))
        axis = norm((0.0, 1.0, -0.45))
        u = norm(cross(axis, (1.0, 0.0, 0.0)))
        w = cross(axis, u)
        verts = [add(base, mul(axis, length))]
        for k in range(6):
            th = 2 * math.pi * k / 6
            verts.append(add(base, add(mul(u, radius * math.cos(th)), mul(w, radius * math.sin(th)))))
        tris = [(0, 1 + k, 1 + (k + 1) % 6) for k in range(6)]
        out.append(object_of(BEAK, verts, tris))
    return out


def necklace(feathers_path, at, scale, rnd):
    """The Pack feather necklace (collar and 16 cards) on the shoulder collar, each card a colour."""
    nif = Nif(feathers_path)
    out = []
    for q in nif.shapes():
        parts = loose_parts(q)
        collar = parts[0]
        cv = [q["verts"][i] for t in collar for i in t]
        centre = mean(cv)
        for n, g in enumerate(parts):
            ids = sorted({i for t in g for i in t})
            at_i = {v: k for k, v in enumerate(ids)}
            verts = [tuple(at[k] + scale * (q["verts"][i][k] - centre[k]) for k in range(3)) for i in ids]
            tris = [tuple(at_i[i] for i in t) for t in g]
            out.append(object_of(FEATHERS[n % len(FEATHERS)] if n else BEAK, verts, tris))
    return out


def flat_feathers(pieces, cards, side, rnd, part, density=14.0, size=1.9):
    """The necklace's cards laid flat on an arm part, hung point-down from its top: the first
    from the fur's lower edge (the blue dome) over the orange band, the second over the green."""
    tris = part_surface(pieces, side, part)
    zs = [v[2] for t in tris for v in t]
    cut = max(zs) - 0.55 * (max(zs) - min(zs))
    return scatter(cards, tris, axis_of(tris), density, size, 0.9, rnd, tilt=3.0, spin=0.2, hang=True,
                   colour=FEATHERS, keep=lambda m, n: m[2] > cut)


def bird_mask(at, scale, spin=0.0):
    """The Pack bird mask (mask and feather crest) set on the helmet's face."""
    nif = Nif(PACK + "dlc04_zoogang_mask02_m.nif")
    out = []
    c, s = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    for q in nif.shapes():
        parts = loose_parts(q)
        base = [q["verts"][i] for t in parts[0] for i in t]
        centre = mean(base)
        for n, g in enumerate(parts):
            ids = sorted({i for t in g for i in t})
            at_i = {v: k for k, v in enumerate(ids)}
            verts = []
            for i in ids:
                x, y, z = (scale * (q["verts"][i][k] - centre[k]) for k in range(3))
                verts.append((at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z))
            out.append(object_of(MASK if n == 0 else FEATHERS[n % len(FEATHERS)], verts,
                                 [tuple(at_i[i] for i in t) for t in g]))
    return out


MASK_AT = ((-1.2, 9.0, 143.0), 2.6)      # where the bird mask sits on the helmet, and its scale


def chop_helmet(pieces, mask):
    """Remove the helmet's triangles that stand inside the mask's outline and in front of its back,
    so the helmet does not poke through the mask (the build would cut the same triangles)."""
    body = [v for c, (q, t) in mask if c == MASK for tri in t for v in (q["verts"][i] for i in tri)]
    lo = [min(v[k] for v in body) - 0.6 for k in range(3)]
    hi = [max(v[k] for v in body) + 0.6 for k in range(3)]
    kept, gone = [], 0
    for q, parts in pieces["helmet"]:
        keep = []
        for t in q["tris"]:
            m = mean([q["verts"][i] for i in t])
            inside = lo[0] <= m[0] <= hi[0] and lo[2] <= m[2] <= hi[2] and m[1] >= lo[1] + 1.0
            gone += inside
            if not inside:
                keep.append(t)
        kept.append((q, keep))
    print("helmet triangles cut for the mask:", gone)
    return kept


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/x01-study"))
    ap.add_argument("--only", default="")
    ap.add_argument("--size", type=int, default=560)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    COLOURS[:] = [("suit", (120, 124, 130)), ("fur", (140, 96, 58)), ("frame", (70, 70, 72)),
                  ("mask", (222, 214, 190)), ("beak", (230, 160, 40)),
                  ("f1", (60, 160, 200)), ("f2", (210, 70, 90)), ("f3", (230, 190, 50)),
                  ("f4", (80, 180, 110)), ("f5", (150, 90, 200)), ("z", (0, 0, 0))]
    bones = place["skeleton"](PA + "skeleton.nif")
    pieces = suit_pieces(bones)
    helmet = chop_helmet(pieces, bird_mask(*MASK_AT))
    suit = [(SUIT, (q, t)) for n in pieces if n != "helmet" for q, parts in pieces[n] for t in [q["tris"]]]
    suit += [(SUIT, (q, keep)) for q, keep in helmet]
    suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    rnd = random.Random(7)
    fur_cards = cards_of(PACK + "pack_underarmor_04_m.nif", "_Fur")
    leaf_cards = cards_of(PACK + "dlc04_zoogang_ultralightchest_02_m.nif", "UltraLightChest", skip_largest=True)
    print("fur cards", len(fur_cards), "feather cards", len(leaf_cards))
    looks = {
        "suit": lambda: [],
        "fur": lambda: fur_cover(pieces, fur_cards, rnd),
        "full": lambda: (fur_cover(pieces, fur_cards, rnd)
                         + necklace(PACK + "dlc04_zoogang_ultralightchest_02_m.nif", (0.0, 0.0, 142.0), 1.9, rnd)
                         + sum((flat_feathers(pieces, leaf_cards, side, rnd, 3)
                                + flat_feathers(pieces, leaf_cards, side, rnd, 2)
                                for side in ("larm", "rarm")), [])
                         + sum((claws(pieces, side, rnd) for side in ("lleg", "rleg")), [])
                         + bird_mask(*MASK_AT)),
    }
    looks["head"] = lambda: bird_mask(*MASK_AT)
    for name, make in looks.items():
        if args.only and args.only != name:
            continue
        parts = make()
        scene = suit
        if name == "head":                                       # the helmet only, close up
            scene = [(SUIT, (q, keep)) for q, keep in helmet]
        render(scene + parts, args.size, os.path.join(args.outdir, "bearowl_%s.png" % name))
        print("drew", name, len(parts), "objects", sum(len(s[1][1]) for s in parts), "triangles", flush=True)


if __name__ == "__main__":
    main()
