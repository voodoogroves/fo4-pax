"""Robot torso shell (roboarmortorsolight part 1) posed on the T-60 skeleton. python3 -I work/chest_carry.py [name] [scale]"""
import runpy, sys
m = runpy.run_path("/home/deck/Repos/fo4-pax/models/mockup_sentry.py"); pl = m["place"]
E = "/home/deck/Games/pax-build/extracted/meshes/"
bones = pl["skeleton"](E + "actors/powerarmor/characterassets/skeleton.nif")
for n in ("L_RibHelper", "R_RibHelper"): bones[n] = bones["Chest"]          # not in the T-60 skeleton; only fins/hoses use them
shells = pl["posed"](E + "dlc01/armor/roboarmor/roboarmortorsolight.nif", bones)
sh = max(shells, key=lambda s: len(s["tris"])); parts = m["loose_parts"](sh)       # TorsoLight:0, every loose part of it
sh_t = next(p for p in parts if len(p) == 1103)                                     # part 1: the chest shell
pts = [sh["verts"][i] for t in sh_t for i in t]
print("posed on the T-60 skeleton: " + "  ".join("%s %.1f..%.1f" % ("XYZ"[a], min(p[a] for p in pts), max(p[a] for p in pts)) for a in range(3)), "|", len(sh_t), "tris")
m["COLOURS"][:] = [("suit",(110,120,128)),("frame",(60,60,64)),("shell",(232,140,40))]
name = sys.argv[1] if len(sys.argv) > 1 else "chest_carry"
m["render"](m["t60"](("body", "larm", "rarm"), frame=False) + [(3, (sh, sh_t))], 700, "/home/deck/Repos/fo4-pax/work/renders/sentry/%s.png" % name)
