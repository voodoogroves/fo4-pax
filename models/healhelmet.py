#!/usr/bin/env python3
"""Clean the diver helmet's texture where its right-hand valve stood. Standard library.

  python3 -I healhelmet.py EXTRACTED OUTDIR

The game painted only a smear there (color and bumps), since the valve's stem always covered it; Pharos wears the helmet without the valve
(`without_valve` in mockup_pharosfull.py). A clean disc of the same dome is laid over it, its edge blended in, on every mip level. Only the blocks touched are
packed again; the rest stay byte for byte. The helmet's two sides share the texture, so both are cleaned.
EXTRACTED holds textures/dlc03/armor/divingsuit/divingsuithelmet_{d,n}.dds and materials/dlc03/armor/divingsuit/divingsuithelmet.bgsm. Writes
OUTDIR/Textures/PAX/PharosHelmet_{d,n}.dds and OUTDIR/Materials/PAX/PharosHelmet.bgsm. Derived from game files: keep it out of every repo.
"""
import math
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
chrome = runpy.run_path(os.path.join(HERE, "makechrome.py"))
renamed = runpy.run_path(os.path.join(HERE, "makepharos.py"))["renamed"]
SIZE, HEADER = 2048, 148
HOLE = (543.3, 734.0)                                    # the middle of the hole on the texture, in texels; its corners are 54 to 61 out
FULL, EDGE = 66.0, 92.0                                  # wholly replaced this far out, untouched beyond that
SOURCE = (-80, 176)                                       # from the hole to the clean disc: the best match all round the edge without bumps


def pack_bc1(px):
    """Sixteen colors as one BC1 block: its ends are the darkest and lightest along the colors' main spread."""
    mean = [sum(p[k] for p in px) / 16 for k in range(3)]
    axis = [1.0, 1.0, 1.0]
    for _ in range(8):
        axis = [sum((p[k] - mean[k]) * sum((p[j] - mean[j]) * axis[j] for j in range(3)) for p in px) for k in range(3)]
        size = math.sqrt(sum(x * x for x in axis))
        if size < 1e-6:
            axis = [1.0, 1.0, 1.0]
            break
        axis = [x / size for x in axis]
    order = sorted(px, key=lambda p: sum(p[k] * axis[k] for k in range(3)))
    to565 = lambda p: round(p[0] * 31 / 255) << 11 | round(p[1] * 63 / 255) << 5 | round(p[2] * 31 / 255)
    hi, lo = sorted((to565(order[-1]), to565(order[0])), reverse=True)
    if hi == lo:
        return struct.pack("<HHI", hi, lo, 0)
    ends = chrome["bc1_block"](struct.pack("<HHI", hi, lo, 0b11100100), 0)[:4]
    idx = 0
    for k, p in enumerate(px):
        idx |= min(range(4), key=lambda i: sum((ends[i][c] - p[c]) ** 2 for c in range(3))) << (2 * k)
    return struct.pack("<HHI", hi, lo, idx)


def heal(dds, step):
    """The texture with the disc laid over the hole. step: bytes a block, 8 for BC1 and 16 for BC5."""
    want = {8: 71, 16: 83}[step]
    if struct.unpack_from("<II", dds, 12) != (SIZE, SIZE) or struct.unpack_from("<I", dds, 128)[0] - want not in (0, 1):
        raise SystemExit("FAIL: the helmet's texture is not as expected")
    out, start, size = bytearray(dds), HEADER, SIZE
    while size >= 32:
        wide, share = size // 4, size / SIZE

        def block(bx, by):
            o = start + (by * wide + bx) * step
            if step == 8:
                return chrome["bc1_block"](dds, o)
            return list(zip(chrome["bc4_block"](dds[o:o + 8]), chrome["bc4_block"](dds[o + 8:o + 16])))
        cache = {}

        def texel(x, y):
            key = (x // 4, y // 4)
            if key not in cache:
                cache[key] = block(*key)
            return cache[key][y % 4 * 4 + x % 4]
        cx, cy, far = HOLE[0] * share, HOLE[1] * share, EDGE * share
        dx, dy = (round(s * share) for s in SOURCE)
        for by in range(int(cy - far) // 4, int(cy + far) // 4 + 1):
            for bx in range(int(cx - far) // 4, int(cx + far) // 4 + 1):
                px, touched = [], False
                for k in range(16):
                    x, y = bx * 4 + k % 4, by * 4 + k // 4
                    t = min(1.0, max(0.0, (EDGE - math.hypot(x + 0.5 - cx, y + 0.5 - cy) / share) / (EDGE - FULL)))
                    t = t * t * (3 - 2 * t)
                    old = texel(x, y)
                    if t > 0:
                        touched, new = True, texel(x + dx, y + dy)
                        old = tuple(round(a + (b - a) * t) for a, b in zip(old, new))
                    px.append(old)
                if touched:
                    o = start + (by * wide + bx) * step
                    out[o:o + step] = pack_bc1(px) if step == 8 else b"".join(chrome["encode_bc4"]([p[c] for p in px]) for c in (0, 1))
        start += wide * wide * step
        size //= 2
    return bytes(out)


def main():
    root, out = sys.argv[1:3]
    for d in ("Textures/PAX", "Materials/PAX"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    rd = lambda p: open(os.path.join(root, p), "rb").read()
    bgsm = rd("materials/dlc03/armor/divingsuit/divingsuithelmet.bgsm")
    for kind, step in (("d", 8), ("n", 16)):
        dds = rd("textures/dlc03/armor/divingsuit/divingsuithelmet_%s.dds" % kind)
        new = heal(dds, step)
        with open(os.path.join(out, "Textures/PAX/PharosHelmet_%s.dds" % kind), "wb") as f:
            f.write(new)
        bgsm = renamed(bgsm, "DLC03/Armor/DivingSuit/DivingSuithelmet_%s.dds" % kind, "PAX/PharosHelmet_%s.dds" % kind)
        print("PharosHelmet_%s.dds: %d of %d blocks changed" % (kind, sum(dds[i:i + step] != new[i:i + step] for i in range(HEADER, len(dds), step)), (len(dds) - HEADER) // step))
    with open(os.path.join(out, "Materials/PAX/PharosHelmet.bgsm"), "wb") as f:
        f.write(bgsm)


if __name__ == "__main__":
    main()
