"""Belly slimmed on the sides. python3 -I slim.py NAME SX KNEE LIMIT   (points past KNEE from centre are eased in so none passes LIMIT; KNEE 0 = plain squeeze)"""
import runpy, sys
L=runpy.run_path("lib.py"); name=sys.argv[1]; sx,knee,lim=map(float,sys.argv[2:5])
L["COLOURS"][:]=[("suit",(110,120,128)),("frame",(60,60,64)),("hood",(232,140,40)),("belly",(60,160,90)),("bar",(50,110,220)),("helmet",(235,205,70))]
b=L["belly"](1.25,sx,(0,4.5,112))
if knee:
    m=max(abs(v[0]) for _,(sh,_) in b for v in sh["verts"])
    def ease(x):
        a=abs(x)
        if a<=knee: return x
        t=(a-knee)/(m-knee); r=(lim-knee)/(m-knee)
        return (1 if x>0 else -1)*(knee+(m-knee)*(t+(r-1)*t*t if r>=.5 else r*t))
    for _,(sh,_) in b: sh["verts"]=[(ease(v[0]),v[1],v[2]) for v in sh["verts"]]
tris=[[sh["verts"][i] for i in t] for _,(sh,tr) in b for t in tr]
box=[(min(p[0] for p in T),max(p[0] for p in T),min(p[2] for p in T),max(p[2] for p in T),sum(p[1] for p in T)/3) for T in tris]
def inside(P):
    n=0
    for x,y,z in P:
        f=L["front"](b,x,z)
        if f is None or y>=f: continue
        n+= y>min((c[4] for c in box if c[0]<=x<=c[1] and c[2]<=z<=c[3]),default=f)-.5
    return n
for a in ("larm","rarm"):
    P=[sh["verts"][i] for _,(sh,tr) in L["t51"]((a,),False) for i in {i for t in tr for i in t}]
    print(name,a,"points in belly",inside(P),"of",len(P))
poke=0
for _,(sh,tr) in L["t51"](("body",),False):
    for i in {i for t in tr for i in t}:
        x,y,z=sh["verts"][i]; f=L["front"](b,x,z) if y>2 else None
        poke+= f is not None and y>f+.05
print(name,"half width %.1f"%L["bounds"](b)[0][1],"chest points poking through belly",poke)
kit=L["hood"](1.4,.9,(0,4.5,129.5),-18)+L["bar"](1.4,.85,(0,-17,143),50)+L["helmet"]()+b
L["render"](L["t51"]()+kit,620,L["OUT"]+name+".png")
