import runpy
L=runpy.run_path("lib.py"); F=runpy.run_path("fast.py"); s=next(iter(L["Nif"]("src/meshes/setdressing/tank/tank.nif").shapes())); P=sorted(L["loose_parts"](s),key=len,reverse=True)
pal=[(0,c) for c in ((110,120,128),(232,140,40),(60,160,90),(50,110,220),(235,205,70),(190,45,45),(160,70,190),(90,200,200))]; out=[]
for i,q in enumerate(P):
    b=L["bounds"]([(1,(s,q))])
    if b[0][0]>-262 and b[0][1]<-70 and b[1][1]>105 and b[1][0]>60 and b[2][0]>85:
        out.append((len(out)%8+1,(s,q))); print(i,len(q),"colour",(len(out)-1)%8,"  ".join("%s %.0f..%.0f"%("XYZ"[a],*b[a]) for a in range(3)))
F["render"](out,420,L["OUT"]+"src_rack.png",pal)
