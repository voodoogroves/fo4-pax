"""Basic Sentry mockup: T-60 (front handles off, helmet on) + sentry legs + forearm sleeves + the hood chest cut at the top and tilted.
python3 -I work/sentry_basic.py search            # poke-through for a few tilts
python3 -I work/sentry_basic.py render NAME PITCH DY DZ [ZCUT]"""
import runpy, sys, collections, math
M = runpy.run_path("/home/deck/Repos/fo4-pax/models/mockup_sentry.py"); pl = M["place"]
E = "/home/deck/Games/pax-build/extracted/meshes/actors/"; SEN = M["SENTRY"]
HANDLES = (12, 13, 14, 15, 16, 17)                      # loose parts of PA_T60_Body:0: the two front wire loops and their end studs
def t60_body_no_handles(with_arms=True, helmet=True):
    out = []
    for c, (sh, tr) in M["t60"](("body",) + (("larm", "rarm") if with_arms else ()) + (("helmet",) if helmet else ()), frame=False):
        if sh.get("name") == "PA_T60_Body:0":
            parts = M["loose_parts"](sh); keep = [t for k, p in enumerate(parts) for t in p if k not in HANDLES]
            out.append((c, (sh, keep)))
        else: out.append((c, (sh, tr)))
    return out
def hood(scale=1.4, sx=0.75, at=(0, 9, 130), pitch=0.0):
    sh = M["moved"](SEN + "headsentrytype1.nif", scale, 0, pitch, 0, at, sx=sx)
    big = max(((c, p) for c, p in sh for _ in [0]), key=lambda cp: len(cp[1][1]))[1][0]
    parts = M["loose_parts"](big); return big, max(parts, key=len)
def cut_tris(zcut, at, scale=1.4, sx=0.75):
    big, tris = hood(scale, sx, at, 0.0); V = big["verts"]
    return [t for t in tris if sum(V[i][2] for i in t) / 3 < zcut]
def poke(tris, big, body_pts):
    cell = 2.0; grid = collections.defaultdict(list); V = big["verts"]
    T = [[V[i] for i in t] for t in tris]
    for tr in T:
        for gx in range(int(min(p[0] for p in tr) // cell), int(max(p[0] for p in tr) // cell) + 1):
            for gz in range(int(min(p[2] for p in tr) // cell), int(max(p[2] for p in tr) // cell) + 1): grid[(gx, gz)].append(tr)
    def front(x, z):
        best = None
        for tr in grid.get((int(x // cell), int(z // cell)), []):
            (ax, _, az), (bx, _, bz), (cx, _, cz) = tr; d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9: continue
            l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d; l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d
            if min(l1, l2, 1 - l1 - l2) < 0: continue
            y = l1 * tr[0][1] + l2 * tr[1][1] + (1 - l1 - l2) * tr[2][1]; best = y if best is None else max(best, y)
        return best
    cov = pk = 0; worst = 0.0
    for x, y, z in body_pts:
        f = front(x, z)
        if f is None: continue
        cov += 1
        if y > f + 0.05: pk += 1; worst = max(worst, y - f)
    return cov, pk, worst, front
def body_points():
    pts = []
    for c, (sh, tr) in t60_body_no_handles(with_arms=False, helmet=False):
        pts += [sh["verts"][i] for t in tr for i in t if sh["verts"][i][1] > 0 and 105 < sh["verts"][i][2] < 140]
    return list(dict.fromkeys(pts))
if __name__ == "__main__" and sys.argv[1] == "search":
    ZC = 137.0; bp = body_points(); print("T-60 body points in the plate's range:", len(bp), flush=True)
    for pitch in (12, 18, 24):
        for dy in (0, 2, 4):
            at = (0, 9 + dy, 130); tr = cut_tris(ZC, (0, 9, 130)); big, _ = hood(1.4, 0.75, at, pitch)
            cov, pk, w, _ = poke(tr, big, bp); print("pitch %2d dy %2d: covered %d poke %d worst %.1f" % (pitch, dy, cov, pk, w), flush=True)
def legs():
    out = []
    for side, left in (("left", True), ("right", False)):
        shin = max(M["t60"](("lleg" if left else "rleg",), frame=False), key=lambda p: len(p[1][1]))[1][0]
        calf = loose_calf = M["loose_parts"](shin)[0]
        mine = list(M["Nif"](SEN + "sentry%slegarmor.nif" % side).shapes())
        a = M["axis_of"]([v for sh in mine for v in sh["verts"]])
        c = M["axis_of"]([shin["verts"][i] for t in calf for i in t]) if left else (-0.15, 0.31, 0.94)
        spin, roll, at = (-45, -1.5, (-14.0, 5.95, 48.5)) if left else (45, 1.5, (14.0, 5.95, 48.5))
        out += M["moved"](SEN + "sentry%slegarmor.nif" % side, 1.0, 0, -1.6, roll, at, align=M["turning"](a, c, spin))
    return out
def render_all(name, pitch, dy, dz, zcut=137.0, theta=None):
    sys.argv = ["x", "fa_tmp", "30"]; fb = runpy.run_path("/home/deck/Repos/fo4-pax/work/forearm_both.py")        # its own render is a throwaway; we reuse the sleeves it fitted
    sleeves = fb["out"]
    M["COLOURS"][:] = [("suit",(110,120,128)),("frame",(60,60,64)),("sentry",(232,140,40))]
    if theta is None:
        tr = cut_tris(zcut, (0, 9, 130)); big, _ = hood(1.4, 0.75, (0, 9 + dy, 130 + dz), pitch)
    else:
        big, tr = plate_top_pivot(theta, dy, zcut=zcut)
    lg = [(3, (s, t)) for c, (s, t) in legs()]
    base = t60_body_no_handles(True, True) + M["t60"](("lleg", "rleg"), frame=False)
    M["render"](base + sleeves + lg + [(3, (big, tr))], 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
    print("rendered", name)
if __name__ == "__main__" and sys.argv[1] == "render":
    a = sys.argv[2:]; render_all(a[0], float(a[1]), float(a[2]), float(a[3]), float(a[4]) if len(a) > 4 else 137.0)
FRONT_TOP = 132.6                                      # top of the T-60 front armor (loose part 1 of PA_T60_Body:0)
def plate_top_pivot(theta, dy, ztop=FRONT_TOP, zcut=137.0, pitch0=0.0):
    """The cut hood with its top edge put at ztop and the whole plate rotated by theta about that edge (negative: the bottom edge swings in toward the body); dy moves it forward."""
    big, _ = hood(1.4, 0.75, (0, 9, 130), pitch0); tr = cut_tris(zcut, (0, 9, 130)); V = big["verts"]
    used = sorted({i for t in tr for i in t}); top = max(V[i][2] for i in used)
    ring = [V[i] for i in used if V[i][2] > top - 2.0]; py = sum(v[1] for v in ring) / len(ring)
    c, s = math.cos(math.radians(theta)), math.sin(math.radians(theta)); new = list(V)
    for i in used:
        x, y, z = V[i]; y0, z0 = y - py, z - top
        new[i] = (x, py + dy + y0 * c - z0 * s, ztop + y0 * s + z0 * c)
    return dict(big, verts=new), tr
if __name__ == "__main__" and sys.argv[1] == "search2":
    bp = body_points(); print("T-60 body points:", len(bp), flush=True)
    for th in (-18, -24, -30):
        for dy in (12, 14):
            big, tr = plate_top_pivot(th, dy); cov, pk, w, _ = poke(tr, big, bp)
            ys = [big["verts"][i][1] for t in tr for i in t]; zs = [big["verts"][i][2] for t in tr for i in t]
            print("theta %3d dy %d: covered %d poke %d worst %.1f | plate Y %.1f..%.1f Z %.1f..%.1f" % (th, dy, cov, pk, w, min(ys), max(ys), min(zs), max(zs)), flush=True)

if __name__ == "__main__" and sys.argv[1] == "render2":
    render_all(sys.argv[2], 0, float(sys.argv[4]), 0, 137.0, float(sys.argv[3]))

def plate_folded(theta, dy, rise, zfold=FRONT_TOP):
    """Plate raised by `rise`, then everything above zfold folded back flat onto the top of the armor."""
    big, tr = plate_top_pivot(theta, dy, FRONT_TOP + rise); V = list(big["verts"])
    for i in {i for t in tr for i in t}:
        x, y, z = V[i]
        if z > zfold: V[i] = (x, y - (z - zfold), zfold + 0.3)
    return dict(big, verts=V), tr
def render3(name, theta, dy, rise):
    sys.argv = ["x", "fa_tmp", "30"]; sleeves = runpy.run_path("/home/deck/Repos/fo4-pax/work/forearm_both.py")["out"]
    M["COLOURS"][:] = [("suit",(110,120,128)),("frame",(60,60,64)),("sentry",(232,140,40))]
    big, tr = plate_folded(theta, dy, rise); front = poke(tr, big, [])[3]
    base = []; removed = 0
    for c, (sh, tris) in t60_body_no_handles(True, True):
        if sh.get("name") == "PA_T60_Body:0":
            V = sh["verts"]; keep = []
            for t in tris:
                P = [V[i] for i in t]; cx = sum(p[0] for p in P)/3; cz = sum(p[2] for p in P)/3; cy = sum(p[1] for p in P)/3
                f = front(cx, cz)
                if f is not None and cy > f + 0.05 and cy > 0: removed += 1
                else: keep.append(t)
            tris = keep
        base.append((c, (sh, tris)))
    print("T-60 body triangles removed:", removed, flush=True)
    lg = [(3, (s, t)) for c, (s, t) in legs()]
    base += M["t60"](("lleg", "rleg"), frame=False)
    M["render"](base + sleeves + lg + [(3, (big, tr))] + EXTRA, 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
    print("rendered", name)
EXTRA = []
if __name__ == "__main__" and sys.argv[1] == "render3":
    render3(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]))

MAN = "/home/deck/Games/pax-build/extracted/meshes/setdressing/sidewalkclutter/roadmanholefree01.nif"
def manhole(diam=34.0, stand=14.0, slide=0.0, tilt=0.0, colour=2):
    """The manhole cover (parts 1, 4, 5 of roadmanholefree01: rim and lid; the frame is left off) as a shield on the outside of the left forearm.
    stand: how far the back face sits off the forearm axis; slide: toward the hand (+) from the forearm middle; tilt: degrees of lean of the disc about the forearm's perpendicular."""
    elbow, hand = (-23.8, -8.8, 106.5), (-35.2, -1.0, 83.4)
    a = [h - e for e, h in zip(elbow, hand)]; L = math.sqrt(sum(x * x for x in a)); a = [x / L for x in a]
    n = [-1.0, 0.0, 0.0]; d = sum(x * y for x, y in zip(n, a)); n = [x - d * y for x, y in zip(n, a)]; m = math.sqrt(sum(x * x for x in n)); n = [x / m for x in n]
    e2 = [a[1] * n[2] - a[2] * n[1], a[2] * n[0] - a[0] * n[2], a[0] * n[1] - a[1] * n[0]]
    ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    n2 = [ct * n[i] + st * a[i] for i in range(3)]; a2 = [ct * a[i] - st * n[i] for i in range(3)]
    mid = [(e + h) / 2 + slide * a[i] for i, (e, h) in enumerate(zip(elbow, hand))]
    nif = M["Nif"](MAN); out = []; sc = diam / 99.6
    for k, sh in enumerate(nif.shapes()):
        if k not in (0, 3, 4): continue
        V = [tuple(mid[i] + n2[i] * (stand + (v[2] + 8.4) * sc) + a2[i] * v[0] * sc + e2[i] * v[1] * sc for i in range(3)) for v in sh["verts"]]
        out.append((colour, (dict(sh, verts=V), sh["tris"])))
    return out
if __name__ == "__main__" and sys.argv[1] == "render4":
    EXTRA[:] = manhole(*[float(x) for x in sys.argv[3:7]]); render3(sys.argv[2], -30, 6, 12)
