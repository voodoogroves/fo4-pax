import runpy
L=runpy.run_path("lib.py"); F=runpy.run_path("fast.py")
f=lambda b:"  ".join("%s %.0f..%.0f"%("XYZ"[a],*b[a]) for a in range(3))
S=list(L["Nif"]("src/meshes/setdressing/tank/tank.nif").shapes()); out=[]; n=0
pal=[(0,c) for c in ((110,120,128),(232,140,40),(60,160,90),(50,110,220),(235,205,70),(190,45,45),(160,70,190),(90,200,200))]
for s in S:
    P=sorted(L["loose_parts"](s),key=len,reverse=True); print(s["name"],len(s["tris"]),"parts",len(P),f(L["bounds"]([(1,(s,s["tris"]))])))
    for i,q in enumerate(P):
        n+=1; out.append((n%8+1,(s,q)))
        if len(q)>150: print("   part",i,len(q),"colour",n%8,f(L["bounds"]([(1,(s,q))])))
F["render"](out,560,L["OUT"]+"src_tank.png",pal)
