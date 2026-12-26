"""T-51 juggernaut, whole suit. python3 -I full.py NAME [size=600] [leg=1.0] [arm=0.9] [bar=1] [lf=5.0 launcher forward] [ls=1.5 spread] [rise=21] [bary=-17] [barz=143] [bars=1.4]"""
import runpy, sys, os
J=os.path.dirname(os.path.abspath(__file__))+"/"; L=runpy.run_path(J+"lib.py"); H=L["REPO"]; SRC=H+"work/juggernaut/src/"; F=runpy.run_path(J+"fast.py")
name=sys.argv[1]; o=dict(size=600,leg=1.0,arm=.9,bar=1,lf=5.0,ls=1.5,rise=21,bary=-17,barz=143,bars=1.4,fix=0,out=2.0,rear=.72,ry=-17,rz=42,ua=1.15,ux=27,uy=-8,uz=111,tank=0,drum=0,rack=0,rk=.2,rx=25,rry=-7,sink=1.5,ankle=0,arms=0,ram=.62,rout=3,rslide=15,sh=.34,shw=.62,pod=.19,vent=0,vk=.62,vx=15.5,vy=-27,vz=106,flip=0,psink=3,pthick=2.2,pslide=16,armview=0,ramp=0,dry=0,helm=1.0,inner=0,twin=0,trim=0,barw=.85,snug=0,short=0,low=0,lk=1.0,lx=14.5,ly=-23,lz=105.5,lin=0,lup=0); o.update({k:float(v) for k,v in (a.split("=") for a in sys.argv[2:])})
SUIT,FR,HOOD,BELLY,BAR,HELM,LIMB,HOUSE,TUBE=range(1,10)
cols=[(0,c) for c in ((110,120,128),(60,60,64),(232,140,40),(60,160,90),(50,110,220),(235,205,70),(190,95,45),(190,45,45),(205,210,215),(225,150,60),(150,110,190),(95,120,70),(70,170,180),(200,190,165))]
def belly():
    b=L["belly"](1.25,.8,(0,4.5,112)); knee,lim=11,18.5; m=max(abs(v[0]) for _,(s,_) in b for v in s["verts"]); r=(lim-knee)/(m-knee)
    def e(x):
        a=abs(x)
        if a<=knee: return x
        t=(a-knee)/(m-knee); return (1 if x>0 else -1)*(knee+(m-knee)*(t+(r-1)*t*t))
    for _,(s,_) in b: s["verts"]=[(e(v[0]),v[1],v[2]) for v in s["verts"]]
    return b
def limbs():
    W=runpy.run_path(H+"models/writesentry.py"); g=W["sleeve_map"].__globals__; pl=g["place"]; [L["remember"](c) for c in (g["Nif"],pl["Nif"],g["mock"]["Nif"])]; meshes=os.path.expanduser("~/Games/pax-build/extracted/meshes/")
    g["SLEEVE_SHRINK"]=o["arm"]; g["ARMS"]={k:(v[0].replace("t60","t51"),)+v[1:] for k,v in g["ARMS"].items()}
    old=pl["posed"]; pl["posed"]=lambda p,b:[max((q for q in old(p,b)),key=lambda q:-min(v[2] for v in q["verts"]))]   # the shape that reaches the hand: the forearm
    bones=pl["skeleton"](L["PA"]+"skeleton.nif"); sk=pl["skeleton"](meshes+"actors/robot/characterassets/skeletonsentrybodypart.nif"); out=[]
    for p in ("larm","rarm"):
        fn,_,sh,mine=g["sleeve_map"](meshes,bones,sk,p); tb=bones[g["ARMS"][p][1]+"Arm_ForeArm1"]
        n=dict(sh,verts=[pl["to_model"](tb,fn(v)) for v in sh["verts"]]); out+=[(LIMB,(n,t)) for t in mine]
    pl["posed"]=old
    for p in ("lleg","rleg"):
        fn,nif=W["leg_map"](p); at=g["LEGS"][p][5]; k=o["leg"]
        for sh in nif.shapes(): out.append((LIMB,(dict(sh,verts=[tuple(at[a]+k*(q[a]-at[a]) for a in range(3)) for q in map(fn,sh["verts"])]),sh["tris"])))
    return out
C=runpy.run_path(H+"models/mockup_cherrybomb.py"); [L["remember"](c) for c in (C["Nif"],C["place"]["Nif"])]; la=C["shoulder_launchers"](rise=o["rise"],forward=o["lf"],spread=o["ls"]); la=[(HOUSE if i%4==0 else TUBE,p[1]) for i,p in enumerate(la) if i%4<2]
kit=L["hood"](1.4,.9,(0,4.5,129.5),-18)+belly()+L["helmet"](scale=o["helm"])+limbs()+la
if o["bar"]: kit+=L["bar"](o["bars"],o["barw"],(0,o["bary"],o["barz"]),50)
suit=L["t51"]()
exec(open(J+"extras.py").read())
for n,c in (("limbs",LIMB),("housing",HOUSE),("tube",TUBE),("bar",BAR)):
    p=[q for q in kit if q[0]==c]
    if p: print(n,"  ".join("%s %.1f..%.1f"%("XYZ"[a],*L["bounds"](p)[a]) for a in range(3)))
for q in kit:
    if q[0]==LIMB: print("  piece",len(q[1][1]),"  ".join("%s %.1f..%.1f"%("XYZ"[a],*L["bounds"]([q])[a]) for a in range(3)))
# T-51 shin points standing out in front of the leg shell
for leg in ("lleg","rleg"):
    sh=[q for q in kit if q[0]==LIMB and (L["bounds"]([q])[2][1]<80) and ((sum(L["bounds"]([q])[0])<0)==(leg=="lleg"))]; n=t=0; w=0
    for _,(s,tr) in L["t51"]((leg,),False):
        for i in {i for q in tr for i in q}:
            x,y,z=s["verts"][i]
            if y<0: continue
            f=L["front"](sh,x,z)
            if f is None: continue
            t+=1
            if y>f+.05: n+=1; w=max(w,y-f)
    print(leg,"front points under shell",t,"poking",n,"worst %.1f"%w)
if o["armview"]:
    lo=[] if o["armview"]==3 else [(c,(sh,[t for t in tr if max(sh["verts"][i][0] for i in t)<-11 and 60<min(sh["verts"][i][2] for i in t) and max(sh["verts"][i][2] for i in t)<150])) for c,(sh,tr) in suit+kit]
    if lo: F["render"]([p for p in lo if p[1][1]],330,L["OUT"]+name+"_arm.png",cols)
    if o["armview"]==3:
        F["render"].__globals__["VIEWS"][2]=("front left",(1,-1,-.45),(0,0,1)); F["render"].__globals__["VIEWS"][5]=("back left",(1,1,-.3),(0,0,1))
        F["render"]([(1,(q,q["tris"])) for q in [p[1][0] for p in L["t51"](("larm",),False)]]+sad+plates+[p for p in kit if p[0]==UPPER and side(p)<0],330,L["OUT"]+name+".png",cols); raise SystemExit
    if o["armview"]==2: raise SystemExit
if o.get("ankle"):
    low=[(c,(sh,[t for t in tr if max(sh["verts"][i][2] for i in t)<48])) for c,(sh,tr) in suit+kit]; F["render"]([p for p in low if p[1][1]],420,L["OUT"]+name+"_ankle.png",cols)
if not o["dry"]: F["render"](suit+kit,int(o["size"]),L["OUT"]+name+".png",cols)
