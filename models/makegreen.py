#!/usr/bin/env python3
"""Make the Super T45's green: a palette and a material, both from the player's game files. Standard library.

  python3 -I makegreen.py EXTRACTED OUTDIR

EXTRACTED is the extracted game folder (the one holding meshes/, materials/ and textures/; it needs materials/actors/powerarmor/t45arm01.bgsm and
textures/actors/powerarmor/pa_palette_d.dds). The T-45's diffuse texture is a grey mask: the colour
comes from the palette, which the material names. This writes OUTDIR/Materials/PAX/PA_T45_Super.bgsm
(the vanilla material with our palette) and OUTDIR/Textures/PAX/PA_palette_super.dds (every palette
entry recoloured to a sickly green, brightness kept). The output is derived from game files: keep it
out of every repo.
"""
import os
import struct
import sys

TARGET = (128, 140, 66)                # the owner's pick, mockup B (2026-12-01)
MEAN = 92.0                            # the vanilla palette's mean brightness
OLD, NEW = b"Actors/PowerArmor/PA_palette_d.dds", b"PAX/PA_palette_super.dds"
HEADER, DXGI_B8G8R8A8 = 148, 87        # 128-byte DDS header, then the DX10 one


def main():
    root, out = sys.argv[1:3]
    dds = open(os.path.join(root, "textures/actors/powerarmor/pa_palette_d.dds"), "rb").read()
    if struct.unpack_from("<I", dds, 128)[0] != DXGI_B8G8R8A8:
        raise SystemExit("FAIL: the palette is not uncompressed B8G8R8A8")
    body = bytearray(dds[HEADER:])
    for i in range(0, len(body), 4):               # every mip level, pixel by pixel
        b, g, r = body[i:i + 3]
        light = (0.299 * r + 0.587 * g + 0.114 * b) / MEAN
        body[i:i + 3] = bytes(min(255, round(c * light)) for c in (TARGET[2], TARGET[1], TARGET[0]))
    os.makedirs(os.path.join(out, "Textures/PAX"), exist_ok=True)
    open(os.path.join(out, "Textures/PAX/PA_palette_super.dds"), "wb").write(dds[:HEADER] + bytes(body))

    bgsm = open(os.path.join(root, "materials/actors/powerarmor/t45arm01.bgsm"), "rb").read()
    old = struct.pack("<I", len(OLD) + 1) + OLD + b"\0"
    if bgsm.count(old) != 1:
        raise SystemExit("FAIL: the palette string is not in the material exactly once")
    os.makedirs(os.path.join(out, "Materials/PAX"), exist_ok=True)
    open(os.path.join(out, "Materials/PAX/PA_T45_Super.bgsm"), "wb").write(
        bgsm.replace(old, struct.pack("<I", len(NEW) + 1) + NEW + b"\0"))
    print("wrote the green palette and material under", out)


if __name__ == "__main__":
    main()
