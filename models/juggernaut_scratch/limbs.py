import runpy
L=runpy.run_path("/home/deck/Repos/fo4-pax/work/juggernaut/lib.py"); M=L["M"]
f=lambda b:"  ".join("%s %.1f..%.1f"%("XYZ"[a],*b[a]) for a in range(3))
for k,get in (("T51",lambda n:L["t51"]((n,),False)),("T60",lambda n:M["t60"]((n,),False))):
    for n in ("lleg","larm"):
        for c,(sh,tr) in get(n):
            for i,p in enumerate(L["loose_parts"](sh)):
                if len(p)>60: print(k,n,sh["name"],i,len(p),f(L["bounds"]([(1,(sh,p))])))
