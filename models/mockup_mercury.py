#!/usr/bin/env python3
"""Mock up Mercury, the overclock X-01 (docs/x01/notes.md), with the game's own models and textures; no game model is written. Standard library plus ffmpeg.

  python3 -I models/mockup_mercury.py parts         # the candidate parts side by side, true size against each other
  python3 -I models/mockup_mercury.py look NAME [waist]  # first try at the whole look: sensors, applicators, belt, chip and lights
  python3 -I models/mockup_mercury.py frame         # torso and hips, the shared frame tinted orange: what is ours to change and what is not

Sources are unpacked in the main checkout's work/x01/src; pictures go to work/renders/mercury: keep both out of every repo.
Coordinates: X to the wearer's right, Y forward, Z up.
"""
import math, os, random, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.dirname(HERE).split("/work/wt-")[0]
CAR = os.path.expanduser("~/Games/pax-build/extracted/meshes/vehicles/automotive/sportscar01.nif")
SRC, OUT = MAIN + "/work/x01/src", MAIN + "/work/renders/mercury"
L = runpy.run_path(HERE + "/juggernaut_scratch/lib.py")
T = runpy.run_path(HERE + "/texfast.py")
Nif, PA, place = L["Nif"], L["PA"], L["place"]
BRUSH = T["paint"]([SRC, os.path.expanduser("~/Games/pax-build/extracted")])
for reader in (Nif, place["Nif"]):
    T["coat"](reader, BRUSH)
for n in ("arm", "leg", "body", "helmet"):      # the Institute paint
    BRUSH.files["materials/actors/powerarmor/x1%s01.bgsm" % n] = SRC + "/materials/actors/powerarmor/x01%sinst.bgsm" % n
LOOSE = runpy.run_path(HERE + "/writekaiju.py")["loose"]
COLS = [(0, c) for c in ((150, 150, 155), (225, 120, 40), (110, 200, 255), (110, 200, 255), (225, 245, 255), (165, 222, 255), (225, 245, 255))]
UP = (0, 0, 1)
PARTS = [("applicator", "props/institute/institute_applicator01"), ("sensor", "props/institute/institute_sensor01"),
         ("chip or synth component", "props/synthchip/synthchip"), ("relay grenade", "weapons/grenade/transmittergrenadems02placed"),
         ("Institute pulse grenade", "weapons/grenade/pulsegrenadeinstitute"), ("Stealth Boy", "props/stealthboy01"),
         ("Institute box", "setdressing/institute/institutecontainer01")]


def draw(kit, name, size, views):
    T["VIEWS"][:] = views
    kit = [p for p in kit if "card" not in p[1][0]]
    os.makedirs(OUT, exist_ok=True)
    T["render"](kit, size, "%s/%s.png" % (OUT, name), COLS)
    print("%s/%s.png" % (OUT, name))


def suit(tinted):
    bones, kit = place["skeleton"](PA + "skeleton.nif"), []
    for n in ("body", "helmet", "larm", "rarm", "lleg", "rleg"):
        kit += [(1, (q, q["tris"])) for q in place["posed"](PA + "mods/pa_x1_%s.nif" % n, bones)]
    for q in place["posed"](PA + "frame.nif", bones):
        if tinted:
            q = {k: v for k, v in q.items() if k != "paint"}
        kit.append((2, (q, q["tris"])))
    return kit


def cut(kit, keep):
    out = [(c, (s, [t for t in tr if keep([sum(s["verts"][i][a] for i in t) / 3 for a in range(3)])])) for c, (s, tr) in kit]
    return [p for p in out if p[1][1]]


def parts():
    kit, x = [], 0
    for name, path in PARTS:
        qs = list(Nif(SRC + "/meshes/" + path + ".nif").shapes())
        lo = min(v[0] for q in qs for v in q["verts"])
        hi = max(v[0] for q in qs for v in q["verts"])
        mid = [(min(v[a] for q in qs for v in q["verts"]) + max(v[a] for q in qs for v in q["verts"])) / 2 for a in range(3)]
        kit += [(1, (dict(q, verts=[(v[0] - lo + x, v[1] - mid[1], v[2] - mid[2]) for v in q["verts"]]), q["tris"])) for q in qs]
        print("%-26s x %5.1f to %5.1f" % (name, x, x + hi - lo))
        x += hi - lo + 4
    draw(kit, "parts", 900, [("top", (0, 0, -1), (0, 1, 0)), ("front", (0, 1, 0), UP), ("corner", (.5, 1, -.8), UP),
                             ("under", (0, 0, 1), (0, 1, 0)), ("back", (0, -1, 0), UP), ("low corner", (-.5, -1, -.8), UP)])


def frame():
    kit = cut(suit(True), lambda p: 76 < p[2] < 150)
    draw(kit, "frame", 760, [("front", (0, -1, 0), UP), ("side", (-1, 0, 0), UP), ("back right", (-1, 1, -.1), UP),
                             ("back", (0, 1, 0), UP), ("low front", (0, -1, .5), UP), ("above back", (0, 1, -.9), UP)])


add = lambda a, b, k=1: tuple(x + k * y for x, y in zip(a, b))
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
norm = lambda a: tuple(x / math.sqrt(dot(a, a)) for x in a)
MADE = {}


def tint(tex, how):
    if not isinstance(tex, (bytes, bytearray)):
        return tex
    if (id(tex), how) not in MADE:
        seen, out = {}, bytearray(len(tex))
        for i in range(0, len(tex), 3):
            p = bytes(tex[i:i + 3])
            if p not in seen:
                seen[p] = bytes(max(0, min(255, int(c))) for c in how(*p))
            out[i:i + 3] = seen[p]
        MADE[id(tex), how] = (bytes(out), tex)
    return MADE[id(tex), how][0]


def accent(rgb):
    """The parts' orange turned to `rgb`; everything else stays."""
    return lambda r, g, b: tuple(c * r / 235 for c in rgb) if r > b + 60 else (r, g, b)


def hoses(r, g, b):
    return (g * .8 + 25,) * 3 if r > 1.7 * g and r > 40 else (r, g, b)


DIRT = (134 / 177, 118 / 174, 88 / 170)                    # the suit's dirt against its clean white, measured on its texture
PANEL = (367 / 512, 57 / 512, 457 / 512, 216 / 512)        # the recessed panel on the box's front, which is only painted on: its corners on the texture
GRIME, GRIME_REACH = .85, 1.1                              # how strong at its worst, and how far from an edge, in the Institute box's own units
SUNK = .3                                                  # how deep the sensors' backs lie in the shin, so their ends do not float where it curves away
SENSOR, LENGTH, GAP = .65, .9, .55                          # of the game's own size: width and depth, length; and the gap from a sensor's side to its rib
APPLICATOR = .54                                           # sunk .35 deeper than first set (.97 to .32 below): their edges stood up to .26 off the arm
HUB, HUB_TILT = (-3.1, 10.12), .1                          # the middle of the ankle hub (y, z), between its inner and outer rims, and how far its face turns up
PUCK = .54                                                 # the ankle pucks, of the sports car tail light's size: 6 across; Cherry Bomb's are .30
LED = .42                                                  # the blue lights: radius
# The middle of each light fitting and the way it faces, measured on the model (the suit's left and right are not exact mirrors).
FITTINGS = [((11.15, 17.27, 126.81), (.39, .89, .23)), ((-11.62, 17.27, 126.81), (-.38, .9, .23)),         # chest: the hex bolts, upper and lower
            ((12.02, 17.54, 124.23), (.38, .9, .23)), ((-12.49, 17.54, 124.23), (-.38, .9, .23)),
            ((6.23, 14.19, 91.95), (.62, .78, 0)), ((-6.66, 14.19, 91.95), (-.63, .78, 0)),                # groin
            ((12.91, 10.16, 113.76), (.79, .46, .4)), ((-13.31, 10.26, 113.83), (-.79, .46, .4)),          # ribs
            ((19.31, 6.96, 70.75), (.71, .71, .03)), ((-19.31, 6.96, 70.75), (-.71, .71, .04)),            # thighs
            ((6.69, -24.92, 143.35), (.23, -.72, .65))]                                                    # back
STUDS = [((18.24, 12.62, 130.94), (.51, .75, .42)), ((-18.44, 12.57, 130.88), (-.5, .75, .43))]            # shoulders: a stud above and one below the middle
PIECE = {"Body": "body", "Helmet": "helmet", "LArm": "larm", "RArm": "rarm", "LLeg": "lleg", "RLeg": "rleg"}
RED, GREEN = accent((215, 45, 35)), accent((60, 190, 90))


def grime(qs, film=0, panel=None):
    """The texture these shapes share, with the suit's own dirt brushed along their edges and seams: patchy, and only a little (owner).
    film: how much of it also lies away from the edges. panel: a rectangle painted on the texture that counts as a seam."""
    N, tex = T["SIZE"], qs[0]["paint"]
    lines, dirt, spot = [], [film] * (N * N), lambda p: tuple(round(c, 2) for c in p)
    for q in qs:
        V, sides = q["verts"], {}
        for t in q["tris"]:
            n = cross(add(V[t[1]], V[t[0]], -1), add(V[t[2]], V[t[0]], -1))
            if dot(n, n) < 1e-9:
                continue
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                sides.setdefault(tuple(sorted((spot(V[a]), spot(V[b])))), []).append((norm(n), a, b))
        for (p, o), found in sides.items():
            if len(found) > 1 and min(dot(found[0][0], f[0]) for f in found) > .97 or math.dist(p, o) < .3:
                continue                                         # flat across: no edge here
            for _, a, b in found:
                (u0, v0), (u1, v1) = ((c * N for c in q["uv"][i]) for i in (a, b))
                lines.append((u0, v0, u1, v1, max(3.0, min(12.0, GRIME_REACH * math.hypot(u1 - u0, v1 - v0) / math.dist(p, o)))))
    x0, y0, x1, y1 = (c * N for c in panel or (0, 0, 0, 0))
    lines += [] if not panel else [(*a, *b, 9.0) for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))]
    for u0, v0, u1, v1, reach in lines:
        span = math.hypot(u1 - u0, v1 - v0)
        for k in range(int(span / 2) + 1):
            x, y = u0 + (u1 - u0) * 2 * k / max(span, 2), v0 + (v1 - v0) * 2 * k / max(span, 2)
            for j in range(int(y - reach), int(y + reach) + 1):
                for i in range(int(x - reach), int(x + reach) + 1):
                    d = 1 - math.hypot(i - x, j - y) / reach
                    at = j % N * N + i % N
                    if d > dirt[at]:
                        dirt[at] = d
    rnd = random.Random(1229)                                    # always the same patches
    grid = {n: [rnd.random() for _ in range(n * n)] for n in (12, 40, 128)}

    def cloud(x, y, n):
        fx, fy = x * n / N, y * n / N
        i, j, fx, fy = int(fx), int(fy), fx % 1, fy % 1
        g = lambda a, b: grid[n][b % n * n + a % n]
        return (g(i, j) * (1 - fx) + g(i + 1, j) * fx) * (1 - fy) + (g(i, j + 1) * (1 - fx) + g(i + 1, j + 1) * fx) * fy
    out = bytearray(tex)
    for at, d in enumerate(dirt):
        if d > 0:
            patch = .5 * cloud(at % N, at // N, 12) + .3 * cloud(at % N, at // N, 40) + .2 * cloud(at % N, at // N, 128)
            k = GRIME * d ** .8 * max(0, min(1, (patch - .4) / .25))
            for c in range(3):
                out[3 * at + c] = int(out[3 * at + c] * (1 - k + k * DIRT[c]))
    return bytes(out)


def look(parts_only=False):
    kit = [(c, (dict(q, paint=tint(q["paint"], hoses)) if "paint" in q else q, t)) for c, (q, t) in suit(False)]
    faces = [tuple(q["verts"][i] for i in t) for c, (q, tr) in kit for t in tr]
    SUIT = len(kit)
    legs = [tuple(q["verts"][i] for i in t) for c, (q, tr) in kit if "Leg" in q["name"] for t in tr]

    body = [tuple(q["verts"][i] for i in t) for c, (q, tr) in kit if "Arm" not in q["name"] and "Hands" not in q["name"] for t in tr]

    def rides(p):
        """The armor piece and bone under the point `p`: those of the nearest point of the armor."""
        q, i = min(((math.dist(p, v), q, i) for c, (q, tr) in kit[:SUIT] if c == 1 for i, v in enumerate(q["verts"])), key=lambda f: f[0])[1:]
        return PIECE[next(k for k in PIECE if k in q["name"])], q["bones"][max(q["weights"][i], key=lambda w: w[1])[0]]

    held = {}

    def balls(faces):
        """Each face with its middle and how far from it the face reaches, squared."""
        if id(faces) not in held:
            held[id(faces)] = [(c, max(math.dist(c, p) for p in f) ** 2 + .01, f) for f in faces for c in (tuple(sum(p[k] for p in f) / 3 for k in range(3)),)]
        return held[id(faces)]

    def hit(a, d, on=None):
        """The first point of the armor met from `a` along `d`."""
        d, best = norm(d), None
        for c, reach, (p, q, r) in balls(on or faces):
            x, y, z = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            along = x * d[0] + y * d[1] + z * d[2]
            if x * x + y * y + z * z - along * along > reach or best is not None and along * along > (best + 60) ** 2:
                continue
            e, f = add(q, p, -1), add(r, p, -1)
            h = cross(d, f)
            k = dot(e, h)
            if abs(k) < 1e-9:
                continue
            s = add(a, p, -1)
            u, g = dot(s, h) / k, cross(s, e)
            v, t = dot(d, g) / k, dot(f, g) / k
            if u >= 0 and v >= 0 and u + v <= 1 and t > 0 and (best is None or t < best):
                best = t
        if best is None:
            raise SystemExit("no armor from %s along %s" % (a, d))
        return add(a, d, best)

    def part(path, at, X, Y, Z, k, how=None, skip=(), above=None, on=None, film=0, panel=None, drop=None, middle=None):
        """A model with its own x, y and z axes turned to X, Y and Z and its middle at `at`. `k` is one size, or one for each axis."""
        k = k if isinstance(k, tuple) else (k,) * 3
        qs = [q for q in Nif(SRC + "/meshes/" + path + ".nif").shapes() if not q["name"].startswith(skip or ("-",))]
        for q in qs:
            if q["name"] == "SynthChip:0":                       # an effect shape, which the reader gives one flat color: its real texture
                q["paint"] = T["P"]["pixels"](BRUSH.files["textures/interiors/institute/institutepanel02_d.dds"])
                q["paint"] = bytes(int(min(255, sum(q["paint"][i:i + 3]) / 3) * c) for i in range(0, len(q["paint"]), 3) for c in (1, .983, .96))      # bluish: to the suit's white
        vs = [v for q in qs for v in q["verts"] if above is None or v[2] > above]
        mid = [(min(v[a] for v in vs) + max(v[a] for v in vs)) / 2 for a in range(3)]
        mid = middle or mid
        on, dirty = on or rides(at), {}
        if how == "Grimy":                                       # shapes that share a texture get it dirtied once
            for tex in {id(q["paint"]): q["paint"] for q in qs}.values():
                dirty[id(tex)] = grime([q for q in qs if q["paint"] is tex], film, panel)
        for q in qs:
            tr = [t for t in q["tris"] if above is None or min(q["verts"][i][2] for i in t) > above]
            if drop:
                tr = [t for piece in LOOSE(q["verts"], tr) if not drop([q["verts"][i] for t in piece for i in t]) for t in piece]
            turned = [tuple(at[a] + sum(k[i] * (v[i] - mid[i]) * (X, Y, Z)[i][a] for i in range(3)) for a in range(3)) for v in q["verts"]]
            kit.append((1, (dict(q, verts=turned, ids=range(len(turned)), on=on, how={RED: "Red", GREEN: "Green", "Grimy": "Grimy"}.get(how, ""), paint=(dirty[id(q["paint"])] if dirty else tint(q["paint"], how)) if how else q.get("paint", (150, 150, 155))), tr)))

    def halo(c, n, up, r, shade, on):
        """A small soft glow on a flat card facing `n` (the writer gives it the tapes' round glow texture). The pictures leave it out."""
        u, w = norm(cross(up, n)), up
        kit.append((shade, ({"verts": [c] + [add(add(c, u, r * math.cos(k * math.pi / 8)), w, r * math.sin(k * math.pi / 8)) for k in range(16)], "tris": [], "name": "halo",
                             "on": on, "lit": shade, "card": (c, u, w, r)}, [(0, 1 + k, 1 + (k + 1) % 16) for k in range(16)])))

    def led(a, d):
        """A small round bulb in the middle of a fitting: a blue skirt and a pale cap."""
        around = [hit(add(a, w, .25), d) for w in ((1, 0, 0), (-.5, 0, .87), (-.5, 0, -.87))]
        n = norm(cross(add(around[1], around[0], -1), add(around[2], around[0], -1)))
        n = n if dot(n, d) < 0 else tuple(-x for x in n)
        bulb(hit(a, d), n, LED)

    def bulb(c, n, LED, on=None):
        u = norm(cross(n, UP) if abs(n[2]) < .9 else cross(n, (0, 1, 0)))
        w = cross(n, u)
        ring = lambda deg: [add(add(add(c, n, LED * math.sin(math.radians(deg)) - .05), u, LED * math.cos(math.radians(deg)) * math.cos(k * math.pi / 6)),
                                w, LED * math.cos(math.radians(deg)) * math.sin(k * math.pi / 6)) for k in range(12)]
        band = lambda at: [t for k in range(12) for j in ((k + 1) % 12,) for t in ((at + k, at + 12 + k, at + 12 + j), (at + k, at + 12 + j, at + j))]
        on, number = on or rides(c), len(kit)
        kit.append((3, ({"verts": ring(0) + ring(25) + ring(48), "tris": [], "name": "led", "on": on, "bulb": number, "lit": 3}, band(0) + band(12))))
        kit.append((5, ({"verts": ring(48) + ring(70) + [add(c, n, LED - .05)], "tris": [], "name": "led", "on": on, "bulb": number, "lit": 5},
                        band(0) + [(12 + k, 12 + (k + 1) % 12, 24) for k in range(12)])))

    for s in (1, -1):
        # Shin: one sensor in each of the three grooves the two ribs make down its front (the owner's lines), leaning as the ribs do. x at height 35, on the
        # right leg: the ribs' outer edges are at 12.7 and 18.0, the channel between them from 13.6 to 17.1; they lean out by .09 for each unit down.
        # The side panels slant, so the outer ones are set off from their rib along the panel: all four gaps come out the same.
        front = lambda x, z: hit((s * (x + (35 - z) * .09), 60, z), (0, -1, 0), legs)
        off = 1.85 * SENSOR + GAP
        for edge, way in ((12.7, -1), (15.35, 0), (18.0, 1)):
            near = edge + .15 * way
            slant = norm(add(front(near + 1.5 * way, 35), front(near, 35), -1)) if way else (0, 0, 0)
            x = near + way * off * abs(slant[0])
            c, up = front(x, 35), norm(add(front(x, 40), front(x, 30), -1))
            across = add(front(x + .8, 35), front(x - .8, 35), -1)
            for _ in range(3):                                   # the shin curves: lay it on the best flat fit of the armor under its whole length
                out = norm(cross(up, across) if cross(up, across)[1] > 0 else cross(across, up))
                side = norm(cross(up, out))
                rows = [(t, w, dot(add(hit(add(add(add(c, up, t), side, w), out, 8), tuple(-k for k in out), legs), c, -1), out)) for t in range(-5, 6) for w in (-.7, 0, .7)]
                tilt, roll = (sum(q[k] * q[2] for q in rows) / sum(q[k] ** 2 for q in rows) for k in (0, 1))
                rise = sum(q[2] for q in rows) / len(rows)
                c, up, across = add(c, out, rise), norm(add(up, out, tilt)), add(side, out, roll)
            out = norm(cross(up, across) if cross(up, across)[1] > 0 else cross(across, up))
            up = norm(add(up, out, -dot(up, out)))
            at, on = add(c, out, 1.4 * SENSOR - SUNK), ("rleg", "RLeg_Calf") if s > 0 else ("lleg", "LLeg_Calf")
            part("props/institute/institute_sensor01", at, norm(cross(up, out)), up, out, (SENSOR, LENGTH, SENSOR), GREEN, on=on)
            tip = add(at, up, 7.12 * LENGTH + .08)
            halo(tip, up, out, 1.7, 8, on)                       # over the green end, and standing behind it for who looks from the front
            halo(add(tip, up, -.1), out, up, 1.7, 8, on)
        p, q = hit((60 * s, -5.6, 102.3), (-s, 0, 0)), hit((60 * s, .2, 86.4), (-s, 0, 0))      # the owner's red line, along the forearm
        up = norm(add(p, q, -1))
        out = norm(cross((0, s, 0), up))
        for z in (103.0, 94.9, 87.0):                            # the middle of each section: rim 106.8, ribs 99.2 and 90.7, rim 83.4 on that line
            c = add(hit((60 * s, -5.6 + (102.3 - z) * .365, z), (-s, 0, 0)), out, .32 * APPLICATOR)
            part("props/institute/institute_applicator01", c, norm(cross(up, out)), up, out, APPLICATOR, RED)
            halo(add(c, out, 2.4 * APPLICATOR + .06), out, up, 1.7, 9, rides(c))
    for c, n in FITTINGS:
        led(add(c, n, 2), tuple(-x for x in n))
    for c, n in STUDS:
        n = norm(n)
        rise = norm(add(UP, n, -dot(UP, n)))
        for k in (1.17, -.97):
            led(add(add(c, rise, k), n, 2), tuple(-x for x in n))
    def hip(s, y, z):
        """A spot on the side of the hip, a bit forward: the point, the way out, and the way along the hip toward the front."""
        out = norm((s, .45, 0))
        p = hit(add((14 * s, y, z), out, 45), tuple(-c for c in out), body)
        return p, out, norm(cross(UP, out) if s > 0 else cross(out, UP))

    p, out, along = hip(1, 0, 99)                                # right hip: two recall beacons
    print("beacons at", [round(c, 1) for c in p])
    down = lambda t, z: hit(add((p[0], p[1], z), add(tuple(c * t for c in along), out, 30)), tuple(-c for c in out), body)
    slope = lambda lean: norm(add(down(lean * 5, 101), down(-lean * 5, 91), -1))      # along the plate, leaning forward as the owner drew it
    up = slope(.12)
    face = norm(add(out, up, -dot(out, up)))
    for t in (-2.9, 2.9):
        part("weapons/grenade/transmittergrenadems02placed", add(add(down(t, 99), face, 1.4), up, 2), cross(up, face), up, face, .8, on=("rleg", "RLeg_Thigh_Armor"))
    p, top = (hit((0, 60, z), (0, -1, 0), body) for z in (107, 109.5))                    # under the chest, on the belly plate: the Stealth Boy, buttons up, in its white box
    rise = norm(add(top, p, -1))                                 # leaning out with that plate; its bottom stays above the plate's lower edge (104.5)
    ahead, on = cross((1, 0, 0), rise), ("body", rides(p)[1])
    ahead = ahead if ahead[1] > 0 else tuple(-c for c in ahead)
    b = add(p, ahead, 2.5)
    print("Stealth Boy at", [round(c, 1) for c in p], "on", on, "leaning %.0f degrees" % math.degrees(math.atan2(rise[1], rise[2])))
    part("setdressing/institute/institutecontainer01", b, (1, 0, 0), tuple(-c for c in rise), ahead, (.28, .28, .42), "Grimy", on=on, panel=PANEL)
    top, k = add(b, rise, 2.75), .37
    # Without its front rail, which lay half in the box and showed as a dark bar (owner), and without its red button.
    part("props/stealthboy01", top, (-1, 0, 0), tuple(-c for c in ahead), rise, k, None, ("StealthBoy01:18", "Object6668", "Object6674", "Object6672"), 14.5, on=on, middle=(-.365, .211, 16.757),
         drop=lambda vs: max(v[1] for v in vs) < -4.5 and min(v[1] for v in vs) < -5.2)
    bulb(add(add(add(top, (-1, 0, 0), 4.1 * k), ahead, 2.35 * k), rise, 1.38 * k), rise, .26, on)      # in the button's place: a small blue LED
    # The synth component: standing in the tray in FRONT of the helmet (the owner's X), on the wearer's left between the middle beam and the round knob.
    # Plug down, so the white rounded end shows: the end people know (owner).
    p, face, down = (-3.5, 15.75, 127.5), norm((-.31, .95, 0)), (0, 0, -1)
    part("props/synthchip/synthchip", p, down, cross(face, down), face, .7, "Grimy", on=("body", rides(p)[1]), film=.55)
    # Pucks: Cherry Bomb's heel light in blue, one in the round hub on the outside of each ankle: the sports car's tail light collar and our own low dome.
    car = next(q for q in Nif(CAR).shapes() if q["name"] == "SportsCar01:2")
    ring = [t for t in car["tris"] if all(216.5 < v[0] < 218 and 80 < v[1] < 92 and 36 < v[2] < 48 for v in (car["verts"][i] for i in t))]
    if len(ring) < 20:
        raise SystemExit("FAIL: the tail light's collar is not where expected")
    for s in (1, -1):
        hub = hit((60 * s, HUB[0], HUB[1]), (-s, 0, 0))         # the hub's floor is the bare frame's
        if not 27 < abs(hub[0]) < 29:
            raise SystemExit("FAIL: the puck is not in the ankle hub: %s" % (hub,))
        on = ("rleg" if s > 0 else "lleg", rides(hub)[1])
        print("puck at", [round(c, 1) for c in hub], "on", on)
        face, rise = norm((s, 0, HUB_TILT)), norm((-s * HUB_TILT, 0, 1))
        at = lambda x, y, z: add(add(add(hub, face, x - .45), (0, s, 0), y), rise, z)      # the car's own axes, turned (not mirrored) to face out as the hub does
        kit.append((1, (dict(car, verts=[at(PUCK * (v[0] - 216.62), PUCK * (v[1] - 86.06), PUCK * (v[2] - 41.92)) for v in car["verts"]], ids=range(len(car["verts"])), on=on, how=""), ring)))
        rings = [(4.95, 1.1), (4.6, 1.6), (3.8, 2.05), (2.7, 2.35), (1.4, 2.52)]      # radius and height, in the car's units
        verts = [at(PUCK * h, PUCK * q * math.cos(k * math.pi / 12), PUCK * q * math.sin(k * math.pi / 12)) for q, h in rings for k in range(24)] + [at(PUCK * 2.57, 0, 0)]
        band = lambda n: [t for k in range(24) for a, b in ((24 * n + k, 24 * n + (k + 1) % 24),) for t in ((a, b, b + 24), (a, b + 24, a + 24))]
        for shade, tris in ((4, band(0) + band(1)), (6, band(2)), (7, band(3) + [(96 + k, 96 + (k + 1) % 24, 120) for k in range(24)])):
            kit.append((shade, ({"verts": verts, "tris": [], "name": "puck", "on": on, "lit": shade}, tris)))
    if parts_only:
        return kit[SUIT:]
    views = [("front", (0, -1, 0), UP), ("right", (-1, 0, 0), UP), ("front right", (-1, -1.2, -.25), UP),
             ("back", (0, 1, 0), UP), ("left", (1, 0, 0), UP), ("front left, above", (1, -1.2, -.6), UP)]
    if sys.argv[3:] == ["chest"]:                                # the Stealth Boy and the chest's lights, large
        views = [("front", (0, -1, 0), UP), ("right", (-1, 0, 0), UP), ("front right, above", (-1, -1.2, -.7), UP)] * 2
        kit = cut(kit, lambda p: 99 < p[2] < 134 and abs(p[0]) < 21 and p[1] > 0)
    if sys.argv[3:] == ["neck"]:
        views = [("above, front left", (.35, -.6, -.75), UP), ("front", (0, -1, -.35), UP), ("above", (0, .02, -1), UP)] * 2
        kit = cut(kit, lambda p: p[2] > 122 and abs(p[0]) < 13 and p[1] > 2)
    if sys.argv[3:] == ["foot"]:
        views = [("right", (-1, 0, 0), UP), ("front right", (-1, -.8, -.2), UP), ("back right, above", (-1, .7, -.5), UP)] * 2
        kit = cut(kit, lambda p: p[2] < 30 and p[0] > 5)
    if sys.argv[3:] == ["shin"]:
        views = [("front", (0, -1, 0), UP), ("front right", (-.6, -1, 0), UP), ("front, above", (0, -1, -.7), UP)] * 2
        kit = cut(kit, lambda p: 18 < p[2] < 56 and p[0] > 0)
    if sys.argv[3:] == ["arm"]:
        views = [("right", (-1, 0, 0), UP), ("front right", (-1, -.8, 0), UP), ("back right", (-1, .8, 0), UP)] * 2
        kit = cut(kit, lambda p: 76 < p[2] < 112 and p[0] > 18)
    if sys.argv[3:] == ["waist"]:                                # hips, thighs and forearms, large
        views[1:2], views[3:5] = [("front right, low", (-1, -.6, 0), UP)], [("right", (-1, 0, 0), UP), ("front left", (1, -.8, 0), UP)]
        kit = cut(kit, lambda p: 64 < p[2] < 109)
    draw(kit, sys.argv[2], 400, views)


if __name__ == "__main__":
    {"parts": parts, "frame": frame, "look": look}[sys.argv[1]]()
