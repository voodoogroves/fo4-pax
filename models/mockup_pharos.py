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
import math
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
cb = runpy.run_path(os.path.join(HERE, "mockup_cherrybomb.py"))
Nif, render, all_parts, COLOURS, place, PA, put = (cb[k] for k in ("Nif", "render", "all_parts", "COLOURS", "place", "PA", "put"))
BODY, CHROME, FRAME, LAMP = cb["BODY"], cb["CHROME"], cb["FRAME"], cb["LAMP"]
TANK_Y, TANK_TOP = cb["TANK_Y"], cb["TANK_TOP"]
BRONZE, FLAME, VANE, PORT, STARBOARD = 7, 8, 9, 10, 11
loose_parts = cb["nifpreview"]["loose_parts"]
TESLA = os.path.join(REPO, "work/pharos/tesla/meshes/actors/dlc01/powerarmor/characterassets/mods/pa_t60_tesla_%sarm.nif")

DIVER = os.path.join(REPO, "work/pharos/diver/meshes/dlc03/armor/divingsuit/mhelmet.nif")
POLE = os.path.join(REPO, "work/pharos/src/meshes/dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif")
SKIP = {2, 21, 27}       # the hanging hose, which crossed a launcher (owner, 2026-12-25: trim it; its fitting, part 13, stays as a cap), and the water and glow decals at the foot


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


def lamps(side, offset=(0.0, 0.0, 0.0), scale=1.0, bones=None):
    """The Tesla T-60 shoulder lamp cluster (the loose pieces skinned wholly to the pauldron bone, bulbs, stalks
    and cables, with their glow twins), posed on the T-51 skeleton. side -1 left (port, red), +1 right (starboard,
    green). offset: suit-space shift after posing; scale: about the cluster's centre."""
    word, bone = ("l", "L_Pauldron") if side < 0 else ("r", "R_Pauldron")
    pieces = []
    for shape in place["posed"](TESLA % word, bones):
        if not shape["name"].startswith("Telsa_"):
            continue
        for tris in loose_parts(shape, False):
            used = {i for t in tris for i in t}
            if all(max(shape["weights"][i], key=lambda bw: bw[1])[0] < len(shape["bones"])
                   and shape["bones"][max(shape["weights"][i], key=lambda bw: bw[1])[0]] == bone for i in used):
                pieces.append((shape, tris))
    pts = [shape["verts"][i] for shape, tris in pieces for t in tris for i in t]
    c = tuple(sum(v[k] for v in pts) / len(pts) for k in range(3))
    out = []
    for shape, tris in pieces:
        v = [tuple(c[k] + (p[k] - c[k]) * scale + offset[k] for k in range(3)) for p in shape["verts"]]
        out.append((PORT if side < 0 else STARBOARD, ({"verts": v, "tris": tris, "weights": [], "bones": [], "of": shape.get("of")}, tris)))
    print("lamps", word, len(pieces), "pieces, centre", tuple(round(x, 1) for x in c))
    return out


def tube(pts, radius, colour, sides=8, steps=24):
    """A hose: a cubic Bezier through the four control points `pts`, swept as a round tube."""
    def at(t):
        u = 1 - t
        return tuple(u**3 * pts[0][k] + 3 * u * u * t * pts[1][k] + 3 * u * t * t * pts[2][k] + t**3 * pts[3][k] for k in range(3))
    path = [at(i / steps) for i in range(steps + 1)]
    verts, tris = [], []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, steps)]
        d = cb["norm"](tuple(b[k] - a[k] for k in range(3)))
        side = cb["norm"](cb["cross"](d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)))
        up = cb["cross"](side, d)
        for j in range(sides):
            ang = 2 * math.pi * j / sides
            verts.append(tuple(p[k] + radius * (math.cos(ang) * side[k] + math.sin(ang) * up[k]) for k in range(3)))
    for i in range(steps):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            tris += [(a, b, b + sides), (a, b + sides, a + sides)]
    return (colour, ({"verts": verts, "tris": tris, "weights": [], "bones": []}, tris))


def diver_fittings(c, scale, y_pole, foot, lamp_at, hose_r):
    """The side lamp and the hose for the diver helmet scaled `scale` about its centre c: the lamp up on the
    right as on the T-51 (the T-51's headlamp housing is at x 3..9, z 148..156); the hose from the helmet's back
    port (local 0, -15, 138.6) down to the beacon pole's foot."""
    def sc(p):
        return tuple(c[k] + (p[k] - c[k]) * scale for k in range(3))
    out = []
    lx, ly, lz = lamp_at
    out.append(cb["ellipsoid"]((lx, ly, lz), (2.8, 3.4, 2.8), BRONZE))
    out.append(cb["ellipsoid"]((lx, ly + 2.4, lz), (2.0, 1.4, 2.0), FLAME))
    port = sc((0.05, -14.95, 138.6))
    end = (0.0, y_pole - 1.0, foot + 42.0)
    out.append(tube([port, (port[0], port[1] - 14.0, port[2] - 4.0), (end[0], end[1] - 14.0, end[2] - 4.0), end], hose_r, VANE))
    return out


OUTFIT = os.path.join(REPO, "work/pharos/diver/meshes/dlc03/armor/divingsuit/moutfit.nif")
SRC = os.path.join(REPO, "work/pharos/src/meshes/")
VALVE = "setdressing/valves/valve01.nif"
# Gauge faces on the machine kit's texture (its own dial models are knobs, not gauges): middle and radius, in 2048ths
FACES = {"pressure": (744.9, 1239.7, 55.5), "ammeter": (1330.3, 1394.8, 78.0), "small": (1363.0, 1966.2, 52.0)}
FACE_NIF = os.path.join(SRC, "setdressing/machinekit/machineparts/macconpaneldial02.nif")


def outfit(bones):
    """The diver outfit's loose parts on the PA skeleton, as (dominant bone, vertex count, (shape, tris)); the
    human skeleton's two rib helper bones stand in on the chest."""
    bones = dict(bones, L_RibHelper=bones["Chest"], R_RibHelper=bones["Chest"])
    out = []
    for shape in place["posed"](OUTFIT, bones):
        if shape["name"] != "MOutfit:0":
            continue
        for tris in loose_parts(shape, False):
            first = next(iter({i for t in tris for i in t}))
            bone = shape["bones"][max(shape["weights"][first], key=lambda bw: bw[1])[0]]
            out.append((bone, len(tris), (shape, tris)))
    return out


def span(part):
    shape, tris = part
    pts = [shape["verts"][i] for t in tris for i in t]
    return pts, tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))


def scaled(part, colour, scale, shift=(0.0, 0.0, 0.0)):
    pts, c = span(part)
    shape, tris = part
    v = [tuple(c[k] + (p[k] - c[k]) * scale + shift[k] for k in range(3)) for p in shape["verts"]]
    return (colour, ({"verts": v, "tris": tris, "weights": [], "bones": []}, tris))


def gauge(face, radius, at, up, out, height=1.6, sides=24):
    """A round gauge standing on `at`: a flat face from the machine kit's texture, `up` the way its figures stand, in a copper rim that wears the pole's texture.
    "made" tells the writer what each part wears: the source model, its shape, and every point's texture place and normal."""
    cross, norm = cb["cross"], cb["norm"]
    up = norm(tuple(up[k] - sum(up[j] * out[j] for j in range(3)) * out[k] for k in range(3)))
    right = cross(up, out)                                 # to the right of someone looking at the face
    turn = [(math.cos(2 * math.pi * s / sides), math.sin(2 * math.pi * s / sides)) for s in range(sides + 1)]
    spot = lambda x, y, z: tuple(at[k] + right[k] * x + up[k] * y + out[k] * z for k in range(3))
    way = lambda x, y, z: norm(tuple(right[k] * x + up[k] * y + out[k] * z for k in range(3)))
    cu, cv, cr = (x / 2048 for x in FACES[face])
    dial = [(spot(0, 0, height), (cu, cv), out)] + [(spot(c * radius * .94, s * radius * .94, height), (cu + c * cr, cv - s * cr), out) for c, s in turn]
    rim = []                                               # its profile from the arm up, over the edge and down to the face
    for r0, z0, r1, z1, v in ((1.0, -1.5, 1.0, height + .1, .05), (1.0, height + .1, .95, height + .4, .16), (.95, height + .4, .88, height + .4, .18), (.88, height + .4, .86, height - .1, .20)):
        a, b = z1 - z0, (r0 - r1) * radius                 # the normal: across the profile's line, outward
        ln = math.hypot(a, b)
        for r, z, w in ((r0, z0, v), (r1, z1, v + .015)):
            rim += [(spot(c * radius * r, s * radius * r, z), (.02 + .13 * n / sides, w), way(c * a / ln, s * a / ln, b / ln)) for n, (c, s) in enumerate(turn)]
    k = sides + 1
    discs = [(0, n + 1, n + 2) for n in range(sides)]
    walls = [t for p in range(4) for n in range(sides) for a in (2 * p * k + n,) for t in ((a, a + 1, a + k), (a + 1, a + k + 1, a + k))]
    made = lambda pts, tris, wears: ({"verts": [p[0] for p in pts], "tris": tris, "weights": [], "bones": [], "made": (wears, [p[1] for p in pts], [p[2] for p in pts])}, tris)
    return made(dial, discs, (FACE_NIF, "MacConPanelDial02:3")), made(rim, walls, (POLE, "FogCondensorMesh:0"))


def arm_gauges(cuff, scale, dial_scale, valve_scale, out_dir, surface=None):
    """Gauges and a valve on the back of the left forearm cuff (the side you see when you look at the arm).
    out_dir: horizontal direction the gauges face (suit space)."""
    pts, c = span(cuff)
    zs = sorted(p[2] for p in pts)
    lo = [p for p in pts if p[2] < zs[len(zs) // 5]]
    hi = [p for p in pts if p[2] > zs[-len(zs) // 5]]
    axis = cb["norm"](tuple(sum(p[k] for p in hi) / len(hi) - sum(p[k] for p in lo) / len(lo) for k in range(3)))   # wrist to elbow, up
    d = sum(out_dir[k] * axis[k] for k in range(3))
    n = cb["norm"](tuple(out_dir[k] - d * axis[k] for k in range(3)))
    side = cb["cross"](n, axis)
    length = (max(sum((p[k] - c[k]) * axis[k] for k in range(3)) for p in pts) - min(sum((p[k] - c[k]) * axis[k] for k in range(3)) for p in pts)) * 0.5
    def dot(p, v):
        return sum((p[k] - c[k]) * v[k] for k in range(3))
    ref = surface if surface is not None else pts
    local = [(dot(p, axis), dot(p, side), dot(p, n)) for p in ref]

    def at(t, s=0.0, lift=0.0):
        """Point on the arm's own surface at t (along the arm, -1 wrist to +1 elbow, in half-cuff lengths) and s
        sideways, lifted off it by `lift`: the highest surface point within 3.5 of that spot."""
        t0 = t * length
        h = [z for a, b, z in local if (a - t0) ** 2 + (b - s) ** 2 < 3.5 ** 2]
        r = (max(h) if h else 0.0) * scale + lift
        return tuple(c[k] + axis[k] * t0 + side[k] * s + n[k] * r for k in range(3))
    out = []
    for face, r, t, s in (("small", 1.8, -0.85, -2.0), ("ammeter", 3.4, -0.62, 2.5), ("pressure", 3.0, -0.4, -2.0)):
        dial, rim = gauge(face, r * dial_scale, at(t, s), axis, n)
        out += [(CHROME, dial), (BRONZE, rim)]
    valve = all_parts(Nif(SRC + VALVE))
    for part in valve:
        out.append(put(part, VANE, axis, side, n, (valve_scale,) * 3, at(-0.22, 0.0), anchor=(0.0, 0.0, 0.0)))
    return out, at, axis, n


BROADSIDER = os.path.join(REPO, "work/pharos/broad/meshes/weapons/broadsider/broadsider.nif")
FRAME_SHAPES = ("BroadsiderReceiver", "BroadsiderFrontStrutA", "BroadsiderFrontStrutB", "BroadsiderGuideA", "BroadsiderGuideB", "BroadsiderRearStrutB")


def broadsider_frame(cuff, surface, wrist=-25.0, elbow=-1.0, pistons=False, mount="top"):
    """The Broadsider's frame (its Receiver: the hoops and the long ribs) and the rear linkage wrapped round a
    forearm, with no barrel, cannonball, hammer, grip or flint and no front pistons. The three hoops keep their
    size and thickness; only the spacing between them and the long ribs are shortened so the whole frame (rear
    end y 1.8 to the wrist-end hoop's far edge y 42.7) sits on the T-51 forearm shell, which runs from `wrist` to
    `elbow` along the arm, measured from the diver cuff's centre (the T-51 shell is shorter than the cuff). The weapon's Y (muzzle) points at the hand; its barrel axis (x 0,
    z -13.9) lies on the forearm's axis. pistons: swing the two front pistons back from their knuckles on the
    wrist-end hoop so they run up the forearm to the rear linkage.
    cuff: the diver cuff on that forearm, for the arm's axis and length only; surface: the arm's vertices."""
    pts, c = span(cuff)
    zs = sorted(p[2] for p in pts)
    lo = [p for p in pts if p[2] < zs[len(zs) // 5]]
    hi = [p for p in pts if p[2] > zs[-len(zs) // 5]]
    up = cb["norm"](tuple(sum(p[k] for p in hi) / len(hi) - sum(p[k] for p in lo) / len(lo) for k in range(3)))   # wrist to elbow
    # find the forearm shell's own centre line (the diver cuff only gives a first guess): the middle of the shell's
    # cross-section in its lower and upper half, and the shell's radius about that line
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
    e1 = cb["norm"](cb["cross"](up, (0.0, 1.0, 0.0)))
    e2 = cb["cross"](up, e1)
    shell = [p for p in surface if wrist <= dot(sub(p, c), up) <= elbow]
    mid = (wrist + elbow) / 2
    ends = []
    for half in ([p for p in shell if dot(sub(p, c), up) < mid], [p for p in shell if dot(sub(p, c), up) >= mid]):
        mids = []
        for e in (e1, e2):
            v = sorted(dot(sub(p, c), e) for p in half)
            mids.append((v[len(v) // 20] + v[-1 - len(v) // 20]) / 2)
        sm = sum(dot(sub(p, c), up) for p in half) / len(half)
        ends.append(tuple(c[j] + up[j] * sm + e1[j] * mids[0] + e2[j] * mids[1] for j in range(3)) + (sm,))
    (lo_p, lo_s), (hi_p, hi_s) = (ends[0][:3], ends[0][3]), (ends[1][:3], ends[1][3])
    up = cb["norm"](sub(hi_p, lo_p))
    axis_at = lambda sv: tuple(lo_p[j] + (hi_p[j] - lo_p[j]) * (sv - lo_s) / (hi_s - lo_s) for j in range(3))
    c_old = c
    c = axis_at(0.0)                                      # the centre line, where the cuff centre would be
    def off_axis(p):
        d = sub(p, c)
        t = dot(d, up)
        return sum((d[j] - t * up[j]) ** 2 for j in range(3)) ** 0.5
    rs = sorted(off_axis(p) for p in shell)
    radius = rs[int(len(rs) * 0.9)]
    print("forearm centre line moved %.1f from the cuff's; shell radius %.1f (frame hoops are 11 out)" % (sum((a - b) ** 2 for a, b in zip(c, c_old)) ** 0.5, radius))
    hand = tuple(-x for x in up)
    out_dir = (1.0, 0.3, 0.0)
    d = sum(out_dir[k] * up[k] for k in range(3))
    outward = cb["norm"](tuple(out_dir[k] - d * up[k] for k in range(3)))
    side = cb["cross"](hand, outward)
    Y0, Y1, H3 = 1.8, 42.7, 41.3                         # the frame's rear end, the wrist-end hoop's far edge, that hoop's centre
    k = (elbow - wrist) / (Y1 - Y0)                      # how much the long pieces shrink
    f = lambda y: (y - Y0) * k                           # a long piece's Y, counted from the rear end
    print("frame %.1f long on a %.1f forearm: hoops at 5.8, 29.6, 41.3 -> %.1f, %.1f, %.1f from the elbow end; long ribs x%.2f" % (Y1 - Y0, elbow - wrist, f(5.8), f(29.6), f(H3), k))
    out = []
    for shape, tris in all_parts(Nif(BROADSIDER)):
        name = shape["name"].split(":")[0]
        if name == "BroadsiderReceiver" and max(abs(v[0]) for v in (shape["verts"][i] for i in {i for t in tris for i in t})) < 1.6:
            continue                                      # the back trigger's bits, at the rear end of the frame
        if name not in FRAME_SHAPES or (name == "BroadsiderFrontStrutA" and not pistons) or name in ("BroadsiderGuideA", "BroadsiderGuideB", "BroadsiderFrontStrutB"):
            continue
        used = sorted({i for t in tris for i in t})
        old = [shape["verts"][i] for i in used]
        ylo, yhi = min(v[1] for v in old), max(v[1] for v in old)
        if name == "BroadsiderFrontStrutA":
            # both the big pistons (y 42-61) and their knuckles (y 40-44): swing back about the wrist-end hoop
            # the free end then reaches the elbow-end hoop: its side rail ("top") or the hoop's lower corner ("low")
            tz = {"top": -9.4, "low": -22.0}[mount]
            new = []
            for v in old:
                s_ = min(1.0, max(0.0, (v[1] - 43.1) / 16.5))   # 0 at the wrist knuckle, 1 at the piston's far end
                sx = 1.0 if v[0] > 0 else -1.0
                new.append((v[0] + s_ * (sx * 12.0 - sx * 10.5), f(H3) - (v[1] - H3) + s_ * (f(5.8) - 4.9), v[2] + s_ * (tz + 18.0)))
            colour = VANE
        elif yhi - ylo < 3.6:                            # a hoop (or a small fitting): keep its size, move it
            shift = f((ylo + yhi) / 2) - (ylo + yhi) / 2
            new = [(v[0], v[1] + shift, v[2]) for v in old]
            colour = BRONZE if name == "BroadsiderReceiver" else VANE
        else:                                            # a long rib: shorten it
            new = [(v[0], f(v[1]), v[2]) for v in old]
            colour = BRONZE if name == "BroadsiderReceiver" else VANE
        # snug round the shell, with every bar keeping its full thickness: a part's middle moves in, its bars do not shrink
        kk = (radius + 1.6) / 11.4
        rr = [((v[0]) ** 2 + (v[2] + 13.9) ** 2) ** 0.5 for v in new]
        r_mid = sorted(rr)[len(rr) // 2]
        new = [(v[0] * (r_mid * (kk - 1) + r) / r if r > 1e-6 else v[0], v[1], -13.9 + (v[2] + 13.9) * (r_mid * (kk - 1) + r) / r if r > 1e-6 else v[2])
               for v, r in zip(new, rr)]
        remap = {i: n for n, i in enumerate(used)}
        t2 = [tuple(remap[i] for i in t) for t in tris]
        part = ({"verts": new, "tris": t2, "weights": [], "bones": []}, t2)
        at = tuple(c[j] + up[j] * (elbow + 2.0) for j in range(3))      # the frame's rear end sits at the elbow end of the shell
        out.append(put(part, colour, side, hand, outward, (1.0, 1.0, 1.0), at, anchor=(0.0, 0.0, -13.9)))
    return out


SENTRY_LEG3 = os.path.join(REPO, "work/berserker/src/meshes/actors/dlc01/robot/parts/sentrybot/sentryrightlegwastelandarmor_03.nif")


def leg_fittings(lv):
    """The sentry's plate-03 pipes (loose parts 4 = the orange U-loop, 2 = the blue bent pipe, 3 = the green straight
    one; part 1 is the shell they hang on), each laid on the outside of a T-51 calf with BOTH ends touching it:
    the pipe's two ends are mapped onto two points on the calf's outer surface (z, front-back offset from the
    calf's middle) and its bend bulges outward. One on the left calf, two on the right."""
    shape = next(sh for sh, _ in all_parts(Nif(SENTRY_LEG3)))
    groups = loose_parts(shape)
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
    nrm = cb["norm"]

    def surface(v, z, dy, sgn):
        q = [p for p in v if abs(p[2] - z) < 1.5]
        yc = (min(p[1] for p in q) + max(p[1] for p in q)) / 2 + dy
        band = [p[0] for p in q if abs(p[1] - yc) < 6.0] or [p[0] for p in q]
        band.sort()
        cut = band[len(band) // 50] if sgn < 0 else band[-1 - len(band) // 50]      # the outer skin, ignoring a thin flange
        return (cut, yc, z)

    def lay(idx, key, sgn, ends, colour, depth=1.0):
        (z0, dy0), (z1, dy1) = ends
        A, B = surface(lv[key], z0, dy0, sgn), surface(lv[key], z1, dy1, sgn)
        used = sorted({i for t in groups[idx - 1] for i in t})
        old = [shape["verts"][i] for i in used]
        ext = [max(v[a] for v in old) - min(v[a] for v in old) for a in range(3)]
        ax = ext.index(max(ext))
        # the pipe's own long axis: the principal axis of its vertices (the bar of the U dominates it; the bbox axis
        # is skewed by the arms), found by power iteration on the covariance
        cm = tuple(sum(v[k] for v in old) / len(old) for k in range(3))
        ax_v = (1.0, 0.7, 0.3)
        for _ in range(30):
            nxt = [0.0, 0.0, 0.0]
            for v in old:
                r = sub(v, cm)
                d_ = dot(r, ax_v)
                for k in range(3):
                    nxt[k] += d_ * r[k]
            ax_v = nrm(tuple(nxt))
        lo = sorted(old, key=lambda v: dot(sub(v, cm), ax_v))
        m = max(3, len(lo) // 12)
        P0 = tuple(sum(v[k] for v in lo[:m]) / m for k in range(3))
        P1 = tuple(sum(v[k] for v in lo[-m:]) / m for k in range(3))
        a = nrm(sub(P1, P0))
        cen = tuple(sum(v[k] for v in old) / len(old) for k in range(3))
        mid = tuple((P0[k] + P1[k]) / 2 for k in range(3))
        shell = [shape["verts"][i] for t in groups[0] for i in t]
        sc = tuple((min(v[q] for v in shell) + max(v[q] for v in shell)) / 2 for q in range(3))
        d = sub(cen, sc)                                  # outward in the plate: from its shell's middle to the pipe
        b = tuple(d[k] - dot(d, a) * a[k] for k in range(3))
        if sum(x * x for x in b) < 1e-6:
            b = cb["cross"](a, (0.0, 0.0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0.0, 0.0))
        b = nrm(b)
        c = cb["cross"](a, b)
        a2 = nrm(sub(B, A))
        out_ = (sgn, 0.0, 0.0)
        n2 = nrm(tuple(out_[k] - dot(out_, a2) * a2[k] for k in range(3)))
        c2 = cb["cross"](a2, n2)
        k = (sum(x * x for x in sub(B, A)) ** 0.5) / (sum(x * x for x in sub(P1, P0)) ** 0.5)
        print("pipe", idx, "ends apart %.1f -> %.1f, scale %.2f" % (sum(x * x for x in sub(P1, P0)) ** 0.5, sum(x * x for x in sub(B, A)) ** 0.5, k))
        new = []
        ws = [dot(sub(v, P0), b) for v in old]
        wmin, wmax = min(ws), max(ws)
        tb = 1.4                                          # the bar's own thickness: only the arms get longer, not the bar
        for v in old:
            r = sub(v, P0)
            u, w, t = dot(r, a), dot(r, b), dot(r, c)
            if depth != 1.0:
                ln = wmax - wmin
                w = w if w <= wmin + 3.4 else wmin + 3.4 + (w - wmin - 3.4) * depth     # the bar (3.4 across, round) keeps its size; only what lies beyond it lengthens
            w -= wmin                                     # the arm tips (smallest w) land on the calf
            new.append(tuple(A[j] + k * (u * a2[j] + w * n2[j] + t * c2[j]) + 0.5 * n2[j] for j in range(3)))
        # balance: measure how far each arm tip sits outside the calf's skin, then tilt the pipe in or out along
        # its bar so both tips sit 0.5 outside it
        gaps = []
        for half in (0, 1):
            q = sorted((v for v in new if (dot(sub(v, A), a2) > 0.5 * dot(sub(B, A), a2)) == bool(half)), key=lambda v: dot(sub(v, A), n2))[:6]
            tip = tuple(sum(v[j] for v in q) / len(q) for j in range(3))
            gaps.append((tip[2], dot(sub(tip, surface(lv[key], tip[2], 0.0, sgn)), n2)))
        (zg0, g0), (zg1, g1) = gaps
        span_ = dot(sub(B, A), a2)
        new = [tuple(v[j] - n2[j] * (g0 - 0.5 + (g1 - g0) * dot(sub(v, A), a2) / span_) for j in range(3)) for v in new]
        remap = {i: n for n, i in enumerate(used)}
        t2 = [tuple(remap[i] for i in t) for t in groups[idx - 1]]
        return (colour, ({"verts": new, "tris": t2, "weights": [], "bones": []}, t2))

    # ends: (z, front-back offset from the calf's middle); the left calf's follows the owner's yellow line
    colour, (part, tris) = lay(4, "L", -1.0, ((29.0, -0.5), (42.0, 1.5)), BRONZE, depth=2.6)
    mirrored = ({"verts": [(-v[0], v[1], v[2]) for v in part["verts"]], "tris": [(a, c, b) for a, b, c in tris], "weights": [], "bones": []})
    return [(colour, (part, tris)), (colour, (mirrored, mirrored["tris"]))]      # the right is the left's exact mirror


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/pharos"))
    ap.add_argument("--scales", default="0.30,0.35,0.45")
    ap.add_argument("--rise", type=float, default=21.0, help="launcher rise, as Cherry Bomb")
    ap.add_argument("--foot", type=float, default=112.0, help="height of the pole's foot")
    ap.add_argument("--size", type=int, default=560)
    ap.add_argument("--lamps", default="0,0,0", help="shift of the left lamp cluster in suit space (x is mirrored for the right); 'off' to leave them out")
    ap.add_argument("--diver", type=float, default=0.0, help="wear the Far Harbor diver helmet at this scale instead of the T-51 helmet (0 = off)")
    ap.add_argument("--fit", action="store_true", help="with --diver: add the side lamp and the back hose")
    ap.add_argument("--lamp-at", default="8.5,3.0,152.5", help="helmet lamp centre in suit space")
    ap.add_argument("--hose", type=float, default=1.1, help="hose radius")
    ap.add_argument("--arm", action="store_true", help="draw only the left arm: the diver forearm cuff, gauges, valve and pipe")
    ap.add_argument("--rarm", action="store_true", help="draw only the right arm with the Broadsider frame and pistons wrapped round the forearm")
    ap.add_argument("--legs", action="store_true", help="draw only the T-51 legs: Berserker-style pipes down the left calf, a rope coil on the right")
    ap.add_argument("--pistons", action="store_true", help="with --rarm: swing the front pistons back along the forearm")
    ap.add_argument("--mount", default="top", choices=["top", "low"], help="with --pistons: where the piston ends meet the elbow-end hoop")
    ap.add_argument("--cuff", type=float, default=1.3, help="diver cuff scale about its own centre")
    ap.add_argument("--dial", type=float, default=1.0)
    ap.add_argument("--valve", type=float, default=0.14)
    ap.add_argument("--face", default="-0.8,0.5,0.0", help="direction the gauges face (suit space, horizontal)")
    ap.add_argument("--tank", default="", help="mount the diver back tank low: x,y,z[,scale] centre in suit space")
    ap.add_argument("--lamp-scale", type=float, default=1.0)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    COLOURS[:] = [("body", (170, 24, 34)), ("chrome", (205, 210, 216)), ("frame", (70, 70, 72)),
                  ("lamp", (250, 190, 60)), ("lens", (255, 80, 80)), ("brake", (255, 30, 30)),
                  ("bronze", (150, 112, 62)), ("flame", (255, 225, 90)), ("vane", (70, 170, 150)), ("port", (235, 30, 30)), ("starboard", (30, 215, 60)), ("z", (0, 0, 0))]
    bones = place["skeleton"](PA + "skeleton.nif")
    suit = []
    for n in (("body", "larm", "rarm") if args.diver else ("body", "helmet", "larm", "rarm")):
        suit += [(BODY, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % n, bones)]
    suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    if args.diver:
        head = [q for q in place["posed"](DIVER, bones)]
        pts = [v for q in head for v in q["verts"]]
        c = tuple(sum(v[k] for v in pts) / len(pts) for k in range(3))
        for q in head:
            v = [tuple(c[k] + (p[k] - c[k]) * args.diver for k in range(3)) for p in q["verts"]]
            suit.append((BRONZE, (dict(q, verts=v), q["tris"])))
        helm_c = c
    if args.rarm:
        parts = outfit(bones)
        cuff = next(q for b, n, q in parts if b.startswith("RArm_ForeArm") and n == 704)
        arm = [(BODY, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_rarm.nif", bones)]
        arm = [(BODY, (q, [t for g_ in loose_parts(q) if not (len(g_) == 28 and len(q["verts"]) > 28) for t in g_])) for _, (q, _t) in arm]   # drop the 28-triangle nub on the forearm
        surface = [v for q in arm for v in q[1][0]["verts"]]
        if os.environ.get("ARMDBG"):
            print("cuff centre", span(cuff)[1])
            for _, (q, _t) in arm:
                for g_ in loose_parts(q):
                    vv = [q["verts"][i] for t in g_ for i in t]
                    print(len(g_), [round(sum(v[k] for v in vv) / len(vv), 1) for k in range(3)])
        render(arm + broadsider_frame(cuff, surface, pistons=args.pistons, mount=args.mount), args.size, os.path.join(args.outdir, "pharos_rarm_%s.png" % args.mount))
        return
    if args.legs:
        legs = {}
        for side_, n_ in (("L", "lleg"), ("R", "rleg")):
            legs[side_] = [(BODY, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % n_, bones)]
        lv = {k: [v for _, (q, _t) in parts_ for v in q["verts"]] for k, parts_ in legs.items()}
        out = legs["L"] + legs["R"] + leg_fittings(lv)
        render(out, args.size, os.path.join(args.outdir, "pharos_legs.png"))
        return
    if args.arm:
        parts = outfit(bones)
        cuff = next(q for b, n, q in parts if b.startswith("LArm_ForeArm") and n == 704)
        arm = [(BODY, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_larm.nif", bones)]
        face = tuple(float(x) for x in args.face.split(","))
        big = scaled(cuff, BRONZE, args.cuff)
        surface = [v for q in arm for v in q[1][0]["verts"]]
        gauges, at, axis, n = arm_gauges(big[1], 1.0, args.dial, args.valve, face, surface)
        pipe = tube([at(-0.22, 0.0, 1.2), at(-0.3, 4.5, 1.2), at(-0.5, -4.5, 1.2), at(-0.9, 0.0, 1.0)], 0.7, BRONZE)
        render(arm + gauges + [pipe], args.size, os.path.join(args.outdir, "pharos_arm.png"))
        return
    tubes = cb["shoulder_launchers"](rise=args.rise)
    lamp = []
    if args.lamps != "off":
        dx, dy, dz = (float(x) for x in args.lamps.split(","))
        lamp = (lamps(-1, (dx, dy, dz), args.lamp_scale, bones) + lamps(1, (-dx, dy, dz), args.lamp_scale, bones))
    if args.tank:
        v = [float(x) for x in args.tank.split(",")]
        k = v[3] if len(v) > 3 else 1.0
        body = next(q for b, n, q in outfit(bones) if b == "Chest_Rear_Skin" and n == 158)
        pts, _ = span(body)
        trim = lambda a: (sorted(p[a] for p in pts)[len(pts) // 20], sorted(p[a] for p in pts)[-len(pts) // 20])
        mid = tuple(sum(trim(a)) / 2 for a in range(3))       # the cylinder's own centre, not the valve's pull on the average
        half = (trim(2)[1] - trim(2)[0]) / 2 * k
        top = v[2]                      # the third number is the tank's top
        v[2] = top - half
        lamp.append(put(body, BRONZE, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (k,) * 3, tuple(v[:3]), anchor=mid))
        # the hose leaves the tank's top at the wearer's left and runs up and in, into the armour
        lamp.append(tube([(v[0] - 8.0, v[1], top - 1.0), (v[0] - 8.0, v[1], top + 6.0), (v[0] - 6.0, v[1] + 3.0, top + 10.0), (v[0] - 4.0, v[1] + 7.0, top + 14.0)], 1.1, VANE))
    y = TANK_Y + 5.0          # the launchers' own forward shift
    for s in [float(x) for x in args.scales.split(",")]:
        if args.diver and args.fit:
            lamp = lamp + diver_fittings(helm_c, args.diver, y, args.foot, tuple(float(x) for x in args.lamp_at.split(",")), args.hose)
        head = args.foot + 290.0 * s
        render(suit + tubes + lamp + pole(s, args.foot, y), args.size, os.path.join(args.outdir, "pharos_%s_%s.png" % ("diver" if args.diver else "back", s)))
        print("scale", s, "flame top at z %.0f (helmet top 156.8)" % head, flush=True)


if __name__ == "__main__":
    main()
