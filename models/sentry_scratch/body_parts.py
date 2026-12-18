import runpy
m = runpy.run_path("/home/deck/Repos/fo4-pax/models/mockup_sentry.py")
body = m["t60"](("body",), frame=False)
m["COLOURS"][:] = [("suit",(110,120,128)),("a",(232,140,40)),("b",(40,150,70)),("c",(220,40,40)),("d",(50,110,220))]
out = []
for c,(sh,tr) in body:
    parts = m["loose_parts"](sh); print(sh.get("name"), len(sh["verts"]), len(tr), "parts", len(parts))
    for i,p in enumerate(parts[:40]):
        pts=[sh["verts"][j] for t in p for j in t]
        if len(p) < 400: print(" ", i, len(p), "tris", " ".join("%s %.1f..%.1f"%("XYZ"[a],min(q[a] for q in pts),max(q[a] for q in pts)) for a in range(3)))
sh = body[1][1][0]; parts = m["loose_parts"](sh)
out = [(1,(sh,[t for k,p in enumerate(parts) if k not in (12,13,14,15,16,17) for t in p]))] + [(2,(sh,parts[k])) for k in (12,13)] + [(3,(sh,parts[k])) for k in (14,15,16,17)]
m["render"](out, 500, "/home/deck/Repos/fo4-pax/work/renders/sentry/body_handles.png")
