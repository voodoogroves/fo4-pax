"""T-60 helmet lamp (the bulb: loose part 11) carried onto the sentry helmet. python3 -I work/lamp.py [name] [dx dy dz]"""
import runpy, sys
sv = runpy.run_path("/home/deck/Repos/fo4-pax/work/slice_view.py")
m = sv["m"]
name = sys.argv[1] if len(sys.argv) > 1 else "lamp"
d = [float(a) for a in sys.argv[2:5]] if len(sys.argv) > 4 else None
h = m["t60"](("helmet",), frame=False)
sh = h[1][1][0]; parts = m["loose_parts"](sh)
def ctr(pts): return [(min(p[a] for p in pts) + max(p[a] for p in pts)) / 2 for a in range(3)]
t60c = ctr([sh["verts"][j] for t in parts[0] for j in t])           # T-60 helmet shell
sen = m["moved"](sv["HELM"], 1.0, 0, 0, 0, (0, -1.5, 140.65), colour=3)
senc = ctr([s["verts"][j] for _, (s, tr) in sen for t in tr for j in t])
if d is None: d = [senc[a] - t60c[a] for a in range(3)]; d[0] += 2.5      # +2.5 out so the bulb clears the hood wall (x 9.9 at its height)
print("T-60 helmet centre", [round(x, 1) for x in t60c], "sentry helmet centre", [round(x, 1) for x in senc], "shift", [round(x, 1) for x in d])
V = [(v[0] + d[0], v[1] + d[1], v[2] + d[2]) for v in sh["verts"]]
lamp = dict(sh); lamp["verts"] = V
m["COLOURS"].append(("lamp",(250,220,60)))
nc = runpy.run_path("/home/deck/Repos/fo4-pax/work/neck_cyl.py")
m["COLOURS"].append(("clone",(160,70,190)))
out = sv["build"](top=False) + nc["closed_plate"]()[0]
out += [(7, (lamp, parts[i])) for i in (11,)]
b = m["bounds"]([(7, (lamp, parts[i])) for i in (11,)])
print("lamp X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f" % tuple(v for a in range(3) for v in b[a]))
m["render"](out, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
