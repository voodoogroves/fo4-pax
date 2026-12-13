#!/usr/bin/env python3
"""Make chrome versions of two game textures that keep their detail. Standard library.

  python3 -I makechrome.py EXTRACTED OUTDIR

EXTRACTED holds textures/actors/sentrybot/shoulderlauncher_{d,s}.dds (the sentry's shoulder launcher), textures/dlc04/clothes/nukaspacegirl/
nukaspacegirl_helmet_d.dds (the Nuka-Girl helmet ring) and materials/vehicles/automotive/sportscar02.bgsm (the car's chrome material).
Writes OUTDIR/Textures/PAX/CherryChrome{Launcher,Ring}_{d,s}.dds and OUTDIR/Materials/PAX/CherryChrome{Launcher,Ring}.bgsm: the car's
material with its diffuse and specular swapped for ours (the normal map stays the vanilla one, so panel lines and rivets keep their relief).
The diffuse is a dark chrome grey plus the original's light and dark detail (so lines show), with the original kept where it is nearly
black (the launcher's three holes); the specular is full, with the original's gloss only slightly shaping it.
The output is derived from game files: keep it out of every repo.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work"))     # work/bc.py is not needed here; the decoders are below
GREY = (52, 53, 57)          # the car's chrome diffuse is a dark grey (the reflection does the rest)
DETAIL = 1.0                 # how much of the original's light and dark shows through
HOLE = 18                    # a diffuse darker than this is kept as it was (holes, black rubber)
ORIG = {"Launcher": ("Actors/SentryBot/ShoulderLauncher_n.dds", 512), "Ring": ("DLC04/Clothes/NukaSpaceGirl/NukaSpaceGirl_Helmet_n.dds", 1024)}


def c565(v):
    return ((v >> 11 & 31) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31)


def bc1_block(d, o):
    c0, c1, idx = struct.unpack_from("<HHI", d, o)
    a, b = c565(c0), c565(c1)
    p = [a, b, tuple((2 * a[i] + b[i]) // 3 for i in range(3)), tuple((a[i] + 2 * b[i]) // 3 for i in range(3))] if c0 > c1 \
        else [a, b, tuple((a[i] + b[i]) // 2 for i in range(3)), (0, 0, 0)]
    return [p[idx >> (2 * k) & 3] for k in range(16)]


def bc4_block(b):
    a0, a1 = b[0], b[1]
    idx = int.from_bytes(b[2:8], "little")
    p = [a0, a1] + ([(6 - i) * a0 // 7 + (i + 1) * a1 // 7 for i in range(6)] if a0 > a1
                    else [(4 - i) * a0 // 5 + (i + 1) * a1 // 5 for i in range(4)] + [0, 255])
    return [p[idx >> (3 * k) & 7] for k in range(16)]


def decode(d, size, fmt):
    """Mip 0 of a DX10 texture as rows of (r, g, b) for BC1/BC3 (71, 77) or of (r, g, 0) for BC5 (83)."""
    n = size // 4
    img = [[None] * size for _ in range(size)]
    step = {71: 8, 77: 16, 83: 16}[fmt]
    for by in range(n):
        for bx in range(n):
            o = 148 + (by * n + bx) * step
            if fmt == 83:
                r, g = bc4_block(d[o:o + 8]), bc4_block(d[o + 8:o + 16])
                px = [(r[k], g[k], 0) for k in range(16)]
            else:
                px = bc1_block(d, o + (8 if fmt == 77 else 0))
            for k in range(16):
                img[by * 4 + k // 4][bx * 4 + k % 4] = px[k]
    return img


def encode_bc4(v):
    hi, lo = max(v), min(v)
    if hi == lo:
        return bytes((hi, lo)) + bytes(6)
    pal = [hi, lo] + [((6 - i) * hi + (i + 1) * lo) // 7 for i in range(6)] + [0, 255]
    idx = 0
    for k in range(16):
        best = min(range(8), key=lambda i: abs(pal[i] - v[k]))
        idx |= best << (3 * k)
    return bytes((hi, lo)) + idx.to_bytes(6, "little")


def mips(img, size):
    """Box-filtered levels from `size` down to 1 pixel; each level is a square list of rows of tuples."""
    levels = [img]
    while len(levels[-1]) > 1:
        a, n = levels[-1], len(levels[-1]) // 2
        levels.append([[tuple((a[2 * y][2 * x][c] + a[2 * y][2 * x + 1][c] + a[2 * y + 1][2 * x][c] + a[2 * y + 1][2 * x + 1][c]) // 4
                              for c in range(len(a[0][0]))) for x in range(n)] for y in range(n)])
    return levels


def write_bgra(path, template, img):
    """An uncompressed B8G8R8A8 DX10 texture with a full mip chain, using the vanilla palette's header as the template."""
    size = len(img)
    head = bytearray(template[:148])
    levels = mips(img, size)
    struct.pack_into("<III", head, 12, size, size, size * 4)                  # height, width, pitch
    struct.pack_into("<I", head, 28, len(levels))
    body = b"".join(bytes(c for row in lvl for (r, g, b) in row for c in (b, g, r, 255)) for lvl in levels)
    open(path, "wb").write(bytes(head) + body)


def write_bc5(path, template, img):
    """A BC5 DX10 texture (red and green channels of `img`) with a full mip chain; `template` is a vanilla BC5 file's header."""
    size = len(img)
    head = bytearray(template[:148])
    out = bytearray()
    levels = mips(img, size)
    for lvl in levels:
        n = len(lvl)
        w = max(4, n)
        for by in range(w // 4):
            for bx in range(w // 4):
                px = [lvl[min(n - 1, by * 4 + k // 4)][min(n - 1, bx * 4 + k % 4)] for k in range(16)]
                out += encode_bc4([p[0] for p in px]) + encode_bc4([p[1] for p in px])
    struct.pack_into("<I", head, 28, len(levels))
    open(path, "wb").write(bytes(head) + bytes(out))


def chrome(diffuse, spec):
    """(chrome diffuse, chrome specular) from the original diffuse rows and the original specular rows (or None)."""
    size = len(diffuse)
    lum = [[(p[0] + p[1] + p[2]) // 3 for p in row] for row in diffuse]
    # local mean over a 33 x 33 window, by integral image
    r = 16
    integ = [[0] * (size + 1) for _ in range(size + 1)]
    for y in range(size):
        run = 0
        for x in range(size):
            run += lum[y][x]
            integ[y + 1][x + 1] = integ[y][x + 1] + run
    new_d, new_s = [], []
    for y in range(size):
        y0, y1 = max(0, y - r), min(size, y + r + 1)
        rd, rs = [], []
        for x in range(size):
            x0, x1 = max(0, x - r), min(size, x + r + 1)
            mean = (integ[y1][x1] - integ[y0][x1] - integ[y1][x0] + integ[y0][x0]) / ((y1 - y0) * (x1 - x0))
            if lum[y][x] < HOLE:                       # a hole or black rubber: as it was
                rd.append(diffuse[y][x])
                rs.append(spec[y][x] if spec else (0, 0, 0))
                continue
            t = (lum[y][x] - mean) * DETAIL
            rd.append(tuple(max(0, min(255, round(GREY[c] + t))) for c in range(3)))
            gloss = spec[y][x][1] if spec else 220
            rs.append((255, max(0, min(255, round(215 + (gloss - 128) * 0.25))), 0))
        new_d.append(rd)
        new_s.append(rs)
    return new_d, new_s


def main():
    root, out = sys.argv[1:3]
    os.makedirs(os.path.join(out, "Textures/PAX"), exist_ok=True)
    os.makedirs(os.path.join(out, "Materials/PAX"), exist_ok=True)
    rd = lambda p: open(os.path.join(root, p), "rb").read()
    palette = rd("textures/actors/powerarmor/pa_palette_d.dds")
    jobs = {"Launcher": ("textures/actors/sentrybot/shoulderlauncher_d.dds", "textures/actors/sentrybot/shoulderlauncher_s.dds", "Actors/SentryBot/ShoulderLauncher_n.dds"),
            "Ring": ("textures/dlc04/clothes/nukaspacegirl/nukaspacegirl_helmet_d.dds", None, "DLC04/Clothes/NukaSpaceGirl/NukaSpaceGirl_Helmet_n.dds")}
    bs_template = rd("textures/actors/sentrybot/shoulderlauncher_s.dds")
    car = rd("materials/vehicles/automotive/sportscar02.bgsm")
    for name, (dp, sp, normal) in jobs.items():
        dd = rd(dp)
        size = struct.unpack_from("<I", dd, 12)[0]
        diffuse = decode(dd, size, struct.unpack_from("<I", dd, 128)[0])
        spec = decode(rd(sp), size, 83) if sp else None
        new_d, new_s = chrome(diffuse, spec)
        if size != 512:                                    # the s template header is 512: patch width, height and linear size
            pass
        write_bgra(os.path.join(out, "Textures/PAX/CherryChrome%s_d.dds" % name), palette, new_d)
        head = bytearray(bs_template[:148])
        struct.pack_into("<III", head, 8, struct.unpack_from("<I", head, 8)[0], size, size)
        struct.pack_into("<I", head, 20, size * size)
        write_bc5(os.path.join(out, "Textures/PAX/CherryChrome%s_s.dds" % name), bytes(head), new_s)
        bgsm = car
        for old, new in (("Vehicles/Automotive/Sportscar02_d.dds", "PAX/CherryChrome%s_d.dds" % name),
                         ("Vehicles/Automotive/Sportscar02_n.dds", normal),
                         ("Vehicles/Automotive/Sportscar02_s.dds", "PAX/CherryChrome%s_s.dds" % name)):
            o = struct.pack("<I", len(old) + 1) + old.encode() + b"\0"
            if bgsm.count(o) != 1:
                raise SystemExit("FAIL: %s is not in the car material exactly once" % old)
            bgsm = bgsm.replace(o, struct.pack("<I", len(new) + 1) + new.encode() + b"\0")
        open(os.path.join(out, "Materials/PAX/CherryChrome%s.bgsm" % name), "wb").write(bgsm)
        print("wrote CherryChrome%s (%d px)" % (name, size))


if __name__ == "__main__":
    main()
