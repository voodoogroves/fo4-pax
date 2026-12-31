#!/usr/bin/env python3
"""Mercury's own textures and materials: the game's Institute X-01 with the hoses dark gray and the bare metal chrome, and on the body the back's headline reading
"X01 - P4-10" and the chest's logo in color. Standard library plus ffmpeg.

  python3 -I models/makemercury.py SRC OUTDIR      # SRC holds the unpacked materials/ and textures/ (work/x01/src)

Only the blocks that change are written anew, so the rest of the texture keeps the game's quality. The letters are drawn here from strokes, on the same bent
line, in the same color. Derived from game files: keep the output out of every repo.
"""
import math
import multiprocessing
import os
import runpy
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
mk = runpy.run_path(os.path.join(HERE, "makekaiju.py"))
strings_of = runpy.run_path(os.path.join(HERE, "texpreview.py"))["strings_of"]
mc = runpy.run_path(os.path.join(HERE, "makechrome.py"))
HEADLINE = "X01 - P4-10"
FULL, HEAD = 2048, 148
X0, Y0, N = 1792, 896, 256                                 # the square that holds the lettering
START, CAP, STROKE, GAP, SPACE = 37, 20.5, 2.6, 5.0, 6.0   # along the line, letter height, half a stroke, between letters, a space
INK = (72, 66, 55)
line = lambda u: 53.5 - .06 * (u - START) - .00048 * (u - START) ** 2      # the headline's foot, measured on the game's texture
ring = lambda cx, cy, rx, ry, a, b, n=20: [(cx + rx * math.cos(math.radians(a + (b - a) * k / n)), cy + ry * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]
# Strokes in a letter's own box, height 1: (width, lines)
GLYPHS = {"X": (.80, [[(.10, .1), (.70, .9)], [(.70, .1), (.10, .9)]]), "0": (.80, [ring(.40, .5, .28, .38, 0, 360)]), "1": (.42, [[(.10, .76), (.28, .87), (.28, .1)]]),
          "-": (.40, [[(.10, .42), (.30, .42)]]), "P": (.74, [[(.13, .1), (.13, .88), (.36, .88)] + ring(.36, .66, .25, .22, 90, -90) + [(.13, .44)]]),
          "4": (.82, [[(.56, .1), (.56, .88), (.10, .32), (.74, .32)]])}


def headline():
    """How much ink lies on each point (u along the line, v down) of the turned square: {(u, v): 0 to 1}."""
    segments, u = [], START
    for ch in HEADLINE:
        if ch == " ":
            u += SPACE
            continue
        width, strokes = GLYPHS[ch]
        for s in strokes:
            pts = []
            for x, y in s:
                at = u + x * CAP
                pts.append((at, line(at) - y * CAP))
            segments += [(a, b) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > .01]
        u += width * CAP + GAP
    ink = {}
    for (ax, ay), (bx, by) in segments:
        for x in range(int(min(ax, bx) - 4), int(max(ax, bx) + 5)):
            for y in range(int(min(ay, by) - 4), int(max(ay, by) + 5)):
                k = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
                d = math.dist((x, y), (ax + k * (bx - ax), ay + k * (by - ay)))
                ink[x, y] = max(ink.get((x, y), 0), min(1, max(0, STROKE + .5 - d)))
    return ink, u


def lettered(path):
    """The lettering's square with the new headline, and which of its points changed."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-vf", "format=gbrp,crop=%d:%d:%d:%d" % (N, N, X0, Y0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    new, changed = bytearray(raw), set()
    spot = lambda u, v: (1920 + v - X0, 920 + 259 - u - Y0)       # turned a quarter: along the line is up the texture
    ink, end = headline()
    for u in range(START - 3, 206):                        # the old headline out: the clean plate just above it, moved down
        foot = round(line(u))
        for v in range(foot - 23, foot + 2):
            (x, y), (sx, sy) = spot(u, v), spot(u, v - 26)
            new[3 * (y * N + x):3 * (y * N + x) + 3] = raw[3 * (sy * N + sx):3 * (sy * N + sx) + 3]
            changed.add((x, y))
    for (u, v), k in ink.items():
        if k:
            x, y = spot(u, v)
            at = 3 * (y * N + x)
            new[at:at + 3] = bytes(round(a + (b - a) * k * .96) for a, b in zip(new[at:at + 3], INK))
            changed.add((x, y))
    print("headline from %d to %.0f along the line" % (START, end))
    return bytes(new), changed


LOGO = (448, 1664)                                         # the square that holds the chest's logo, which stands on its head in the texture
MIDDLE, PLAIN = (89, 117.2), 172                           # the ring's middle in that square, and how light the plate round it is
BLACK, GREEN, BLUE, YELLOW, RED = (24, 24, 26), (28, 98, 66), (28, 66, 122), (236, 180, 40), (200, 62, 38)      # the owner's picks, as in logo_x01.py


RED = tuple(round(c + .25 * (PLAIN - c)) for c in RED)      # a little faded, so the peace sign comes forward (owner)


def limbs(ink):
    """The color of every inked point, {(x, y): color}: the logo's separate shapes each get one. The raised arms are joined to the body in the game's mark:
    those are cut apart, and the cut (None) lies on the texture's 4 by 4 blocks, which can hold only two colors well."""
    solid, shapes = {p for p, k in ink.items() if k > .45}, []
    while solid:
        found, todo = set(), [solid.pop()]
        while todo:
            x, y = todo.pop()
            found.add((x, y))
            near = {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)} & solid
            solid -= near
            todo += near
        if len(found) > 12:
            shapes.append(found)
    colors, seen = {}, []
    for shape in shapes:
        cx, cy = (sum(p[k] for p in shape) / len(shape) - MIDDLE[k] for k in (0, 1))
        far = sum(math.dist(p, MIDDLE) for p in shape) / len(shape)
        if len(shape) > 700:
            color = BLUE
        elif far > 34:
            color = BLACK
        elif abs(cx) < 6:
            color = GREEN
        else:
            color = YELLOW if cy > 0 else GREEN
        seen.append(color)
        colors.update(dict.fromkeys(shape, color))
    if sorted(map(seen.count, (BLACK, GREEN, YELLOW, BLUE))) != [1, 2, 3, 5]:
        raise SystemExit("FAIL: the logo's shapes are not as expected: %s" % [(len(q), c) for q, c in zip(shapes, seen)])
    for x, y in [p for p, c in colors.items() if c == BLUE and p[1] > 127]:
        if not 82 <= x < 98:
            colors[x, y] = None if 80 <= x < 100 else RED
    whole = dict(colors)
    for p in ink:                                          # the soft edges go with the nearest shape
        if p not in colors:
            close = [(math.dist(p, q), q) for q in ((p[0] + a, p[1] + b) for a in range(-3, 4) for b in range(-3, 4)) if q in colors]
            whole[p] = colors[min(close)[1]] if close else BLACK
    return whole


def colored(path):
    """The logo's square with each limb in its color, at each stored size, as shrunk() gives them. The game's scratches and worn spots stay."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-vf", "format=gbrp,crop=%d:%d:%d:%d" % (N, N, *LOGO), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    new, ink = bytearray(raw), {}
    for y in range(68, 166):
        for x in range(40, 138):
            k = max(0, min(1, (PLAIN - 14 - sum(raw[3 * (y * N + x):][:3]) / 3) / (PLAIN - 14 - 66)))
            if k and math.dist((x, y), MIDDLE) < 47.5:
                ink[x, y] = k
    changed = limbs(ink)
    for (x, y) in changed:                                 # the plate with the logo taken off
        at = 3 * (y * N + x)
        new[at:at + 3] = bytes(max(0, min(255, round(c + ink[x, y] * (PLAIN - o)))) for c, o in zip(raw[at:at + 3], (73, 64, 57)))
    if not 1200 < len(changed) < 4000:
        raise SystemExit("FAIL: the logo is not where expected: %d points" % len(changed))
    print("logo colored: %d points" % len(changed))
    plate, n, cover = bytes(new), N, {p: {c: ink[p]} for p, c in changed.items() if c}
    while True:
        # A 4 by 4 block of the stored texture holds one limb's color and the plate's; a second limb's would bleed into it (the owner saw it). So each block
        # goes to one limb, at every size. The small head counts for more and the long ring for less, or the head would be the first to go.
        blocks, out = {}, bytearray(plate)
        for (x, y), shares in cover.items():
            block = blocks.setdefault((x // 4, y // 4), {})
            for c, k in shares.items():
                weight = .6 if c == BLACK else 2.5 if c == GREEN and (y + .5) * N / n > 134 else 1
                block[c] = block.get(c, 0) + k * weight
        for (x, y), shares in cover.items():
            block, at = blocks[x // 4, y // 4], 3 * (y * n + x)
            c = max(block, key=block.get)
            out[at:at + 3] = bytes(max(0, min(255, round(p + shares.get(c, 0) * (k - PLAIN)))) for p, k in zip(plate[at:at + 3], c))
        yield bytes(out), n, {(x * N // n, y * N // n) for x, y in cover} | set(changed)
        plate, n, big = halved(plate, n), n // 2, cover
        cover = {}
        for (x, y), shares in big.items():
            small = cover.setdefault((x // 2, y // 2), {})
            for c, k in shares.items():
                small[c] = small.get(c, 0) + k / 4


def halved(pic, n):
    return bytes((pic[3 * (2 * y * n + 2 * x) + k] + pic[3 * (2 * y * n + 2 * x + 1) + k] + pic[3 * ((2 * y + 1) * n + 2 * x) + k] + pic[3 * ((2 * y + 1) * n + 2 * x + 1) + k]) // 4
                 for y in range(n // 2) for x in range(n // 2) for k in range(3))


def shrunk(pic, changed):
    """The same picture at each stored size: (picture, its side, the points that changed at full size)."""
    n = N
    while True:
        yield pic, n, changed
        pic, n = halved(pic, n), n // 2


def grayed(block, red, lift):
    """A block of red hose in dark gray, `lift` lighter; one whose red is less than `red` times its green is no hose and stays. At the hose's edge only the
    red one of the block's two colors turns, or a thin red line is left."""
    c0, c1, bits = struct.unpack("<HHI", block)
    rgb = [((c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31) for c in (c0, c1)]
    whole = sum(c[0] for c in rgb) >= red * sum(c[1] for c in rgb)
    turn = [whole or c[0] > 40 and c[0] > 1.7 * c[1] for c in rgb]
    if not any(turn):
        return block
    out = []
    for c, old, yes in zip(rgb, (c0, c1), turn):
        l = round(max(0, min(255, 1.05 * (.3 * c[0] + .59 * c[1] + .11 * c[2]) + lift)) * 31 / 255)
        out.append(l << 11 | 2 * l << 5 | l if yes else old)
    four = c0 > c1                                         # which end is bigger says what kind of block it is: keep it
    if out[0] == out[1]:
        return struct.pack("<HHI", *out, 0)
    if (out[0] > out[1]) != four:
        out = out[::-1]
        bits ^= 0x55555555 if four else 0x55555555 & ~(bits >> 1)      # the three-color kind's middle and black stay
    return struct.pack("<HHI", *out, bits)


# The hoses on each sheet: x and y from, to; how red a block must be; how much lighter it gets. The helmet has two: a deep red one with rusty metal close by, and
# a thick brown one, where every block turns.
HOSES = {"body": [((1742, 0, 2048, 602), 1.12, 8), ((36, 1580, 352, 1872), 1.12, 8), ((1048, 1580, 1376, 1860), 1.12, 8)],
         "helmet": [((1104, 764, 1392, 1532), 1.5, 30), ((1636, 0, 2048, 792), 0, -18)]}
# The bare metal that goes chrome (owner), as boxes on each sheet at 1024: x and y from, to. In a box all of it goes but the white around it (and red hose).
# Left as they are: the eyes, the thin cables, the rivets, the lettering.
METAL = {"helmet": [(155, 0, 314, 142), (44, 40, 140, 156), (40, 285, 135, 398), (54, 170, 249, 277), (181, 301, 272, 388), (113, 380, 257, 524), (375, 378, 423, 421),
                    (421, 352, 472, 407), (706, 356, 800, 449), (788, 400, 956, 578), (0, 404, 122, 600), (818, 568, 986, 736), (986, 500, 1024, 1024), (104, 857, 289, 1024),
                    (640, 964, 807, 1024), (326, 704, 554, 813), (688, 466, 795, 743)],
         "body": [(0, 0, 202, 106), (520, 0, 710, 118), (722, 0, 785, 216), (0, 192, 62, 402), (609, 327, 653, 366), (673, 349, 728, 413), (683, 426, 708, 449), (683, 534, 708, 557),
                  (98, 446, 255, 671), (727, 464, 806, 537), (872, 479, 897, 509), (762, 554, 806, 599), (672, 570, 727, 634), (536, 572, 600, 636), (747, 606, 801, 661),
                  (649, 637, 792, 774), (9, 712, 56, 759), (749, 742, 857, 818), (532, 743, 576, 789), (124, 746, 170, 789), (0, 924, 108, 1024),
                  (186, 912, 208, 960), (487, 912, 513, 960)],
         "arm": [(448, 42, 509, 108), (625, 447, 691, 507), (671, 522, 758, 687)],
         "leg": [(180, 216, 233, 300), (354, 219, 408, 299), (552, 502, 932, 651), (464, 638, 571, 742)]}
CHROME, DETAIL = (58, 59, 63), .6                         # the color under the reflection, a little lighter than the car's; how much of the paint's own light and dark stays
MIRROR = "Shared/Cubemaps/mipblur_InstInterior.dds"       # what metal reflects: the same Institute room as the game's own material, whose picture is the dim one for paint
DIM = .48                                                  # that dim picture against this one, measured: the white's shine goes down by it, so the white reflects as before


def metal(path, piece):
    """The chrome's points at 1024, each with how light its patch of metal is on average: {(x, y): 0 to 255}."""
    n = 1024
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-vf", "format=gbrp,scale=%d:%d:flags=area" % (n, n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    at, light = lambda x, y: raw[3 * (y * n + x):3 * (y * n + x) + 3], {}
    for x0, y0, x1, y1 in METAL[piece]:
        inside = {(x, y) for x in range(x0, x1) for y in range(y0, y1)}
        paint = {(x, y) for x, y in inside if (lambda r, g, b: r + g + b >= 330 or r > 1.8 * g)(*at(x, y))}
        around = [p for p in paint if p[0] in (x0, x1 - 1) or p[1] in (y0, y1 - 1)]      # paint that reaches the box's edge; light spots inside are scratches
        out = set(around)
        while around:
            x, y = around.pop()
            for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if p in paint and p not in out:
                    out.add(p)
                    around.append(p)
        left, found = inside - out, set()
        while left:                                        # the box's big patches; the small ones are rivets and painted lines
            patch, todo = set(), [left.pop()]
            while todo:
                x, y = todo.pop()
                patch.add((x, y))
                near = {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)} & left
                left -= near
                todo += near
            found |= patch if len(patch) >= 100 else set()
        if len(found) < 100:
            raise SystemExit("FAIL: no metal in %s's box %s" % (piece, (x0, y0, x1, y1)))
        mean = sum(sum(at(x, y)) / 3 for x, y in found) / len(found)
        light.update(dict.fromkeys(found, mean))
    print("%s: chrome on %.1f%% of the sheet" % (piece, 100 * len(light) / n / n))
    return light


def bc4(v):
    """makechrome.py's encode_bc4, worked out instead of searched for: much of a sheet goes through here."""
    hi, lo = max(v), min(v)
    if hi == lo:
        return bytes((hi, lo)) + bytes(6)
    bits = 0
    for k in range(16):
        step = (14 * (hi - v[k]) + hi - lo) // (2 * (hi - lo))      # 0 is hi, 7 is lo
        bits |= (0 if step == 0 else 1 if step == 7 else step + 1) << 3 * k
    return bytes((hi, lo)) + bits.to_bytes(6, "little")


def whole_color(block, mean):
    """A color block that is all chrome: its two colors turn, and which point takes which stays."""
    c0, c1, bits = struct.unpack("<HHI", block)
    if c0 <= c1:                                           # the kind with black in it: point by point
        return None
    out = []
    for c in (c0, c1):
        t = max(-30, min(45, round(((((c >> 11) * 255 // 31) + ((c >> 5 & 63) * 255 // 63) + ((c & 31) * 255 // 31)) / 3 - mean) * DETAIL)))
        r, g, b = (v + t for v in CHROME)
        out.append(round(r * 31 / 255) << 11 | round(g * 63 / 255) << 5 | round(b * 31 / 255))
    if out[0] == out[1]:
        return struct.pack("<HHI", *out, 0)
    return struct.pack("<HHI", *out, bits) if out[0] > out[1] else struct.pack("<HHI", *out[::-1], bits ^ 0x55555555)


def whole_shine(block):
    """The same for a shine block: full strength, and the gloss follows the paint's own."""
    if block[0] < block[1]:
        return None
    hi, lo = (max(0, min(255, round(205 + (v - 100) * .25))) for v in block[:2])
    return bytes((255, 255)) + bytes(6) + bytes((hi, lo)) + (bytes(block[2:]) if hi > lo else bytes(6))


def chromed(color, shine, light):
    """A point whose light is INK_ON_CHROME is lettering, white and not chrome. The chrome put into a color texture (BC1, 2048) and a shine texture (BC5, 1024), block by block at every stored size."""
    color, shine, fine = bytearray(color), bytearray(mk["duller"](shine, DIM, 1)), shine
    levels = [None, light]                                 # the largest size takes its points from the next one
    while len(levels) < 9:                                 # down to 8 by 8
        half = {}
        for (x, y), v in levels[-1].items():
            half.setdefault((x // 2, y // 2), []).append(v)
        levels.append({p: INK_ON_CHROME if 2 * v.count(INK_ON_CHROME) >= len(v) else sum(x for x in v if x >= 0) / (len(v) - v.count(INK_ON_CHROME)) for p, v in half.items() if len(v) > 1})
    clamp = lambda v, lo=0, hi=255: max(lo, min(hi, round(v)))
    for data, first, step in ((color, 0, 8), (shine, 1, 16)):
        at = HEAD
        for level in range(first, 9):
            side, blocks = 2048 >> level, {}
            if level:
                for (x, y), v in levels[level].items():
                    blocks.setdefault((x // 4, y // 4), {})[y % 4 * 4 + x % 4] = v
            else:
                for (x, y), v in light.items():
                    k = y % 2 * 8 + x % 2 * 2
                    blocks.setdefault((x // 2, y // 2), {}).update({k: v, k + 1: v, k + 4: v, k + 5: v})
            for (bx, by), spots in blocks.items():
                i = at + (by * (side // 4) + bx) * step
                if len(spots) == 16 and len(set(spots.values())) == 1 and spots[0] != INK_ON_CHROME:      # all of it is one plate's chrome, as most are
                    whole = whole_color(data[i:i + 8], spots[0]) if step == 8 else whole_shine(fine[i + 8:i + 16])
                    if whole:
                        data[i:i + step] = whole
                        continue
                if step == 8:
                    px = mc["bc1_block"](data, i)
                    for k, mean in spots.items():
                        t = clamp((sum(px[k]) / 3 - mean) * DETAIL, -30, 45)
                        px[k] = LETTERS if mean == INK_ON_CHROME else tuple(c + t for c in CHROME)
                    data[i:i + 8] = mk["squeezed"](b"".join(bytes(p) for p in px), 4)[:8]
                else:
                    strong, gloss, was = mc["bc4_block"](data[i:i + 8]), mc["bc4_block"](data[i + 8:i + 16]), mc["bc4_block"](fine[i + 8:i + 16])
                    for k in (k for k, mean in spots.items() if mean != INK_ON_CHROME):
                        strong[k], gloss[k] = 255, clamp(205 + (was[k] - 100) * .25)
                    data[i:i + 16] = bc4(strong) + bc4(gloss)
            at += (side // 4) ** 2 * step
    return bytes(color), bytes(shine)


def sheet(src, piece):
    """A piece's texture with its hoses gray: (its path, the bytes)."""
    path = os.path.join(src, "textures/actors/powerarmor/x1%sinst_d.dds" % piece)
    data = open(path, "rb").read()
    if struct.unpack_from("<2I", data, 12) != (FULL, FULL) or data[84:88] != b"DX10" or struct.unpack_from("<I", data, 128)[0] != 71:
        raise SystemExit("FAIL: the %s texture is not as expected" % piece)
    new, start = bytearray(data), HEAD
    for level in range(10):
        side = FULL >> level
        for (x0, y0, x1, y1), red, lift in HOSES.get(piece, ()):
            for by in range((y0 >> level) // 4, -(-(y1 >> level) // 4)):
                for bx in range((x0 >> level) // 4, -(-(x1 >> level) // 4)):
                    i = start + (by * (side // 4) + bx) * 8
                    new[i:i + 8] = grayed(bytes(new[i:i + 8]), red, lift)
        start += (side // 4) ** 2 * 8
    print("%s: %d hose blocks grayed" % (piece, sum(data[i:i + 8] != new[i:i + 8] for i in range(HEAD, len(data), 8))))
    return path, new


PATCH = (908, 100, 1016, 184)                              # the dark square the game paints on the helmet's snout: x and y from, to, at 2048


def unpatched(data, first, step):
    """The snout's dark square gone (owner): the scratched white just below it copied over, at every stored size it shows in. `first`: 0 for 2048, 1 for 1024."""
    new, at = bytearray(data), HEAD
    for level in range(first, 7):
        side, (x0, y0), (x1, y1) = (FULL >> level) // 4, (v >> level + 2 for v in PATCH[:2]), (-(-v >> level + 2) for v in PATCH[2:])
        for y in range(y0, y1):
            to, by = at + (y * side + x0) * step, (y1 - y0) * side * step
            new[to:to + (x1 - x0) * step] = data[to + by:to + by + (x1 - x0) * step]
        at += side ** 2 * step
    return new


INK_ON_CHROME, LETTERS, PRINT = -1, (196, 194, 190), (966, 485, 1001, 575)      # lettering on chrome turns white, as dark on chrome cannot be read; where the back's lettering is, at 1024
INKED = 105                                                # as dark as this on a white plate is lettering, a rivet or a painted line: it stays, also on chrome


def saved(src, out, piece, path, new):
    """The sheet as it is, and once more for each of the two test sets with more chrome (mercuryplates.py); the helmet is the same on all."""
    light = metal(path, piece)
    written(src, out, piece, path, new, light, "Mercury")
    if piece == "helmet":
        return
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(out, "Textures/PAX2/Mercury%s_d.dds" % piece.capitalize()), "-frames:v", "1", "-vf", "format=gbrp,scale=1024:1024:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    fork, jobs = multiprocessing.get_context("fork"), []   # the sets have nothing to do with each other either
    for look, plates in runpy.run_path(os.path.join(HERE, "mercuryplates.py"))["chosen"](piece).items():
        more = dict(light)
        for plate in plates:
            tone = {p: sum(raw[3 * (p[1] * 1024 + p[0]):3 * (p[1] * 1024 + p[0]) + 3]) / 3 for p in plate if p not in light}
            mean = sum(tone.values()) / len(tone)
            more.update((p, mean) for p, v in tone.items() if v > INKED)
            if piece == "body":
                x0, y0, x1, y1 = PRINT
                more.update((p, INK_ON_CHROME if v < 135 else mean) for p, v in tone.items() if x0 <= p[0] < x1 and y0 <= p[1] < y1)
        jobs.append(fork.Process(target=written, args=(src, out, piece, path, new, more, look)))
        jobs[-1].start()
    for job in jobs:
        job.join()
    if any(job.exitcode for job in jobs):
        raise SystemExit("FAIL: the %s sheet's chrome sets were not made" % piece)


def written(src, out, piece, path, new, light, look):
    name = look + piece.capitalize()
    shine = open(path.replace("_d.dds", "_s.dds"), "rb").read()
    if struct.unpack_from("<2I", shine, 12) != (1024, 1024):
        raise SystemExit("FAIL: the %s shine texture is not as expected" % piece)
    if piece == "helmet":
        new, shine = unpatched(new, 0, 8), bytes(unpatched(shine, 1, 16))
    new, shine = chromed(new, shine, light)
    with open(os.path.join(out, "Textures/PAX2/%s_s.dds" % name), "wb") as f:
        f.write(shine)
    with open(os.path.join(out, "Textures/PAX2/%s_d.dds" % name), "wb") as f:
        f.write(new)
    bgsm = open(os.path.join(src, "materials/actors/powerarmor/x01%sinst.bgsm" % piece), "rb").read()
    with open(os.path.join(out, "Materials/PAX2/%s.bgsm" % name), "wb") as f:
        room = [k for k, s in enumerate(strings_of(bgsm)) if s.lower() == "shared/cubemaps/mipblur_instinterior_dialectric.dds"]
        if len(room) != 1:
            raise SystemExit("FAIL: the %s material does not reflect what was expected" % piece)
        f.write(mk["material"](bgsm, {0: "PAX2/%s_d.dds" % name, 2: "PAX2/%s_s.dds" % name, room[0]: MIRROR}, strings_of))


def body(src, out):
    path, new = sheet(src, "body")
    for (left, top), sizes in (((X0, Y0), shrunk(*lettered(path))), (LOGO, colored(path))):
        at = HEAD
        for level, (pic, n, changed) in zip(range(4), sizes):      # the four largest sizes; smaller ones cannot show it
            side = FULL >> level
            tile = mk["squeezed"](pic, n)
            for bx, by in {(x >> level + 2, y >> level + 2) for x, y in changed}:
                to = at + (((top >> level) // 4 + by) * (side // 4) + (left >> level) // 4 + bx) * 8
                new[to:to + 8] = tile[(by * (n // 4) + bx) * 8:][:8]
            at += (side // 4) ** 2 * 8
    saved(src, out, "body", path, new)


def other(src, out, piece):
    saved(src, out, piece, *sheet(src, piece))


def main():
    src, out = sys.argv[1:3]
    for d in ("Materials/PAX2", "Textures/PAX2"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    fork = multiprocessing.get_context("fork")             # the sheets have nothing to do with each other: all four at once
    jobs = [fork.Process(target=body, args=(src, out))] + [fork.Process(target=other, args=(src, out, piece)) for piece in ("helmet", "arm", "leg")]
    for job in jobs:
        job.start()
    for job in jobs:
        job.join()
    if any(job.exitcode for job in jobs):
        raise SystemExit("FAIL: a texture was not made")


if __name__ == "__main__":
    main()
