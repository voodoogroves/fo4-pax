"""The hood chest shell with the cowl cut off: triangles above z-cut drawn green (removed), the rest orange. python3 -I work/hood_cut.py [name] [zcut]"""
import runpy, sys
sv = runpy.run_path("/home/deck/Repos/fo4-pax/work/slice_view.py"); m = sv["m"]
name = sys.argv[1] if len(sys.argv) > 1 else "hood_cut"; zc = float(sys.argv[2]) if len(sys.argv) > 2 else 137.0
out = sv["build"](top=False, helm=False); res = []; keep = cut = 0
for c, (sh, tr) in out:
    if c in (3, 4):
        V = sh["verts"]; a = [t for t in tr if sum(V[i][2] for i in t) / 3 < zc]; b = [t for t in tr if sum(V[i][2] for i in t) / 3 >= zc]
        keep += len(a); cut += len(b); res += [(3, (sh, a)), (4, (sh, b))]
    else: res.append((c, (sh, tr)))
print("z cut %.0f: kept %d triangles, cut %d" % (zc, keep, cut))
m["render"](res, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
