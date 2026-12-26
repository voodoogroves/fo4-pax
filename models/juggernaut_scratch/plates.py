"""Look at ram plate candidates one by one: python3 -I plates.py NAME PATH"""
import runpy,sys,os
os.chdir(os.path.dirname(os.path.abspath(sys.argv[0]))); L=runpy.run_path("lib.py"); F=runpy.run_path("fast.py")
pal=[(0,c) for c in ((150,155,160),(232,140,40),(60,160,90),(50,110,220),(235,205,70),(190,45,45),(160,70,190),(90,200,200))]
out=[]
for s in L["Nif"](sys.argv[2]).shapes():
    for q in sorted(L["loose_parts"](s),key=len,reverse=True): out.append((len(out)%8+1,(s,q)))
b=L["bounds"](out); print(sys.argv[1],"parts",len(out),"tris",sum(len(p[1][1]) for p in out),"size",[round(x[1]-x[0]) for x in b],"biggest",[len(p[1][1]) for p in out[:6]])
F["render"](out,260,L["OUT"]+"src_%s.png"%sys.argv[1],pal)
