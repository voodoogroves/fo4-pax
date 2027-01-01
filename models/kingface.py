"""The King's face in three paints, to compare in the game (docs/king/crown.md): dirty ivory enamel, the same worn through to tarnished silver, and dirty chrome. For writeking.py.

The Disciples' own texture already paints the worn edges of the plates and their scratches (light, warm lines) and the dirt (dark patches): both are read from it.
The color is ours. The two with metal also get a shine texture (red: how much it mirrors, green: how smooth) and the car's chrome material. Standard library plus ffmpeg.
"""
import functools
import random
import struct
import subprocess

N, BOX = 1024, (72, 592, 336, 920)                         # the texture's size, and the square of it that holds the face
LOOKS = {"FaceIvory": False, "FaceWorn": True, "FaceChrome": True}      # name: does it mirror
IVORY, GRIME, CHIPPED, SILVER, TARNISH = (198, 190, 166), (84, 70, 50), (104, 86, 62), (80, 78, 74), (62, 48, 32)
mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
clamp = lambda v, lo=0.0, hi=1.0: max(lo, min(hi, v))


def noise(step, seed):
    """Smooth random values from 0 to 1, a new one every `step` points."""
    rng = random.Random(seed)
    grid = [[rng.random() for _ in range(N // step + 3)] for _ in range(N // step + 3)]

    def at(x, y):
        i, j, u, v = x // step, y // step, x % step / step, y % step / step
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (grid[j][i] * (1 - u) + grid[j][i + 1] * u) * (1 - v) + (grid[j + 1][i] * (1 - u) + grid[j + 1][i + 1] * u) * v
    return at


def read(path):
    """What the game's texture says of each point in the box: how light it is (1 = average), how much of a worn edge, how dirty."""
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-frames:v", "1", "-vf", "scale=%d:%d" % (N, N), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    x0, y0, x1, y1 = BOX
    points = [(x, y) for y in range(y0, y1) for x in range(x0, x1)]
    px = {(x, y): raw[3 * (y * N + x):3 * (y * N + x) + 3] for x, y in points}
    cx, cy, rx, ry = 204, 755, 100, 128                    # well inside the face: what is normal there
    inside = [p for p in points if ((p[0] - cx) / rx) ** 2 + ((p[1] - cy) / ry) ** 2 < 1]
    light = {p: (.3 * c[0] + .59 * c[1] + .11 * c[2]) for p, c in px.items()}
    warm = {p: ((c[0] + c[1]) / 2 - c[2]) * (light[p] > 0) for p, c in px.items()}
    rank = lambda d, q: sorted(d[p] for p in inside)[int(q * (len(inside) - 1))]
    mean, low, high, dark = rank(light, .5), rank(warm, .88), rank(warm, .97), rank(light, .04)
    edge = {p: clamp((warm[p] - low) / (high - low or 1)) * (light[p] > mean) for p in points}
    dirt = {p: clamp((mean * .92 - light[p]) / (mean * .92 - dark or 1)) for p in points}
    for _ in range(2):                                     # softened: the game's texture is blocky in the dark
        dirt = {(x, y): sum(dirt.get((x + a, y + b), dirt[x, y]) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9 for x, y in points}
    return points, {p: v / mean for p, v in light.items()}, edge, dirt


def spread(field, points, reach):
    """Each point's largest neighbor, falling off over `reach` points: thin lines grown into chips."""
    near = [(a, b, 1 - (a * a + b * b) ** .5 / (reach + 1)) for a in range(-reach, reach + 1) for b in range(-reach, reach + 1) if a * a + b * b <= reach * reach]
    out = dict.fromkeys(points, 0.0)
    for (x, y), v in field.items():
        if v > .05:
            for a, b, k in near:
                if v * k > out.get((x + a, y + b), 9):
                    out[x + a, y + b] = v * k
    return out


def painted(path):
    """{look: (color as N x N rgb bytes, shine as a dict of the box's points or None)}"""
    points, light, edge, dirt = read(path)
    grown, big, mid, fine = spread(edge, points, 3), noise(44, 1), noise(13, 2), noise(4, 3)
    color = {look: bytearray(bytes(round(c) for c in (SILVER if look == "FaceChrome" else IVORY)) * (N * N)) for look in LOOKS}
    shine = {look: {} for look, mirrors in LOOKS.items() if mirrors}
    for p in points:
        x, y = p
        b, m, f = big(x, y), mid(x, y), fine(x, y)
        shade, grime = clamp(light[p], .5, 1.5), clamp(.75 * dirt[p] + .9 * (b * .6 + m * .4 - .52))
        enamel = mix(tuple(c * (.74 + .26 * shade) for c in IVORY), GRIME, .62 * grime)
        tarnish = clamp(.55 * grime + 1.5 * (b * .5 + m * .35 + f * .15 - .5))
        silver = mix(tuple(c * (.55 + .45 * shade) for c in SILVER), TARNISH, .8 * tarnish)
        chip = max(grown[p] * 1.15, clamp(3 * (m * .65 + b * .35 - .80))) + .7 * (f - .5) * (grown[p] > .05)      # along the edges and scratches, and here and there a flake
        bare, rim = clamp((chip - .62) * 6), clamp((chip - .42) * 5)
        at = 3 * (y * N + x)
        put = lambda look, c: color[look].__setitem__(slice(at, at + 3), bytes(round(clamp(v, 0, 255)) for v in c))
        put("FaceIvory", mix(enamel, CHIPPED, .6 * edge[p]))
        put("FaceWorn", mix(mix(enamel, CHIPPED, .8 * rim), silver, bare))
        gleam = (round(245 - 120 * tarnish), round(212 - 95 * tarnish))
        shine["FaceWorn"][p] = tuple(round(a + (b_ - a) * bare) for a, b_ in zip((48, 105), gleam))
        soot = clamp(1.3 * grime + .25 * (m - .5))         # dirt on the chrome: dull, brown, and least on the rubbed edges
        soot *= 1 - .8 * edge[p]
        put("FaceChrome", mix(tuple(c * (.55 + .45 * shade) for c in SILVER), TARNISH, .75 * soot))
        shine["FaceChrome"][p] = round(250 - 165 * soot), round(215 - 110 * soot)
    return {look: (bytes(color[look]), shine.get(look)) for look in LOOKS}


def shine_file(points, encode):
    """A BC5 texture with mip levels from the box's points; the rest of it is plain. `encode` is makechrome.py's encode_bc4."""
    block = functools.lru_cache(None)(lambda v: encode(list(v)))
    plain = points[BOX[0], BOX[1]]
    level, n, out, count = points, N, [], 0
    while True:
        side = max(1, n // 4)
        empty = block((plain[0],) * 16) + block((plain[1],) * 16)
        data = bytearray(empty * (side * side))
        for bx, by in {(x // 4, y // 4) for x, y in level}:
            px = [level.get((bx * 4 + k % 4, by * 4 + k // 4), plain) for k in range(16)]
            i = (by * side + bx) * 16
            data[i:i + 16] = block(tuple(p[0] for p in px)) + block(tuple(p[1] for p in px))
        out.append(bytes(data))
        count += 1
        if n == 1:
            break
        half = {}
        for (x, y), v in level.items():
            half.setdefault((x // 2, y // 2), []).append(v)
        level, n = {p: tuple(sum(c) // len(v) for c in zip(*v)) for p, v in half.items()}, n // 2
    head = b"DDS " + struct.pack("<7I", 124, 0xA1007, N, N, len(out[0]), 0, count) + bytes(44) + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    return head + struct.pack("<5I", 83, 3, 0, 1, 0) + b"".join(out)
