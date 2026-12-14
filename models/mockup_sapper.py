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
SAWHAND = os.path.join(REPO, "work/sapper/meshes/actors/robot/parts/sawhand.nif")      # the Handy's saw hand (Fallout4 - Meshes.ba2)

SUIT, FRAME, ARM, SAW, BRACKET, DISC = 1, 2, 3, 4, 5, 6
BASE = ("LArm_Hub1", "LArm_Hub2")                                  # the shoulder hub stays on the bracket
LAST = ("LArm_5", "LArm_6", "LArm_7", "LArm_Palm")                   # the links after the corner, where the arm turns back down
FOREARM = ("LArm_4", "LArm_5", "LArm_6", "LArm_7", "LArm_Palm")     # past the elbow; the upper arm is LArm_1 to LArm_3


def handy_arm(side="L"):
    """The Handy's `side` arm as a list of (colour, (shape, tris)) in the model's own space."""
    nif = Nif(HANDY)
    out = []
    mapped = {}
    for q in nif.shapes():
        if not q["name"].startswith("Arms"):
            continue
        for g in loose_parts(q):
            v0 = g[0][0]
            bone = q["bones"][max(q["weights"][v0], key=lambda bw: bw[1])[0]]
            if not bone.startswith(side + "Arm"):
                continue
            if bone.endswith("Hub1") and min(q["verts"][i][2] for t in g for i in t) > 0:
                continue                                          # the cup on the Handy's base (owner: not needed)
            if side == "M":
                # The middle arm bends forward (Y) where the left arm bends outward (X): turn it a quarter so it reads
                # like the left one, and name its bones like the left arm's so the posing code treats both alike.
                if id(q) not in mapped:
                    mapped[id(q)] = dict(q, verts=[(-v[1], v[0], v[2]) for v in q["verts"]])
                name = "LArm_Palm" if "Palm" in bone else "LArm_" + bone[len("MArm_"):]
                colour = (DISC if "Bone" in bone else SAW) if name == "LArm_Palm" else ARM        # the pincer jaws are the DISC colour
                out.append((colour, mapped[id(q)], g, name))
                continue
            colour = (DISC if len(g) == 256 else SAW) if bone.endswith("Palm") else ARM    # the 256-triangle part is the saw disc
            out.append((colour, q, g, bone))
    return out


def saw_hand(parts, scale=1.0):
    """The Handy's saw hand (blade, guard, bracket, wrist stub) as parts, set on the tip of the arm's last link and
    pointing along it. The blade's flat face looks along the Handy's X axis, which is outward once the arm is turned."""
    def cen(b):
        pts = [q["verts"][i] for c, q, g, bb in parts if bb == b for t in g for i in t]
        return tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
    c6, c7 = cen("LArm_6"), cen("LArm_7")
    d = tuple(c7[k] - c6[k] for k in range(3))
    n = math.sqrt(sum(c * c for c in d))
    d = tuple(c / n for c in d)
    tip = max((q["verts"][i] for c, q, g, bb in parts if bb == "LArm_7" for t in g for i in t),
              key=lambda v: sum((v[k] - c6[k]) * d[k] for k in range(3)))
    side = (1.0, 0.0, 0.0)                                              # the blade's flat face looks along this
    ds = sum(side[k] * d[k] for k in range(3))
    nx = tuple(side[k] - ds * d[k] for k in range(3))
    m = math.sqrt(sum(c * c for c in nx))
    nx = tuple(c / m for c in nx)
    tz = (d[1] * nx[2] - d[2] * nx[1], d[2] * nx[0] - d[0] * nx[2], d[0] * nx[1] - d[1] * nx[0])
    out = []
    for q in Nif(SAWHAND).shapes():
        verts = [tuple(tip[k] + scale * (sx * nx[k] + (sy + 1.3) * d[k] + sz * tz[k]) for k in range(3))
                 for sx, sy, sz in q["verts"]]
        shape = {"verts": verts}
        for g in loose_parts(q):
            bone = q["bones"][max(q["weights"][g[0][0]], key=lambda bw: bw[1])[0]]
            out.append((DISC if "SawBlade" in bone else SAW, shape, g, "LArm_Palm"))
    return out, tip


def turned(parts, flip, scale, yaw, at, pivot, hand=1.0, wrist=None, roll=0.0, tilt=0.0, lean=0.0, elbow=0.0, elbow_at=None, level=1.0, forward=0.0, corner=None, lean2=0.0, fwd2=0.0, joint2=None, base_yaw=0.0, base_pitch=0.0, lean3=0.0, joint3=None, snap=None, roll5=0.0, axis5=None, up5=0.0, roll6=0.0, yaw6=0.0, j56=None, in6=0.0, down6=0.0):
    """Move the parts: scale about the pivot, half a turn about X or Y, yaw about Z, then to `at`."""
    def spin(p, c, deg):                                   # turn about the Y axis through c; the top moves toward -X
        r = math.radians(deg)
        dx, dz = p[0] - c[0], p[2] - c[2]
        return (c[0] + dx * math.cos(r) + dz * math.sin(r), p[1], c[2] - dx * math.sin(r) + dz * math.cos(r))

    def pitch(p, c, deg):                                  # turn about the X axis through c; the top moves toward +Y (the Handy's front)
        r = math.radians(deg)
        dy, dz = p[1] - c[1], p[2] - c[2]
        return (p[0], c[1] + dy * math.cos(r) - dz * math.sin(r), c[2] + dy * math.sin(r) + dz * math.cos(r))

    rolled56 = None
    if j56 is not None:                                     # where sections 5 and 6 meet, after section 5 has turned
        (cx, cy, cz), (ax, ay, az) = axis5
        r = math.radians(roll5); co, si = math.cos(r), math.sin(r)
        dx, dy, dz = j56[0] - cx, j56[1] - cy, j56[2] - cz
        k = ax * dx + ay * dy + az * dz
        rolled56 = (cx + dx * co + (ay * dz - az * dy) * si + ax * k * (1 - co),
                    cy + dy * co + (az * dx - ax * dz) * si + ay * k * (1 - co),
                    cz + dz * co + (ax * dy - ay * dx) * si + az * k * (1 - co))

    def pose(v, bone):                                     # the chain in model space, before the turn: elbow, then the second section's lean, then the first's
        d0 = None
        if roll5 and bone in LAST:                          # section 5 turns on its own long axis, from where it meets section 4; the links after it come along
            (cx, cy, cz), (ax, ay, az) = axis5
            r = math.radians(roll5); co, si = math.cos(r), math.sin(r)
            dx, dy, dz = v[0] - cx, v[1] - cy, v[2] - cz
            k = ax * dx + ay * dy + az * dz
            v = (cx + dx * co + (ay * dz - az * dy) * si + ax * k * (1 - co),
                 cy + dy * co + (az * dx - ax * dz) * si + ay * k * (1 - co),
                 cz + dz * co + (ax * dy - ay * dx) * si + az * k * (1 - co))
        if roll6 and bone in ("LArm_6", "LArm_7", "LArm_Palm"):   # the last section and the claw swing round section 5's axis to the other side
            (ax, ay, az) = axis5[1]
            cx, cy, cz = rolled56
            r = math.radians(roll6); co, si = math.cos(r), math.sin(r)
            dx, dy, dz = v[0] - cx, v[1] - cy, v[2] - cz
            k = ax * dx + ay * dy + az * dz
            v = (cx + dx * co + (ay * dz - az * dy) * si + ax * k * (1 - co),
                 cy + dy * co + (az * dx - ax * dz) * si + ay * k * (1 - co),
                 cz + dz * co + (ax * dy - ay * dx) * si + az * k * (1 - co))
        if snap and bone == "LArm_4":
            d0 = snap[0][0] * (v[0] - snap[1][0]) + snap[0][1] * (v[2] - snap[1][1])
        if bone in FOREARM:
            v = spin(v, elbow_at, elbow)
        if d0 is not None and abs(d0) < 0.6:                # the butt end of section 4 is laid flat on section 3's, wherever the elbow turned it
            n, p0, u = snap
            t = -(n[0] * (v[0] - p0[0]) + n[1] * (v[2] - p0[1])) / (n[0] * u[0] + n[1] * u[1])
            v = (v[0] + t * u[0], v[1], v[2] + t * u[1])
        if lean3 and bone not in BASE and bone not in ("LArm_1", "LArm_2"):
            v = spin(v, joint3, lean3)
        if bone not in BASE and bone != "LArm_1" and (lean2 or fwd2):
            v = pitch(spin(v, joint2, lean2), joint2, fwd2)
        if bone not in BASE:
            v = spin(v, pivot, lean)
        return v

    t = math.radians(yaw)
    def xform(v):                                          # scale, half a turn, yaw, lean back, then to `at`
        x, y, z = ((v[k] - pivot[k]) * scale for k in range(3))
        if flip == "x":
            y, z = -y, -z
        else:
            x, z = -x, -z
        x, y = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)
        k = math.radians(tilt)                             # lean the whole arm back from the base (top toward -Y)
        y, z = y * math.cos(k) - z * math.sin(k), y * math.sin(k) + z * math.cos(k)
        return (x + at[0], y + at[1], z + at[2])

    top1 = [q["verts"][i] for c, q, g, b in parts if b == "LArm_1" for tr in g for i in tr if q["verts"][i][2] > -12.0]
    jt = xform(pose((sum(v[0] for v in top1) / len(top1), 0.0, sum(v[2] for v in top1) / len(top1)), "LArm_1"))   # the joint between the mount and the first section
    def spin_base(p_):                                     # the mount turns on its own, about its own anchor `at` (suit axes)
        if not (base_yaw or base_pitch):
            return p_
        r = math.radians(-base_yaw)                       # positive = clockwise seen from above
        dx, dy = p_[0] - at[0], p_[1] - at[1]
        p_ = (at[0] + dx * math.cos(r) - dy * math.sin(r), at[1] + dx * math.sin(r) + dy * math.cos(r), p_[2])
        r = math.radians(-base_pitch)                     # positive = the top goes back
        dy, dz = p_[1] - at[1], p_[2] - at[2]
        return (p_[0], at[1] + dy * math.cos(r) - dz * math.sin(r), at[2] + dy * math.sin(r) + dz * math.cos(r))

    jt0 = jt
    jt1 = spin_base(jt0)
    carry = tuple(jt1[k] - jt0[k] for k in range(3))
    objs = []
    shapes_b = []
    dbg = {}
    for colour, q, g, bone in parts:
        vs = []
        for v in q["verts"]:
            if hand != 1.0 and colour in (SAW, DISC):
                v = tuple(wrist[k] + (v[k] - wrist[k]) * hand for k in range(3))
                if roll:                                  # turn the tool about the Handy's Y axis, at the wrist
                    r = math.radians(roll)
                    dx, dz = v[0] - wrist[0], v[2] - wrist[2]
                    v = (wrist[0] + dx * math.cos(r) + dz * math.sin(r), v[1], wrist[2] - dx * math.sin(r) + dz * math.cos(r))
            v = pose(v, bone)
            if level and colour in (SAW, DISC) and (lean or elbow):      # keep the saw hanging: undo the posed turn about the wrist
                w2 = pose(wrist, "LArm_Palm")
                v = spin(v, w2, -(lean + elbow) * level)
            if forward and bone in LAST:                       # swing the last links (and the saw on them) toward the front, about their corner
                j2 = pose(corner, "LArm_5")
                f = math.radians(forward)                     # positive = toward the front (checked by the saw-centre printout)
                dy, dz = v[1] - j2[1], v[2] - j2[2]
                v = (v[0], j2[1] + dy * math.cos(f) - dz * math.sin(f), j2[2] + dy * math.sin(f) + dz * math.cos(f))
            p_ = xform(v)
            if bone in BASE:
                p_ = spin_base(p_)
            else:
                p_ = tuple(p_[k] + carry[k] for k in range(3))
                if bone in LAST:
                    p_ = (p_[0], p_[1], p_[2] + up5)
                if yaw6 and bone in ("LArm_6", "LArm_7", "LArm_Palm"):   # swing the last section and claw about the upright through where section 5 ends
                    jx = xform(pose(j56, "LArm_5"))
                    jx = (jx[0] + carry[0], jx[1] + carry[1], jx[2] + carry[2] + up5)
                    r = math.radians(yaw6); dx, dy = p_[0] - jx[0], p_[1] - jx[1]
                    p_ = (jx[0] + dx * math.cos(r) - dy * math.sin(r), jx[1] + dx * math.sin(r) + dy * math.cos(r), p_[2])     # the rest of the arm hangs from the mount's joint, wherever the mount turned it
            vs.append(p_)
            dbg.setdefault(bone, []).append(p_)
        shape = {"verts": vs, "tris": g, "weights": [], "bones": [], "name": q["name"]}
        objs.append((colour, (shape, g)))
        shapes_b.append((shape, bone))
    if in6:                                                 # push the last section in toward section 5, further into the joint
        c5 = [sum(v[k] for v in dbg["LArm_5"]) / len(dbg["LArm_5"]) for k in range(3)]
        c6 = [sum(v[k] for v in dbg["LArm_6"]) / len(dbg["LArm_6"]) for k in range(3)]
        L = math.dist(c5, c6); d = [(c5[k] - c6[k]) / L * in6 for k in range(3)]
        for shape, bone in shapes_b:
            if bone in ("LArm_6", "LArm_7", "LArm_Palm"):
                shape["verts"] = [tuple(v[k] + d[k] for k in range(3)) for v in shape["verts"]]
    if down6:                                               # drop the last section and the claw straight down
        for shape, bone in shapes_b:
            if bone in ("LArm_6", "LArm_7", "LArm_Palm"):
                shape["verts"] = [(v[0], v[1], v[2] - down6) for v in shape["verts"]]
    if os.environ.get("SAPDBG"):
        for a_, b_ in (("LArm_4", "LArm_5"), ("LArm_5", "LArm_6")):
            print(a_, b_, "closest verts", round(min(math.dist(p, q) for p in dbg[a_] for q in dbg[b_]), 2))                           # the sections' axes as the viewer sees them from behind: degrees below horizontal, going toward the wearer's left
        for b in ("LArm_2", "LArm_3", "LArm_4", "LArm_5"):
            S = dbg[b]; n = len(S); cx = sum(v[0] for v in S) / n; cz = sum(v[2] for v in S) / n
            th = 0.5 * math.atan2(2 * sum((v[0] - cx) * (v[2] - cz) for v in S), sum((v[0] - cx) ** 2 for v in S) - sum((v[2] - cz) ** 2 for v in S))
            d = math.degrees(th)
            if d > 90: d -= 180
            if d < -90: d += 180
            print(b, "axis", round(d, 1), "centre", round(cx, 1), round(cz, 1), "(+ = rises toward +x)")
    return objs


PLATE_Y = -28.7          # the back plate between the tanks (T-51 body, z 123 to 133, x -4 to 4); the wheel valve below it tops out near z 114


def _box(x0, x1, y0, y1, z0, z1):
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    tris = []
    for a, b, c, e in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]:
        tris += [(a, b, c), (a, c, e)]
    return vs, tris


def _cyl(cx, cz, r, y0, y1, n=12):
    """A cylinder whose axis runs along Y, from y0 to y1."""
    vs = [(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for y in (y0, y1) for i in range(n)]
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [(i, j, n + j), (i, n + j, n + i)]
    for i in range(1, n - 1):
        tris += [(0, i + 1, i), (n, n + i, n + i + 1)]
    return vs, tris


def bracket(at, w=8.0, h=10.0):
    """The arm's mount on the plate between the tanks, standing on the plate face (PLATE_Y) and reaching back from it:
    a base plate, four bolt heads, and a round swivel housing the arm's first link comes out of (the Handy's own base, simplified)."""
    x, y, z = at
    parts = []
    for vs, tris in (
        _box(x - w / 2, x + w / 2, y - 1.0, y, z - h / 2, z + h / 2),                       # base plate against the armor
        _box(x - w / 2 + 0.6, x + w / 2 - 0.6, y - 1.6, y - 1.0, z - h / 2 + 0.6, z + h / 2 - 0.6),  # raised inner panel
        _cyl(x, z, 3.4, y - 3.4, y - 1.6),                                                   # swivel housing
        _cyl(x, z, 2.2, y - 4.2, y - 3.4),                                                   # cap the arm plugs into
        _box(x - 1.0, x + 1.0, y - 2.4, y - 1.0, z - h / 2 + 0.2, z - 3.0),                  # lower gusset under the housing
    ):
        parts.append((BRACKET, ({"verts": vs, "tris": tris, "weights": [], "bones": []}, tris)))
    for dx in (-1, 1):
        for dz in (-1, 1):
            vs, tris = _cyl(x + dx * (w / 2 - 1.1), z + dz * (h / 2 - 1.1), 0.55, y - 1.6, y - 2.2, 6)
            parts.append((BRACKET, ({"verts": vs, "tris": tris, "weights": [], "bones": []}, tris)))
    return parts


def arm_parts(args):
    """The posed arm as (colour, (shape, tris)) in suit space, and where its base sits."""
    if args.tool == "saw":
        parts = [p for p in handy_arm("L") if not p[3].endswith("Palm")]     # the left arm without its own torch hand
    else:
        parts = handy_arm("M")                                               # the middle arm with its pincer
    if args.cut:
        def mid(b):
            pts = [q["verts"][i] for c, q, g, bb in parts if bb == b for t in g for i in t]
            return tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
        d = tuple(mid("LArm_7")[k] - mid("LArm_6")[k] for k in range(3))     # one link's pitch
        out = []
        for c, q, g, bb in parts:
            if bb == "LArm_7":
                continue
            if bb == "LArm_Palm":
                q = dict(q, verts=[tuple(v[k] - d[k] for k in range(3)) for v in q["verts"]])
            out.append((c, q, g, bb))
        parts = out
    if args.tool == "pincer" and args.shaft != 1.0:
        def pts(sel):
            return [q["verts"][i] for c, q, g, bb in parts if bb == "LArm_Palm" and sel(c) for t in g for i in t]
        sh, jw = pts(lambda c: c == SAW), pts(lambda c: c == DISC)
        cs = tuple(sum(v[k] for v in sh) / len(sh) for k in range(3))
        cj = tuple(sum(v[k] for v in jw) / len(jw) for k in range(3))
        ax = tuple(cj[k] - cs[k] for k in range(3))
        n = math.sqrt(sum(a * a for a in ax)); ax = tuple(a / n for a in ax)
        pr = [sum(v[k] * ax[k] for k in range(3)) for v in sh]
        lo, hi = min(pr), max(pr)                                  # the shaft runs from lo (wrist) to hi
        cut = (hi - lo) * (1 - args.shaft)
        out = []
        for c, q, g, bb in parts:
            if bb == "LArm_Palm":
                if c == SAW:
                    vv = []
                    for v in q["verts"]:
                        t = sum(v[k] * ax[k] for k in range(3)) - lo
                        f = args.shaft if t > 0 else 1.0
                        sh_ = t * (1 - f) if t > 0 else 0.0
                        vv.append(tuple(v[k] - ax[k] * sh_ for k in range(3)))
                else:
                    vv = [tuple(v[k] - ax[k] * cut for k in range(3)) for v in q["verts"]]
                q = dict(q, verts=vv)
            out.append((c, q, g, bb))
        parts = out
    merged = getattr(args, "merge34", False)
    if merged:                                             # sections 3 and 4 become one: drop 3 and draw 4 and what follows up to where 3 was
        def mid2(b):
            pts = [q["verts"][i] for c, q, g, bb in parts if bb == b for t in g for i in t]
            return tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
        d3 = tuple(mid2("LArm_4")[k] - mid2("LArm_3")[k] for k in range(3))
        out = []
        for c, q, g, bb in parts:
            if bb == "LArm_3":
                continue
            if bb in ("LArm_4", "LArm_5", "LArm_6", "LArm_Palm"):
                q = dict(q, verts=[tuple(v[k] - d3[k] for k in range(3)) for v in q["verts"]])
            out.append((c, q, g, bb))
        parts = out
    vs = [q["verts"][i] for _, q, g, _b in parts for t in g for i in t]
    top = max(vs, key=lambda v: v[2])                       # the shoulder end, before the turn
    pivot = (top[0], top[1], top[2])
    at = tuple(float(c) for c in args.at.split(","))
    def cen(b):
        pts = [q["verts"][i] for c, q, g, bb in parts if bb == b for t in g for i in t]
        return tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
    if merged:
        elbow_at = cen("LArm_4")
    else:                                                   # the elbow turns about where sections 3 and 4 touch, not the middle of their centres
        a3 = {v for c, q, g, bb in parts if bb == "LArm_3" for t in g for v in (q["verts"][i] for i in t)}
        a4 = {v for c, q, g, bb in parts if bb == "LArm_4" for t in g for v in (q["verts"][i] for i in t)}
        touch = [a for a in a3 if min(sum((a[k] - b[k]) ** 2 for k in range(3)) for b in a4) < 1.5 ** 2]
        elbow_at = tuple(sum(v[k] for v in touch) / len(touch) for k in range(3))
        if args.edge:                                       # turn about the face's edge instead, so that side stays shut
            e = max(touch, key=lambda v: args.edge * v[0])
            elbow_at = tuple(sum(v[k] for v in touch if abs(v[0] - e[0]) < 0.1) / sum(1 for v in touch if abs(v[0] - e[0]) < 0.1) for k in range(3))
    if args.tool == "saw":
        hand_parts, wrist = saw_hand(parts, args.hand)     # wrist: where the hand sits on the last link
        parts = parts + hand_parts
    else:
        palm = [q["verts"][i] for c, q, g, bb in parts if bb == "LArm_Palm" and c == SAW for t in g for i in t]
        wrist = tuple(sum(v[k] for v in palm) / len(palm) for k in range(3))   # the pincer's palm; the jaws open from here
    low = min((v for c, q, g, bb in parts if bb == "LArm_1" for t in g for v in (q["verts"][i] for i in t)), key=lambda v: v[2])
    foot = [v for c, q, g, bb in parts if bb == "LArm_1" for t in g for v in (q["verts"][i] for i in t) if v[2] < low[2] + 3.0]
    joint2 = (sum(v[0] for v in foot) / len(foot), 0.0, low[2] + 1.5)     # the bottom joint disc of the first section (the Handy's arm hangs at x -8, not 0)                             # where the first section ends and the second begins
    def verts_of(b):
        return {v for c, q, g, bb in parts if bb == b for t in g for v in (q["verts"][i] for i in t)}
    a2, a3, a4 = verts_of("LArm_2"), verts_of("LArm_3"), verts_of("LArm_4")
    near = lambda A, B: [a for a in A if min(sum((a[k] - b[k]) ** 2 for k in range(3)) for b in B) < 1.5 ** 2]
    t23 = near(a3, a2)
    joint3 = tuple(sum(v[k] for v in t23) / len(t23) for k in range(3))
    t34 = near(a3, a4)
    c34 = tuple(sum(v[k] for v in t34) / len(t34) for k in range(3))
    xs, zs = [v[0] for v in t34], [v[2] for v in t34]
    th = 0.5 * math.atan2(2 * sum((x - c34[0]) * (z - c34[2]) for x, z in zip(xs, zs)), sum((x - c34[0]) ** 2 for x in xs) - sum((z - c34[2]) ** 2 for z in zs))
    nrm = (-math.sin(th), math.cos(th))                    # the face's normal in x-z
    m3 = [sum(v[k] for v in a3) / len(a3) for k in range(3)]
    m4 = [sum(v[k] for v in a4) / len(a4) for k in range(3)]
    sx = sum((v[0] - m3[0]) ** 2 for v in a3); sz = sum((v[2] - m3[2]) ** 2 for v in a3); sxz = sum((v[0] - m3[0]) * (v[2] - m3[2]) for v in a3)
    ta = 0.5 * math.atan2(2 * sxz, sx - sz)
    u = (math.cos(ta), math.sin(ta))
    if u[0] * (m4[0] - m3[0]) + u[1] * (m4[2] - m3[2]) < 0:
        u = (-u[0], -u[1])
    a5 = verts_of("LArm_5")
    t45 = near(a5, a4)
    c45 = tuple(sum(v[k] for v in t45) / len(t45) for k in range(3))
    m5 = [sum(v[k] for v in a5) / len(a5) for k in range(3)]
    w = (1.0, 0.7, 0.4)
    for _ in range(60):                                    # the long axis of section 5 (power iteration on its spread)
        n_ = [0.0, 0.0, 0.0]
        for v in a5:
            d = [v[k] - m5[k] for k in range(3)]
            dot = sum(d[k] * w[k] for k in range(3))
            for k in range(3):
                n_[k] += d[k] * dot
        l_ = math.sqrt(sum(x * x for x in n_)); w = tuple(x / l_ for x in n_)
    axis5 = (c45, w)
    a6 = verts_of("LArm_6")
    t56 = near(a6, a5)
    j56 = tuple(sum(v[k] for v in t56) / len(t56) for k in range(3))
    snap = (nrm, (c34[0], c34[2]), u) if args.snap else None
    corner = tuple((cen("LArm_4")[k] + cen("LArm_5")[k]) / 2 for k in range(3))
    arm = turned(parts, args.flip, args.scale, args.yaw, at, pivot, args.hand, wrist, args.roll, args.tilt, args.lean, args.elbow, elbow_at, args.level, args.forward, corner,
                 getattr(args, "lean2", 0.0), getattr(args, "fwd2", 0.0), joint2, getattr(args, "base_yaw", 0.0), getattr(args, "base_pitch", 0.0), args.lean3, joint3, snap, args.roll5, axis5, args.up5, args.roll6, args.yaw6, j56, args.in6, args.down6)
    return arm, at


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir", nargs="?", default=os.path.join(REPO, "work/renders/sapper"))
    ap.add_argument("--tool", default="pincer", choices=("pincer", "saw"), help="the hand: the Handy's pincer (middle arm) or its saw hand (left arm)")
    ap.add_argument("--flip", default="x", choices=("x", "y"))
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--at", default="0,-30.5,128", help="where the arm's base lands (suit space)")
    ap.add_argument("--hand", type=float, default=1.0, help="scale the saw hand by this factor")
    ap.add_argument("--roll", type=float, default=0.0, help="turn the tool end about the Handy's Y axis (degrees)")
    ap.add_argument("--tilt", type=float, default=6.0, help="lean the arm back from the base (degrees)")
    ap.add_argument("--lean", type=float, default=30.0, help="lean the upper arm outward (toward the left shoulder) by this many degrees")
    ap.add_argument("--lean3", type=float, default=0.0, help="turn sections 3 and on about the 2-3 joint")
    ap.add_argument("--roll5", type=float, default=0.0, help="turn section 5 (and the links after it) on its long axis")
    ap.add_argument("--roll6", type=float, default=0.0, help="swing the last section and the claw round section 5's axis")
    ap.add_argument("--yaw6", type=float, default=0.0, help="swing the last section and claw about the upright (degrees, + = counter-clockwise seen from above)")
    ap.add_argument("--in6", type=float, default=0.0, help="push the last section toward section 5 by this many units")
    ap.add_argument("--down6", type=float, default=0.0, help="drop the last section and claw straight down by this many units")
    ap.add_argument("--up5", type=float, default=0.0, help="lift section 5 and after, in suit units")
    ap.add_argument("--snap", action="store_true", help="lay the butt end of section 4 flat on section 3")
    ap.add_argument("--edge", type=int, default=0, help="elbow pivots on the +1 / -1 (x) edge of the 3-4 contact face")
    ap.add_argument("--elbow", type=float, default=55.0, help="extra bend at the elbow (degrees)")
    ap.add_argument("--level", type=float, default=1.0, help="how much of the arm's posed turn to undo at the saw, so it hangs (1 = fully)")
    ap.add_argument("--forward", type=float, default=70.0, help="swing the last links and the saw toward the front by this many degrees")
    ap.add_argument("--cut", action="store_true", default=True, help="drop the last link (LArm_7) and join the pincer on the link before it")
    ap.add_argument("--shaft", type=float, default=1.0, help="shorten the pincer's shaft to this fraction of its length (jaws move up with it)")
    ap.add_argument("--lean2", type=float, default=0.0, help="lean the second section and what follows toward the left shoulder (degrees)")
    ap.add_argument("--fwd2", type=float, default=0.0, help="lean the second section and what follows toward the front (degrees)")
    ap.add_argument("--base-yaw", dest="base_yaw", type=float, default=0.0, help="turn the mount clockwise seen from above (degrees)")
    ap.add_argument("--base-pitch", dest="base_pitch", type=float, default=0.0, help="turn the mount's top toward the back (degrees)")
    ap.add_argument("--merge34", action="store_true", help="make sections 3 and 4 one piece")
    ap.add_argument("--yaw", type=float, default=0.0)
    ap.add_argument("--name", default="arm")
    ap.add_argument("--size", type=int, default=560)
    ap.add_argument("--arm-only", action="store_true", help="draw the arm and bracket without the suit")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    COLOURS[:] = [("suit", (96, 112, 120)), ("frame", (70, 70, 72)), ("arm", (225, 160, 40)),
                  ("saw", (205, 210, 216)), ("bracket", (150, 60, 50)), ("disc", (235, 235, 240)), ("z", (0, 0, 0))]
    bones = place["skeleton"](PA + "skeleton.nif")
    suit = []
    for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg"):
        suit += [(SUIT, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_t51_%s.nif" % n, bones)]
    suit += [(FRAME, (q, q["tris"])) for q in place["posed"](PA + "frame.nif", bones)]
    arm, at = arm_parts(args)
    print("arm parts", len(arm))
    disc = [v for c, (sh, g) in arm if c == DISC for t in g for v in (sh["verts"][i] for i in t)]
    if disc:
        print("saw centre (x, y, z):", tuple(round(sum(v[k] for v in disc) / len(disc), 1) for k in range(3)), "(y negative = behind the suit's middle)")
    render(([] if args.arm_only else suit) + arm + bracket((at[0], PLATE_Y, at[2])), args.size, os.path.join(args.outdir, "sapper_%s.png" % args.name))


if __name__ == "__main__":
    main()
