#!/usr/bin/env python3
"""Mock up growth on the Dark Whisperer's limbs: a short fringe at the elbow or knee, one thorned vine spiralling round the forearm or
calf, and small tufts scattered on the plates to break up their pattern (flat colours; no game model is written). Standard library only.

  python3 -I models/mockup_limbs.py [--tag T] [--seed 1] [--size 520]

Draws the left arm (work/renders/vines/limbs_arm<tag>.png) and the left leg (limbs_leg<tag>.png). Reuses mockup_vines.py.

Method: per height slice the limb's axis is the centre of the slice's bounding box (smoothed); R(angle, z) is the outermost radius of
the piece at that angle and height. The vine and the fringe sit at R + margin, so they follow every bump. Keep-out spheres (the forearm
spurs, the calf's brain fungus) break the vine and drop fringe strands and tufts that would land in them.
"""
import argparse
import math
import os
import random
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
mv = runpy.run_path(os.path.join(HERE, "mockup_vines.py"))
strands, dense, TONES, PLANTS, DLC = mv["strands"], mv["dense"], mv["TONES"], mv["PLANTS"], mv["DLC"]
GREEN, BROWN, BLACK, MOSS, TAN, BONE = mv["GREEN"], mv["BROWN"], mv["BLACK"], mv["MOSS"], mv["TAN"], mv["BONE"]
place, nifpreview, render, PA = mv["place"], mv["nifpreview"], mv["render"], mv["PA"]

# piece, z range of the limb segment, z of the ring the fringe hangs from, keep-out spheres (x, y, z, radius), z cut for the picture
def _mirror(keep):
    return [(-x, y, z, r) for x, y, z, r in keep]


_ARM = {"z0": 80.0, "z1": 99.0, "ring": 99.0, "fringe": 13.0, "cut": 72.0, "top": 104.0, "tz": (76.0, 104.0), "clusters": 12, "step": 17.0,
        "aspect": (0.12, 0.32), "wmax": 3.6, "turns": 0.8, "bone": "ForeArm_Armor", "lz": (80.0, 99.0), "cap": 3.0,
        "rings": [(99.0, 13.0)], "vines": [{"z0": 80.0, "z1": 99.0, "turns": 0.8, "phase": 40.0, "dir": 1.0}]}
_LEG = {"z0": 26.0, "z1": 60.0, "ring": 60.0, "fringe": 14.0, "cut": 15.0, "top": 102.0, "tz": (22.0, 86.0), "clusters": 48, "step": 12.0,
        "aspect": (0.1, 0.24), "wmax": 2.6, "turns": 0.9, "bone": "Calf", "lz": (26.0, 90.0), "cap": 1.6,
        "rings": [], "vines": [], "sprouts": 14, "sprout_gap": 9.0}
SPURS_L = [(-32.15, -7.7, 101.1, 5.0), (-34.3, -4.2, 93.9, 5.0), (-36.5, -0.7, 86.7, 5.0)]
LIMBS = {
    "arm": dict(_ARM, piece="larm", side="L", keep=SPURS_L),
    "leg": dict(_LEG, piece="lleg", side="L", keep=[(-16.0, -15.0, 45.0, 9.0)],
                vines=[{"z0": 26.0, "z1": 60.0, "turns": 0.9, "phase": 40.0, "dir": 1.0},
                       {"z0": 66.0, "z1": 84.0, "turns": 0.6, "phase": 215.0, "dir": -1.0},
                       {"z0": 30.0, "z1": 52.0, "turns": 0.7, "phase": 250.0, "dir": -1.0}]),
    "rarm": dict(_ARM, piece="rarm", side="R", keep=_mirror(SPURS_L),
                 vines=[{"z0": 80.0, "z1": 99.0, "turns": 0.65, "phase": 190.0, "dir": -1.0}]),
    "rleg": dict(_LEG, piece="rleg", side="R", keep=[(24.0, 0.0, 38.0, 9.0)],
                 vines=[{"z0": 28.0, "z1": 60.0, "turns": 1.15, "phase": 130.0, "dir": -1.0},
                        {"z0": 64.0, "z1": 82.0, "turns": 0.5, "phase": 20.0, "dir": 1.0},
                        {"z0": 32.0, "z1": 54.0, "turns": 0.8, "phase": 300.0, "dir": 1.0}]),
}
BONE_FOR = {"larm": "LArm_ForeArm_Armor", "rarm": "RArm_ForeArm_Armor", "lleg": "LLeg_Calf", "rleg": "RLeg_Calf"}


class Limb:
    def __init__(self, shapes, z0, z1):
        self.shapes = shapes
        self.pts = [p for p in dense(shapes) if z0 - 6 <= p[2] <= z1 + 14]
        self.z0, self.z1 = z0, z1
        self.cx = {}
        zs = sorted({int(p[2] // 4) for p in self.pts})
        raw = {}
        for k in zs:
            sl = [p for p in self.pts if int(p[2] // 4) == k]
            if len(sl) >= 20:
                raw[k] = ((min(p[0] for p in sl) + max(p[0] for p in sl)) / 2, (min(p[1] for p in sl) + max(p[1] for p in sl)) / 2)
        for k in raw:
            near = [raw[j] for j in (k - 1, k, k + 1) if j in raw]
            self.cx[k] = (sum(a for a, _ in near) / len(near), sum(b for _, b in near) / len(near))
        self.ks = sorted(self.cx)
        self.cache = {}

    def centre(self, z):
        k = max(self.ks[0], min(self.ks[-1], int(z // 4)))
        while k not in self.cx:
            k += 1
        return self.cx[k]

    def radius(self, phi, z):
        """Outermost radius at angle phi (degrees) and height z, smoothed over about 24 degrees and 6 units of height."""
        key = (int(round(phi / 4.0)) % 90, int(z / 2.0))
        if key in self.cache:
            return self.cache[key]
        cx, cy = self.centre(z)
        best = 0.0
        for x, y, zz in self.pts:
            if abs(zz - z) > 2.5:
                continue
            a = math.degrees(math.atan2(y - cy, x - cx))
            if abs((a - phi + 180.0) % 360.0 - 180.0) <= 7.0:
                best = max(best, math.hypot(x - cx, y - cy))
        self.cache[key] = best or 8.0
        return self.cache[key]

    def at(self, phi, z, r):
        cx, cy = self.centre(z)
        a = math.radians(phi)
        return (cx + r * math.cos(a), cy + r * math.sin(a), z)


def hit(p, keep, pad=0.0):
    return any((p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - z) ** 2 < (r + pad) ** 2 for x, y, z, r in keep)


def tube(limb, vine, keep, tone, thorn_tone, margin=0.7, rad=0.55):
    """A thorned vine spiralling up the limb: ring cross sections every ~1.3 units, broken where it would meet a keep-out."""
    z0, z1, turns = vine["z0"], vine["z1"], vine["turns"]
    n = int((z1 - z0) * turns * 1.0) + 24
    pts, items = [], []
    for k in range(n + 1):
        t = k / n
        z = z0 + (z1 - z0) * t
        phi = vine["phase"] + vine["dir"] * 360.0 * turns * t
        pts.append((phi, z, limb.at(phi, z, limb.radius(phi, z) + margin)))
    runs, cur = [], []
    for phi, z, p in pts:
        if hit(p, keep, 1.0):
            if len(cur) > 2:
                runs.append(cur)
            cur = []
        else:
            cur.append((phi, z, p))
    if len(cur) > 2:
        runs.append(cur)
    for run in runs:
        verts, tris, uvp, arc = [], [], [], 0.0
        for i, (phi, z, p) in enumerate(run):
            if i:
                arc += math.dist(p, run[i - 1][2])
            a = run[max(0, i - 1)][2]
            b = run[min(len(run) - 1, i + 1)][2]
            T = tuple(b[k] - a[k] for k in range(3))
            tl = math.sqrt(sum(c * c for c in T)) or 1.0
            T = tuple(c / tl for c in T)
            cx, cy = limb.centre(z)
            N = (p[0] - cx, p[1] - cy, 0.0)
            nl = math.hypot(N[0], N[1]) or 1.0
            N = (N[0] / nl, N[1] / nl, 0.0)
            B = (T[1] * N[2] - T[2] * N[1], T[2] * N[0] - T[0] * N[2], T[0] * N[1] - T[1] * N[0])
            bl = math.sqrt(sum(c * c for c in B)) or 1.0
            B = tuple(c / bl for c in B)
            for q in range(4):
                ang = q * math.pi / 2
                verts.append(tuple(p[k] + rad * (math.cos(ang) * N[k] + math.sin(ang) * B[k]) for k in range(3)))
                uvp.append((q / 4.0, arc))
            if i:
                for q in range(4):
                    a0, a1, b0, b1 = (i - 1) * 4 + q, (i - 1) * 4 + (q + 1) % 4, i * 4 + q, i * 4 + (q + 1) % 4
                    tris += [(a0, a1, b0), (a1, b1, b0)]       # winding: outward
            if i % 3 == 1:                                   # a thorn: a three sided cone along the outward normal
                base = len(verts)
                for q in range(3):
                    ang = q * 2 * math.pi / 3
                    verts.append(tuple(p[k] + N[k] * rad * 0.8 + 0.5 * (math.cos(ang) * B[k] + math.sin(ang) * T[k]) for k in range(3)))
                verts.append(tuple(p[k] + N[k] * (rad + 1.9) for k in range(3)))
                uvp += [(0.2, arc), (0.5, arc), (0.8, arc), (0.5, arc + 1.0)]
                for a_, b_, c_ in ((base, base + 1, base + 3), (base + 1, base + 2, base + 3), (base + 2, base, base + 3), (base, base + 2, base + 1)):
                    va, vb, vc = verts[a_], verts[b_], verts[c_]
                    nn = ((vb[1] - va[1]) * (vc[2] - va[2]) - (vb[2] - va[2]) * (vc[1] - va[1]),
                          (vb[2] - va[2]) * (vc[0] - va[0]) - (vb[0] - va[0]) * (vc[2] - va[2]),
                          (vb[0] - va[0]) * (vc[1] - va[1]) - (vb[1] - va[1]) * (vc[0] - va[0]))
                    mid = tuple((va[k] + vb[k] + vc[k]) / 3 - p[k] for k in range(3))
                    tris.append((a_, b_, c_) if sum(nn[k] * mid[k] for k in range(3)) >= 0 else (a_, c_, b_))
        items.append((tone, ({"verts": verts, "tris": tris, "weights": [], "bones": [], "uvp": uvp}, tris)))
    return items


def fringe(limb, spec, keep, pool, tones, rnd, ring, length, step=17.0, wmax=3.6, margin=0.5):
    """Short strands hanging from a ring round the limb, draped outside it (a running outermost radius going down)."""
    items, phi = [], rnd.uniform(0, step)
    while phi < 360.0:
        verts, tris = pool[rnd.randrange(len(pool))]
        top = max(v[2] for v in verts)
        bot = min(v[2] for v in verts)
        L = length * rnd.uniform(0.55, 1.15)
        s = L / (top - bot)
        width = max(v[0] for v in verts) - min(v[0] for v in verts)
        kx = min(1.0, wmax / (width * s)) if width * s > 0 else 1.0
        cx_ = (max(v[0] for v in verts) + min(v[0] for v in verts)) / 2
        cy_ = sum(v[1] for v in verts) / len(verts)
        mir = rnd.choice((-1.0, 1.0))
        out = []
        for lx, ly, lz in verts:
            z = ring - (top - lz) * s
            r0 = limb.radius(phi, ring)
            cum = r0
            zz = ring
            while zz > z:                                   # running outermost radius from the ring down to z
                zz -= 3.0
                cum = max(cum, limb.radius(phi, max(zz, z)))
            r = min(cum, limb.radius(phi, z) + spec["cap"]) + margin + (ly - cy_) * s * 0.6 + 1.5 * max(0.0, (z - (ring - 4.0)) / 4.0) * 0.0
            ph = phi + math.degrees((lx - cx_) * s * kx * mir / max(r, 6.0))
            out.append(limb.at(ph, z, r))
        if not hit(out[len(out) // 2], keep, 1.0):
            items.append((tones[len(items) % len(tones)], ({"verts": out, "tris": tris, "weights": [], "bones": []}, tris)))
        phi += step * rnd.uniform(0.8, 1.2)
    return items


def tufts(limb, spec, keep, tones, rnd, clusters=12, per=3, leaf_pool=None):
    """Small clumps of leaf blades standing out of the plates: area weighted random triangles that face outward."""
    tri = []
    cum = 0.0
    for q in limb.shapes:
        v = q["verts"]
        for a, b, c in q["tris"]:
            if not all(spec["tz"][0] <= v[i][2] <= spec["tz"][1] for i in (a, b, c)):
                continue
            e1 = tuple(v[b][k] - v[a][k] for k in range(3))
            e2 = tuple(v[c][k] - v[a][k] for k in range(3))
            n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            area = math.sqrt(sum(c_ * c_ for c_ in n)) / 2
            if area < 0.05:
                continue
            cum += area
            tri.append((cum, v[a], v[b], v[c], tuple(c_ / (2 * area) for c_ in n)))
    items, chosen = [], []
    tries = 0
    while len(chosen) < clusters and tries < 4000:
        tries += 1
        r = rnd.uniform(0, cum)
        lo, hi = 0, len(tri) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if tri[mid][0] < r:
                lo = mid + 1
            else:
                hi = mid
        _, a, b, c, n = tri[lo]
        u, w = rnd.random(), rnd.random()
        if u + w > 1:
            u, w = 1 - u, 1 - w
        p = tuple(a[k] + u * (b[k] - a[k]) + w * (c[k] - a[k]) for k in range(3))
        cx, cy = limb.centre(p[2])
        radial = (p[0] - cx, p[1] - cy)
        rl = math.hypot(*radial) or 1.0
        if (n[0] * radial[0] + n[1] * radial[1]) / rl < 0.25 and n[2] < 0.5:       # faces outward or up
            continue
        if hit(p, keep, 2.0) or any(math.dist(p, q) < 7.0 for q in chosen):
            continue
        chosen.append(p)
        nl = math.sqrt(sum(c_ * c_ for c_ in n)) or 1.0
        n = tuple(c_ / nl for c_ in n)
        t1 = (-n[1], n[0], 0.0)
        tl = math.hypot(t1[0], t1[1])
        t1 = (t1[0] / tl, t1[1] / tl, 0.0) if tl > 1e-6 else (1.0, 0.0, 0.0)
        t2 = (n[1] * t1[2] - n[2] * t1[1], n[2] * t1[0] - n[0] * t1[2], n[0] * t1[1] - n[1] * t1[0])
        for _ in range(per + 2):
            ang = rnd.uniform(0, 2 * math.pi)
            off = rnd.uniform(0.0, 1.8)
            base = tuple(p[k] + (math.cos(ang) * t1[k] + math.sin(ang) * t2[k]) * off - n[k] * 0.3 for k in range(3))
            lean = rnd.uniform(0.2, 0.9)
            d = tuple(n[k] + lean * (math.cos(ang) * t1[k] + math.sin(ang) * t2[k]) for k in range(3))
            dl = math.sqrt(sum(c_ * c_ for c_ in d))
            d = tuple(c_ / dl for c_ in d)
            h, wd = rnd.uniform(2.6, 5.0), rnd.uniform(0.9, 1.5)
            side = tuple(math.sin(ang) * t1[k] - math.cos(ang) * t2[k] for k in range(3))
            if leaf_pool:                                    # a real leaf card from the vine creeper models, stood up along d
                lv, lt = leaf_pool[rnd.randrange(len(leaf_pool))]
                top_, bot_ = max(v_[2] for v_ in lv), min(v_[2] for v_ in lv)
                sc = h * 0.8 / (top_ - bot_)
                cxl = (max(v_[0] for v_ in lv) + min(v_[0] for v_ in lv)) / 2
                cyl = sum(v_[1] for v_ in lv) / len(lv)
                ov = [tuple(base[k] + d[k] * (lz - bot_) * sc + side[k] * (lx - cxl) * sc + n[k] * (ly - cyl) * sc * 0.5 for k in range(3))
                      for lx, ly, lz in lv]
                items.append((tones[len(items) % len(tones)], ({"verts": ov, "tris": lt, "weights": [], "bones": [], "face": tuple(base[k] - n[k] * 3 for k in range(3))}, lt)))
                continue
            mid = tuple(base[k] + d[k] * h * 0.55 for k in range(3))
            verts = [tuple(base[k] - side[k] * wd / 2 for k in range(3)), tuple(base[k] + side[k] * wd / 2 for k in range(3)),
                     tuple(mid[k] - side[k] * wd * 0.42 for k in range(3)), tuple(mid[k] + side[k] * wd * 0.42 for k in range(3)),
                     tuple(base[k] + d[k] * h + side[k] * 0.1 for k in range(3))]
            tt = [(0, 1, 2), (1, 3, 2), (2, 3, 4)]
            items.append((tones[len(items) % len(tones)], ({"verts": verts, "tris": tt, "weights": [], "bones": []}, tt)))
    return items


SPROUT_DIR = os.path.join(REPO, "work/whisperer/sprouts/meshes/landscape/plants/")
SPROUT_MODELS = ("beachgrassbluffsmall", "beachgrassbluffsmall02", "fern01")


def sprouts(limb, spec, keep, rnd, count, strands_fn):
    """A few small grass and fern clumps (whole vanilla plant models, shrunk) standing out of the plates, tips along the surface normal."""
    clumps = [strands_fn(SPROUT_DIR + n + ".nif", min_tris=1, min_height=0.0, min_aspect=0.0, max_aspect=1e9) for n in SPROUT_MODELS]
    tri, cum = [], 0.0
    for q in limb.shapes:
        v = q["verts"]
        for a, b, c in q["tris"]:
            if not all(spec["tz"][0] <= v[i][2] <= spec["tz"][1] for i in (a, b, c)):
                continue
            e1 = tuple(v[b][k] - v[a][k] for k in range(3))
            e2 = tuple(v[c][k] - v[a][k] for k in range(3))
            n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            area = math.sqrt(sum(c_ * c_ for c_ in n)) / 2
            if area < 0.3:
                continue
            cum += area
            tri.append((cum, v[a], v[b], v[c], tuple(c_ / (2 * area) for c_ in n)))
    items, chosen, tries = [], [], 0
    while len(chosen) < count and tries < 4000:
        tries += 1
        r = rnd.uniform(0, cum)
        lo, hi = 0, len(tri) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if tri[mid][0] < r:
                lo = mid + 1
            else:
                hi = mid
        _, a, b, c, n = tri[lo]
        u, w = rnd.random(), rnd.random()
        if u + w > 1:
            u, w = 1 - u, 1 - w
        p = tuple(a[k] + u * (b[k] - a[k]) + w * (c[k] - a[k]) for k in range(3))
        cx, cy = limb.centre(p[2])
        rl = math.hypot(p[0] - cx, p[1] - cy) or 1.0
        nl = math.sqrt(sum(c_ * c_ for c_ in n)) or 1.0
        n = tuple(c_ / nl for c_ in n)
        if (n[0] * (p[0] - cx) + n[1] * (p[1] - cy)) / rl < 0.5 or hit(p, keep, 3.0) or any(math.dist(p, q) < spec.get("sprout_gap", 14.0) for q in chosen):
            continue
        chosen.append(p)
        t1 = (-n[1], n[0], 0.0)
        tl = math.hypot(t1[0], t1[1])
        t1 = (t1[0] / tl, t1[1] / tl, 0.0) if tl > 1e-6 else (1.0, 0.0, 0.0)
        t2 = (n[1] * t1[2] - n[2] * t1[1], n[2] * t1[0] - n[0] * t1[2], n[0] * t1[1] - n[1] * t1[0])
        clump = clumps[rnd.randrange(len(clumps))]
        allv = [v_ for vs, _ in clump for v_ in vs]
        zmin = min(v_[2] for v_ in allv)
        mx, my = sum(v_[0] for v_ in allv) / len(allv), sum(v_[1] for v_ in allv) / len(allv)
        sc = rnd.uniform(6.0, 9.0) / (max(v_[2] for v_ in allv) - zmin)
        turn = rnd.uniform(0, 2 * math.pi)
        ct, st = math.cos(turn), math.sin(turn)
        base = tuple(p[k] - n[k] * 0.6 for k in range(3))
        for vs, ts in clump:
            ov = []
            for x, y, z in vs:
                dx, dy = (x - mx) * ct - (y - my) * st, (x - mx) * st + (y - my) * ct
                ov.append(tuple(base[k] + t1[k] * dx * sc + t2[k] * dy * sc + n[k] * (z - zmin) * sc for k in range(3)))
            items.append((GREEN, ({"verts": ov, "tris": ts, "weights": [], "bones": [], "face": tuple(base[k] - n[k] * 3 for k in range(3))}, ts)))
    return items


def leaf_sources(strands_fn):
    return [x for n in ("vinecreepersmall01", "vinecreepersmall02", "vinecreepersmall03", "vinecreeperxsmall01", "vinecreeperxsmall02",
                        "vinecreepermed01", "vinecreepermed02")
            for x in strands_fn(PLANTS + n + ".nif", min_tris=3, min_height=60.0, max_aspect=1.6, min_aspect=0.45)]


def decorate(spec, shapes, strands_fn, seed=1):
    """The growth on one limb: {"vine": items, "fringe": items, "tufts": items, "vine_src": the strand whose shader and uv region the
    vine borrows}. Items are (tone, (shape, tris)) in world space."""
    hangers = [PLANTS + "vinehanging%02d.nif" % n for n in (3, 5, 7, 9, 11)]
    dead = [PLANTS + "blastedforestvineshanging0%d.nif" % n for n in (1, 2)] + [DLC + "blastedforestvineshanging03.nif"]
    lo, hi = spec["aspect"]
    pool = [x for f in hangers + dead for x in strands_fn(f, min_aspect=lo, max_aspect=hi)]
    vine_src = strands_fn(PLANTS + "blastedforestvineshanging01.nif", min_aspect=0.08, max_aspect=0.4)[0]
    limb = Limb(shapes, spec["lz"][0], spec["lz"][1])
    rnd = random.Random(seed)
    vines = [it for v in spec["vines"] for it in tube(limb, v, spec["keep"], BROWN, BLACK)]
    fr = [it for ring, length in spec["rings"]
          for it in fringe(limb, spec, spec["keep"], pool, [GREEN, BLACK, MOSS, BROWN], rnd, ring, length, step=spec["step"], wmax=spec["wmax"])]
    return {"vine": vines, "fringe": fr,
            "tufts": tufts(limb, spec, spec["keep"], [GREEN, MOSS, TAN, BLACK], rnd, spec["clusters"], leaf_pool=leaf_sources(strands_fn)),
            "sprouts": sprouts(limb, spec, spec["keep"], rnd, spec.get("sprouts", 3), strands_fn),
            "vine_src": vine_src, "limb": limb}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", default="")
    ap.add_argument("--size", type=int, default=520)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--only", default="arm,leg", help="arm, leg, rarm, rleg")
    args = ap.parse_args()
    nifpreview["COLOURS"][:] = TONES
    bones = place["skeleton"](PA + "skeleton.nif")
    hangers = [PLANTS + "vinehanging%02d.nif" % n for n in (3, 5, 7, 9, 11)]
    dead = [PLANTS + "blastedforestvineshanging0%d.nif" % n for n in (1, 2)] + [DLC + "blastedforestvineshanging03.nif"]
    pool = [x for f in hangers + dead for x in strands(f, min_aspect=0.12, max_aspect=0.32)]
    for name in args.only.split(","):
        spec = LIMBS[name]
        shapes = place["posed"](PA + "mods/pa_x1_%s.nif" % spec["piece"], bones)
        got = decorate(spec, shapes, strands, args.seed)
        items = got["vine"] + got["fringe"] + got["tufts"] + got["sprouts"]
        for x, y, z, _ in spec["keep"]:
            items.append((BONE, ({"verts": [(x + .8, y, z), (x - .8, y, z), (x, y + .8, z), (x, y - .8, z), (x, y, z + .8), (x, y, z - .8)],
                                  "tris": [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)],
                                  "weights": [], "bones": []}, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])))
        suit = [(mv["SUIT"], (q, q["tris"])) for q in shapes]
        lo, hi = spec["cut"], spec["top"]
        keep = lambda lst: [(c, (q, [t for t in q["tris"] if all(lo < q["verts"][i][2] < hi for i in t)])) for c, (q, _) in lst]
        nifpreview["VIEWS"][:] = [("front", (0, -1, 0), (0, 0, 1)), ("back", (0, 1, 0), (0, 0, 1)), ("left side", (1, 0, 0), (0, 0, 1)),
                                  ("right side", (-1, 0, 0), (0, 0, 1)), ("front left", (1, -1, -0.2), (0, 0, 1)), ("back right", (-1, 1, -0.2), (0, 0, 1))]
        out = os.path.join(REPO, "work/renders/vines")
        os.makedirs(out, exist_ok=True)
        path = os.path.join(out, "limbs_%s%s.png" % (name, args.tag))
        render(keep(suit) + keep(items), args.size, path)
        print("drew", path, "pieces", len(items))


if __name__ == "__main__":
    main()
