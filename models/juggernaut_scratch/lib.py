"""Shared bits for the T-51 juggernaut mockups (sentry cowl, belly, neck bar, helmet)."""
import os, runpy, math
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
M = runpy.run_path(REPO + "models/mockup_sentry.py")
def remember(cls):
    """Make every shape this reader gives say which file and shape it is ("of"), for the model writer."""
    if getattr(cls, "remembers", False): return
    plain = cls.shapes
    def shapes(self):
        for s in plain(self): yield dict(s, of=(self, s["name"]))
    cls.shapes, cls.remembers = shapes, True
remember(M["Nif"]); remember(M["place"]["Nif"])
moved, render, COLOURS, Nif, loose_parts, place, PA, bounds, S = (M[k] for k in ("moved","render","COLOURS","Nif","loose_parts","place","PA","bounds","SENTRY"))
HELM = os.path.expanduser("~/Games/pax-build/extracted/meshes/dlc01/armor/roboarmor/roboarmorsentryhelmet.nif")
OUT = REPO + "work/renders/juggernaut/"
def t51(pieces=("body","larm","rarm","lleg","rleg"), frame=True):
    bones = place["skeleton"](PA + "skeleton.nif"); out = []
    for n in pieces: out += [(1,(q,q["tris"])) for q in place["posed"](PA+"mods/pa_t51_%s.nif"%n, bones)]
    if frame: out += [(2,(q,q["tris"])) for q in place["posed"](PA+"frame.nif", bones)]
    return out
def hoodprep(shapes):
    for s in shapes:
        if s["name"].startswith("HeadSentryType1:0"):
            big = max(loose_parts(s), key=len); used = sorted({i for t in big for i in t}); m = {o:n for n,o in enumerate(used)}
            return [dict(s, ids=used, verts=[s["verts"][i] for i in used], tris=[tuple(m[i] for i in t) for t in big])]
    raise SystemExit("no hood")
def hood(scale, sx, at, pitch=0, colour=3): return moved(S+"headsentrytype1.nif", scale, 0, pitch, 0, at, sx=sx, prep=hoodprep, colour=colour)
def belly(scale, sx, at, pitch=0, colour=4): return moved(S+"sentryfrontarmor.nif", scale, 0, pitch, 0, at, sx=sx, colour=colour)
def helmet(at=(0,-1.5,140.65), scale=1.0): return moved(HELM, scale, 0,0,0, at, colour=6)
def bar(scale, sx, at, pitch=50, colour=5):
    """The neck plate closed into a full bar: mirrored across the chord of its open edge (as neck_cyl.py)."""
    (c,(sh,tr)), = moved(S+"sentrytoparmor.nif", scale, 0, pitch, 0, at, sx=sx, colour=colour)
    V = sh["verts"]; best=(0,None)
    for i in range(0,len(V),2):
        for j in range(i+1,len(V)):
            d=(V[i][1]-V[j][1])**2+(V[i][2]-V[j][2])**2
            if d>best[0]: best=(d,(i,j))
    A,B = V[best[1][0]],V[best[1][1]]; n=(-(B[2]-A[2]),B[1]-A[1]); L=math.hypot(*n); n=(n[0]/L,n[1]/L)
    mir=[]
    for v in V:
        d=(v[1]-A[1])*n[0]+(v[2]-A[2])*n[1]; mir.append((v[0],v[1]-2*d*n[0],v[2]-2*d*n[1]))
    return [(colour,(sh,tr)),(colour,(dict(sh,verts=mir),[(t[0],t[2],t[1]) for t in tr]))]
_G={}
def _grid(sh,tr,cell=3.0):
    k=(id(sh),id(tr))
    if k not in _G:
        V=sh["verts"]; g={}
        for t in tr:
            T=tuple(V[i] for i in t); xs=[p[0] for p in T]; zs=[p[2] for p in T]
            for a in range(int(min(xs)//cell),int(max(xs)//cell)+1):
                for b in range(int(min(zs)//cell),int(max(zs)//cell)+1): g.setdefault((a,b),[]).append(T)
        _G[k]=(g,sh,tr)                      # sh and tr are kept so their ids stay theirs
    return _G[k][0]
def front(parts, x, z, cell=3.0):
    """Most forward y of the surface at (x,z), or None. Triangles are looked up in a grid; shapes must not be edited after the first call."""
    best=None; key=(int(x//cell),int(z//cell))
    for _,(sh,tr) in parts:
        for a,b,c in _grid(sh,tr).get(key,()):
            d=(b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2])
            if abs(d)<1e-9: continue
            p=((b[2]-c[2])*(x-c[0])+(c[0]-b[0])*(z-c[2]))/d; q=((c[2]-a[2])*(x-c[0])+(a[0]-c[0])*(z-c[2]))/d
            if min(p,q,1-p-q)<0: continue
            y=p*a[1]+q*b[1]+(1-p-q)*c[1]; best=y if best is None else max(best,y)
    return best
