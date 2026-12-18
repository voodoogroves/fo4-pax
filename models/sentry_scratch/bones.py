import runpy
pl = runpy.run_path("/home/deck/Repos/fo4-pax/models/placeshield.py")
E = "/home/deck/Games/pax-build/extracted/meshes/actors/"
for tag, path in (("T-60", E + "powerarmor/characterassets/skeleton.nif"), ("sentry", E + "robot/characterassets/skeletonsentrybodypart.nif")):
    b = pl["skeleton"](path)
    print(tag, len(b), "bones")
    for n in sorted(b):
        if any(k in n.lower() for k in ("forearm", "hand", "upperarm")) and "l" == n.lower().lstrip("_")[0:1] or n.lower().startswith(("larm", "l_")) and "twist" not in n.lower():
            p = pl["to_model"](b[n], (0, 0, 0)); print("  %-26s %s" % (n, tuple(round(x, 1) for x in p)))
