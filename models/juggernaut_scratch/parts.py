import runpy,sys,os
L=runpy.run_path("lib.py"); P=os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/robot/parts/"); W=os.path.expanduser("~/Repos/fo4-pax/work/cars/meshes/actors/robot/parts/")
f=lambda b:"  ".join("%s %.1f..%.1f"%("XYZ"[a],*b[a]) for a in range(3))
for p in (P+"armleftsentryarmor.nif",W+"sentryrearlegarmor.nif",P+"sentryleftlegarmor.nif"):
    if not os.path.exists(p): print("missing",p); continue
    n=L["Nif"](p)
    for s in n.shapes():
        print(os.path.basename(p),s["name"],len(s["tris"]),"bones",s.get("bones"))
        for i,q in enumerate(L["loose_parts"](s),1):
            if len(q)>15: print("  part",i,len(q),f(L["bounds"]([(1,(s,q))])))
