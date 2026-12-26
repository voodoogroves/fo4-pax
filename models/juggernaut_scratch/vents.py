"""Candidate vent parts, coloured and listed. python3 -I vents.py torso|tankrear"""
import runpy,sys,os
L=runpy.run_path("lib.py"); F=runpy.run_path("fast.py"); w=sys.argv[1]
pal=[(n,c) for n,c in (("grey",(110,120,128)),("orange",(232,140,40)),("green",(60,160,90)),("blue",(50,110,220)),("yellow",(235,205,70)),("red",(190,45,45)),("purple",(160,70,190)),("teal",(90,200,200)))]
f=lambda b:"  ".join("%s %.0f..%.0f"%("XYZ"[a],*b[a]) for a in range(3)); out=[]
p={"torso":L["S"]+"torsosentrybot.nif","tankrear":"src/meshes/setdressing/tank/tank.nif"}[w]
for s in L["Nif"](p).shapes():
    P=sorted(L["loose_parts"](s),key=len,reverse=True)
    for i,q in enumerate(P):
        b=L["bounds"]([(1,(s,q))])
        if w=="tankrear" and not (b[0][1]<-150 and b[2][0]>60 and i>1): continue
        out.append((len(out)%8+1,(s,q)))
        if len(q)>=30: print(s["name"][:14],i,len(q),pal[(len(out)-1)%8][0],f(b))
F["render"](out,460,L["OUT"]+"src_%s.png"%w,pal)
