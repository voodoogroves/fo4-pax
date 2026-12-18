"""Sentry forearm armor carried from the bot's LForearm1 bone to the T-60's LArm_ForeArm1 bone (axis, roll and anchor all from the bones).
python3 -I work/forearm_bone.py [name] [scale] [slide]   slide: + moves the sleeve toward the hand, after its lower end is put level with the T-60 forearm's lower end"""
import runpy, sys
m = runpy.run_path("/home/deck/Repos/fo4-pax/models/mockup_sentry.py"); pl = m["place"]
a = sys.argv[1:]; name = a[0] if a else "fa_bone"; scale = float(a[1]) if len(a) > 1 else 1.0; slide = float(a[2]) if len(a) > 2 else 0.0; spin = float(a[3]) if len(a) > 3 else 0.0   # spin: degrees about the forearm axis, + = counter-clockwise seen from the hand looking toward the elbow
E = "/home/deck/Games/pax-build/extracted/meshes/actors/"
sb = pl["skeleton"](E + "robot/characterassets/skeletonsentrybodypart.nif")["LForearm1"]
tb = pl["skeleton"](E + "powerarmor/characterassets/skeleton.nif")["LArm_ForeArm1"]
P = E + "robot/parts/armleftsentryarmor.nif"
m["COLOURS"][:] = [("suit",(110,120,128)),("frame",(60,60,64)),("armor",(232,140,40))]
body = m["t60"](("body", "larm", "rarm"), frame=False)
arm, = [p for p in m["t60"](("larm",), frame=False) if len(p[1][1]) > 1000]
ash = arm[1][0]; fore = m["loose_parts"](ash)[1]
loc_f = [pl["to_bone"](tb, ash["verts"][i]) for t in fore for i in t]              # T-60 forearm in its bone's frame
sh, = list(m["Nif"](P).shapes()); parts = m["loose_parts"](sh); mine = [parts[i - 1] for i in (2, 4, 5)]
import math
c_, s_ = math.cos(math.radians(spin)), math.sin(math.radians(spin))
def spun(q, cy=0.0, cz=0.0):                               # turn about the bone's x axis (through y=cy, z=cz): right-handed about +x, which points elbow -> hand
    y, z = q[1] - cy, q[2] - cz
    return (q[0], cy + y * c_ - z * s_, cz + y * s_ + z * c_)
_raw = [pl["to_bone"](sb, sh["verts"][i]) for p in mine for t in p for i in t]
_cy, _cz = (min(q[1] for q in _raw) + max(q[1] for q in _raw)) / 2, (min(q[2] for q in _raw) + max(q[2] for q in _raw)) / 2
loc_s = [spun(q, _cy, _cz) for q in _raw]     # sleeve in the bot bone's frame
rng = lambda pts, k: (min(p[k] for p in pts), max(p[k] for p in pts))
print("T-60 forearm in bone frame: x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f" % (*rng(loc_f, 0), *rng(loc_f, 1), *rng(loc_f, 2)))
print("sentry sleeve in bone frame: x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f" % (*rng(loc_s, 0), *rng(loc_s, 1), *rng(loc_s, 2)))
cs = [sum(rng(loc_s, k)) / 2 for k in (1, 2)]; cf = [sum(rng(loc_f, k)) / 2 for k in (1, 2)]
dx = rng(loc_f, 1 - 1)[1] - scale * rng(loc_s, 0)[1] + slide                         # lower (hand) ends level
shift = (dx, cf[0] - scale * cs[0], cf[1] - scale * cs[1])                         # and centred on the forearm sideways
print("shift in bone frame", [round(x, 1) for x in shift])
new = dict(sh, verts=[pl["to_model"](tb, tuple(scale * c + s for c, s in zip(spun(pl["to_bone"](sb, v), _cy, _cz), shift))) for v in sh["verts"]])
fitted = [(3, (new, p)) for p in mine]
b = m["bounds"](fitted); print("fitted X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f" % tuple(v for k in range(3) for v in b[k]))
m["render"](body + fitted, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
