#!/usr/bin/env python3
"""Scrappy Raider, the second look (docs/second-look.md): new junk tried on the built suit, with the game's own textures. Standard library plus ffmpeg.

  python3 -B mockup_scrappylook.py OUT.png PROPS --look now|A|B [--view front,fl,fr,back] [--size 600] [--box x0,x1,y0,y1,z0,z1] --suit DIR --skeleton NIF --root DIR ...

--suit: the folder with the built Scrappy*.nif. PROPS: a folder holding meshes/ (and materials/, textures/) unpacked for the junk. A mockup only: nothing is
skinned or written to a model. Coordinates: X to the wearer's right, Y forward, Z up. The pictures come from game files: keep them out of every repo.
"""
import argparse, math, os, runpy, struct, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
P = runpy.run_path(os.path.join(HERE, "texpreview.py"))
place, Nif, SHAPES, SIZE = P["place"], P["Nif"], P["nifpreview"]["SHAPES"], P["SIZE"]
PIECES = ("Torso", "Helmet", "BladedArm", "BrickArm", "LeftLeg", "RightLeg")
BLADE, BRICK = ("PAXScrappy0:0", "PAXScrappy1:0", "PAXScrappy5:0"), ("PAXScrappy3:0", "PAXScrappy4:0", "PAXScrappy5:0")    # the plate, the blade and its chain; the brick, its frame and chain
STREET = ("PAXScrappy2:0",)              # the street sign on the forearm, under the shells in A
# the four shotguns on the torso, by shape: (shapes, shift, size, middle to grow from)
HEAD_R, HEAD_L, WAIST_R, WAIST_L = range(3, 7), range(7, 13), range(13, 19), range(19, 25)
GUNS = {"PAXScrappy%d:0" % k: name for name, r in (("head r", HEAD_R), ("head l", HEAD_L), ("waist r", WAIST_R), ("waist l", WAIST_L)) for k in r}

dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
add = lambda a, b, k=1.0: tuple(x + k * y for x, y in zip(a, b))


def unit(v):
    n = math.sqrt(dot(v, v))
    return tuple(x / n for x in v)


def tint(tex, rgb, gain=1.0, own=0.35):
    """A texture recolored: its light and dark kept, its color mostly replaced. own: how much of its own color stays."""
    if not isinstance(tex, bytes):
        return tex
    out = bytearray(len(tex))
    for i in range(0, len(tex), 3):
        l = (tex[i] * 3 + tex[i + 1] * 6 + tex[i + 2]) / 10 * gain
        for k in range(3):
            out[i + k] = min(255, int(own * gain * tex[i + k] + (1 - own) * l * rgb[k] / 128))
    return bytes(out)


def flat(rgb):
    return bytes(rgb) * (SIZE * SIZE)


RED = lambda t: tint(t, (128, 128, 128), 1.7, 1.0)          # the shells as they are, only brighter
RUST, LEATHER, BLACK = flat((104, 62, 38)), flat((78, 52, 34)), flat((38, 36, 36))


class Suit:
    def __init__(self, args):
        roots = args.root + [args.props]
        self.paint, self.props, self.tris, self.cache = P["Paint"](roots), args.props, [], {}
        self.bones = place["skeleton"](args.skeleton)
        self.armor = {}
        for piece in PIECES:
            self.armor[piece] = list(self.read(os.path.join(args.suit, "Scrappy%s.nif" % piece), posed=True))

    def read(self, path, posed=False):
        """(name, verts, tris, uv, texture) for each shape."""
        nif = Nif(path)
        shapes = place["posed"](path, self.bones) if posed else list(nif.shapes())
        found = [i for i, b in enumerate(nif.blocks) if b[0] in SHAPES and struct.unpack_from("<I", nif.d, nif.av_object(i)[2] + 42)[0]]
        for i, s in zip(found, shapes, strict=True):
            p = nif.av_object(i)[2]
            desc = struct.unpack_from("<Q", nif.d, p + 28)[0]
            stride, at = (desc & 15) * 4, 16 if desc >> 44 & 0x400 else 8
            uv = [struct.unpack_from("<2e", nif.d, p + 46 + v * stride + at) for v in range(len(s["verts"]))]
            yield s["name"], s["verts"], s["tris"], uv, self.paint.of(nif, i)

    def put(self, verts, tris, uv, tex):
        if tex is not None:
            self.tris += [([verts[k] for k in t], [uv[k] for k in t], tex) for t in tris if len(set(t)) == 3]

    def wear(self, piece, drop=(), change=lambda name, verts, tex: (verts, tex)):
        for name, verts, tris, uv, tex in self.armor[piece]:
            if name not in drop:
                verts, tex = change(name, verts, tex)
                self.put(verts, tris, uv, tex)

    def surface(self, piece, start, out, drop=()):
        """Where a ray from `start` along `out` last leaves the piece: the armor's outside there."""
        far = 0.0
        for name, verts, tris, _, _ in self.armor[piece]:
            if name in drop:
                continue
            for t in tris:
                a, b, c = (verts[k] for k in t)
                e, f = add(b, a, -1), add(c, a, -1)
                h = cross(out, f)
                d = dot(e, h)
                if abs(d) < 1e-9:
                    continue
                s = add(start, a, -1)
                u = dot(s, h) / d
                q = cross(s, e)
                v = dot(out, q) / d
                if u >= 0 and v >= 0 and u + v <= 1:
                    far = max(far, dot(f, q) / d)
        return add(start, out, far)

    def prop(self, path, at, up, fwd, scale=1.0, shapes=None, paint=lambda t: t, middle=(.5, .5, .5), stretch=None):
        """A game model: its Z along `up`, its Y along `fwd`. `middle`: which point of its box lands on `at` (0 to 1 on each axis)."""
        if path not in self.cache:
            self.cache[path] = list(self.read(os.path.join(self.props, "meshes", path)))
        got = [s for i, s in enumerate(self.cache[path]) if shapes is None or i in shapes]
        z = unit(up)
        y = unit(add(fwd, z, -dot(fwd, z)))
        x = cross(y, z)
        box = [(min(v[k] for s in got for v in s[1]), max(v[k] for s in got for v in s[1])) for k in range(3)]
        mid = [a + (b - a) * m for (a, b), m in zip(box, middle)]
        for _, verts, tris, uv, tex in got:
            put = [tuple(at[k] + scale * sum((v[j] - mid[j]) * (stretch or (1, 1, 1))[j] * ax[k] for j, ax in enumerate((x, y, z))) for k in range(3)) for v in verts]
            self.put(put, tris, uv, paint(tex))

    def tube(self, points, radius, tex=RUST, sides=7):
        rings = []
        for i, p in enumerate(points):
            along = unit(add(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)], -1))
            a = unit(cross(along, (0.31, 0.2, 0.93)))
            b = cross(along, a)
            rings.append([add(add(p, a, radius * math.cos(2 * math.pi * k / sides)), b, radius * math.sin(2 * math.pi * k / sides)) for k in range(sides)])
        verts = [v for r in rings for v in r] + [points[0], points[-1]]
        tris = []
        for i in range(len(rings) - 1):
            for k in range(sides):
                a, b, c, d = i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + k, (i + 1) * sides + (k + 1) % sides
                tris += [(a, b, c), (b, d, c)]
        n = len(rings) * sides
        for k in range(sides):
            tris += [(n, (k + 1) % sides, k), (n + 1, n - sides + k, n - sides + (k + 1) % sides)]
        self.put(verts, tris, [(0, 0)] * len(verts), tex)

    def limb(self, a, b, piece, drop):
        """Places round a limb: f(share of the way from bone a to bone b, degrees round it) -> (point on the armor, outward, along). 0 degrees is outward from the body."""
        start, end = (place["to_model"](self.bones[n], (0, 0, 0)) for n in (a, b))
        along = unit(add(end, start, -1))
        side = (math.copysign(1, start[0]), 0, 0)
        out0 = unit(add(side, along, -dot(side, along)))
        front = cross(along, out0)
        front = front if front[1] > 0 else tuple(-q for q in front)

        def f(share, degrees):
            t = math.radians(degrees)
            out = add(tuple(math.cos(t) * q for q in out0), front, math.sin(t))
            return self.surface(piece, add(start, add(end, start, -1), share), out, drop), out, along
        return f

    def band(self, f, share, turn, width=2.2, thick=0.5, tex=LEATHER, steps=10, lift=0.3):
        """A strap round a limb, pulled over the armor."""
        spots = [f(share, turn[0] + (turn[1] - turn[0]) * i / steps) for i in range(steps + 1)]
        verts, tris = [], []
        for p, out, along in spots:
            verts += [add(add(p, out, lift), along, -width / 2), add(add(p, out, lift + thick), along, -width / 2), add(add(p, out, lift + thick), along, width / 2), add(add(p, out, lift), along, width / 2)]
        for i in range(steps):
            for k in range(4):
                a, b, c, d = 4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4
                tris += [(a, b, c), (b, d, c), (a, c, b), (b, c, d)]
        self.put(verts, tris, [(0, 0)] * len(verts), tex)


SHELL, BOX = "ammo/shotgunshell/shotgunshellammo.nif", "ammo/shotgunshell/shotgunshellbox.nif"
CONE, LIGHT = "setdressing/construction/trafficcone01.nif", "setdressing/trafficlights/trafficlightpart01.nif"
WHEEL, GRILLE = "setdressing/autoparts/autopartsteeringwheel01.nif", "setdressing/autoparts/autopartchromegrill01.nif"
CAR, PIN, BALL = "props/toycar.nif", "setdressing/sportsequipment/bowlingpin01.nif", "setdressing/sportsequipment/bowlingball01.nif"
KETTLE, PAN, GLOBE = ("setdressing/playerhouse_ruin/playerhouse_ruin_%s01.nif" % n for n in ("teakettle", "cakepan", "globe_"))
GLOVE, BASEBALL = "props/baseballglove.nif", "props/baseball.nif"


def guns(suit, paint, forward, grow):
    """The torso with its head-height shotguns brought out in front of the cage, every gun painted."""
    group = {}
    for name, verts, *_ in suit.armor["Torso"]:
        if name in GUNS:
            group.setdefault(GUNS[name], []).extend(verts)
    middle = {g: tuple((min(v[k] for v in vs) + max(v[k] for v in vs)) / 2 for k in range(3)) for g, vs in group.items()}

    def change(name, verts, tex):
        g = GUNS.get(name)
        if not g:
            return verts, tex
        if g.startswith("head"):
            m, side = middle[g], 1 if g.endswith("r") else -1
            shift = (side * forward[0], forward[1], forward[2])
            verts = [tuple(m[k] + grow * (v[k] - m[k]) + shift[k] for k in range(3)) for v in verts]
        return verts, paint(tex)
    suit.wear("Torso", (), change)


def shells(suit, f, share, degrees, count, size=1.5):
    """A row of shells side by side round a limb, brass toward the hand, and the belt that holds them."""
    lo, hi = degrees
    suit.band(f, share, (lo - 14, hi + 14), 2.4, 0.5)
    for i in range(count):
        p, out, along = f(share, lo + (hi - lo) * i / (count - 1))
        suit.prop(SHELL, add(p, out, 1.5), tuple(-q for q in along), out, size, shapes=[0], paint=RED)
    suit.band(f, share, (lo - 14, hi + 14), 1.2, 0.35, lift=3.2)


def signal(suit):
    """The traffic light behind the left shoulder, against the flamingo, its lamps to the back where the player sees them."""
    at, up = (-16, -27, 148), unit((-.18, 0, 1))
    suit.prop(LIGHT, at, up, (0, 1, 0), LIGHT_SIZE)
    for k, rgb in ((1, (225, 40, 30)), (0, (240, 170, 30)), (-1, (50, 200, 90))):
        p = add(at, up, k * 11.3)
        suit.tube([add(p, (0, 1, 0), -1), add(p, (0, 1, 0), -4.6)], 3.3, rgb, 14)


def look_a(suit):
    """A, tidy: bare steel guns, one more piece of junk on every part."""
    guns(suit, lambda t: tint(t, (150, 152, 158), 1.8, 0.15), (3.5, 5, 1), 1.3)
    suit.wear("Helmet"), suit.wear("LeftLeg"), suit.wear("RightLeg"), suit.wear("BrickArm", BRICK + STREET), suit.wear("BladedArm", BLADE)
    left, right = suit.limb("LArm_ForeArm1", "LArm_Hand", "BrickArm", BRICK + STREET), suit.limb("RArm_ForeArm1", "RArm_Hand", "BladedArm", BLADE)
    for share in (0.32, 0.72):
        shells(suit, left, share, (-70, 70), 9)
    # the brace: three bars along the forearm, held by two rings, and the ball glove as its rest
    for d in (-50, 0, 50):
        pts = [add(*right(s, d)[:2], 2.0) for s in (0.05, 0.3, 0.6, 0.85)]
        suit.tube(pts + [add(pts[-1], right(0.85, d)[2], 7)], 0.75)
    for s in (0.2, 0.75):
        suit.tube([add(*right(s, d)[:2], 2.2) for d in range(-90, 91, 18)], 0.75)
    p, out, along = right(0.5, 0)
    suit.prop(GLOVE, add(p, out, 4.0), tuple(-q for q in along), out, 0.8)
    suit.prop(CAR, (0, -1, 156.5), (0, 0, 1), (1, 0, 0), 0.8, middle=(.5, .5, 0))                   # a toy car parked on the helmet's cage
    signal(suit)                         # behind the left shoulder, against the flamingo
    knee = suit.limb("LLeg_Thigh", "LLeg_Calf", "LeftLeg", ())
    suit.band(knee, 1.05, (-25, 95), 2.4, 0.5, lift=4.6)
    p, out, along = knee(1.05, 60)
    suit.prop(PIN, add(p, out, 2.5), tuple(-q for q in along), out, 0.85)
    shin = suit.limb("RLeg_Thigh", "RLeg_Calf", "RightLeg", ())
    p, out, along = shin(0.55, 65)
    suit.prop(KETTLE, add(p, out, 1.5), (0, 0, 1), out, 0.7, paint=lambda t: tint(t, (128, 124, 118), 0.75, 0.6))


def look_b(suit):
    """B, loud: guns painted safety orange with bare muzzles, two more pieces of junk on most parts."""
    guns(suit, lambda t: tint(t, (225, 92, 24), 2.0, 0.1), (3.5, 5, 1), 1.3)
    suit.wear("Helmet"), suit.wear("LeftLeg"), suit.wear("RightLeg"), suit.wear("BrickArm", BRICK), suit.wear("BladedArm", BLADE)
    left, right = suit.limb("LArm_ForeArm1", "LArm_Hand", "BrickArm", BRICK), suit.limb("RArm_ForeArm1", "RArm_Hand", "BladedArm", BLADE)
    shells(suit, left, 0.8, (-70, 70), 9)
    p, out, along = left(0.35, 0)                                                                   # a cake pan full of shells
    suit.prop(PAN, add(p, out, -1.5), out, along, 0.72, middle=(.5, .5, 0))
    side = cross(out, along)
    for i in range(5):
        for j in range(4):
            if (i, j) not in ((0, 0), (0, 3), (4, 0), (4, 3)):
                suit.prop(SHELL, add(add(add(p, out, 2.5), along, (i - 2) * 2.7), side, (j - 1.5) * 2.7), add(out, side, .15 * (i % 3 - 1)), along, 1.35, shapes=[0], paint=RED)
    # a steering wheel round the forearm like a gun shield, on two bars, and a chrome grille down the outside
    p, out, along = right(0.45, 0)
    side = cross(along, out)                                                                        # the grille lies flat: its long side down the arm, its face out
    suit.prop(GRILLE, add(p, out, 1.2), side, along, 0.36, stretch=(1, 1, 1.25))
    suit.prop(WHEEL, add(p, out, 5.0), out, along, 0.7)
    for d in (-1, 1):
        suit.tube([add(add(p, side, d * 5), out, -1), add(add(p, side, d * 5), out, 5)], 0.7)
    suit.prop(CONE, (0, -1, 154), (0, .05, 1), (0, 1, 0), 0.36, middle=(.5, .5, 0))                   # the cone as a party hat on the cage
    signal(suit)
    suit.prop(CAR, (-24, -4, 146), (-.5, 0, 1), (.2, 1, 0), 0.9, middle=(.5, .5, 0))
    knee = suit.limb("LLeg_Thigh", "LLeg_Calf", "LeftLeg", ())
    suit.band(knee, 1.05, (-25, 95), 2.4, 0.5, lift=4.6)
    p, out, along = knee(1.05, 60)
    suit.prop(PIN, add(p, out, 2.5), tuple(-q for q in along), out, 0.85)
    p, out, along = knee(1.05, 10)
    suit.prop(PIN, add(p, out, 2.5), tuple(-q for q in along), out, 0.85)
    shin = suit.limb("RLeg_Thigh", "RLeg_Calf", "RightLeg", ())
    p, out, along = shin(0.55, 65)
    suit.prop(KETTLE, add(p, out, 1.5), (0, 0, 1), out, 0.7, paint=lambda t: tint(t, (128, 124, 118), 0.75, 0.6))
    p, out, along = shin(1.2, 85)
    suit.prop(BALL, add(p, out, 2), (0, 0, 1), out, 0.45)


LIGHT_SIZE = 0.38


def now(suit):
    for piece in PIECES:
        suit.wear(piece)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out"), ap.add_argument("props")
    ap.add_argument("--look", default="A", choices=("now", "A", "B"))
    ap.add_argument("--view", default="front,fl,fr,back")
    ap.add_argument("--size", type=int, default=600)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--box")
    ap.add_argument("--suit", required=True), ap.add_argument("--skeleton", required=True)
    ap.add_argument("--root", action="append", default=[])
    args = ap.parse_args()
    suit = Suit(args)
    {"now": now, "A": look_a, "B": look_b}[args.look](suit)
    tris = suit.tris
    if args.box:
        b = [float(q) for q in args.box.split(",")]
        tris = [t for t in tris if all(b[2 * k] <= sum(v[k] for v in t[0]) / 3 <= b[2 * k + 1] for k in range(3))]
        mid, scale = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2), args.size * .95 / max(b[1] - b[0], b[5] - b[4])
    else:
        mid, scale = (0, -4, 84), args.size / 178
    views, jobs = args.view.split(","), []
    for name in views:
        r, w = os.pipe()
        if os.fork() == 0:
            os.close(r)
            with os.fdopen(w, "wb") as f:
                f.write(P["draw"](tris, name, args.size, (mid, mid[2], scale)))
            os._exit(0)
        os.close(w)
        jobs.append(os.fdopen(r, "rb"))
    pics, n = [j.read() for j in jobs], args.size
    cols = min(args.cols, len(pics))
    pics += [bytes(b"\x2a\x2d\x33" * (n * n))] * (-len(pics) % cols)
    sheet = b"".join(pic[y * n * 3:(y + 1) * n * 3] for row in range(0, len(pics), cols) for y in range(n) for pic in pics[row:row + cols])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (cols * n, len(pics) // cols * n), "-i", "-", "-frames:v", "1", args.out], input=sheet, check=True)
    print("drew", args.out)


if __name__ == "__main__":
    main()
