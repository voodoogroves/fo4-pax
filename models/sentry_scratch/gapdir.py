import runpy, math, sys
m = runpy.run_path("/home/deck/Repos/fo4-pax/models/mockup_sentry.py"); pl = m["place"]
E = "/home/deck/Games/pax-build/extracted/meshes/actors/"
sb = pl["skeleton"](E + "robot/characterassets/skeletonsentrybodypart.nif")["LForearm1"]
tb = pl["skeleton"](E + "powerarmor/characterassets/skeleton.nif")["LArm_ForeArm1"]
sh, = list(m["Nif"](E + "robot/parts/armleftsentryarmor.nif").shapes()); parts = m["loose_parts"](sh)
L = [pl["to_bone"](sb, sh["verts"][i]) for k in (2, 4, 5) for t in parts[k - 1] for i in t]
cy, cz = sum(q[1] for q in L) / len(L), sum(q[2] for q in L) / len(L)
ang = sorted(math.degrees(math.atan2(q[2] - cz, q[1] - cy)) % 360 for q in L if abs(q[1] - cy) + abs(q[2] - cz) > 4)
gaps = [((ang[(i + 1) % len(ang)] - ang[i]) % 360, ang[i]) for i in range(len(ang))]
g, a0 = max(gaps); mid = (a0 + g / 2) % 360
print("widest empty arc %.0f deg, centred at %.0f deg (angle in the bone's y-z plane, 0 = +y, 90 = +z)" % (g, mid))
o = pl["to_model"](tb, (0, 0, 0))
for spin in (0, 30):
    a = math.radians(mid + spin); p = pl["to_model"](tb, (0, math.cos(a), math.sin(a))); d = [p[i] - o[i] for i in range(3)]
    print("spin %2d: gap faces (x %.2f, y %.2f, z %.2f)   [+x = toward the body, +y = forward, +z = up]" % (spin, *d))
