#!/usr/bin/env python3
"""Mercury's own body texture: the game's Institute X-01 with the back's headline reading "X01 - P4-10", the red hoses dark gray and the
chest's logo in color. Standard library plus ffmpeg.

  python3 -I models/makemercury.py SRC OUTDIR      # SRC holds the unpacked materials/ and textures/ (work/x01/src)

Only the blocks that change are written anew, so the rest of the texture keeps the game's quality. The letters are drawn here from strokes, on the same bent
line, in the same color. Derived from game files: keep the output out of every repo.
"""
import math
import os
import runpy
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
mk = runpy.run_path(os.path.join(HERE, "makekaiju.py"))
strings_of = runpy.run_path(os.path.join(HERE, "texpreview.py"))["strings_of"]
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


def grayed(block):
    """A block of red hose in dark gray."""
    c0, c1, bits = struct.unpack("<HHI", block)
    rgb = [((c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31) for c in (c0, c1)]
    r, g, _ = (sum(c[k] for c in rgb) for k in range(3))
    if r < 1.12 * g:
        return block
    out = []
    for c in rgb:
        l = min(255, 1.05 * (.3 * c[0] + .59 * c[1] + .11 * c[2]) + 8)
        out.append(round(l * 31 / 255) << 11 | round(l * 63 / 255) << 5 | round(l * 31 / 255))
    four = c0 > c1                                         # which end is bigger says what kind of block it is: keep it
    if out[0] == out[1]:
        return struct.pack("<HHI", *out, 0)
    if (out[0] > out[1]) != four:
        out = out[::-1]
        bits ^= 0x55555555 if four else 0x55555555 & ~(bits >> 1)      # the three-color kind's middle and black stay
    return struct.pack("<HHI", *out, bits)


HOSES = ((1742, 0, 2048, 602), (36, 1580, 352, 1872), (1048, 1580, 1376, 1860))      # the red areas of the sheet: x and y from, to


def main():
    src, out = sys.argv[1:3]
    path = os.path.join(src, "textures/actors/powerarmor/x1bodyinst_d.dds")
    data = open(path, "rb").read()
    if struct.unpack_from("<2I", data, 12) != (FULL, FULL) or data[84:88] != b"DX10" or struct.unpack_from("<I", data, 128)[0] != 71:
        raise SystemExit("FAIL: the body texture is not as expected")
    new, start = bytearray(data), HEAD
    for level in range(10):
        side = FULL >> level
        for x0, y0, x1, y1 in HOSES:
            for by in range((y0 >> level) // 4, -(-(y1 >> level) // 4)):
                for bx in range((x0 >> level) // 4, -(-(x1 >> level) // 4)):
                    i = start + (by * (side // 4) + bx) * 8
                    new[i:i + 8] = grayed(bytes(new[i:i + 8]))
        start += (side // 4) ** 2 * 8
    print("%d hose blocks grayed" % sum(data[i:i + 8] != new[i:i + 8] for i in range(HEAD, len(data), 8)))
    for (left, top), sizes in (((X0, Y0), shrunk(*lettered(path))), (LOGO, colored(path))):
        at = HEAD
        for level, (pic, n, changed) in zip(range(4), sizes):      # the four largest sizes; smaller ones cannot show it
            side = FULL >> level
            tile = mk["squeezed"](pic, n)
            for bx, by in {(x >> level + 2, y >> level + 2) for x, y in changed}:
                to = at + (((top >> level) // 4 + by) * (side // 4) + (left >> level) // 4 + bx) * 8
                new[to:to + 8] = tile[(by * (n // 4) + bx) * 8:][:8]
            at += (side // 4) ** 2 * 8
    for d in ("Materials/PAX2", "Textures/PAX2"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    with open(os.path.join(out, "Textures/PAX2/MercuryBody_d.dds"), "wb") as f:
        f.write(new)
    bgsm = open(os.path.join(src, "materials/actors/powerarmor/x01bodyinst.bgsm"), "rb").read()
    with open(os.path.join(out, "Materials/PAX2/MercuryBody.bgsm"), "wb") as f:
        f.write(mk["material"](bgsm, {0: "PAX2/MercuryBody_d.dds"}, strings_of))


if __name__ == "__main__":
    main()
