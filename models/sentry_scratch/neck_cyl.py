"""Neck plate closed into a full bar: the plate plus a copy mirrored across its open edge. python3 -I work/neck_cyl.py [name]"""
import runpy, math, sys
sv = runpy.run_path("/home/deck/Repos/fo4-pax/work/slice_view.py")
m = sv["m"]; S = sv["S"]
def closed_plate(scale=1.4, sx=0.75, pitch=50, at=(0, -17, 143)):
    p = m["moved"](S + "sentrytoparmor.nif", scale, 0, pitch, 0, at, sx=sx)
    (c, (sh, tr)), = p
    V = sh["verts"]
    # the open edge's chord: the two tips of the crescent = the farthest-apart pair of vertices in the y-z section
    best = (0, None)
    for i in range(0, len(V), 2):
        for j in range(i + 1, len(V)):
            d = (V[i][1] - V[j][1]) ** 2 + (V[i][2] - V[j][2]) ** 2
            if d > best[0]: best = (d, (i, j))
    A, B = V[best[1][0]], V[best[1][1]]
    ch = (0.0, B[1] - A[1], B[2] - A[2])
    n = (0.0, -ch[2], ch[1]); L = math.hypot(n[1], n[2]); n = (0.0, n[1] / L, n[2] / L)    # normal of the plane holding the chord and the x axis
    mir = []
    for v in V:
        d = (v[1] - A[1]) * n[1] + (v[2] - A[2]) * n[2]
        mir.append((v[0], v[1] - 2 * d * n[1], v[2] - 2 * d * n[2]))
    clone = dict(sh); clone["verts"] = mir
    clone_tr = [(t[0], t[2], t[1]) for t in tr]                                           # flip winding so the faces still point outward
    return [(6, (sh, tr)), (7, (clone, clone_tr))], A, B
if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "neckcyl"
    base = sv["build"](top=False)
    m["COLOURS"].append(("clone", (160, 70, 190)))
    pl, A, B = closed_plate()
    b = m["bounds"](pl)
    print("tips (placed):", [round(x, 1) for x in A], [round(x, 1) for x in B])
    print("plate+clone X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f" % tuple(v for a in range(3) for v in b[a]))
    m["render"](base + pl, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
