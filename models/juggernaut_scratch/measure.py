import runpy
L=runpy.run_path("lib.py")
f=lambda b:"  ".join("%s %.1f..%.1f"%("XYZ"[a],*b[a]) for a in range(3))
body=L["t51"](("body",),False)
print("body",f(L["bounds"](body)))
for c,(sh,tr) in body:
    for i,p in enumerate(L["loose_parts"](sh)):
        if len(p)>25: print(" ",sh["name"],i,len(p),f(L["bounds"]([(1,(sh,p))])))
print("larm",f(L["bounds"](L["t51"](("larm",),False)))); print("t51 helmet",f(L["bounds"](L["t51"](("helmet",),False))))
h=L["hood"](1.4,.75,(0,9,130)); b=L["belly"](1.25,.75,(0,12,121)); n=L["bar"](1.4,.75,(0,-17,143)); H=L["helmet"]()
for k,p in (("hood",h),("belly",b),("bar",n),("helm",H)): print(k,f(L["bounds"](p)))
print("front y at x: z, body@0, body@8, hood@0, hood@8, belly@0, belly@8")
g=lambda p,x,z:(lambda v:"  -  " if v is None else "%5.1f"%v)(L["front"](p,x,z))
for z in range(84,152,4): print(z,g(body,.3,z),g(body,8,z),g(h,.3,z),g(h,8,z),g(b,.3,z),g(b,8,z))
