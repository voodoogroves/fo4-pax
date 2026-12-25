"""Look at source sentry parts on their own, coloured by loose part. python3 -I look.py arm|rear"""
import runpy,sys,os
L=runpy.run_path("lib.py"); F=runpy.run_path("fast.py")
P=os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/robot/parts/")
pal=[(0,c) for c in ((235,205,70),(110,120,128),(232,140,40),(150,155,160),(180,185,190),(60,160,90),(50,110,220),(190,45,45),(160,70,190))]
w=sys.argv[1]; out=[]
fn={"arm":"armleftsentryarmor.nif","rear":"sentryrearlegarmor.nif"}[w]
for s in L["Nif"](P+fn).shapes():
    for i,q in enumerate(L["loose_parts"](s),1): out.append((min(i,9),(s,q)))
F["render"](out,420,L["OUT"]+"src_%s.png"%w,pal)
