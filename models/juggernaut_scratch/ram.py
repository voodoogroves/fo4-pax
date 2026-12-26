# run inside extras.py (left arm). Plate frame: x toward the elbow, y out from the arm, z across the arm. Uses put-frame u,out_,w at the forearm.
import math
RIV=14
def fb(sh,tr,c,k,ax):                                            # source shape -> plate frame; ax = source directions for (x,y,z)
    return dict(sh,verts=[tuple(k[i]*sum((v[a]-c[a])*ax[i][a] for a in range(3)) for i in range(3)) for v in sh["verts"]]),tr
def lift(ps,y0):                                                  # seat the plate: its lowest point at y0
    lo=min(sh["verts"][i][1] for sh,tr in ps for t in tr for i in t); return [(dict(sh,verts=[(v[0],v[1]-lo+y0,v[2]) for v in sh["verts"]]),tr) for sh,tr in ps]
def stud(x,y,z,r,h,n=6,dome=False):
    V=[]; rows=((1,-.4),(1,h*.55),(.6,h)) if dome else ((1,-.4),(1,h))
    for q,yy in rows: V+=[(x+r*q*math.cos(2*math.pi*i/n),y+yy,z+r*q*math.sin(2*math.pi*i/n)) for i in range(n)]
    T=[t for j in range(len(rows)-1) for i in range(n) for a,b in ((j*n+i,j*n+(i+1)%n),) for t in ((a,b,b+n),(a,b+n,a+n))]; o=(len(rows)-1)*n
    return {"verts":V},T+[(o,o+i,o+i+1) for i in range(1,n-1)]
def strip(face,a,b,wd,h,n=10):                                    # a raised bar that follows the plate from a to b (x,z)
    d=math.hypot(b[0]-a[0],b[1]-a[1]); nx,nz=-(b[1]-a[1])/d*wd/2,(b[0]-a[0])/d*wd/2; V=[]; T=[]
    for i in range(n+1):
        x=a[0]+(b[0]-a[0])*i/n; z=a[1]+(b[1]-a[1])*i/n; y=face(x,z); y=y if y is not None else (V[-1][1]-h if V else 0)
        V+=[(x-nx,y-.4,z-nz),(x+nx,y-.4,z+nz),(x+nx,y+h,z+nz),(x-nx,y+h,z-nz)]
        if i: p=4*(i-1); T+=[t for j in range(4) for t in ((p+j,p+(j+1)%4,p+4+(j+1)%4),(p+j,p+4+(j+1)%4,p+4+j))]
    e=4*n; return {"verts":V},T+[(0,1,2),(0,2,3),(e,e+1,e+2),(e,e+2,e+3)]
def ram(kind,y0):
    if kind==1:                                                    # the tank's blast shield as a slab, bolted frame and two ribs
        c=mid(ts,tp[72]); base=[fb(ts,tp[72],c,(o["sh"],o["sh"]*.6,o["shw"]),((1,0,0),(0,-1,0),(0,0,1)))]
        base=lift([(dict(sh,verts=[(v[0],v[1]+d,v[2]) for v in sh["verts"]]),tr) for sh,tr in base for d in (0,.6,1.2,1.8,2.4)],y0)
    elif kind==2:                                                  # Liberty Prime's hatch
        sh,=[s for s in L["Nif"](SRC+"meshes/actors/libertyprime/hatch/libertyprimehatch01.nif").shapes()][:1]; tr=sh["tris"]; pts=[(0,sh["verts"][i][1],sh["verts"][i][2]) for t in tr for i in t]
        a=L["M"]["axis_of"](pts); nn=(0,-a[2],a[1]); nn=nn if nn[1]>0 else tuple(-x for x in nn); c=mid(sh,tr); base=lift([fb(sh,tr,c,(.31,.31,.27),(a,nn,(1,0,0)))],y0)
    else:                                                          # the Brotherhood barricade plate, its bend toward the hand
        sh=next(iter(L["Nif"](SRC+"meshes/architecture/airport/barricade/bosbarricadeplatebend02.nif").shapes())); tr=L["loose_parts"](sh)[0]; c=mid(sh,tr); s=1 if c[0]<0 else -1
        base=lift([fb(sh,tr,c,(.35,.3,.31),((-s,0,0),(0,-1,0),(0,0,1)))],y0-3)
    fp=[(1,p) for p in base]; face=lambda x,z:L["front"](fp,x,z); ex=[]; B=L["bounds"](fp); cx,cz=[sum(B[i])/2 for i in (0,2)]
    def rimpts(n,inset):
        for i in range(n):
            ca,sa=math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n); d=0
            while face(cx+(d+.3)*ca,cz+(d+.3)*sa) is not None: d+=.3
            yield cx+(d-inset)*ca,cz+(d-inset)*sa
    def add(x,z,r,h,**k):
        y=face(x,z)
        if y is not None: ex.append(stud(x,y,z,r,h,**k))
    if kind==1:
        X0,X1,Z0,Z1=B[0][0]+1.6,B[0][1]-1.6,B[2][0]+1.6,B[2][1]-1.6; up=.9
        for a,b in (((X0,Z0),(X1,Z0)),((X0,Z1),(X1,Z1)),((X0,Z0),(X0,Z1)),((X1,Z0),(X1,Z1)),((X0,Z0),(X1,Z1)),((X0,Z1),(X1,Z0))): ex.append(strip(face,a,b,2.6,up))
        studs=[(X0+(X1-X0)*i/6,z) for i in range(7) for z in (Z0,Z1)]+[(x,Z0+(Z1-Z0)*i/4) for i in (1,2,3) for x in (X0,X1)]
        for x,z in studs: ex.append(stud(x,face(x,z)+up,z,.95,.9))
        ex.append(stud(0,face(0,0)+up,0,3.2,1.2,n=12)); ex.append(stud(0,face(0,0)+up+1.2,0,1.6,1.0))
    elif kind==2:
        for x,z in rimpts(18,1.3): add(x,z,.95,1.0)
        for i in range(10): add(cx-1+7.2*math.cos(i*math.pi/5),cz+7.2*math.sin(i*math.pi/5),.55,.6,n=8,dome=True)
    else:
        for x,z in rimpts(20,1.5): add(x,z,.95,.9)
        for i in range(-4,5):
            for j in range(-3,4):
                x,z=cx+i*3.6+(j%2)*1.8,cz+j*3.6
                if all(face(x+dx,z+dz) is not None for dx in (-2.9,2.9) for dz in (-2.9,2.9)): add(x,z,.55,.55,n=8,dome=True)
    org=along(-1,o["pslide"],0); wor=lambda v:tuple(org[a]+v[0]*u[a]+v[1]*out_[a]+v[2]*w[a] for a in range(3))
    plate=[(TANK,(dict(sh,verts=[wor(v) for v in sh["verts"]]),tr)) for sh,tr in base]          # like: the part whose texture a made-up part wears
    return plate+[(RIV,(dict(sh,verts=[wor(v) for v in sh["verts"]],like=plate[0]),tr)) for sh,tr in ex]
