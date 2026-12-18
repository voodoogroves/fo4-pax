"""Gap between the closed neck bar and the hood's rear edge (green). python3 -I work/gap_neck.py"""
import runpy, math, sys
nc = runpy.run_path("/home/deck/Repos/fo4-pax/work/neck_cyl.py")
cs = runpy.run_path("/home/deck/Repos/fo4-pax/work/clear_shell.py")
m = cs["m"]; S = cs["S"]
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def dot(a, b): return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
def add(a, b, s=1.0): return (a[0]+s*b[0], a[1]+s*b[1], a[2]+s*b[2])
def closest(p, a, b, c):                                  # closest point on triangle abc to p (Ericson)
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a)
    d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0 and d2 <= 0: return a
    bp = sub(p, b); d3, d4 = dot(ab, bp), dot(ac, bp)
    if d3 >= 0 and d4 <= d3: return b
    vc = d1*d4 - d3*d2
    if vc <= 0 and d1 >= 0 and d3 <= 0: return add(a, ab, d1/(d1-d3))
    cp = sub(p, c); d5, d6 = dot(ab, cp), dot(ac, cp)
    if d6 >= 0 and d5 <= d6: return c
    vb = d5*d2 - d1*d6
    if vb <= 0 and d2 >= 0 and d6 <= 0: return add(a, ac, d2/(d2-d6))
    va = d3*d6 - d5*d4
    if va <= 0 and (d4-d3) >= 0 and (d5-d6) >= 0: return add(b, sub(c, b), (d4-d3)/((d4-d3)+(d5-d6)))
    den = 1.0/(va+vb+vc); v, w = vb*den, vc*den
    return add(add(a, ab, v), ac, w)
def dist(p, tri): q = closest(p, *tri); d = sub(p, q); return math.sqrt(dot(d, d))
shell = cs["comp_big"](m["moved"](S + "headsentrytype1.nif", 1.4, 0, 0, 0, (0, 9, 130), sx=0.75))
(c, (ssh, str_)), = shell
green = [[ssh["verts"][i] for i in t] for t in str_ if sum(ssh["verts"][i][1] for i in t) / 3 < -2]
pl, A, B = nc["closed_plate"]()
P0 = [(sh, tr) for _, (sh, tr) in pl]
pill_tris = [[sh["verts"][i] for i in t] for sh, tr in P0 for t in tr]
pill_verts = [v for sh, tr in P0 for v in sh["verts"]]
gv = {tuple(v) for T in green for v in T}
def gap(dy, dz):
    sh = lambda v: (v[0], v[1] + dy, v[2] + dz)
    best = 1e9
    for v in pill_verts:
        w = sh(v)
        for T in green: best = min(best, dist(w, T))
    sT = [[sh(v) for v in T] for T in pill_tris]
    for v in gv:
        for T in sT: best = min(best, dist(v, T))
    return best
if __name__ == "__main__":
    print("green tris:", len(green), "pill tris:", len(pill_tris))
    print("gap at B (0,0): %.2f" % gap(0, 0))
    res = []
    for dy in (0, 2, 4, 6):
        for dz in (0, 2, 4, 6):
            res.append((gap(dy, dz), dy, dz)); print("dy %d dz %d gap %.2f" % (dy, dz, res[-1][0]), flush=True)
