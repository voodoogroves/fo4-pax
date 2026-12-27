#!/usr/bin/env python3
"""Make Kaiju's paint files: the rusted army-green T-45, the rusted robot plates, and plain rust and venom sheets for the parts we make. Standard library plus ffmpeg.

  python3 -I makekaiju.py SOURCES OUTDIR

SOURCES holds the vanilla materials/ and textures/ (work/kaiju/src). The colors are the mockup's (kaijupaint.py), painted at SIZE. Writes OUTDIR/Materials/PAX/Kaiju*.bgsm
and OUTDIR/Textures/PAX/Kaiju*.dds, the painted ones compressed as BC1 (`squeezed`), about 0.7 MB each. The T-45's materials lose their palette: the color
is in the texture. Derived from game files: keep the output out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 1024
PAINTED = {"actors/powerarmor/t45%s01" % k: "KaijuT45%s" % k for k in ("arm", "body", "leg", "helmet")}
PAINTED["actors/robot/wastelandrobotkit"] = "KaijuPlates"
STRINGS, PALETTE_FLAG, MIRROR = 63, 62, 57                             # where a material's texture names start, and its "color comes from the palette" switch


def squeezed(rgb, w):
    """One mip level as BC1: a block's two colors are its extremes along its widest channel, pulled in a little, and each texel takes the nearest of the four shades."""
    out, row = bytearray(), 3 * w
    for y in range(0, w, 4):
        lines = [rgb[min(y + k, w - 1) * row:(min(y + k, w - 1) + 1) * row] for k in range(4)]
        for x in range(0, w, 4):
            if w >= 4:
                raw = b"".join(line[3 * x:3 * x + 12] for line in lines)
            else:
                raw = b"".join(line[3 * min(i, w - 1):3 * min(i, w - 1) + 3] for line in lines for i in range(4))
            r, g, b = raw[0::3], raw[1::3], raw[2::3]
            wide = max((r, g, b), key=lambda c: max(c) - min(c))
            hi, lo = wide.index(max(wide)), wide.index(min(wide))
            ends = []
            for p, q in ((hi, lo), (lo, hi)):
                c = [(15 * s[p] + s[q]) / 16 for s in (r, g, b)]
                ends.append(round(c[0] * 31 / 255) << 11 | round(c[1] * 63 / 255) << 5 | round(c[2] * 31 / 255))
            c0, c1 = max(ends), min(ends)
            if c0 == c1:
                out += struct.pack("<HHI", c0, c1, 0)
                continue
            (r0, g0, b0), (r1, g1, b1) = (((c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31) for c in (c0, c1))
            dr, dg, db = r1 - r0, g1 - g0, b1 - b0
            k = 3 / (dr * dr + dg * dg + db * db)
            base, bits = (r0 * dr + g0 * dg + b0 * db) * k - .5, 0
            for i in range(16):
                step = int(r[i] * dr * k + g[i] * dg * k + b[i] * db * k - base)
                bits |= (0, 2, 3, 1)[0 if step < 0 else 3 if step > 3 else step] << 2 * i
            out += struct.pack("<HHI", c0, c1, bits)
    return bytes(out)


def dds(rgb, n, small=True):
    """A texture with mip levels from n x n rgb bytes: BC1, or uncompressed B8G8R8A8."""
    levels, w = [], n
    while True:
        if small:
            levels.append(squeezed(rgb, w))
        else:
            out = bytearray(b"\xff" * (w * w * 4))
            out[0::4], out[1::4], out[2::4] = rgb[2::3], rgb[1::3], rgb[0::3]
            levels.append(bytes(out))
        if w == 1:
            break
        half = bytearray((w // 2) ** 2 * 3)
        for y in range(w // 2):
            a, b = rgb[6 * w * y:6 * w * y + 3 * w], rgb[6 * w * y + 3 * w:6 * w * y + 6 * w]
            for c in range(3):
                half[y * (w // 2) * 3 + c:(y + 1) * (w // 2) * 3:3] = bytes((p + q + s + u) >> 2 for p, q, s, u in zip(a[c::6], a[c + 3::6], b[c::6], b[c + 3::6]))
        rgb, w = bytes(half), w // 2
    head = b"DDS " + struct.pack("<7I", 124, 0xA1007 if small else 0x2100F, n, n, len(levels[0]) if small else n * 4, 0, len(levels)) + bytes(44) + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    return head + struct.pack("<5I", 71 if small else 87, 3, 0, 1, 0) + b"".join(levels)


def duller(shine, strength, gloss):
    """A BC5 shine texture with both its channels turned down (strength, gloss: 1 = as it was)."""
    if shine[84:88] != b"DX10" or struct.unpack_from("<I", shine, 128)[0] != 83:
        raise SystemExit("FAIL: the shine texture is not BC5")
    out = bytearray(shine)
    for at in range(148, len(out), 8):
        k = strength if (at - 148) % 16 == 0 else gloss
        a, b = out[at], out[at + 1]
        x, y = int(a * k), int(b * k)
        if a > b and x <= y:                               # which end is larger says how the block is read
            x = y + 1
        out[at], out[at + 1] = x, y
    return bytes(out)


def material(bgsm, names, strings_of, gleam=1):
    """A material with other textures: names maps a slot (0 color, 1 bumps, 2 shine, 3 palette) to its new texture."""
    old = strings_of(bgsm)
    end = STRINGS + sum(5 + len(s) for s in old)
    new = [names.get(k, s) for k, s in enumerate(old)]
    head = bytearray(bgsm[:STRINGS])
    if head[PALETTE_FLAG] not in (0, 1) or not old[0].lower().endswith("_d.dds"):
        raise SystemExit("FAIL: the material is not laid out as expected")
    if names.get(3) == "":
        head[PALETTE_FLAG] = 0
    if gleam != 1:                                         # how much of the surroundings it mirrors
        head[MIRROR] = bool(gleam)
        struct.pack_into("<f", head, MIRROR + 1, struct.unpack_from("<f", head, MIRROR + 1)[0] * gleam)
    return bytes(head) + b"".join(struct.pack("<I", len(s) + 1) + s.encode("latin1") + b"\0" for s in new) + bgsm[end:]


def main():
    src, out = sys.argv[1:3]
    T = runpy.run_path(os.path.join(HERE, "texpreview.py"))
    P = runpy.run_path(os.path.join(HERE, "kaijupaint.py"))
    brush = T["Paint"]([src])
    brush.read.__func__.__globals__["pixels"] = lambda path, size=SIZE, height=None, plain=T["pixels"]: plain(path, size, height)
    P["wear"].__globals__["N"] = SIZE
    P["wear"](brush)
    for d in ("Textures/PAX", "Materials/PAX"):
        os.makedirs(os.path.join(out, d), exist_ok=True)

    def put(path, data):
        with open(os.path.join(out, path), "wb") as f:
            f.write(data)
    kids = []
    for key, name in PAINTED.items():                      # one process a texture
        bgsm = open(brush.files["materials/%s.bgsm" % key], "rb").read()
        put("Materials/PAX/%s.bgsm" % name, material(bgsm, {0: "PAX/%s_d.dds" % name, 3: ""} | ({2: "PAX/KaijuPlates_s.dds"} if name == "KaijuPlates" else {}), T["strings_of"], .5 if name == "KaijuPlates" else 1))
        pid = os.fork()
        if pid == 0:
            ok = 1
            try:
                put("Textures/PAX/%s_d.dds" % name, dds(brush.read("materials/%s.bgsm" % key, None, -1), SIZE))
                ok = 0
            finally:
                os._exit(ok)
        kids.append((pid, name))
    shine = T["strings_of"](open(brush.files["materials/actors/robot/wastelandrobotkit.bgsm"], "rb").read())[2].lower().replace("\\", "/")
    put("Textures/PAX/KaijuPlates_s.dds", duller(open(brush.files["textures/" + shine], "rb").read(), .4, .6))      # as the game has it, the rust shone like chrome
    n = P["wear"].__globals__["N"] = 512
    big, fine = P["noise"](45, ((6, 1), (13, .6), (29, .35))), P["noise"](7, ((37, 1), (83, .8), (190, .6)))
    put("Textures/PAX/KaijuRust_d.dds", dds(P["paint"](bytes((50, 50, 50)) * (n * n), big, fine, False, .9), n))
    put("Textures/PAX/KaijuVenom_d.dds", dds(b"".join(bytes((int(60 + 50 * a), int(120 + 70 * a), int(24 + 30 * b))) for a, b in zip(big, fine)), n))
    put("Textures/PAX/KaijuFlat_n.dds", dds(bytes((128, 128, 255)) * 16, 4, False))
    put("Textures/PAX/KaijuDull_s.dds", dds(bytes((25, 45, 0)) * 16, 4, False))
    plate = open(brush.files["materials/actors/robot/wastelandrobotkit.bgsm"], "rb").read()
    for name in ("KaijuRust", "KaijuVenom"):
        put("Materials/PAX/%s.bgsm" % name, material(plate, {0: "PAX/%s_d.dds" % name, 1: "PAX/KaijuFlat_n.dds", 2: "PAX/KaijuDull_s.dds", 3: ""}, T["strings_of"], 0))
    for pid, name in kids:
        if os.waitpid(pid, 0)[1]:
            raise SystemExit("FAIL: painting %s" % name)
    print("wrote %d materials and %d textures under %s" % (len(PAINTED) + 2, len(PAINTED) + 5, out))


if __name__ == "__main__":
    main()
