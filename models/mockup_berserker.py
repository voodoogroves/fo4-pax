#!/usr/bin/env python3
"""Berserker mockup: leg plates from the Automatron Wasteland sentry bot armor over the T-60 lower legs, flat colours; writes no model.

  python3 -I mockup_berserker.py legs --left 06 --right 05 [--name N] [--spin-l -45] [--spin-r 45] [--scale 1.0]
        [--at-l X,Y,Z] [--at-r X,Y,Z] [--pitch -1.6] [--roll-l -1.5] [--roll-r 1.5] [--views] [--size 520]

--left / --right: a plate number from work/berserker/src (e.g. 06 for sentryleftlegwastelandarmor_06.nif), or a path.
Starts from Bulwark's leg placement (docs/sentry/notes.md); same axis alignment as models/sentry_scratch/sentry_basic.py `legs()`.
Output: work/renders/berserker/<name>.png. Game-derived pictures: keep them out of every repo."""
import argparse, os, runpy

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
M = runpy.run_path(os.path.join(HERE, "mockup_sentry.py"))
SRC = os.path.join(REPO, "work/berserker/src/meshes/actors/dlc01/robot/parts/sentrybot/")


def plate(side, n):
    return n if os.path.exists(n) else SRC + "sentry%slegwastelandarmor_%s.nif" % (side, n)


def narrow(part, k):
    """A `prep` hook for moved(): squeeze loose part number `part` (1 = the first, as `nifpreview.py info` numbers them) to k of its width about its own centre."""
    def prep(shapes):
        out = []
        for sh in shapes:
            parts = M["loose_parts"](sh)
            if part - 1 < len(parts) and k != 1.0:
                idx = sorted({i for t in parts[part - 1] for i in t}); xs = [sh["verts"][i][0] for i in idx]
                cx = (min(xs) + max(xs)) / 2; v = list(sh["verts"])
                for i in idx: v[i] = (cx + (v[i][0] - cx) * k, v[i][1], v[i][2])
                sh = dict(sh, verts=v)
            out.append(sh)
        return out
    return prep


def sized(w, h, d, inner=None):
    """A `prep` hook: scale the whole plate to w (x, across), h (z, tall) and d (y, front to back) of its size, about its own centre; `inner` runs first."""
    def prep(shapes):
        if inner:
            shapes = inner(shapes)
        pts = [v for sh in shapes for v in sh["verts"]]
        c = [(min(p[a] for p in pts) + max(p[a] for p in pts)) / 2 for a in range(3)]
        return [dict(sh, verts=[(c[0] + (v[0] - c[0]) * w, c[1] + (v[1] - c[1]) * d, c[2] + (v[2] - c[2]) * h) for v in sh["verts"]]) for sh in shapes]
    return prep


def grafted_only(part):
    """Prep hook: keep only loose part number `part` (compacting the vertices)."""
    def prep(shapes):
        sh = shapes[0]
        tris = [tuple(t) for t in M["loose_parts"](sh)[part]]
        used = sorted({i for t in tris for i in t}); idx = {o: n for n, o in enumerate(used)}
        return [dict(sh, verts=[sh["verts"][i] for i in used], tris=[tuple(idx[i] for i in t) for t in tris])]
    return prep


def grafted(spec, inner=None):
    """Prep hook: `spec` is FILE:1,2,5-9 (FILE under work/berserker/src unless it is a path). Copies those loose parts of FILE into the plate being placed (the same file space), to carry a plate's spikes onto another. `inner` runs first."""
    def prep(shapes):
        if inner:
            shapes = inner(shapes)
        if not spec:
            return shapes
        bf, _, picks = spec.partition(":")
        want = set()
        for r in picks.split(","):
            lo, _, hi = r.partition("-"); want |= set(range(int(lo), int(hi or lo) + 1))
        src = list(M["Nif"](bf if os.path.exists(bf) else SRC + bf).shapes())[0]
        sp = M["loose_parts"](src)
        tris = [tuple(t) for i in sorted(want) for t in sp[i]]
        used = sorted({i for t in tris for i in t}); idx = {o: n for n, o in enumerate(used)}
        base = shapes[0]
        n = dict(base)
        n["verts"] = list(base["verts"]) + [src["verts"][i] for i in used]
        off = len(base["verts"])
        n["tris"] = [tuple(t) for t in base["tris"]] + [tuple(off + idx[i] for i in t) for t in tris]
        return [n] + list(shapes[1:])
    return prep


def leg(side, n, scale, spin, roll, pitch, at, blade=1.0, file_side=None, whd=None, borrow=""):
    left = side == "left"
    shin = max(M["t60"](("lleg" if left else "rleg",), frame=False), key=lambda p: len(p[1][1]))[1][0]
    calf = M["loose_parts"](shin)[0]
    path = plate(file_side or side, n)                          # file_side: use the other side's plate file (a swap)
    mine = list(M["Nif"](path).shapes())
    a = M["axis_of"]([v for sh in mine for v in sh["verts"]])
    c = M["axis_of"]([shin["verts"][i] for t in calf for i in t]) if left else (-0.15, 0.31, 0.94)
    return M["moved"](path, scale, 0, pitch, roll, at, align=M["turning"](a, c, spin), prep=sized(*whd, inner=grafted(borrow.replace("{side}", file_side or side), narrow(1, blade))) if whd else grafted(borrow.replace("{side}", file_side or side), narrow(1, blade)))


def trimmed_legs():
    """The T-60 lower legs without the ankle loop and the bars at the foot (the same two loose parts writesentry.py cuts for Bulwark)."""
    out = []
    for n in ("lleg", "rleg"):
        raw = next(iter(M["Nif"](M["PA"] + "mods/pa_t60_%s.nif" % n).shapes()))
        lv = lambda p: [raw["verts"][i] for t in p for i in t]
        cut = {tuple(t) for p in M["loose_parts"](raw) if (len(p) == 78 and all(10.0 < v[1] < 14.5 for v in lv(p)))
               or (len(p) == 172 and all(-36.0 < v[2] < -22.0 and 0.5 < v[1] < 12.0 for v in lv(p))) for t in p}
        for col, (sh, tris) in M["t60"]((n,), frame=False):
            kept = [t for t in tris if tuple(t) not in cut]
            print(n, "tris", len(tris), "->", len(kept))
            out.append((col, (sh, kept)))
    return out


def keep_cap(drop_sleeve):
    """Prep hook: keep only the shoulder cap of a Wasteland arm file (loose parts that are not the big sleeve), compacting the vertices."""
    def prep(shapes):
        out = []
        for s in shapes:
            parts = M["loose_parts"](s)
            sleeve = [p for p in parts if min(s["verts"][i][2] for t in p for i in t) < 100] if drop_sleeve else []
            gone = {tuple(t) for p in sleeve for t in p}
            tris = [t for t in s["tris"] if tuple(t) not in gone]
            used = sorted({i for t in tris for i in t}); idx = {o: n for n, o in enumerate(used)}
            n = dict(s); n["verts"] = [s["verts"][i] for i in used]; n["tris"] = [tuple(idx[i] for i in t) for t in tris]
            out.append(n)
        return out
    return prep


def keep_barrel(shapes):
    """Prep hook: plate 09 without its shin part: keep the barrel and barbs (loose parts that start below z 40), drop the blade stack above."""
    out = []
    for s in shapes:
        keep = [p for p in M["loose_parts"](s) if min(s["verts"][i][2] for t in p for i in t) < 40]
        tris = [tuple(t) for p in keep for t in p]
        used = sorted({i for t in tris for i in t}); idx = {o: n for n, o in enumerate(used)}
        n = dict(s); n["verts"] = [s["verts"][i] for i in used]; n["tris"] = [tuple(idx[i] for i in t) for t in tris]
        out.append(n)
    return out


def keep_sleeve(shapes):
    """Prep hook: keep only the big forearm sleeve of the right Wasteland arm file."""
    out = []
    for s in shapes:
        parts = M["loose_parts"](s)
        keep = [p for p in parts if min(s["verts"][i][2] for t in p for i in t) < 100]
        tris = [tuple(t) for p in keep for t in p]
        used = sorted({i for t in tris for i in t}); idx = {o: n for n, o in enumerate(used)}
        n = dict(s); n["verts"] = [s["verts"][i] for i in used]; n["tris"] = [tuple(idx[i] for i in t) for t in tris]
        out.append(n)
    return out


def peeled_arms():
    """The T-60 arms without the shoulder cap with the hole (the biggest loose part above z 118)."""
    out = []
    for n in ("larm", "rarm"):
        for col, (sh, tris) in M["t60"]((n,), frame=False):
            ps = [p for p in M["loose_parts"](sh) if min(sh["verts"][i][2] for t in p for i in t) > 118]
            if ps and len(tris) > 1000:
                cap = max(ps, key=len); gone = {tuple(t) for t in cap}
                print(n, "cap tris removed", len(cap))
                tris = [t for t in tris if tuple(t) not in gone]
            out.append((col, (sh, tris)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("legs", "chest", "arms", "head"))
    ap.add_argument("--file", default="sentrywastelandfrontarmor_06.nif", help="chest: plate file in work/berserker/src")
    ap.add_argument("--sx", type=float, default=1.0); ap.add_argument("--yaw", type=float, default=0.0); ap.add_argument("--roll", type=float, default=0.0)
    ap.add_argument("--at", default="0,10,115")
    ap.add_argument("--sleeve", default="", help="arms: X,Y,Z to also put the right sleeve plate on the right forearm")
    ap.add_argument("--lf", default="", help="arms: X,Y,Z to put leg plate 02 (the half barrel) on the left forearm")
    ap.add_argument("--lf-scale", type=float, default=0.75); ap.add_argument("--lf-spin", type=float, default=0.0)
    ap.add_argument("--rf", default="", help="arms: X,Y,Z to put a half-barrel leg plate on the right forearm (mirrored)")
    ap.add_argument("--rf-spin", type=float, default=0.0); ap.add_argument("--rf-file", default="sentryleftlegwastelandarmor_02.nif")
    ap.add_argument("--lf-barrel", action="store_true", help="arms: drop the shin part (above z 40) of plate 09, keep barrel and barbs")
    ap.add_argument("--extra", action="append", default=[], help="file,scale,yaw,pitch,roll,x,y,z: one more plate placed on the suit (repeatable; chest, arms and head modes)")
    ap.add_argument("--borrow", default="", help="chest: FILE:parts, loose parts of another plate to graft onto this one (spikes), e.g. sentrywastelandfrontarmor_10.nif:19-29")
    ap.add_argument("--leg-borrow", default="", help="legs: FILE:parts to graft onto each leg plate; {side} becomes the side of the plate file, e.g. sentry{side}legwastelandarmor_09.nif:3-7")
    ap.add_argument("--rf-borrow", default="", help="arms: FILE:parts to graft onto the right forearm plate")
    ap.add_argument("--flat", type=float, default=1.0, help="head: squash the plate depth to this fraction (flatter curve)")
    ap.add_argument("--dropjaw", action="store_true", help="head: drop the biggest loose part (the jaw)")
    ap.add_argument("--lf-file", default="sentryleftlegwastelandarmor_02.nif")
    ap.add_argument("--sleeve-scale", type=float, default=1.0); ap.add_argument("--sleeve-rot", default="0,0,0", help="yaw,pitch,roll")
    ap.add_argument("--left", default="06"); ap.add_argument("--right", default="05")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--spin-l", type=float, default=-45.0); ap.add_argument("--spin-r", type=float, default=45.0)
    ap.add_argument("--roll-l", type=float, default=-1.5); ap.add_argument("--roll-r", type=float, default=1.5)
    ap.add_argument("--pitch", type=float, default=-1.6)
    ap.add_argument("--at-l", default="-14.0,5.95,48.5"); ap.add_argument("--at-r", default="14.0,5.95,48.5")
    ap.add_argument("--blade", type=float, default=1.0, help="squeeze the blade (loose part 1) to this fraction of its width")
    ap.add_argument("--wh", default="", help="W,H[,D]: width, height, depth as fractions of the plate (replaces --scale; D defaults to 0.75)")
    ap.add_argument("--swap", action="store_true", help="left leg wears the right plate file and the other way round")
    ap.add_argument("--name", default="legs"); ap.add_argument("--size", type=int, default=520)
    a = ap.parse_args()

    def extras():
        out = []
        for e in a.extra:
            f, *n = e.split(",")
            if f.startswith("spike:"):                            # spike:FILE:PART,scale,dx,dy,dz,x,y,z : one cone, pointing (dx,dy,dz), its middle at x,y,z
                _, fn, part = f.split(":")
                sc_, dx, dy, dz, x_, y_, z_ = (float(v) for v in n)
                src = list(M["Nif"](fn if os.path.exists(fn) else SRC + fn).shapes())[0]
                pv = M["loose_parts"](src)[int(part)]
                vs = [src["verts"][j] for t in pv for j in t]
                c = [sum(q[k] for q in vs) / len(vs) for k in range(3)]
                tip = max(vs, key=lambda q: sum((q[k] - c[k]) ** 2 for k in range(3)))
                ax = [tip[k] - c[k] for k in range(3)]; ln = sum(v * v for v in ax) ** 0.5; ax = tuple(v / ln for v in ax)
                dn = (dx * dx + dy * dy + dz * dz) ** 0.5
                out += M["moved"](fn if os.path.exists(fn) else SRC + fn, sc_, 0, 0, 0, (x_, y_, z_), align=M["turning"](ax, (dx / dn, dy / dn, dz / dn), 0.0), prep=grafted_only(int(part)))
                continue
            sc_, yw, pt, rl, x_, y_, z_ = (float(v) for v in n)
            out += M["moved"](f if os.path.exists(f) else SRC + f, sc_, yw, pt, rl, (x_, y_, z_))
        return out
    M["COLOURS"][:] = [("suit", (110, 120, 128)), ("frame", (60, 60, 64)), ("plate", (232, 140, 40)), ("other", (170, 175, 180))]
    if a.what == "arms":
        M["COLOURS"][:] = [("suit", (110, 120, 128)), ("frame", (60, 60, 64)), ("plate", (232, 140, 40)), ("other", (170, 175, 180))]
        xyz = lambda t: tuple(float(x) for x in t.split(","))
        sc = a.scale
        L = M["moved"](SRC + "sentryarmleftwastelandarmor_03.nif", sc, a.yaw, a.pitch, a.roll, xyz(a.at_l), prep=keep_cap(False))
        R = M["moved"](SRC + "sentryarmrightwastelandarmor_04.nif", sc, -a.yaw, a.pitch, -a.roll, xyz(a.at_r), prep=keep_cap(True))
        out = os.path.join(REPO, "work/renders/berserker"); os.makedirs(out, exist_ok=True)
        S = []
        if a.sleeve:
            y_, p_, r_ = (float(x) for x in a.sleeve_rot.split(","))
            S = M["moved"](SRC + "sentryarmrightwastelandarmor_04.nif", a.sleeve_scale, y_, p_, r_, xyz(a.sleeve), prep=keep_sleeve)
        F = []
        fore = None
        for col, (sh, tris) in M["t60"](("larm",), frame=False):
            for p_ in M["loose_parts"](sh):
                if len(p_) == 383:
                    fore = M["axis_of"]([sh["verts"][j] for t in p_ for j in t])

        def drum(path, at, spin, mirror, prep=None):
            mine = list(M["Nif"](path).shapes())
            big = max(M["loose_parts"](mine[0]), key=len)
            bar = M["axis_of"]([mine[0]["verts"][j] for t in big for j in t])
            f = fore
            if mirror:
                bar = (-bar[0], bar[1], bar[2]); f = (-f[0], f[1], f[2])
            return M["moved"](path, a.lf_scale, 0, 0, 0, at, mirror=mirror, align=M["turning"](bar, f, spin), prep=prep)
        if a.lf:
            F += drum(SRC + a.lf_file, xyz(a.lf), a.lf_spin, False, keep_barrel if a.lf_barrel else None)
        if a.rf:
            F += drum(SRC + a.rf_file, xyz(a.rf), a.rf_spin, True, grafted(a.rf_borrow) if a.rf_borrow else None)
        M["render"](M["t60"](("body",), frame=False) + peeled_arms() + L + R + S + F + extras(), a.size, os.path.join(out, a.name + ".png"))
        print("rendered", a.name); return
    if a.what == "head":
        M["COLOURS"][:] = [("suit", (110, 120, 128)), ("frame", (60, 60, 64)), ("plate", (232, 140, 40)), ("other", (170, 175, 180))]
        path = a.file if os.path.exists(a.file) else SRC + a.file
        def nojaw(shapes):
            out = []
            for sh in shapes:
                parts = M["loose_parts"](sh)
                gone = {tuple(t) for t in max(parts, key=len)} if a.dropjaw else set()
                tris = [tuple(t) for t in sh["tris"] if tuple(t) not in gone]
                used = sorted({i for t in tris for i in t}); idx = {o: n for n, o in enumerate(used)}
                n = dict(sh); n["verts"] = [sh["verts"][i] for i in used]; n["tris"] = [tuple(idx[i] for i in t) for t in tris]
                if a.flat != 1.0:                                # flatten the curve: squash depth (y) toward the plate's mean depth
                    ys = [v[1] for v in n["verts"]]; m = sum(ys) / len(ys)
                    n["verts"] = [(v[0], m + (v[1] - m) * a.flat, v[2]) for v in n["verts"]]
                out.append(n)
            return out
        parts = M["moved"](path, a.scale, a.yaw, a.pitch, a.roll, tuple(float(x) for x in a.at.split(",")), sx=a.sx, prep=nojaw)
        out = os.path.join(REPO, "work/renders/berserker"); os.makedirs(out, exist_ok=True)
        M["render"](M["t60"](("helmet",), frame=False) + parts + extras(), a.size, os.path.join(out, a.name + ".png"))
        print("rendered", a.name); return
    if a.what == "chest":
        M["COLOURS"][:] = [("suit", (110, 120, 128)), ("frame", (60, 60, 64)), ("plate", (232, 140, 40)), ("other", (170, 175, 180))]
        path = a.file if os.path.exists(a.file) else SRC + a.file
        parts = M["moved"](path, a.scale, a.yaw, a.pitch, a.roll, tuple(float(x) for x in a.at.split(",")), sx=a.sx, prep=grafted(a.borrow))
        out = os.path.join(REPO, "work/renders/berserker"); os.makedirs(out, exist_ok=True)
        M["render"](M["t60"](("body",), frame=False) + parts + extras(), a.size, os.path.join(out, a.name + ".png"))
        print("rendered", a.name); return
    wh = [float(x) for x in a.wh.split(",")] if a.wh else None
    whd = (wh[0], wh[1], wh[2] if len(wh) > 2 else 0.75) if wh else None
    if whd:
        a.scale = 1.0
    xyz = lambda s: tuple(float(x) for x in s.split(","))
    parts = leg("left", a.left, a.scale, a.spin_l, a.roll_l, a.pitch, xyz(a.at_l), a.blade, "right" if a.swap else None, whd, a.leg_borrow) + leg("right", a.right, a.scale, a.spin_r, a.roll_r, a.pitch, xyz(a.at_r), a.blade, "left" if a.swap else None, whd, a.leg_borrow)
    out = os.path.join(REPO, "work/renders/berserker"); os.makedirs(out, exist_ok=True)
    M["render"](trimmed_legs() + parts + extras(), a.size, os.path.join(out, a.name + ".png"))
    print("rendered", a.name)


if __name__ == "__main__":
    main()
