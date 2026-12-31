#!/usr/bin/env python3
"""Make Sapper's paint files: the olive T-45, the khaki quilted cloth and the brown strap webbing. Standard library plus ffmpeg.

  python3 -I makesapper45.py SOURCES OUTDIR

SOURCES (work/sapper/src) holds the sleeping bag's material and textures, the T-45's materials and the power armor palette; build/sapper-quick.sh unpacks them.
The T-45 keeps the game's own textures. Its four materials name our palette, every row of which is the vanilla row the T-45's Military paint picks (`ROW`),
so whatever row the game asks for, the suit is olive. Writes OUTDIR/Materials/PAX/Sapper*.bgsm and OUTDIR/Textures/PAX/Sapper*.dds.
Derived from game files: keep the output out of every repo.
"""
import math
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T45 = {"T45%s01" % k: "materials\\PAX\\SapperT45%s.bgsm" % k for k in ("arm", "body", "leg", "helmet")}
ROW = 0.9                                                  # PA_T45_Material_Military
FADE, TINT = .5, (1.0, .98, .86)                           # the bag is an orange tan: half its color out, then khaki (mockup_sapper45.py, `dyed`)
LEATHER = (74, 54, 38)
HEADER, DXGI_B8G8R8A8 = 148, 87                            # 128-byte DDS header, then the DX10 one


def olive(palette):
    """The palette with every row the same, at every size."""
    w, levels = struct.unpack_from("<I", palette, 16)[0], struct.unpack_from("<I", palette, 28)[0]
    if struct.unpack_from("<I", palette, 128)[0] != DXGI_B8G8R8A8 or struct.unpack_from("<I", palette, 12)[0] != w:
        raise SystemExit("FAIL: the palette is not a square of uncompressed B8G8R8A8")
    out, at = palette[:HEADER], HEADER
    for _ in range(levels):
        row = at + min(w - 1, int(ROW * w)) * w * 4
        out += palette[row:row + w * 4] * w
        at += w * w * 4
        w = max(1, w // 2)
    if at != len(palette):
        raise SystemExit("FAIL: the palette has more in it than expected")
    return out


def main():
    src, out = sys.argv[1:3]
    T = runpy.run_path(os.path.join(HERE, "texpreview.py"))
    K = runpy.run_path(os.path.join(HERE, "makekaiju.py"))
    dds, material, names = K["dds"], K["material"], T["strings_of"]
    for d in ("Textures/PAX", "Materials/PAX"):
        os.makedirs(os.path.join(out, d), exist_ok=True)

    def get(root, path):
        with open(os.path.join(root, path), "rb") as f:
            return f.read()

    def put(path, data):
        with open(os.path.join(out, path), "wb") as f:
            f.write(data)
    put("Textures/PAX/SapperPalette_d.dds", olive(get(src, "textures/actors/powerarmor/pa_palette_d.dds")))
    for vanilla, ours in T45.items():
        put(ours.replace("\\", "/").replace("materials", "Materials", 1),
            material(get(src, "materials/actors/powerarmor/%s.bgsm" % vanilla.lower()), {3: "PAX/SapperPalette_d.dds"}, names))
    bag, cloth = get(src, "materials/setdressing/sleepingbag01.bgsm"), os.path.join(src, "textures/setdressing/sleepingbag01_d.dds")
    n = struct.unpack_from("<I", get(src, "textures/setdressing/sleepingbag01_d.dds"), 12)[0]
    plain = T["pixels"](cloth, n)
    dyed = bytearray(len(plain))
    for k in range(3):
        gray = [(r + g + b) / 3 for r, g, b in zip(plain[0::3], plain[1::3], plain[2::3])] if k == 0 else gray
        dyed[k::3] = bytes(min(255, int((c + FADE * (g - c)) * TINT[k])) for c, g in zip(plain[k::3], gray))
    put("Textures/PAX/SapperPad_d.dds", dds(bytes(dyed), n))
    put("Materials/PAX/SapperPad.bgsm", material(bag, {0: "PAX/SapperPad_d.dds"}, names))
    # the webbing: a fine weave, a stitched line near each edge (the strap's width is the picture's height)
    m, web = 128, bytearray()
    for y in range(m):
        for x in range(m):
            k = .86 + .10 * math.sin(math.pi * x / 2) * math.sin(math.pi * y / 2) + .05 * math.sin(2 * math.pi * (3 * x + 5 * y) / m)
            edge = min(y, m - 1 - y) / m
            k *= .7 if edge < .06 else 1.45 if abs(edge - .14) < .02 and x % 16 < 10 else 1
            web += bytes(min(255, int(c * k * 1.1)) for c in LEATHER)
    put("Textures/PAX/SapperStrap_d.dds", dds(bytes(web), m))
    put("Textures/PAX/SapperFlat_n.dds", dds(bytes((128, 128, 255)) * 16, 4, False))
    put("Textures/PAX/SapperDull_s.dds", dds(bytes((25, 45, 0)) * 16, 4, False))
    put("Materials/PAX/SapperStrap.bgsm", material(bag, {0: "PAX/SapperStrap_d.dds", 1: "PAX/SapperFlat_n.dds", 2: "PAX/SapperDull_s.dds"}, names))
    print("wrote %d materials and 5 textures under %s" % (len(T45) + 2, out))


if __name__ == "__main__":
    main()
