#!/usr/bin/env python3
"""Make the Super T45's green: a palette and a material, both from the player's game files. Standard library.

  python3 -I makegreen.py EXTRACTED OUTDIR [olive|moss|worn]

EXTRACTED is the extracted game folder (the one holding meshes/, materials/ and textures/; it needs materials/actors/powerarmor/t45arm01.bgsm and
textures/actors/powerarmor/pa_palette_d.dds). The T-45's diffuse texture is a grey mask: the colour
comes from the palette, which the material names. This writes OUTDIR/Materials/PAX/PA_T45_Super.bgsm, PA_T45_SuperLeg.bgsm, PA_T45_SuperBody.bgsm and PA_T45_SuperHelmet.bgsm
(the vanilla arm, leg, body and helmet materials with our palette) and OUTDIR/Textures/PAX/PA_palette_super.dds (every palette
entry shifted toward a sickly green, see VARIANTS). The output is derived from game files: keep it
out of every repo.
"""
import colorsys
import os
import struct
import sys

# Variants (owner picks one): hue in degrees, how far each colour is pulled toward that hue
# (1 = all the way), saturation floor and multiplier, brightness multiplier, and how much of the
# vanilla palette is blended back (its rust and wear). The palette is columns of materials, each with
# its own tones, so these keep every column's own contrast instead of one flat tint.
VARIANTS = {
    "olive": dict(hue=80, pull=0.85, floor=0.30, sat=0.95, bright=0.90, vanilla=0.0),
    "moss": dict(hue=95, pull=0.90, floor=0.35, sat=0.85, bright=0.72, vanilla=0.0),
    "worn": dict(hue=82, pull=0.85, floor=0.30, sat=0.95, bright=0.90, vanilla=0.35),
}
DEFAULT = "worn"
MATERIALS = (("t45arm01", "PA_T45_Super"), ("t45leg01", "PA_T45_SuperLeg"), ("t45body01", "PA_T45_SuperBody"),
             ("t45helmet01", "PA_T45_SuperHelmet"))     # vanilla material, ours
OLD, NEW = b"Actors/PowerArmor/PA_palette_d.dds", b"PAX/PA_palette_super.dds"
HEADER, DXGI_B8G8R8A8 = 148, 87        # 128-byte DDS header, then the DX10 one


def tint(b, g, r, v):
    """One palette entry (blue, green, red) recoloured by variant `v`."""
    h, light, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    h = h + (v["hue"] / 360 - h + 0.5) % 1.0 * v["pull"] - 0.5 * v["pull"]     # the short way round
    sat = min(1.0, max(v["floor"], sat * v["sat"]))
    nr, ng, nb = colorsys.hls_to_rgb(h % 1.0, min(1.0, light * v["bright"]), sat)
    mix = lambda new, old: round(255 * (new * (1 - v["vanilla"])) + old * v["vanilla"])
    return mix(nb, b), mix(ng, g), mix(nr, r)


def main():
    root, out = sys.argv[1:3]
    name = sys.argv[3] if len(sys.argv) > 3 else DEFAULT
    variant = VARIANTS[name]
    dds = open(os.path.join(root, "textures/actors/powerarmor/pa_palette_d.dds"), "rb").read()
    if struct.unpack_from("<I", dds, 128)[0] != DXGI_B8G8R8A8:
        raise SystemExit("FAIL: the palette is not uncompressed B8G8R8A8")
    body = bytearray(dds[HEADER:])
    for i in range(0, len(body), 4):               # every mip level, pixel by pixel
        body[i:i + 3] = bytes(tint(*body[i:i + 3], variant))
    os.makedirs(os.path.join(out, "Textures/PAX"), exist_ok=True)
    open(os.path.join(out, "Textures/PAX/PA_palette_super.dds"), "wb").write(dds[:HEADER] + bytes(body))

    old = struct.pack("<I", len(OLD) + 1) + OLD + b"\0"
    os.makedirs(os.path.join(out, "Materials/PAX"), exist_ok=True)
    for source, target in MATERIALS:                    # the same palette serves the arm and the leg material
        bgsm = open(os.path.join(root, "materials/actors/powerarmor/%s.bgsm" % source), "rb").read()
        if bgsm.count(old) != 1:
            raise SystemExit("FAIL: the palette string is not in %s exactly once" % source)
        open(os.path.join(out, "Materials/PAX/%s.bgsm" % target), "wb").write(
            bgsm.replace(old, struct.pack("<I", len(NEW) + 1) + NEW + b"\0"))
    print("wrote the %s green palette and material under %s" % (name, out))


if __name__ == "__main__":
    main()
