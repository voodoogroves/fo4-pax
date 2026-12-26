# run inside full.py: C3 (fix=1) and the tank bits (tank=1)
REAR,UPPER,TANK=10,11,12
def side(p): return -1 if sum(L["bounds"]([p])[0])<0 else 1
def clampin(p,lim=.8):
    s=side(p); c,(sh,tr)=p
    if not o["inner"]: return (c,(dict(sh,verts=[(s*max(lim,s*v[0]),v[1],v[2]) for v in sh["verts"]]),tr))
    # squeezed, not cut flat: the inner half is eased toward the leg's middle so the calf keeps `inner` from the centre line; at the knee the T-51 is closer in itself
    mid=10.0; lo=min(s*sh["verts"][i][0] for t in tr for i in t); keep=lambda z: o["inner"]+(0.8-o["inner"])*min(1,max(0,(z-38)/14))
    if lo>=o["inner"]: return p
    fix=lambda x,z: x if x>=mid else max(keep(z),mid-(mid-x)*(mid-keep(z))/(mid-lo))
    return (c,(dict(sh,verts=[(s*fix(s*v[0],v[2]),v[1],v[2]) for v in sh["verts"]]),tr))
def snugin(p,s):
    # the leg shell's and the calf piece's outer side come in toward the shin together, so no hollow shows from behind (owner, 2026-12-26); nothing at the knee
    if not o["snug"]: return p
    c,(sh,tr)=p; k=lambda z: 1-(1-o["snug"])*min(1,max(0,(60-z)/12))
    return (c,(dict(sh,verts=[(s*(16.5+(s*x-16.5)*k(z)) if s*x>16.5 else x,y,z) for x,y,z in sh["verts"]]),tr))
def sub(sh,tr):
    V=list(sh["verts"]); out=[]; mids=list(sh.get("mids",()))          # mids: the two points each new one lies between
    for a,b,c in tr:
        mids+=[(a,b),(b,c),(c,a)]; n=len(V); V+= [tuple((V[i][k]+V[j][k])/2 for k in range(3)) for i,j in ((a,b),(b,c),(c,a))]
        out+=[(a,n,n+2),(n,b,n+1),(n+2,n+1,c),(n,n+1,n+2)]
    return dict(sh,verts=V,mids=mids),out
if o["fix"]:
    k2=[]; shells={}
    for p in kit:
        if p[0]==LIMB and L["bounds"]([p])[2][1]<85:
            s=side(p); p=(LIMB,(dict(p[1][0],verts=[(v[0]+s*o["out"],v[1],v[2]) for v in p[1][0]["verts"]]),p[1][1])); p=clampin(snugin(p,s)); shells[s]=p
        if p[0]==BAR:
            tubes=[q for q in kit if q[0]==TUBE]; sh,tr=p[1]
            ax=[]
            for _,(t,tt) in tubes:
                vs=[t["verts"][i] for q in tt for i in q]; zs=sorted(v[2] for v in vs); zm=zs[len(zs)//2]
                m=lambda w:[sum(v[a] for v in w)/len(w) for a in range(3)]; ax.append((m([v for v in vs if v[2]<zm] or vs),m([v for v in vs if v[2]>=zm])))
            def hit(P):
                c=[sum(sh["verts"][i][a] for i in P)/3 for a in range(3)]
                for A,B_ in ax:
                    t=(c[2]-A[2])/((B_[2]-A[2]) or 1); x=A[0]+t*(B_[0]-A[0]); y=A[1]+t*(B_[1]-A[1])
                    if abs(c[0]-x)<5.6 and c[1]<y+5.6: return True
                return False
            def near(P):                                       # only what the tubes come close to is cut finer
                xs=[sh["verts"][i][0] for i in P]; ys=[sh["verts"][i][1] for i in P]
                return any(min(xs)-6<max(A[0],B_[0]) and max(xs)+6>min(A[0],B_[0]) and min(ys)-6<max(A[1],B_[1]) for A,B_ in ax)
            for _ in (1,2,3):
                far=[t for t in tr if not near(t)]; sh,cut=sub(sh,[t for t in tr if near(t)]); tr=far+cut
            p=(BAR,(sh,[t for t in tr if not hit(t)]))
        k2.append(p)
    kit[:]=k2
    # discs just inside the bar's ends close the eye-shaped holes
    bv=[v for p in kit if p[0]==BAR for v in p[1][0]["verts"]]; cy=(min(v[1] for v in bv)+max(v[1] for v in bv))/2; cz=(min(v[2] for v in bv)+max(v[2] for v in bv))/2
    import math
    for sx in (-1,1):
        V=[(sx*14.5,cy,cz)]+[(sx*14.5,cy+7*math.cos(a*math.pi/8),cz+7*math.sin(a*math.pi/8)) for a in range(16)]
        kit.append((BAR,({"verts":V,"like":next(p for p in kit if p[0]==BAR)},[(0,i,i%16+1) for i in range(1,17)])))
    for s in (-1,1):
        r=o["rear"]; m=L["moved"](L["S"]+"sentryrearlegarmor.nif",r,0,0,0,(s*16.5,o["ry"],o["rz"]),colour=REAR,mirror=s>0)
        if o["trim"]:                                      # the wire handle on the inside goes (the two touched, owner 2026-12-25); the box it sat on sinks into the plate
            out=[]
            for c,(sh,tr) in m:
                keep=[]
                for q in L["loose_parts"](dict(sh,tris=tr)):
                    x=[s*sh["verts"][i][0] for t in q for i in t]
                    if len(q)==28 and max(x)<8: continue
                    if len(q)==118:
                        ids={i for t in q for i in t}; sh=dict(sh,verts=[(v[0]+s*o["trim"],v[1],v[2]) if i in ids else v for i,v in enumerate(sh["verts"])])
                    keep+=q
                out.append((c,(sh,keep)))
            m=out
        for _,(sh,tr) in m: sh["plain"]=[(x,y-o["ry"],z-o["rz"]) for x,y,z in sh["verts"]]      # as the game has it, for the writer's gold
        if o["short"]:                                     # the U's two sides end higher (owner, 2026-12-26); the arch between them stays
            top=o["rz"]-8
            for _,(sh,tr) in m: sh["verts"]=[(x,y,top-(top-z)*o["short"] if z<top else z) for x,y,z in sh["verts"]]
        kit+=[clampin(snugin(p,s)) for p in m]
    for s,w in ((-1,"left"),(1,"right")):
        nif=L["Nif"](L["S"]+"arm%ssentryarmor.nif"%w); sh,=nif.shapes(); ps=L["loose_parts"](sh); c=L["bounds"]([(1,(sh,ps[0]+ps[2]))]); c=[sum(q)/2 for q in c]; at=(s*o["ux"],o["uy"],o["uz"]); k=o["ua"]
        kit.append((UPPER,(dict(sh,verts=[tuple(at[a]+k*(v[a]-c[a]) for a in range(3)) for v in sh["verts"]]),ps[0]+ps[2])))
    # clean ankles: the shin's points are tucked in behind the leg shell, nothing is cut
    from functools import lru_cache
    @lru_cache(None)
    def face(s,x,z):
        for up in (0,1.5,3,5,7,9,12):
            f=L["front"]([shells[s]],x,z+up)
            if f is not None: return f
    tuck=0; new=[]
    for c,(sh,tr) in suit:
        if c==SUIT and "LLeg" in sh["name"] or c==SUIT and "RLeg" in sh["name"]:
            for part in L["loose_parts"](sh):
                ids={i for t in part for i in t}; top=max(sh["verts"][i][2] for i in ids)
                if top<30: continue                                      # the foot stays as it is
                V=list(sh["verts"])
                for i in ids:
                    x,y,z=V[i]
                    if z<62 and y>0:
                        f=face(-1 if x<0 else 1,round(x,3),round(z,3))
                        if f is not None and y>f-.8: V[i]=(x,f-.8,z); tuck+=1
                sh=dict(sh,verts=V)
        new.append((c,(sh,tr)))
    suit[:]=new; print("shin points tucked",tuck)
    # the shared frame stands out at the ankle: swell the shell's lower front over it
    fr=[p for p in suit if p[0]==FR]
    for s in (-1,1):
        near=[(c,(sh,[t for t in tr if all(15<sh["verts"][i][2]<40 and sh["verts"][i][0]*s>0 and sh["verts"][i][1]>-2 for i in t)])) for c,(sh,tr) in fr]
        c,(sh,tr)=shells[s]; low=[t for t in tr if min(sh["verts"][i][2] for i in t)<34 and max(sh["verts"][i][1] for i in t)>2]; rest=[t for t in tr if t not in set(low)]
        n,lo=sh,low
        for _ in (1,2): n,lo=sub(n,lo)
        V=list(n["verts"]); moved_=0; big=0
        for i in {i for t in lo for i in t}:
            x,y,z=V[i]
            if y<2 or z>36 or z<17: continue
            fs=[f for dx in (-1.2,0,1.2) for dz in (-1.2,0,1.2) for f in [L["front"](near,x+dx,z+dz)] if f is not None]
            if fs and max(fs)-6.5<y<max(fs)+.8: big=max(big,max(fs)+.8-y); V[i]=(x,max(fs)+.8,z); moved_+=1
        q=(LIMB,(dict(n,verts=V),rest+lo)); kit[[k is shells[s] for k in kit].index(True)]=q; shells[s]=q; print("shell points swelled",moved_,"most %.1f"%big)
    fp=[]
    for c,(sh,tr) in suit:
        if c!=FR: continue
        for i in {i for t in tr for i in t}:
            x,y,z=sh["verts"][i]
            if 12<z<60 and y>0:
                f=L["front"]([shells[-1 if x<0 else 1]],x,z)
                if f is not None and y>f: fp.append(y-f)
    print("frame points through the shell",len(fp),"worst %.1f"%max(fp or [0]))
if o["tank"] or o["drum"] or o["rack"]:
    ts=next(iter(L["Nif"](SRC+"meshes/setdressing/tank/tank.nif").shapes())); tp=sorted(L["loose_parts"](ts),key=len,reverse=True)
    def bit(i,k,fn):
        b=L["bounds"]([(1,(ts,tp[i]))]); c=[sum(q)/2 for q in b]; return (TANK,(dict(ts,verts=[fn([k*(v[a]-c[a]) for a in range(3)]) for v in ts["verts"]]),tp[i]))
    if o["tank"]:
     leg=[v for p in L["t51"](("lleg",),False) for v in p[1][0]["verts"] if 72<v[2]<96 and -8<v[1]<6]
     xo=min(v[0] for v in leg); print("thigh outer x %.1f"%xo)
     for s in (-1,1): kit.append(bit(4,.2,lambda d,s=s:(s*(-xo+1.0+d[1]),-3+d[2],84+d[0])))      # side pod, upright on the outer thigh
    if o["tank"] or o["drum"]: kit.append(bit(26,.24,lambda d:(d[0],-22.5+d[1],94+d[2])))                                     # fuel drums across the lower back

if o["rack"]:
    import math
    def top(x,y):                                   # height of the T-51 shoulder at (x,y)
        best=None
        for _,(sh,tr) in PAUL:
            V=sh["verts"]
            for t in tr:
                a,b,c=(V[i] for i in t); d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
                if abs(d)<1e-9: continue
                p=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d; q=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d
                if min(p,q,1-p-q)<0: continue
                z=p*a[2]+q*b[2]+(1-p-q)*c[2]; best=z if best is None else max(best,z)
        return best
    PAUL=L["t51"](("larm",),False); rx,ry=o["rx"],o["rry"]
    zi,zm,zo=(top(-x,ry) for x in (rx-6,rx,rx+6)); tilt=math.atan2(zi-zo,12); print("shoulder heights inner/mid/outer %.1f %.1f %.1f slope %.0f"%(zi,zm,zo,math.degrees(tilt)))
    k=o["rk"]; whole=o["rack"]==1; ids=[69,70,71,73,75,76,77,78,79]+([21,72] if whole else [72])
    RACK,SHIELD=TANK,TANK
    for s in (-1,1):
        for i in ids:
            q=tp[i]; W=[]
            for v in ts["verts"]:
                a,b_,c=v[0]+168,v[1]-(126 if whole else 134),v[2]-(94 if whole else 119)          # along the row, out from the tank, up
                if whole: ox,oy,oz=k*b_,k*a,k*c                                                 # out, forward, up: as on the tank
                else:
                    if i==72: b_=-b_+8                                                         # shield moved to the breech side
                    ox,oy,oz=k*a,-k*b_,k*c                                                     # row across the shoulder, high end forward
                oz-=o["sink"]
                W.append((s*(rx+ox*math.cos(tilt)+oz*math.sin(tilt)),ry+oy,zm-ox*math.sin(tilt)+oz*math.cos(tilt)))
            kit.append((TANK,(dict(ts,verts=W),q)))
VENT=13
if o["arms"]:
    import math
    pl=L["place"]; BN=pl["skeleton"](L["PA"]+"skeleton.nif"); dot=lambda a,b:sum(x*y for x,y in zip(a,b))
    nrm=lambda a:tuple(x/math.sqrt(dot(a,a)) for x in a); crs=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def axes(s):
        n=("L" if s<0 else "R")+"Arm_ForeArm1"; e=pl["to_model"](BN[n],(0,0,0)); h=pl["to_model"](BN[n],(29,0,0)); u=nrm([a-b for a,b in zip(e,h)])
        q=(s,0,0); d=dot(q,u); out_=nrm([a-d*b for a,b in zip(q,u)]); return e,u,out_,crs(u,out_)
    def put(sh,tr,colour,c,at,ex,ey,ez,k):                     # part axes x,y,z laid along ex,ey,ez, scaled per axis
        return (colour,(dict(sh,verts=[tuple(at[a]+k[0]*(v[0]-c[0])*ex[a]+k[1]*(v[1]-c[1])*ey[a]+k[2]*(v[2]-c[2])*ez[a] for a in range(3)) for v in sh["verts"]]),tr))
    mid=lambda sh,tr:[sum(q)/2 for q in L["bounds"]([(1,(sh,tr))])]
    along=lambda s,t,d:tuple(axes(s)[0][a]-t*axes(s)[1][a]+d*axes(s)[2][a] for a in range(3))
    neg=lambda v:tuple(-x for x in v)
    reach=lambda s,ps:max(dot([p-q for p,q in zip(v,axes(s)[0])],axes(s)[2]) for _,(sh,tr) in ps for t in tr for v in (sh["verts"][i] for i in t))
    # left: the saddle in place of the cuff, closed side out, lobes toward the hand; the tank's blast shield on it
    kit[:]=[p for p in kit if not (p[0]==LIMB and L["bounds"]([p])[0][1]<-15 and L["bounds"]([p])[2][0]>70)]
    e,u,out_,w=axes(-1); k=o["ram"]; sad=[]
    for sh in L["Nif"](L["S"]+"sentryrearlegarmor.nif").shapes():
        P=L["loose_parts"](sh); big=max(P,key=len); sad.append(put(sh,big,LIMB,mid(sh,big),along(-1,o["rslide"],o["rout"]),w,neg(out_),u,(k,k,k*.85)))
    kit+=sad; r=reach(-1,sad)
    ts=next(iter(L["Nif"](SRC+"meshes/setdressing/tank/tank.nif").shapes())); tp=sorted(L["loose_parts"](ts),key=len,reverse=True)
    f=-1 if o["flip"] else 1; ps=[]
    for lift in [o["pthick"]*n/4 for n in range(5)]:           # layers: a slab, not a sheet
        ps.append(put(ts,tp[72],TANK,mid(ts,tp[72]),along(-1,o["pslide"],r-o["psink"]+lift),u,tuple(f*x for x in out_),w,(o["sh"],o["sh"]*.6,o["shw"])))
    if o["ramp"]: exec(open(J+"ram.py").read()); ps=ram(int(o["ramp"]),r-o["psink"])
    kit+=ps; plates=ps
    # right: Bulwark's cuff stays; three of the tank's side pods bolted on as reactive bricks
    cuff=[p for p in kit if p[0]==LIMB and L["bounds"]([p])[0][0]>15 and L["bounds"]([p])[2][0]>70]
    e,u,out_,w=axes(1); r=reach(1,cuff); k=o["pod"]
    for off,dn in ((-7.5,-1.6),(0,0),(7.5,-1.6)):
        at=tuple(q+off*w[a] for a,q in enumerate(along(1,17,r+dn+.6))); a_=math.radians(-off*3.2); oo=tuple(out_[a]*math.cos(a_)-w[a]*math.sin(a_) for a in range(3)); ww=tuple(w[a]*math.cos(a_)+out_[a]*math.sin(a_) for a in range(3))
        kit.append(put(ts,tp[4],TANK,mid(ts,tp[4]),at,u,oo,ww,(k*.85,k,k*.72)))
    arm=lambda s:[p for p in kit if p[0] in (LIMB,TANK) and s*sum(L["bounds"]([p])[0])>40 and L["bounds"]([p])[2][0]>60 and L["bounds"]([p])[2][1]<115]
    for s,n in ((-1,"left"),(1,"right")): print("arm",n,"  ".join("%s %.1f..%.1f"%("XYZ"[a],*L["bounds"](arm(s))[a]) for a in range(3)))
if o["twin"]:                                           # the left arm is the right one mirrored (owner, 2026-12-25)
    onarm=lambda p,s: p[0] in (LIMB,TANK,14) and s*sum(L["bounds"]([p])[0])>30 and 140<sum(L["bounds"]([p])[2])<230
    kit[:]=[p for p in kit if not onarm(p,-1)]
    kit+=[(c,(dict(sh,verts=[(-v[0],v[1],v[2]) for v in sh["verts"]]),[(t[0],t[2],t[1]) for t in tr])) for c,(sh,tr) in [p for p in kit if onarm(p,1)]]
if o["vent"]:
    for sh in L["Nif"](L["S"]+"torsosentrybot.nif").shapes():
        if not sh["name"].startswith("TorsoSentryBot"): continue
        P=sorted(L["loose_parts"](sh),key=len,reverse=True)
        for q in (P[4],P[5]):
            b=L["bounds"]([(1,(sh,q))]); c=[sum(x)/2 for x in b]; s=-1 if c[0]<0 else 1; k=o["vk"]
            p=(VENT,(dict(sh,verts=[(s*o["vx"]+k*(v[0]-c[0]),o["vy"]+k*(v[1]-c[1]),o["vz"]+k*(v[2]-c[2])) for v in sh["verts"]]),q)); kit.append(p); print("vent","  ".join("%s %.1f..%.1f"%("XYZ"[a],*L["bounds"]([p])[a]) for a in range(3)))

if o["low"]:                                            # what fills the drums' first place, under the launchers: 1 small copies of them, 2 the tank's round ports with a fusion core in each, 3 the tank's canisters, upright
    def bitat(sh,q,at,k,turn=lambda d:d):
        c=[sum(x)/2 for x in L["bounds"]([(1,(sh,q))])]
        kit.append((VENT,(dict(sh,verts=[tuple(at[a]+w for a,w in enumerate(turn([k*(v[a]-c[a]) for a in range(3)]))) for v in sh["verts"]]),q)))
    bot={sh["name"]:sh for sh in L["Nif"](L["S"]+"torsosentrybot.nif").shapes()}; tank_=next(iter(L["Nif"](SRC+"meshes/setdressing/tank/tank.nif").shapes())); TP=sorted(L["loose_parts"](tank_),key=len,reverse=True)
    for s in (-1,1):
        at=(s*o["lx"],o["ly"],o["lz"]); k=o["lk"]
        if o["low"]==1:
            sh=next(v for n,v in bot.items() if n.startswith("TorsoSentryBot")); P=sorted(L["loose_parts"](sh),key=len,reverse=True)[4:6]
            q=next(q for q in P if s*sum(L["bounds"]([(1,(sh,q))])[0])>0); bitat(sh,q,at,.42*k)
        elif o["low"]==2:
            # each port and its core turn as one: the outer end up by lup degrees, then in toward the spine by lin; below 0 is down and out (owner, 2026-12-26)
            import math
            u,w=math.radians(o["lup"]),math.radians(o["lin"])
            def aim(d,s=s):
                x,y,z=d[0],d[1]*math.cos(u)+d[2]*math.sin(u),d[2]*math.cos(u)-d[1]*math.sin(u)
                return (x*math.cos(w)+s*y*math.sin(w),y*math.cos(w)-s*x*math.sin(w),z)
            core=next(v for n,v in bot.items() if n.startswith("FusionCore01")); bitat(tank_,TP[50],at,.58*k,aim); bitat(core,core["tris"],at,.95*k,lambda d:aim((d[0],d[1]-4*k,d[2])))
        else: bitat(tank_,TP[18],at,.25*k,lambda d,s=s:(s*d[2],-d[1],d[0]))
