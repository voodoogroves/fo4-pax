"""Stretch the hood's rear edge (green) down to the closed neck bar. python3 -I work/stretch.py [name]"""
import runpy, sys
gn = runpy.run_path("/home/deck/Repos/fo4-pax/work/gap_neck.py")
sv = runpy.run_path("/home/deck/Repos/fo4-pax/work/slice_view.py")
m = sv["m"]; closest = gn["closest"]; sub = gn["sub"]
name = sys.argv[1] if len(sys.argv) > 1 else "stretch"
out = sv["build"](top=False)
pl, A, B = gn["nc"]["closed_plate"]()
bar = gn["pill_tris"]
sh = next(e[1][0] for e in out if e[0] == 4)
V = sh["verts"]; new = list(V); moved = 0; maxd = 0
for i, v in enumerate(V):
    if v[1] < -2: w = 1.0
    elif v[1] < 6: w = (6 - v[1]) / 8 * 0.5
    else: continue
    q = min((closest(v, *T) for T in bar), key=lambda q: sum(c * c for c in sub(v, q)))
    new[i] = tuple(v[a] + w * (q[a] - v[a]) for a in range(3)); moved += 1
    maxd = max(maxd, sum((q[a] - v[a]) ** 2 for a in range(3)) ** .5 * w)
sh["verts"][:] = new
print("moved", moved, "shell verts, farthest move %.1f" % maxd)
m["COLOURS"].append(("clone", (160, 70, 190)))
m["render"](out + pl, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
