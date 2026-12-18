"""Sentry forearm sleeves on both T-60 forearms (bone-to-bone), with a clipping measure. python3 -I work/forearm_both.py [name] [spin]
spin: degrees about the forearm axis; + = counter-clockwise seen from the hand toward the elbow on the left arm; the right arm gets -spin (mirror)."""
import runpy, sys, math
m = runpy.run_path("/home/deck/Repos/fo4-pax/models/mockup_sentry.py"); pl = m["place"]
a = sys.argv[1:]; name = a[0] if a else "fa_both"; spin0 = float(a[1]) if len(a) > 1 else 30.0
E = "/home/deck/Games/pax-build/extracted/meshes/actors/"
m["COLOURS"][:] = [("suit",(110,120,128)),("frame",(60,60,64)),("armor",(232,140,40))]
body = m["t60"](("body", "larm", "rarm"), frame=False)
sk_s = pl["skeleton"](E + "robot/characterassets/skeletonsentrybodypart.nif"); sk_t = pl["skeleton"](E + "powerarmor/characterassets/skeleton.nif")
rng = lambda pts, k: (min(p[k] for p in pts), max(p[k] for p in pts))
out = []
for side, L in (("left", "L"), ("right", "R")):
    spin = spin0 if side == "left" else -spin0
    sb, tb = sk_s[L + "Forearm1"], sk_t[L + "Arm_ForeArm1"]
    arms = [p for p in m["t60"](("larm" if side == "left" else "rarm",), frame=False)]
    arm = max(arms, key=lambda p: len(p[1][1])); ash = arm[1][0]; parts_t = m["loose_parts"](ash)
    fore = max((p for p in parts_t[:6] if 75 < min(ash["verts"][i][2] for t in p for i in t) < 90), key=len)   # the forearm: the big loose part that reaches down to z ~80
    loc_f = [pl["to_bone"](tb, ash["verts"][i]) for t in fore for i in t]
    sh, = list(m["Nif"](E + "robot/parts/arm%ssentryarmor.nif" % side).shapes()); parts = m["loose_parts"](sh); mine = [parts[i - 1] for i in (2, 4, 5)]
    raw = [pl["to_bone"](sb, sh["verts"][i]) for p in mine for t in p for i in t]
    cy, cz = sum(rng(raw, 1)) / 2, sum(rng(raw, 2)) / 2
    c_, s_ = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    spun = lambda q: (q[0], cy + (q[1] - cy) * c_ - (q[2] - cz) * s_, cz + (q[1] - cy) * s_ + (q[2] - cz) * c_)
    loc_s = [spun(q) for q in raw]
    shift = (rng(loc_f, 0)[1] - rng(loc_s, 0)[1], sum(rng(loc_f, 1)) / 2 - sum(rng(loc_s, 1)) / 2, sum(rng(loc_f, 2)) / 2 - sum(rng(loc_s, 2)) / 2)
    place = lambda q: tuple(c + s for c, s in zip(spun(q), shift))
    new = dict(sh, verts=[pl["to_model"](tb, place(pl["to_bone"](sb, v))) for v in sh["verts"]])
    fitted = [(3, (new, p)) for p in mine]; out += fitted
    b = m["bounds"](fitted)
    print("%s: shift in bone frame %s | sleeve X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f | forearm part %d tris" % (side, [round(x, 1) for x in shift], *(v for k in range(3) for v in b[k]), len(fore)))
    # clipping, in the T-60 forearm bone frame: radius about the forearm axis, binned along x and by angle
    S = [place(q) for q in raw]; fy, fz = sum(rng(loc_f, 1)) / 2, sum(rng(loc_f, 2)) / 2
    x0, x1 = rng(S, 0); NB, NA = 5, 24
    def binned(pts):
        d = {}
        for q in pts:
            if not (x0 <= q[0] <= x1): continue
            r = math.hypot(q[1] - fy, q[2] - fz); k = (min(NB - 1, int((q[0] - x0) / (x1 - x0) * NB)), int((math.degrees(math.atan2(q[2] - fz, q[1] - fy)) % 360) / (360 / NA)))
            lo, hi = d.get(k, (1e9, 0)); d[k] = (min(lo, r), max(hi, r))
        return d
    ds, df = binned(S), binned(loc_f)
    both = [k for k in ds if k in df]; poke = [(df[k][1] - ds[k][1]) for k in both if df[k][1] > ds[k][1] + 0.1]
    air = [ds[k][0] - df[k][1] for k in both if ds[k][0] > df[k][1] + 0.5]
    print("   sleeve cells %d, with forearm inside the same cell %d: forearm sticks out through the sleeve in %d (worst %.1f); sleeve floats >0.5 off the forearm in %d (mean %.1f)" % (len(ds), len(both), len(poke), max(poke or [0]), len(air), sum(air) / max(1, len(air))))
    # against the rest of the T-60 (upper arm, body, other loose parts of this arm): sleeve points within 1.5 of their vertices
    others = [ash["verts"][i] for p in parts_t if p is not fore for t in p for i in t] + [v for _, (s, tr) in body if s is not ash for t in tr for v in (s["verts"][i] for i in t)]
    SW = [pl["to_model"](tb, q) for q in S]; near = sum(1 for q in SW[::3] if any(sum((q[k] - o[k]) ** 2 for k in range(3)) < 2.25 for o in others[::5]))
    print("   sleeve points (1 in 3) within 1.5 of other T-60 parts (sampled): %d of %d" % (near, len(SW[::3])))
m["render"](body + out, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
