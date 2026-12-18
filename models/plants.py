#!/usr/bin/env python3
"""Where the Dark Whisperer's plants sit on the posed X-01: brain fungus, blight pods and glowing fungus. Standard library.

Used by mockup_plants.py (a flat-colour render) and writewhisperer.py (the game models). `layout(pieces)` returns one dict per
placed plant part: piece, bone, source path and shape, the placed vertices and triangles (posed world space, X to the wearer's
right, +Y the chest side, Z up) and the source vertex ids, so the writer can copy each vertex's UVs.

A cluster is a few whole plant parts (a dome, a pod, a stalk) set on the suit's outer surface: each part's anchor is found by a
ray onto the named piece, the part stands along the surface normal, and a random yaw and size vary it. Sources are the plants'
own loose parts, unskinned, extracted to work/whisperer/plants/meshes (baunpack of landscape/plants, dlc03/landscape/plants).
"""
import math
import os
import random
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC = os.path.join(REPO, "work/whisperer/plants/meshes/")
BRAIN = [SRC + "landscape/plants/fungusbrain0%d.nif" % n for n in (1, 2, 3)]
BLIGHT = [SRC + "dlc03/landscape/plants/blight01.nif"]
GLOW = [SRC + "landscape/plants/wastelandfungusstalk0%d.nif" % n for n in (1, 2)]

FEVER = SRC + "dlc04/landscape/plants/feverblossomplant01.nif"
FLOWER = SRC + "dlc04/landscape/plants/ingredients/feverblossom_ingredient.nif"
VINE_AT = (37.0, 12.0, 99.0)      # in FEVER's own space: the flower at the end of the stem (parts 5, 6, 18, 19)
VINE_REACH = 32.0                 # how much of the stem back from that flower the vine piece keeps

_np = runpy.run_path(os.path.join(HERE, "nifpreview.py"))
Nif, loose_parts = _np["Nif"], _np["loose_parts"]


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return tuple(x / n for x in a)


def parts_of(paths, pods=False):
    """Every whole plant part of the sources: dict(path, shape, ids, verts, tris, base, height, width). LOD copies (`_1`) are skipped.
    `base` is where the part attaches: the bottom centre of a dome or stalk, the top centre of a pod."""
    out = []
    for path in paths:
        for q in Nif(path).shapes():
            if "_1:" in q["name"] or q["name"].startswith("VisibilityEditor"):
                continue
            for part in loose_parts(q):
                ids = sorted({i for t in part for i in t})
                at = {v: n for n, v in enumerate(ids)}
                verts = [q["verts"][i] for i in ids]
                zs = [v[2] for v in verts]
                z0, z1 = min(zs), max(zs)
                edge = z1 if pods else z0
                ring = [v for v in verts if abs(v[2] - edge) < 0.12 * (z1 - z0) + 0.3]
                cx = sum(v[0] for v in ring) / len(ring)
                cy = sum(v[1] for v in ring) / len(ring)
                out.append({"path": path, "shape": q["name"], "ids": ids, "verts": verts,
                            "tris": [tuple(at[i] for i in t) for t in part], "base": (cx, cy, edge), "height": z1 - z0,
                            "width": max(max(v[0] for v in verts) - min(v[0] for v in verts),
                                         max(v[1] for v in verts) - min(v[1] for v in verts)), "pod": pods})
    return out


SMALL = os.path.expanduser("~/Games/pax-build/extracted/meshes/setdressing/brahminskull/brahmincranium.nif")      # the brahmin skull: part 0 is the skull, parts 1 to 3 its horns (100, 84, 79 tris)


def horn_parts(path):
    """Each loose part of a horn model as a plant part: the root (the thicker end) at the origin, the long axis turned to +z,
    the part's own curl kept (it bends toward +x). `height` is its length root to tip."""
    q = next(iter(Nif(path).shapes()))
    out = []
    for tris in sorted(loose_parts(q), key=len, reverse=True):
        ids = sorted({i for t in tris for i in t})
        at = {v: n for n, v in enumerate(ids)}
        pts = [q["verts"][i] for i in ids]
        cen = tuple(sum(v[k] for v in pts) / len(pts) for k in range(3))
        a = max(pts, key=lambda v: math.dist(v, cen))
        b = max(pts, key=lambda v: math.dist(v, a))
        axis = unit(sub(b, a))
        length = math.dist(a, b)

        def girth(end):
            near = [v for v in pts if math.dist(v, end) < 0.25 * length]
            return sum(math.sqrt(max(0.0, dot(sub(v, end), sub(v, end)) - dot(sub(v, end), axis) ** 2)) for v in near) / len(near)
        root, tip = (a, b) if girth(a) >= girth(b) else (b, a)
        z = unit(sub(tip, root))
        x = unit(sub(sub(cen, root), tuple(dot(sub(cen, root), z) * c for c in z))) if length > 0 else (1.0, 0.0, 0.0)
        y = cross(z, x)
        near = [v for v in pts if math.dist(v, root) < 0.1 * length]
        base = tuple(sum(v[k] for v in near) / len(near) for k in range(3))
        verts = [(dot(sub(v, base), x), dot(sub(v, base), y), dot(sub(v, base), z)) for v in pts]
        out.append({"path": path, "shape": q["name"], "ids": ids, "verts": verts, "tris": [tuple(at[i] for i in t) for t in tris],
                    "base": (0.0, 0.0, 0.0), "height": length, "width": 0.0, "pod": False})
    return out


def whole_flower():
    """The ingredient model as one plant part: every triangle of its shape (petals and leaves), attached at the bottom centre."""
    q = next(iter(Nif(FLOWER).shapes()))
    ids = sorted({i for t in q["tris"] for i in t})
    at = {v: n for n, v in enumerate(ids)}
    verts = [q["verts"][i] for i in ids]
    z0 = min(v[2] for v in verts)
    low = [v for v in verts if v[2] < z0 + 2.0]
    return {"path": FLOWER, "shape": q["name"], "ids": ids, "verts": verts, "tris": [tuple(at[i] for i in t) for t in q["tris"]],
            "base": (sum(v[0] for v in low) / len(low), sum(v[1] for v in low) / len(low), z0), "height": max(v[2] for v in verts) - z0,
            "width": 11.0, "pod": False}


def vine_piece():
    """A short length of the Fever Blossom's stem with the flower at its end: the stem's triangles within VINE_REACH of the flower, plus the
    flower's own parts. `base` is the cut end (the farthest stem vertices), `axis` runs from there to the flower."""
    nif = Nif(FEVER)
    q = next(x for x in nif.shapes() if "_1:" not in x["name"])
    parts = sorted(loose_parts(q), key=len, reverse=True)
    near = lambda v: math.dist(v, VINE_AT) < VINE_REACH
    stem = [t for t in parts[0] if all(near(q["verts"][i]) for i in t)]
    flower = [t for pt in parts[1:] if 15 < len(pt) <= 30 and near(q["verts"][next(iter(pt[0]))]) for t in pt]
    tris = stem + flower
    head_ids = {i for t in flower for i in t}
    ids = sorted({i for t in tris for i in t})
    at = {v: n for n, v in enumerate(ids)}
    verts = [q["verts"][i] for i in ids]
    far = sorted(verts, key=lambda v: -math.dist(v, VINE_AT))[:8]
    base = tuple(sum(v[k] for v in far) / len(far) for k in range(3))
    return {"path": FEVER, "shape": q["name"], "ids": ids, "verts": verts, "tris": [tuple(at[i] for i in t) for t in tris],
            "head": [i in head_ids for i in ids], "base": base, "axis": unit(sub(VINE_AT, base)), "height": 0, "width": 0, "pod": False}


def stand_vine(part, anchor, n, along, scale, lift):
    """The vine piece laid along the wall: its cut end at `anchor` (sunk a little), its axis running along `along` (flattened onto the wall)
    and rising `lift` (0 to 1) away from it, so the flower stands off the armor."""
    a = sub(along, tuple(dot(along, n) * x for x in n))
    f1 = unit(tuple(a[k] / (math.sqrt(dot(a, a)) or 1.0) * (1.0 - lift) + n[k] * lift for k in range(3)))
    f2 = unit(cross(n, f1))
    f3 = cross(f1, f2)
    e1 = part["axis"]
    e2 = unit(cross((0.0, 0.0, 1.0), e1) if abs(e1[2]) < 0.9 else cross((1.0, 0.0, 0.0), e1))
    e3 = cross(e1, e2)
    bx = part["base"]
    local = []
    for v in part["verts"]:
        d = sub(v, bx)
        local.append((dot(d, e1), dot(d, e2), dot(d, e3)))
    best = None
    for roll in range(0, 360, 15):                     # turn the vine about its own axis so it lies flattest on the wall
        c, sn = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        out = []
        for x, y, z in local:
            y, z = c * y - sn * z, sn * y + c * z
            out.append(tuple(anchor[k] - 0.6 * n[k] + scale * (x * f1[k] + y * f2[k] + z * f3[k]) for k in range(3)))
        hi = [i for i, h in enumerate(part["head"]) if h]
        cen = tuple(sum(out[i][k] for i in hi) / len(hi) for k in range(3))
        # the head is a disc facing along the vine; turn it about its own centre to face away from the wall
        ax = unit(cross(f1, n)) if math.sqrt(dot(cross(f1, n), cross(f1, n))) > 1e-6 else f2
        cs, sg = dot(f1, n), math.sqrt(max(0.0, 1.0 - dot(f1, n) ** 2))
        for i in hi:
            d = sub(out[i], cen)
            kd, kv = dot(ax, d), cross(ax, d)
            out[i] = tuple(cen[k] + d[k] * cs + kv[k] * sg + ax[k] * kd * (1 - cs) for k in range(3))
        height = max(dot(sub(v, anchor), n) for v in out)
        if best is None or height < best[0]:
            best = (height, out)
    return best[1]


class Surface:
    """The outer surface of some posed shapes: rays in, hit point and smoothed normal out."""
    def __init__(self, shapes):
        self.tris = []
        for q in shapes:
            v = q["verts"]
            for a, b, c in q["tris"]:
                n = cross(sub(v[b], v[a]), sub(v[c], v[a]))
                area = math.sqrt(dot(n, n))
                if area > 1e-9:
                    mid = tuple((v[a][k] + v[b][k] + v[c][k]) / 3 for k in range(3))
                    self.tris.append((v[a], v[b], v[c], tuple(x / area for x in n), mid, area))

    def hit(self, origin, direction, facing=None):
        """First triangle the ray meets whose face looks against the ray (or toward `facing`). Returns (point, normal) or None."""
        best = None
        for p0, p1, p2, n, _, _ in self.tris:
            e1, e2 = sub(p1, p0), sub(p2, p0)
            h = cross(direction, e2)
            det = dot(e1, h)
            if abs(det) < 1e-12:
                continue
            f = 1.0 / det
            s = sub(origin, p0)
            u = f * dot(s, h)
            if u < 0 or u > 1:
                continue
            qv = cross(s, e1)
            v = f * dot(direction, qv)
            if v < 0 or u + v > 1:
                continue
            t = f * dot(e2, qv)
            if t > 0 and (best is None or t < best[0]) and dot(n, facing or tuple(-x for x in direction)) > 0.05:
                best = (t, n)
        if best is None:
            return None
        t, n = best
        point = tuple(origin[k] + direction[k] * t for k in range(3))
        total = (0.0, 0.0, 0.0)
        for _, _, _, tn, mid, area in self.tris:       # smooth: the area-weighted normal of the triangles within 3 units
            if math.dist(mid, point) < 3.0 and dot(tn, n) > 0.3:
                total = tuple(total[k] + tn[k] * area for k in range(3))
        return point, unit(total) if dot(total, total) > 0 else n


def frame(n, yaw):
    """Two tangent axes for normal n, turned by `yaw` degrees about it; (t1, t2, n) is right-handed."""
    ref = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
    t1 = unit(cross(ref, n))
    t2 = cross(n, t1)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    a = tuple(c * t1[k] + s * t2[k] for k in range(3))
    return a, cross(n, a)


def stand(part, anchor, n, scale, yaw, sink, flat=1.0):
    """The part's vertices, set with its attaching end at `anchor` and growing along n. Pods (attached at the top, tip down in the
    source) are turned over: (x, y, z) -> (x, -y, -z), a rotation, so winding is kept."""
    t1, t2 = frame(n, yaw)
    bx, by, bz = part["base"]
    out = []
    for x, y, z in part["verts"]:
        a, b, c = x - bx, y - by, z - bz
        if part["pod"]:
            b, c = -b, -c
        out.append(tuple(anchor[k] + scale * (a * t1[k] + b * t2[k] + c * flat * n[k]) - sink * n[k] for k in range(3)))
    return out


def stand_side(part, point, nrm, scale, yaw, bury, tilt):
    """A blight pod set like a shelf mushroom: tip down (the source's own way up), its cap against the wall at `point`, `bury`
    of its width sunk into the wall, the tip leaning `tilt` degrees away from the wall. `nrm` is the wall's normal, flattened level."""
    h = unit((nrm[0], nrm[1], 0.0))
    bx, by, bz = part["base"]
    zc = bz - 0.25 * part["height"]                    # the cap: the pod's widest part, near its top
    radius = 0.5 * part["width"] * scale
    centre = tuple(point[k] + h[k] * radius * (1.0 - 2.0 * bury) for k in range(3))
    k_axis = cross((0.0, 0.0, 1.0), h)                 # horizontal, along the wall
    c, sn = math.cos(math.radians(-tilt)), math.sin(math.radians(-tilt))   # negative: the tip (down) swings out, toward h
    cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    out = []
    for x, y, z in part["verts"]:
        a, b, d = x - bx, y - by, z - zc
        a, b = cy_ * a - sy_ * b, sy_ * a + cy_ * b    # yaw about the pod's own axis
        v = (a, b, d)
        kv = cross(k_axis, v)
        kd = dot(k_axis, v)
        r = tuple(v[i] * c + kv[i] * sn + k_axis[i] * kd * (1 - c) for i in range(3))   # Rodrigues: tilt about k_axis
        out.append(tuple(centre[i] + scale * r[i] for i in range(3)))
    return out


def layout(pieces, specs):
    """Place every cluster in `specs`. `pieces` is {piece name: posed shapes}. Each spec is a dict:
    name, piece, bone, kind ('brain', 'blight', 'glow', 'flower', 'vine'), at (x, y, z) a point near the surface, out (direction the surface faces,
    the ray comes from there), count, spread (cluster radius), scale, seed, sink, bury and tilt (blight: how much of a pod is sunk in the wall, how far its tip leans out), turn (degrees counterclockwise seen from above along `out`; offsets and yaws)."""
    sources = {"brain": parts_of(BRAIN), "blight": parts_of(BLIGHT, pods=True), "glow": parts_of(GLOW),
               "flower": [whole_flower()], "vine": [vine_piece()], "horn": horn_parts(SMALL)[1:]}
    if not sources["glow"]:
        raise SystemExit("FAIL: no glowing fungus parts")
    surfaces = {}
    placed = []
    for sp in specs:
        rng = random.Random(sp.get("seed", 1))
        if sp["piece"] not in surfaces:
            surfaces[sp["piece"]] = Surface(pieces[sp["piece"]])
        surf = surfaces[sp["piece"]]
        out = unit(sp["out"])
        pool = [p for p in sources[sp["kind"]] if sp["kind"] != "glow" or 12 < p["height"] < 24]
        if sp["kind"] == "brain":
            pool = [p for p in pool if p["width"] > 5]
        pool = rng.sample(pool, len(pool)) if pool else pool
        t1, t2 = frame(out, sp.get("yaw0", 0.0))
        for k in range(sp["count"]):
            r = sp["spread"] * math.sqrt(k / max(1, sp["count"] - 0.5)) if k else 0.0
            th = math.radians(137.5 * k + sp.get("turn", 0.0))
            p = tuple(sp["at"][i] + r * (math.cos(th) * t1[i] + math.sin(th) * t2[i]) for i in range(3))
            origin = tuple(p[i] + out[i] * 40.0 for i in range(3))
            hit = surf.hit(origin, tuple(-x for x in out), facing=out)
            if hit is None:
                print("MISS", sp["name"], k, [round(x, 1) for x in p])
                continue
            point, nrm = hit
            part = pool[k % len(pool)]
            size = sp["scale"] * (1.0 if k == 0 else 0.7 + 0.35 * rng.random()) * (1.0 if sp["kind"] != "glow" else 0.8 + 0.4 * rng.random())
            yaw = rng.uniform(0, 360) + sp.get("turn", 0.0)
            if sp["kind"] == "horn":            # one chosen horn, `length` long, its curl turned to `yaw`, grown along the wall's normal plus `tip`
                part = sources["horn"][sp.get("horn", 1)]
                size = sp["length"] / part["height"]
                yaw = sp.get("yaw", 0.0)
                if sp.get("fixed"):             # grow straight out along the spec's own direction, whatever the surface tilt where the ray landed
                    nrm = out
                if sp.get("tip"):
                    nrm = unit(tuple(nrm[i] + sp["tip"][i] for i in range(3)))
                if sp.get("curl"):              # turn the horn about its own axis until its tip bends toward the world direction `curl`
                    want = unit(sp["curl"])
                    best = None
                    h = part["height"]
                    tip_i = [i for i, v in enumerate(part["verts"]) if v[2] > 0.8 * h]
                    mid_i = [i for i, v in enumerate(part["verts"]) if 0.5 * h < v[2] < 0.7 * h]
                    for deg in range(0, 360, 5):
                        vs = stand(part, point, nrm, size, deg, sp.get("sink", 1.0), 1.0)
                        zs = sorted(vs, key=lambda v: dot(sub(v, point), nrm))
                        lo, hi = zs[:3], zs[-3:]
                        if sp.get("tangent") and tip_i and mid_i:      # the way the point faces: the last fifth against the middle, not the chord to the tip
                            lo = [vs[i] for i in mid_i]
                            hi = [vs[i] for i in tip_i]
                        disp = sub(tuple(sum(v[k] for v in hi) / len(hi) for k in range(3)), tuple(sum(v[k] for v in lo) / len(lo) for k in range(3)))
                        if not sp.get("tangent"):
                            disp = sub(disp, tuple(dot(disp, nrm) * x for x in nrm))
                        err = 1.0 - dot(disp, want) / (math.sqrt(dot(disp, disp)) or 1.0)
                        if best is None or err < best[0]:
                            best = (err, deg)
                    yaw = best[1]
            if sp.get("leans"):                 # each part's lean aimed at a world direction (degrees: 90 toward the chest, -90 toward the back)
                target = math.radians(sp["leans"][k % len(sp["leans"])])
                dirn = (math.cos(target), math.sin(target), 0.0)
                up = (0.0, 0.0, 1.0)         # grow mostly upright whatever the slope of the collar, then lean
                nrm = unit(tuple(0.7 * up[i] + 0.3 * nrm[i] + sp.get("lean_tilt", 0.3) * dirn[i] for i in range(3)))
                best = None
                for deg in range(0, 360, 5):
                    vs = stand(part, point, nrm, size, deg, sp.get("sink", 1.0), sp.get("flat", 1.0))
                    zs = [v[2] for v in vs]
                    lo = [v for v in vs if v[2] < min(zs) + 2.0]
                    hi = [v for v in vs if v[2] > max(zs) - 3.0]
                    dx = sum(v[0] for v in hi) / len(hi) - sum(v[0] for v in lo) / len(lo)
                    dy = sum(v[1] for v in hi) / len(hi) - sum(v[1] for v in lo) / len(lo)
                    err = 1.0 - (dx * dirn[0] + dy * dirn[1]) / (math.hypot(dx, dy) or 1.0)
                    if best is None or err < best[0]:
                        best = (err, deg)
                yaw = best[1]
            centre = None
            if sp["kind"] == "vine":
                verts = stand_vine(part, point, nrm, unit(sp["along"]), size, sp.get("lift", 0.4))
            elif sp["kind"] == "flower":
                verts = stand(part, point, nrm, size, yaw, sp.get("sink", 1.0), sp.get("flat", 1.0))
                centre = tuple(point[i] - 6.0 * nrm[i] for i in range(3))      # petals face away from the armor
            elif part["pod"]:
                verts = stand_side(part, point, nrm, size, yaw, sp.get("bury", 0.45), sp.get("tilt", 12.0))
            else:
                verts = stand(part, point, nrm, size, yaw, sp.get("sink", 1.0), sp.get("flat", 1.0))
            placed.append({"name": sp["name"], "piece": sp["piece"], "bone": sp["bone"], "path": part["path"], "shape": part["shape"],
                           "ids": part["ids"], "verts": verts, "tris": part["tris"], "kind": sp["kind"], "centre": centre})
    return placed


# The owner's list (2026-12-15). Left and right are the wearer's (right is +X); the cluster is on the left pauldron, the single
# fungus on the opposite (right) chest, the fungus cluster on the back of the left calf, a blight outside the right calf, one on
# the back, and three glowing stalks on the right of the neck between the helmet and the pauldron.
SPECS = [
    {"name": "brain pauldron", "piece": "larm", "bone": "L_Pauldron", "kind": "brain", "at": (-23.5, -8.0, 140.0), "out": (-0.25, 0.0, 1.0),
     "count": 5, "spread": 4.5, "scale": 0.40, "seed": 3, "sink": 1.0},
    {"name": "brain chest", "piece": "body", "bone": "Chest", "kind": "brain", "at": (7.0, 17.0, 124.5), "out": (0.15, 1.0, 0.35),
     "count": 1, "spread": 0.0, "scale": 0.46, "seed": 5, "sink": 1.0, "flat": 0.6},
    {"name": "brain calf", "piece": "lleg", "bone": "LLeg_Calf", "kind": "brain", "at": (-16.0, -15.0, 45.0), "out": (0.0, -1.0, 0.0),
     "count": 4, "spread": 3.2, "scale": 0.36, "seed": 7, "sink": 1.0},
    {"name": "blight calf", "piece": "rleg", "bone": "RLeg_Calf", "kind": "blight", "at": (24.0, 0.0, 38.0), "out": (1.0, 0.0, 0.0),
     "count": 3, "spread": 4.0, "scale": 0.36, "seed": 11, "bury": 0.45, "tilt": 12.0},
    {"name": "blight back", "piece": "body", "bone": "Tank_Armor", "kind": "blight", "at": (9.0, -32.0, 131.0), "out": (0.0, -1.0, 0.0),
     "count": 3, "spread": 5.0, "scale": 0.35, "seed": 13, "bury": 0.45, "tilt": 12.0},
    {"name": "glow neck", "piece": "body", "bone": "Chest", "kind": "glow", "at": (11.5, -10.5, 135.0), "out": (0.2, 0.0, 1.0),
     "count": 3, "spread": 1.4, "scale": 0.8, "seed": 32, "sink": 0.5, "turn": -190.0, "leans": [-90.0, 90.0, 90.0]},
    # Fever Blossom (2026-12-15): two flowers and a length of vine with a third on it. `along` is the vine's run along the wall, `lift` how
    # far it rises off it.
    {"name": "flower arm", "piece": "larm", "bone": "LArm_UpperArm", "kind": "flower", "at": (-24.0, 6.0, 114.0), "out": (0.0, 1.0, 0.05),
     "count": 1, "spread": 0.0, "scale": 0.95, "seed": 37, "sink": 0.8, "flat": 0.6},
    {"name": "flower torso", "piece": "body", "bone": "Chest", "kind": "flower", "at": (12.0, 11.0, 110.0), "out": (0.8, 0.6, 0.0),
     "count": 1, "spread": 0.0, "scale": 0.8, "seed": 41, "sink": 0.8, "flat": 0.6},
    # Horn ridge, forearm spurs and a flower at the left hip (2026-12-15, owner's list). Ridge: front is +y; every curl points forward. Spurs sit on the
    # forearm plate's own axis (centre and direction read off its vertices) and curl toward the elbow.
    *[{"name": "ridge %d" % k, "piece": "helmet", "bone": "HEAD", "kind": "horn", "at": (-0.3, y, 152.0), "out": (0.0, 0.0, 1.0), "fixed": True,
       "tip": (0.0, tp, 0.0), "curl": (0.0, 1.0, 0.0), "horn": 1, "length": ln, "count": 1, "spread": 0.0, "scale": 1.0, "seed": 50 + k, "sink": sk}
      for k, (y, ln, tp, sk) in enumerate(((-12.0, 6.0, 0.15, 1.5), (-7.0, 8.0, 0.15, 1.5), (-2.0, 10.0, 0.15, 1.5),
                                           (3.0, 8.0, 0.15, 1.5), (8.0, 6.0, 0.4, 2.5))) if k > 0],
    *[{"name": "spur %s%d" % (sd, k), "piece": pc, "bone": bn, "kind": "horn", "at": at, "out": unit((sx, 0.0, 0.3)),
       "curl": (-sx * 0.261, -0.427, 0.866), "tangent": True, "fixed": True, "horn": 0, "length": ln, "count": 1, "spread": 0.0, "scale": 1.0, "seed": 60 + k, "sink": 2.5}
      for sd, pc, bn, sx in (("L", "larm", "LArm_ForeArm_Armor", -1.0), ("R", "rarm", "RArm_ForeArm_Armor", 1.0))
      for k, (at, ln) in enumerate((((sx * 32.15, -7.7, 101.1), 8.0), ((sx * 34.3, -4.2, 93.9), 10.0), ((sx * 36.5, -0.7, 86.7), 8.0)))],
    {"name": "flower hip", "piece": "body", "bone": "Pelvis", "kind": "flower", "at": (-8.5, 12.0, 89.0), "out": (-0.5, 0.85, -0.1),
     "count": 1, "spread": 0.0, "scale": 0.8, "seed": 43, "sink": 0.8, "flat": 0.6},
    # More Fever Blossoms and short glowing fungus (2026-12-17, owner's list): right arm above the elbow, back left above the valve, back of the
    # left thigh; a glow cluster on the right pauldron and one at the top of the right foot.
    {"name": "flower rarm", "piece": "rarm", "bone": "RArm_UpperArm", "kind": "flower", "at": (34.0, -9.0, 120.0), "out": (1.0, 0.0, 0.0),
     "count": 1, "spread": 0.0, "scale": 0.9, "seed": 71, "sink": 0.8, "flat": 0.6},
    {"name": "flower back", "piece": "body", "bone": "Tank_Armor", "kind": "flower", "at": (-9.0, -32.0, 119.0), "out": (0.0, -1.0, 0.0),
     "count": 1, "spread": 0.0, "scale": 0.8, "seed": 73, "sink": 0.8, "flat": 0.6},
    {"name": "flower thigh", "piece": "lleg", "bone": "LLeg_Thigh", "kind": "flower", "at": (-10.0, -14.0, 69.0), "out": (0.0, -1.0, 0.0),
     "count": 1, "spread": 0.0, "scale": 0.8, "seed": 75, "sink": 0.8, "flat": 0.6},
    {"name": "glow pauldron", "piece": "rarm", "bone": "R_Pauldron", "kind": "glow", "at": (21.0, -8.0, 141.0), "out": (0.25, 0.0, 1.0),
     "count": 3, "spread": 1.6, "scale": 0.6, "seed": 77, "sink": 0.5, "turn": 40.0, "leans": [-90.0, 90.0, 90.0]},
    {"name": "glow foot", "piece": "rleg", "bone": "RLeg_Calf_Armor1", "kind": "glow", "at": (19.0, 6.0, 22.0), "out": (0.0, 0.5, 0.85),
     "count": 3, "spread": 1.6, "scale": 0.6, "seed": 79, "sink": 0.5, "turn": 10.0, "leans": [-90.0, 90.0, 90.0]},
]
