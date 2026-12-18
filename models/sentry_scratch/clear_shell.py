"""Chest-shell clearance: python3 -I work/clear_shell.py  (grid of y,z). T-60 torso points under the shell with no shell in front of them."""
import runpy, collections, sys
m = runpy.run_path("/home/deck/Repos/fo4-pax/models/mockup_sentry.py")
S = m["SENTRY"]
def comp_big(pieces):
    out = []
    for c, (sh, tr) in pieces:
        V = sh["verts"]; key = {}; idx = [key.setdefault(tuple(round(q, 2) for q in v), len(key)) for v in V]
        par = list(range(len(key)))
        def g(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for t in tr:
            for a, b in ((t[0], t[1]), (t[1], t[2])): par[g(idx[a])] = g(idx[b])
        cs = {}
        for t in tr: cs.setdefault(g(idx[t[0]]), []).append(t)
        out.append((c, (sh, max(cs.values(), key=len))))
    return out
body = m["t60"](("body",), frame=False)
pts = list({tuple(round(c, 1) for c in sh["verts"][i]) for _, (sh, tr) in body for t in tr for i in t})
pts = [p for p in pts if p[1] >= -2]
def check(y, z, scale=1.25, sx=0.75):
    # same transform as the belly: bbox centre of the file mapped to (0, y, z)
    shell = comp_big(m["moved"](S + "headsentrytype1.nif", scale, 0, 0, 0, (0, y, z), sx=sx))
    tris = [[sh["verts"][i] for i in t] for _, (sh, ts) in shell for t in ts]
    cell = 2.0; grid = collections.defaultdict(list)
    for T in tris:
        for gx in range(int(min(p[0] for p in T) // cell), int(max(p[0] for p in T) // cell) + 1):
            for gz in range(int(min(p[2] for p in T) // cell), int(max(p[2] for p in T) // cell) + 1):
                grid[(gx, gz)].append(T)
    def ys(x, zz):
        out = []
        for T in grid.get((int(x // cell), int(zz // cell)), []):
            (ax, _, az), (bx, _, bz), (cx, _, cz) = T
            d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9: continue
            l1 = ((bz - cz) * (x - cx) + (cx - bx) * (zz - cz)) / d
            l2 = ((cz - az) * (x - cx) + (ax - cx) * (zz - cz)) / d
            if min(l1, l2, 1 - l1 - l2) < 0: continue
            out.append(l1 * T[0][1] + l2 * T[1][1] + (1 - l1 - l2) * T[2][1])
        return out
    cov = poke = 0; worst = 0.0
    for x, yy, zz in pts:
        h = ys(x, zz)
        if not h: continue
        cov += 1
        if yy > max(h): poke += 1; worst = max(worst, yy - max(h))
    return cov, poke, worst
if __name__ == "__main__":
    for z in [float(a) for a in sys.argv[2].split(",")]:
        for y in [float(a) for a in sys.argv[1].split(",")]:
            c, p, w = check(y, z)
            print("y %5.1f z %5.1f: %3d covered, %3d poke (worst %.1f)" % (y, z, c, p, w))
