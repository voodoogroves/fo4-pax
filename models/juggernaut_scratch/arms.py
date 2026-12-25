"""How many T-51 arm points sit inside the belly plate's outline and behind its face (arms at rest)."""
import runpy
L=runpy.run_path("lib.py"); arm=L["t51"](("larm",),False)
P=[sh["verts"][i] for _,(sh,tr) in arm for i in {i for t in tr for i in t}]
for sx in (.7,.8,.9):
    b=L["belly"](1.25,sx,(0,4,112)); hit=0; worst=0
    for x,y,z in P:
        f=L["front"](b,x,z)
        if f is not None and y<f:
            V=[f]; # back edge of the plate at this x,z
            back=min((sum(sh["verts"][i][1] for i in t)/3 for _,(sh,tr) in b for t in tr if min(sh["verts"][i][0] for i in t)<=x<=max(sh["verts"][i][0] for i in t) and min(sh["verts"][i][2] for i in t)<=z<=max(sh["verts"][i][2] for i in t)),default=f)
            if y>back-.5: hit+=1; worst=max(worst,y-back)
    print("belly sx",sx,"half width %.1f"%(24.7*1.25*sx),"arm points in the plate",hit,"of",len(P),"deepest %.1f"%worst)
