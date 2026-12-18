"""Chest shell + neck plate on the T-60, with the T-60 body triangles that poke through the shell in red, and the shell's rear part in green."""
import runpy, collections, sys
cs = runpy.run_path("/home/deck/Repos/fo4-pax/work/clear_shell.py")
m = cs["m"]; S = cs["S"]
m["COLOURS"][:] = [("suit",(110,120,128)),("frame",(60,60,64)),("sentry",(232,140,40)),("rear",(40,150,70)),("poke",(220,40,40)),("neck",(50,110,220))]
HELM = "/home/deck/Games/pax-build/extracted/meshes/dlc01/armor/roboarmor/roboarmorsentryhelmet.nif"
def build(scale=1.4, sx=0.75, y=9, z=130, top=True, helm=True):
    k = scale / 1.4
    suit_all = m["t60"](("body", "larm", "rarm"), frame=False)
    body_n = 0
    shell = cs["comp_big"](m["moved"](S + "headsentrytype1.nif", scale, 0, 0, 0, (0, y, z), sx=sx))
    tris = [[sh["verts"][i] for i in t] for _, (sh, ts) in shell for t in ts]
    cell = 2.0; grid = collections.defaultdict(list)
    for T in tris:
        for gx in range(int(min(p[0] for p in T) // cell), int(max(p[0] for p in T) // cell) + 1):
            for gz in range(int(min(p[2] for p in T) // cell), int(max(p[2] for p in T) // cell) + 1):
                grid[(gx, gz)].append(T)
    def front(x, zz):
        best = None
        for T in grid.get((int(x // cell), int(zz // cell)), []):
            (ax, _, az), (bx, _, bz), (cx, _, cz) = T
            d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9: continue
            l1 = ((bz - cz) * (x - cx) + (cx - bx) * (zz - cz)) / d
            l2 = ((cz - az) * (x - cx) + (ax - cx) * (zz - cz)) / d
            if min(l1, l2, 1 - l1 - l2) < 0: continue
            v = l1 * T[0][1] + l2 * T[1][1] + (1 - l1 - l2) * T[2][1]
            best = v if best is None else max(best, v)
        return best
    out = []; poked = 0; total = 0
    for c, (sh, tr) in suit_all:
        if sh is None: continue
        V = sh["verts"]; keep = []; red = []
        for t in tr:
            pk = False
            for i in t:
                f = front(V[i][0], V[i][2])
                if f is not None and V[i][1] > f + 0.05 and V[i][1] > 0: pk = True
            (red if pk else keep).append(t)
        poked += len(red); total += len(tr)
        out.append((1, (sh, keep)))
        if red: out.append((5, (sh, red)))
    # shell: the part behind the T-60's front (y < -2) in green, the rest orange
    for c, (sh, tr) in shell:
        V = sh["verts"]; fr = []; rr = []
        for t in tr: (rr if sum(V[i][1] for i in t) / 3 < -2 else fr).append(t)
        out.append((3, (sh, fr))); 
        if rr: out.append((4, (sh, rr)))
    n_rear = sum(len(x[1][1]) for x in out if x[0] == 4)
    if top:
        at = (0, y + 1.4 * k * (-11.5 - 9.1), z + 1.4 * k * (126.8 - 110))
        out += [(6, p) for _, p in m["moved"](S + "sentrytoparmor.nif", scale, 0, 0, 0, at, sx=sx)]
        print("neck plate at", tuple(round(v, 1) for v in at))
    if helm:
        out += m["moved"](HELM, 1.0, 0, 0, 0, (0, -1.5, 140.65), colour=3)
    print("T-60 triangles poking through:", poked, "of", total, "| shell triangles behind y -2:", n_rear)
    return out
if __name__ == "__main__":
    out = build()
    m["render"](out, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/chest_slice_view.png")
