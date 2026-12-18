"""How far the robot torso shell must scale / move to clear the T-60 chest. python3 -I work/chest_fit.py"""
import runpy, collections, sys
cc = runpy.run_path("/home/deck/Repos/fo4-pax/work/chest_carry.py")
m = cc["m"]; sh = cc["sh"]; sh_t = cc["sh_t"]
V0 = sh["verts"]; pts = [V0[i] for t in sh_t for i in t]
c = [(min(p[a] for p in pts) + max(p[a] for p in pts)) / 2 for a in range(3)]
body = [p for p in m["t60"](("body",), frame=False)]
bv = [v for _, (s, tr) in body for t in tr for v in (s["verts"][i] for i in t) if v[1] > 0]
def check(scale, sx, dy, dz):
    T = [[tuple((v[a] - c[a]) * (scale, sx * scale, scale)[a] * 1 + c[a] + (0, dy, dz)[a] if a != 0 else (v[0] - c[0]) * sx * scale + c[0] for a in range(3)) for v in (V0[i] for i in t)] for t in sh_t]
    cell = 2.0; grid = collections.defaultdict(list)
    for tr in T:
        for gx in range(int(min(p[0] for p in tr) // cell), int(max(p[0] for p in tr) // cell) + 1):
            for gz in range(int(min(p[2] for p in tr) // cell), int(max(p[2] for p in tr) // cell) + 1): grid[(gx, gz)].append(tr)
    covered = poke = 0; worst = 0.0
    for x, y, z in bv:
        best = None
        for tr in grid.get((int(x // cell), int(z // cell)), []):
            (ax, _, az), (bx, _, bz), (cx, _, cz) = tr; d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9: continue
            l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d; l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d
            if min(l1, l2, 1 - l1 - l2) < 0: continue
            yy = l1 * tr[0][1] + l2 * tr[1][1] + (1 - l1 - l2) * tr[2][1]; best = yy if best is None else max(best, yy)
        if best is None: continue
        covered += 1
        if y > best + 0.05: poke += 1; worst = max(worst, y - best)
    return covered, poke, worst
if __name__ == "__main__":
    print("body points in front (y>0):", len(bv), "| shell centre", [round(x, 1) for x in c])
    for sc, sx, dy, dz in [(1.0, 1.0, 0, 0), (1.3, 1.0, 6, 0), (1.3, 1.3, 8, 0), (1.5, 1.3, 10, 0), (1.5, 1.5, 12, 0)]:
        print("scale %.1f sx %.1f dy %d dz %d: covered %d, poke %d (worst %.1f)" % (sc, sx, dy, dz, *check(sc, sx, dy, dz)), flush=True)
