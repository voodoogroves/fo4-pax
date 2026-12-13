#!/usr/bin/env python3
"""Make the Cherry Bomb's black leather straps and chrome pins and buckles. Standard library. Run after makecherry.py.

  python3 -I makestraps.py EXTRACTED OUTDIR

EXTRACTED holds the T-51 meshes and textures/actors/powerarmor/t51{body,leg}01_{d,s}.dds (plus t51{arm,helmet}01_d.dds to find free palette columns).
The T-51's diffuse is a grey mask read through a palette (column = grey / 2), so the straps cannot be told from rust and the buckles
from the plates by colour alone. This finds the loose parts (the collar, the chest straps, the side strips, the leg straps, the pins) by
their UV islands, writes new diffuse and specular textures where those texels get a reserved grey, and patches the two cherry palettes so
that grey reads black leather (a leather island's grey under 150) or chrome (its lighter grey, and the pins). The chrome's specular is full.
Writes OUTDIR/Textures/PAX/PA_T51_{Body,Leg}Straps_{d,s}.dds, patches OUTDIR/Textures/PAX/{PA,PAT51}_palette_cherry.dds, and points
OUTDIR/Materials/PAX/PA_T51_Cherry{Body,Leg}.bgsm at the new textures. Derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
npv = runpy.run_path(os.path.join(HERE, "nifpreview.py"))
chrome = runpy.run_path(os.path.join(HERE, "makechrome.py"))
Nif, loose_parts, SHAPES = npv["Nif"], npv["loose_parts"], npv["SHAPES"]
HEADER = 148
LEATHER_MAX = 150                      # in a leather island, a grey under this is leather and above is buckle
LEATHER = (22, 20, 20)                 # black leather
CHROME = (74, 74, 80)                  # the dark chrome grey: the reflection does the rest
PIECES = {
    # name: (nif, texture stem, palette, shape index, leather part indexes, pin part indexes) -- part numbers as `work/listparts.py` lists them
    "Body": ("characterassets/mods/pa_t51_body.nif", "t51body01", "PAT51_palette", 1, (4, 6, 7, 12, 13), (10, 11, 17, 18, 19, 20)),
    "Leg": ("characterassets/mods/pa_t51_lleg.nif", "t51leg01", "PA_palette", 1, (8, 9), (10, 11, 12, 13)),
}
SHARING = {"PA_palette": ("t51arm01", "t51leg01", "t51helmet01"), "PAT51_palette": ("t51body01",)}     # textures that read each palette


def shape_uvs(nif):
    """Per shape (in `shapes()` order): the UV of every vertex, or None."""
    n = Nif(nif)
    out = []
    for i, (kind, _, _) in enumerate(n.blocks):
        if kind not in SHAPES:
            continue
        n.av_object(i)
        n._u("4f"); n._u("i"); n._u("i"); n._u("i")
        desc, nt, nv = n._u("Q"), n._u("I"), n._u("H")
        if not n._u("I"):
            out.append(None)
            continue
        stride, uvo = (desc & 0xF) * 4, ((desc >> 8) & 0xF) * 4
        out.append([struct.unpack_from("<2e", n.d, n.p + k * stride + uvo) for k in range(nv)])
    return out


def raster(mask, size, tris, uv, value):
    """Fill the UV triangles into `mask` (a bytearray size x size); v = 0 is the top row."""
    for t in tris:
        p = [(uv[i][0] % 1.0 * size if uv[i][0] != 1.0 else size, uv[i][1] * size) for i in t]
        x0, x1 = int(max(0, min(q[0] for q in p) - 1)), int(min(size - 1, max(q[0] for q in p) + 1))
        y0, y1 = int(max(0, min(q[1] for q in p) - 1)), int(min(size - 1, max(q[1] for q in p) + 1))
        (ax, ay), (bx, by), (cx, cy) = p
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + 0.5, y + 0.5
                w0 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
                w1 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
                w2 = 1 - w0 - w1
                if min(w0, w1, w2) >= -0.12:                 # a little past the edge, so the texels at the border change too
                    mask[y * size + x] = value


def grey_block(vals):
    """A BC1 block (8 bytes) for 16 grey values."""
    hi, lo = max(vals), min(vals)
    e = lambda v: (round(v * 31 / 255) << 11) | (round(v * 63 / 255) << 5) | round(v * 31 / 255)
    d = lambda c: ((c >> 11 & 31) * 255 // 31 + (c >> 5 & 63) * 255 // 63 + (c & 31) * 255 // 31) // 3
    c0, c1 = e(hi), e(lo)
    if c0 == c1:
        return struct.pack("<HHI", c0, c0, 0)
    a, b = d(c0), d(c1)
    pal = [a, b, (2 * a + b) // 3, (a + 2 * b) // 3]
    idx = 0
    for k in range(16):
        idx |= min(range(4), key=lambda i: abs(pal[i] - vals[k])) << (2 * k)
    return struct.pack("<HHI", c0, c1, idx)


def free_columns(root, stems, masks):
    """The palette column (1..126) whose three-column band is used least by the textures that read the palette; the masked texels do not count."""
    count = [0] * 128
    for stem in stems:
        dd = open(os.path.join(root, "textures/actors/powerarmor/%s_d.dds" % stem), "rb").read()
        n = 512
        for by in range(n):
            for bx in range(n):
                o = HEADER + (by * n + bx) * 8
                c0, c1, idx = struct.unpack_from("<HHI", dd, o)
                a, b = [((c >> 5 & 63) * 255 // 63) for c in (c0, c1)]
                pal = [a, b, (2 * a + b) // 3, (a + 2 * b) // 3] if c0 > c1 else [a, b, (a + b) // 2, 0]
                for k in range(0, 16, 5):                       # a sample of each block is enough to rank the columns
                    count[pal[idx >> (2 * k) & 3] // 2] += 1
    band = lambda c: count[c - 1] + count[c] + count[c + 1]
    ranked = sorted(range(2, 126), key=band)
    return ranked


def patch_palette(path, lc, cc):
    """The cherry palette (uncompressed BGRA, every mip) with a three-column band of black leather and one of chrome."""
    d = bytearray(open(path, "rb").read())
    width, height = struct.unpack_from("<II", d, 16)[0], struct.unpack_from("<II", d, 12)[0]
    at, w, h = HEADER, width, height
    while at < len(d):
        for y in range(h):
            for x in range(w):
                col = x * width // w
                for c, rgb in ((lc, LEATHER), (cc, CHROME)):
                    if c - 1 <= col <= c + 1:
                        i = at + (y * w + x) * 4
                        d[i:i + 3] = bytes((rgb[2], rgb[1], rgb[0]))
        at += w * h * 4
        w, h = max(1, w // 2), max(1, h // 2)
    open(path, "wb").write(bytes(d))


def main():
    root, out = sys.argv[1:3]
    rd = lambda p: open(os.path.join(root, p), "rb").read()
    cols = {}                                                    # palette -> (leather column, chrome column)
    for pal, stems in SHARING.items():
        ranked = free_columns(root, stems, None)
        lc = ranked[0]
        cc = next(c for c in ranked if abs(c - lc) > 4)
        cols[pal] = (lc, cc)
        print("%s: leather column %d, chrome column %d" % (pal, lc, cc))
        patch_palette(os.path.join(out, "Textures/PAX/%s_cherry.dds" % pal), lc, cc)
    size, ssize = 2048, 1024
    for name, (nif, stem, pal, si, leather_parts, pin_parts) in PIECES.items():
        lc, cc = cols[pal]
        grey_l, grey_c = 2 * lc + 1, 2 * cc + 1
        path = os.path.join(root, "meshes/actors/powerarmor", nif)
        parts = loose_parts(list(Nif(path).shapes())[si])
        uv = shape_uvs(path)[si]
        cls = bytearray(size * size)                              # 0 none, 1 leather island, 2 pin
        for pi in leather_parts:
            raster(cls, size, parts[pi], uv, 1)
        for pi in pin_parts:
            raster(cls, size, parts[pi], uv, 2)
        dd = rd("textures/actors/powerarmor/%s_d.dds" % stem)
        out_d = bytearray(dd)
        final = []                                                # per diffuse level: 0 untouched, 1 leather, 2 chrome per texel
        at, s = HEADER, size
        while s >= 1:
            w = max(4, s)
            step = size // s
            fin = bytearray(s * s)
            for by in range(w // 4):
                for bx in range(w // 4):
                    o = at + (by * (w // 4) + bx) * 8
                    c0, c1, idx = struct.unpack_from("<HHI", dd, o)
                    ga, gb = [((c >> 5 & 63) * 255 // 63) for c in (c0, c1)]
                    pal4 = [ga, gb, (2 * ga + gb) // 3, (ga + 2 * gb) // 3] if c0 > c1 else [ga, gb, (ga + gb) // 2, 0]
                    vals, touched = [], False
                    for k in range(16):
                        x, y = bx * 4 + k % 4, by * 4 + k // 4
                        g = pal4[idx >> (2 * k) & 3]
                        c = cls[(y * step + step // 2) * size + x * step + step // 2] if x < s and y < s else 0
                        if c == 2 or (c == 1 and g >= LEATHER_MAX):
                            g, touched = grey_c, True
                            fin[y * s + x] = 2
                        elif c == 1:
                            g, touched = grey_l, True
                            fin[y * s + x] = 1
                        vals.append(g)
                    if touched:
                        out_d[o:o + 8] = grey_block(vals)
            final.append(fin)
            at += (w // 4) ** 2 * 8
            s //= 2
        print("%s: %d leather texels, %d chrome texels (full size)" % (name, final[0].count(1), final[0].count(2)))
        # specular: BC5 1024 (red specular, green gloss), level L of it is level L + 1 of the diffuse. Chrome full and glossy, leather low and soft.
        sd = rd("textures/actors/powerarmor/%s_s.dds" % stem)
        spec = bytearray(sd)
        at, s, level = HEADER, ssize, 0
        while s >= 1:
            w = max(4, s)
            fin = final[level + 1]
            for by in range(w // 4):
                for bx in range(w // 4):
                    o = at + (by * (w // 4) + bx) * 16
                    r, g = chrome["bc4_block"](sd[o:o + 8]), chrome["bc4_block"](sd[o + 8:o + 16])
                    touched = False
                    for k in range(16):
                        x, y = bx * 4 + k % 4, by * 4 + k // 4
                        if x < s and y < s and fin[y * s + x]:
                            r[k], g[k] = (255, 225) if fin[y * s + x] == 2 else (60, 110)
                            touched = True
                    if touched:
                        spec[o:o + 16] = chrome["encode_bc4"](r) + chrome["encode_bc4"](g)
            at += (w // 4) ** 2 * 16
            s //= 2
            level += 1
        os.makedirs(os.path.join(out, "Textures/PAX"), exist_ok=True)
        open(os.path.join(out, "Textures/PAX/PA_T51_%sStraps_d.dds" % name), "wb").write(out_d)
        open(os.path.join(out, "Textures/PAX/PA_T51_%sStraps_s.dds" % name), "wb").write(spec)
        mpath = os.path.join(out, "Materials/PAX/PA_T51_Cherry%s.bgsm" % name)
        bgsm = open(mpath, "rb").read()
        for suffix in ("d", "s"):
            old = ("Actors/PowerArmor/%s_%s.dds" % (stem, suffix)).encode()
            for cand in (old, ("Actors/PowerArmor/%s_%s.dds" % (stem.replace("t51", "T51").replace("body01", "Body01").replace("leg01", "Leg01"), suffix)).encode()):
                o = struct.pack("<I", len(cand) + 1) + cand + b"\0"
                if bgsm.count(o) == 1:
                    new = ("PAX/PA_T51_%sStraps_%s.dds" % (name, suffix)).encode()
                    bgsm = bgsm.replace(o, struct.pack("<I", len(new) + 1) + new + b"\0")
                    break
            else:
                raise SystemExit("FAIL: %s_%s not in the %s material" % (stem, suffix, name))
        open(mpath, "wb").write(bgsm)
    print("wrote the strap and pin textures")


if __name__ == "__main__":
    main()
