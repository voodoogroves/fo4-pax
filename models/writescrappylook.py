#!/usr/bin/env python3
"""Scrappy Raider's second look (docs/scrappy/sheet.md): the models writeleg.py makes, less the brick and the blade, with the shotguns out in front and more junk on every part. Standard library.

  python3 -I writescrappylook.py BASE MESHES SRC OUTDIR [--only Torso,...]

BASE: writeleg.py's Scrappy*.nif. MESHES: the build's extracted folder (skeleton, junk). SRC: the shells and the leather strap (build/scrappy-quick.sh).
`kit` places everything, a line or two each; mockup_scrappylook.py draws other choices. The mesh work is writejuggernaut.py's `write` and the straps are
writesappersuit.py's. The brick and the blade stay in writeleg.py for another suit (owner). Coordinates: X to the wearer's right, Y forward, Z up.
The output is derived from game files: keep it out of every repo.
"""
import argparse, math, os, runpy, struct, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sapper = runpy.run_path(os.path.join(HERE, "writesappersuit.py"))
jugg, strap, parts_of = sapper["jugg"], sapper["strap"], sapper["parts_of"]
write, save, place, Nif, block_of, shape_block = (jugg[k] for k in ("write", "save", "place", "Nif", "block_of", "shape_block"))
painter = runpy.run_path(os.path.join(HERE, "makescrappy.py"))
paint = painter["swap"]
cherry = runpy.run_path(os.path.join(HERE, "writecherrybomb.py"))        # its unlit glow, played on Cherry Bomb's lights
hat, sphere, ints, NODES, NODE_HEAD, SKINNED_FLAG = (cherry[k] for k in ("hat", "sphere", "ints", "NODES", "NODE_HEAD", "SKINNED_FLAG"))
GLOWS, GLOW_STRENGTH = ((1.0, .08, .04), (1.0, .68, .04), (.06, 1.0, .22)), 2.0      # red, amber, green
TILT = 10                                                  # degrees the traffic light leans forward (owner)
write.__globals__.update(swap=lambda strings: [s.replace("PAXJuggernaut", "PAXScrappyLook") for s in paint(strings)], PATCHES={})
M = runpy.run_path(os.path.join(HERE, "mockup_scrappylook.py"))
add, unit, dot, cross = (M[k] for k in ("add", "unit", "dot", "cross"))
PIECES = ("Torso", "Helmet", "BrickArm", "BrickArm_1st", "BladedArm", "BladedArm_1st", "LeftLeg", "RightLeg")
DROP = {"BladedArm": M["BLADE"], "BrickArm": M["BRICK"] + M["STREET"], "BladedArm_1st": ("PAXScrappy0:0", "PAXScrappy1:0", "PAXScrappy2:0"),
        "BrickArm_1st": ("PAXScrappy0:0", "PAXScrappy1:0", "PAXScrappy2:0")}
# the head-height shotguns: how far each moves (outward, forward, up) and how much bigger it gets on the same axes; its clamps go along.
# Thicker, not longer: 30% longer and 5 forward looked too long, and must not fill the first-person view (owner, 2026-12-30)
FORWARD, GROW = (1.5, 1.5, 1.0), (1.3, 1.0, 1.3)
MOVED = {**{k: v for k, v in M["GUNS"].items() if v.startswith("head")},
         "PAXScrappy25:0": "head r", "PAXScrappy26:0": "head r", "PAXScrappy27:0": "head l", "PAXScrappy28:0": "head l"}


def prepare(piece, path, out, bones):
    """writeleg.py's model with the dropped shapes emptied and the guns moved, ready for `write`."""
    nif = Nif(path)
    blocks, names = [bytes(block_of(nif, i)) for i in range(len(nif.blocks))], [b[0] for b in nif.blocks]
    at = {nif.av_object(i)[0]: i for i, n in enumerate(names) if n.endswith("TriShape")}
    for name in DROP.get(piece, ()):
        i = at[name]
        p = nif.av_object(i)[2] - nif.blocks[i][1]
        (label,), (flags,) = struct.unpack_from("<i", blocks[i]), struct.unpack_from("<I", blocks[i], 12)
        point = lambda x: ((x, 0.0, 0.0), bytes(4), (0, 0, 1), (1, 0, 0), (0, 1, 0))
        blocks[i] = shape_block(label, flags, [point(0.0), point(.01), point(.02)], [(0, 0, 0)], *struct.unpack_from("<3i", blocks[i], p + 16))      # one triangle with no area: draws nothing
    if piece == "Torso":
        posed = {s["name"]: s for s in place["posed"](path, bones)}
        for gun in ("head r", "head l"):
            mine = [n for n, g in MOVED.items() if g == gun]
            pts = [v for n in mine if n in M["GUNS"] for v in posed[n]["verts"]]
            mid = tuple((min(v[k] for v in pts) + max(v[k] for v in pts)) / 2 for k in range(3))
            shift = (FORWARD[0] * (1 if gun == "head r" else -1), *FORWARD[1:])
            for n in mine:
                i, chain = at[n], bones[posed[n]["bones"][0]]
                move = lambda v: place["to_bone"](chain, tuple(m + g * (x - m) + s for x, m, s, g in zip(place["to_model"](chain, v), mid, shift, GROW)))
                b, p = bytearray(blocks[i]), nif.av_object(i)[2] - nif.blocks[i][1]
                stride, (count,) = (struct.unpack_from("<Q", b, p + 28)[0] & 15) * 4, struct.unpack_from("<H", b, p + 40)
                skin = struct.unpack_from("<i", b, p + 16)[0]
                for v in range(count):
                    o = p + 46 + v * stride
                    struct.pack_into("<3e", b, o, *move(struct.unpack_from("<3e", b, o)))
                c = struct.unpack_from("<4f", b, p)
                struct.pack_into("<4f", b, p, *move(c[:3]), c[3] * max(GROW))
                blocks[i] = bytes(b)
                data = struct.unpack_from("<i", blocks[skin], 4)[0]
                d = bytearray(blocks[data])
                c = struct.unpack_from("<4f", d, 4)
                struct.pack_into("<4f", d, 4, *move(c[:3]), c[3] * max(GROW))
                blocks[data] = bytes(d)
    save(nif, blocks, names, list(nif.strings), out)


class Kit(M["Suit"]):
    """The mockup's placing functions, noting what is put where instead of drawing it."""

    def __init__(self, models, bones, folders, leather):
        self.bones, self.folders, self.leather, self.cache, self.on = bones, folders, leather, {}, {p: [] for p in models}
        self.armor, self.solid = {}, {}
        for piece, path in models.items():
            nif = Nif(path)
            self.solid[piece] = [dict(s, of=(nif, s["name"])) for s in place["posed"](path, bones) if len(s["tris"]) > 1]
            self.armor[piece] = [(s["name"], s["verts"], s["tris"], None, None) for s in self.solid[piece]]

    def go(self, piece, bone):
        self.piece, self.bone = piece, bone

    def read(self, path, posed=False):
        full = next(p for p in (path, *(os.path.join(f, "meshes", os.path.relpath(path, "meshes")) for f in self.folders)) if os.path.isfile(p))
        nif = Nif(full)
        for s in nif.shapes():
            yield s["name"], s["verts"], s["tris"], None, (nif, s["name"])

    props = ""

    def put(self, verts, tris, uv, of):
        shape = {"verts": verts, "tris": tris}
        if isinstance(of, tuple):
            shape["of"] = of
        else:                                              # a bar: the bare rust of the armor it sits on
            like = max((s for s in self.solid[self.piece] if s["name"].startswith(("Raider", "PA_Raider"))), key=lambda s: len(s["tris"]))
            shape["like"] = (0, (like, like["tris"]))
        self.on[self.piece].append(((0, (shape, tris)), self.bone))

    def belt(self, at, up, out, half, width=2.2, own=True):
        """Leather pulled tight over the armor and whatever was put on this piece so far."""
        under = self.solid[self.piece] + ([s for (_, (s, _)), b in self.on[self.piece] if b == self.bone and "strap" not in s] if own else [])
        self.on[self.piece].append((strap(self.leather, under, at, up, out, half, width), self.bone))


def hull(points):
    """The convex outline of flat points, clockwise (up the left side, over the top to the right)."""
    points = sorted(set(points))

    def chain(row):
        out = []
        for p in row:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) >= (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]):
                out.pop()
            out.append(p)
        return out[:-1]
    return chain(points) + chain(points[::-1])


def left_arm(k, piece, rows=((0.32, -76, 58), (0.72, -70, 70))):
    """Two belts of nine shotgun shells, brass toward the hand. rows: how far down the arm, and the first and last shell's degrees round it (the upper arm has a
    hole past 70). The strap goes right round the end shells and down to the armor: laid from above it left the last one bare in first person (owner)."""
    k.go(piece, "LArm_ForeArm1")
    f = k.limb("LArm_ForeArm1", "LArm_Hand", piece, ())
    ends = [place["to_model"](k.bones[n], (0, 0, 0)) for n in ("LArm_ForeArm1", "LArm_Hand")]
    for share, first, last in rows:
        middle = tuple(p + (q - p) * share for p, q in zip(*ends))
        spots = [f(share, first + (last - first) * i / 8) for i in range(9)]
        far = [dot(add(p, middle, -1), out) for p, out, _ in spots]
        far = [max(r, min(far[max(i - 1, 0)], far[min(i + 1, 8)])) for i, r in enumerate(far)]      # no shell sinks into a dip between its neighbors
        if min(far) < 5:
            raise SystemExit("FAIL: a shell on %s has no armor under it" % piece)
        _, top, along = f(share, 0)
        side = cross(along, top)
        flat = lambda v: (dot(add(v, middle, -1), side), dot(add(v, middle, -1), top))
        round_them = []
        for r, (_, out, _) in zip(far, spots):
            at = add(middle, out, r + 1.2)
            k.prop(M["SHELL"], at, tuple(-q for q in along), out, 1.5, shapes=[0])
            off = [add(v, at, -1) for v in k.on[piece][-1][0][1][0]["verts"]]
            case = max(math.sqrt(max(0.0, dot(v, v) - dot(v, along) ** 2)) for v in off if dot(v, along) < 0)      # the red end: the brass rim is wider
            x, z = flat(at)
            round_them += [(x + case * math.cos(a), z + case * math.sin(a)) for a in (math.tau * n / 16 for n in range(16))]
        line = hull(round_them)
        gap = max(range(len(line)), key=lambda n: math.dist(line[n - 1], line[n]) if line[n][1] + line[n - 1][1] < 2 * max(z for _, z in line) - 8 else 0)      # under the arm
        line = line[gap:] + line[:gap]
        tails = []
        for degrees, r in ((first - 24, far[0]), (last + 24, far[-1])):
            p, out, _ = f(share, degrees)
            seat = dot(add(p, middle, -1), out)
            tails.append(flat(add(middle, out, seat if seat > 5 else r - 1)))
        if tails[0][0] > tails[1][0]:
            tails.reverse()
        k.on[piece].append((strap(k.leather, [], middle, along, top, 0, 1.7, taut=[tails[0]] + line + [tails[1]]), k.bone))


def right_arm(k, piece, share=0.45, wheel=0.7, grille=0.36):
    """A chrome car grille down the forearm and a steering wheel on two posts over it."""
    k.go(piece, "RArm_ForeArm1")
    f = k.limb("RArm_ForeArm1", "RArm_Hand", piece, ())
    p, out, along = f(share, 0)
    side = cross(along, out)
    k.prop(M["GRILLE"], add(p, out, 0.9), side, along, grille, stretch=(1, 1, 1.25))
    for d in (-25 * grille, 25 * grille):
        k.belt(add(add(p, along, d), out, -4), along, out, 9, 2.0)
    for d in (-1, 1):
        k.tube([add(add(p, side, d * 3.4), out, -2), add(add(p, side, d * 3.4), out, 5.2)], 0.8)
    k.prop(M["WHEEL"], add(p, out, 5.2), out, along, wheel)


def lenses(light, out):
    """The placed traffic light's three lens discs, a hair in front of the painted ones: (points, triangles) each, facing `out`."""
    nif, name = light["of"]
    uv = [struct.unpack_from("<2e", r, 8) for r in jugg["shape_data"](nif, name)["vertices"]]
    found = []
    for middle, _ in painter["LENSES"]:
        tris = [t for t in light["tris"] if all(math.dist(uv[i], middle) < painter["RADIUS"] for i in t)]
        if len(tris) != 8:
            raise SystemExit("FAIL: a lens is not the eight triangles expected")
        used = sorted({i for t in tris for i in t})
        pts = [add(light["verts"][i], out, 0.12) for i in used]
        faces = []
        for t in tris:
            a, b, c = (used.index(i) for i in t)
            n = cross(tuple(x - y for x, y in zip(pts[b], pts[a])), tuple(x - y for x, y in zip(pts[c], pts[a])))
            faces.append((a, b, c) if dot(n, out) > 0 else (a, c, b))
        found.append((pts, faces))
    return found


def light_up(path, out, found, bone, bones):
    """The model again, with each lens as a shape that ignores the lighting (writecherrybomb.py's add_glow, one color each)."""
    nif = Nif(path)
    blocks, names, strings = [bytes(block_of(nif, i)) for i in range(len(nif.blocks))], [b[0] for b in nif.blocks], list(nif.strings)
    flags = struct.unpack_from("<I", blocks[next(i for i, n in enumerate(names) if n.endswith("TriShape"))], 12)[0]
    node = next(i for i, n in enumerate(names) if n in NODES and nif.av_object(i)[0] == bone)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    added = []
    for number, ((pts, faces), color) in enumerate(zip(found, GLOWS)):
        hat["glow_shader"].__globals__.update(GLOW=color, GLOW_STRENGTH=GLOW_STRENGTH)
        shader = bytearray(hat["glow_shader"](string("")))
        f1, f2 = struct.unpack_from("<2I", shader, 12)
        struct.pack_into("<2I", shader, 12, f1 | SKINNED_FLAG, f2 & ~hat["VERTEX_COLOURS"])
        verts = [(place["to_bone"](bones[bone], p), bytes(4), (0, 0, 1), (1, 0, 0), (0, 1, 0)) for p in pts]
        at = len(blocks)
        for kind, block in (("BSTriShape", shape_block(string("PAXTrafficLens:%d" % number), flags, verts, faces, at + 1, at + 3, -1)),
                            ("BSSkin::Instance", ints(0, at + 2) + struct.pack("<I", 1) + ints(node) + struct.pack("<I", 0)),
                            ("BSSkin::BoneData", struct.pack("<I17f", 1, *sphere([v[0] for v in verts]), 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)),
                            ("BSEffectShaderProperty", bytes(shader))):
            names.append(kind)
            blocks.append(block)
        added.append(at)
    root = blocks[0]
    at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
    count = struct.unpack_from("<I", root, at)[0]
    if len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:at] + struct.pack("<I", count + len(added)) + root[at + 4:] + ints(*added)
    save(nif, blocks, names, strings, out)
    if [s["name"] for s in Nif(out).shapes()][-3:] != ["PAXTrafficLens:%d" % n for n in range(3)]:
        raise SystemExit("FAIL: the lenses do not read back")


def kit(k):
    k.go("Torso", "Tank_Armor")                            # behind the left shoulder, across from the flamingo; its lamps to the back, where the player sees them
    at, up = (-15, -28.5, 139), unit((-.18, math.tan(math.radians(TILT)), 1))           # its top well under the flamingo's head (owner)
    ahead = unit(tuple(f - up[1] * u for f, u in zip((0, 1, 0), up)))
    k.prop(M["LIGHT"], at, up, ahead, 0.38)
    k.lenses = lenses(k.on["Torso"][-1][0][1][0], tuple(-q for q in ahead))
    for x in (-15.5, -10.5):                                # two bars down to the back plate
        k.tube([(x, -27.5, 129), (x + 1, -26, 124), (x + 2, -22, 119)], 0.9)
    k.go("Helmet", "HEAD")                                 # a toy car parked on the helmet
    top = max(v[2] for s in k.solid["Helmet"] for v in s["verts"] if abs(v[0]) < 3 and abs(v[1] + 1) < 6)
    k.prop(M["CAR"], (0, -1, top - 0.4), (0, 0, 1), (1, 0, 0), 0.8, middle=(.5, .5, 0))
    k.belt((0, -1, top - 3), (0, 1, 0), (0, 0, 1), 7.5, 1.6)
    left_arm(k, "BrickArm"), left_arm(k, "BrickArm_1st", ((0.2, -70, 70), (0.52, -70, 70)))      # the first-person arms are shorter
    right_arm(k, "BladedArm"), right_arm(k, "BladedArm_1st", 0.36, 0.5, 0.24)      # and a smaller wheel, to keep it out of the view
    k.go("LeftLeg", "LLeg_Thigh")
    f = k.limb("LLeg_Thigh", "LLeg_Calf", "LeftLeg", ())
    p, out, along = f(0.78, 15)
    k.prop(M["PIN"], add(p, out, 2.2), tuple(-q for q in along), out, 0.8)
    for d in (-6, 5):
        k.belt(add(add(p, along, d), out, -4), along, out, 9, 2.0)
    k.go("RightLeg", "RLeg_Thigh")
    f = k.limb("RLeg_Thigh", "RLeg_Calf", "RightLeg", ())
    p, out, along = f(0.5, 60)
    k.prop(M["KETTLE"], add(p, out, 2.2), (0, 0, 1), out, 0.7)
    k.belt(add(p, out, -4), (0, 0, 1), out, 10, 2.0)
    return k.on


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base"), ap.add_argument("meshes"), ap.add_argument("src"), ap.add_argument("outdir")
    ap.add_argument("--only", default=",".join(PIECES))
    args = ap.parse_args()
    bones = place["skeleton"](os.path.join(args.meshes, "meshes/actors/powerarmor/characterassets/skeleton.nif"))
    leather = parts_of(os.path.join(args.src, "meshes"), sapper["LEFT_LEG"], (4,))[0]
    with tempfile.TemporaryDirectory() as tmp:
        models = {p: os.path.join(tmp, p + ".nif") for p in PIECES}
        for p in PIECES:
            prepare(p, os.path.join(args.base, "Scrappy%s.nif" % p), models[p], bones)
        k = Kit(models, bones, (args.src, args.meshes), leather)
        on = kit(k)
        for p in args.only.split(","):
            out = os.path.join(args.outdir, "Scrappy%s.nif" % p)
            dark = os.path.join(tmp, "dark.nif") if p == "Torso" else out
            write("Scrappy" + p, models[p], dark, on[p], [], bones)
            if p == "Torso":
                light_up(dark, out, k.lenses, "Tank_Armor", bones)


if __name__ == "__main__":
    main()
