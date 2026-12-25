"""T-51 juggernaut mockups. python3 -I jugg.py NAME SIZE hood=scale,sx,y,z,pitch bar=scale,sx,y,z,pitch [belly=scale,sx,y,z,pitch] [helm=y,z,scale]"""
import runpy, sys
L=runpy.run_path("lib.py"); name,size=sys.argv[1],int(sys.argv[2]); A={k:[float(x) for x in v.split(",")] for k,v in (a.split("=") for a in sys.argv[3:])}
L["COLOURS"][:]=[("suit",(110,120,128)),("frame",(60,60,64)),("hood",(232,140,40)),("belly",(60,160,90)),("bar",(50,110,220)),("helmet",(235,205,70))]
kit=[]
h=A["hood"]; kit+=L["hood"](h[0],h[1],(0,h[2],h[3]),h[4])
b=A["bar"]; kit+=L["bar"](b[0],b[1],(0,b[2],b[3]),b[4])
if "belly" in A: g=A["belly"]; kit+=L["belly"](g[0],g[1],(0,g[2],g[3]),g[4])
e=A.get("helm",[-1.5,140.65,1.0]); kit+=L["helmet"]((0,e[0],e[1]),e[2])
suit=L["t51"]()
# how far the T-51 body sticks out in front of the kit
body=L["t51"](("body",),False); shell=[p for p in kit if p[0] in (3,4)]; n=tot=0; worst=0
gaps=[]
for _,(sh,tr) in body:
    for i in {i for t in tr for i in t}:
        x,y,z=sh["verts"][i]
        if y<2: continue
        f=L["front"](shell,x,z)
        if f is None: continue
        tot+=1; gaps.append(f-y)
        if y>f+.05: n+=1; worst=max(worst,y-f)
gaps.sort()
print(name,"T-51 front points under shell",tot,"poking",n,"worst %.1f"%worst,"median gap %.1f"%(gaps[len(gaps)//2] if gaps else 0))
for k,c in (("hood",3),("belly",4),("bar",5),("helmet",6)):
    p=[q for q in kit if q[0]==c]
    if p: print("  ",k,"  ".join("%s %.1f..%.1f"%("XYZ"[a],*L["bounds"](p)[a]) for a in range(3)))
L["render"](suit+kit,size,L["OUT"]+name+".png")
