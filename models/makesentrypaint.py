#!/usr/bin/env python3
"""The Sentry's fixed hazard-orange paint on its T-60 parts: a palette and four materials, from the player's game files. Standard library.

  python3 -I makesentrypaint.py T60MATERIALS PALETTE.dds OUTDIR [hazard]      write the palette and the four materials
  python3 -I makesentrypaint.py --nif IN.nif OUT.nif                               swap the T-60 material names in a plain nif (first-person arms)

T60MATERIALS holds materials/actors/powerarmor/t60{arm,leg,body,helmet}01.bgsm (baunpack from Fallout4 - Materials.ba2); PALETTE.dds is
the vanilla textures/actors/powerarmor/pa_palette_d.dds. Writes OUTDIR/Textures/PAX/Sentry/PA_palette_hazard.dds (the plate-paint bands recoloured to one bold orange, brightness kept relative; every other band as vanilla) and OUTDIR/Materials/PAX/Sentry/PA_T60_Hazard*.bgsm
(the vanilla materials with our palette). The models name these materials (`SWAP`, used by build.sh and sentry-quick.sh), so a vanilla paint's
material swap finds nothing to replace and the suit keeps its colour (the Super T45 and Cherry Bomb way).
The output is derived from game files: keep it out of every repo.
"""
import colorsys
import os
import runpy
import struct
import sys

# hue in degrees; the HLS lightness runs from `lo` (palette black) to `hi` (palette white) along `gamma`; saturation `sat`
VARIANTS = {
    # a bold hazard orange on the paint bands only (the 16 palette bands, 13 to 15 are the T-60's plate paint); hoses, rust and dark metal keep vanilla colour
    "hazard": dict(hue=24, lo=0.20, hi=0.90, gamma=1.0, sat=0.95, bands=(13, 14, 15)),
}
DEFAULT = "hazard"
MATERIALS = (("t60arm01", "PA_T60_HazardArm"), ("t60leg01", "PA_T60_HazardLeg"), ("t60body01", "PA_T60_HazardBody"),
             ("t60helmet01", "PA_T60_HazardHelmet"))        # vanilla material, ours
# the name each nif spells (lower case), and ours
SWAP = {"materials\\actors\\powerarmor\\t60arm01.bgsm": "Materials\\PAX\\Sentry\\PA_T60_HazardArm.bgsm",
        "materials\\actors\\powerarmor\\t60leg01.bgsm": "Materials\\PAX\\Sentry\\PA_T60_HazardLeg.bgsm",
        "materials\\actors\\powerarmor\\t60body01.bgsm": "Materials\\PAX\\Sentry\\PA_T60_HazardBody.bgsm",
        "materials\\actors\\powerarmor\\t60helmet01.bgsm": "Materials\\PAX\\Sentry\\PA_T60_HazardHelmet.bgsm"}
OLD, NEW = b"Actors/PowerArmor/PA_palette_d.dds", b"PAX/Sentry/PA_palette_hazard.dds"
HEADER, DXGI_B8G8R8A8 = 148, 87        # 128-byte DDS header, then the DX10 one


def tint(b, g, r, v):
    """One palette entry (blue, green, red) recoloured to variant `v`, keeping its relative brightness."""
    _, light, _ = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    light = v["lo"] + (v["hi"] - v["lo"]) * light ** v["gamma"]
    nr, ng, nb = colorsys.hls_to_rgb(v["hue"] / 360, light, v["sat"])
    return round(255 * nb), round(255 * ng), round(255 * nr)


def write_materials(materials, palette, out, name):
    v = VARIANTS[name]
    dds = open(palette, "rb").read()
    if struct.unpack_from("<I", dds, 128)[0] != DXGI_B8G8R8A8:
        raise SystemExit("FAIL: the palette is not uncompressed B8G8R8A8")
    body = bytearray(dds[HEADER:])
    pos, size = 0, 128
    while pos < len(body):                         # every mip level, pixel by pixel (alpha untouched); the band is the column's eighth
        for y in range(size):
            for x in range(size):
                if x * 128 // size // 8 in v["bands"]:
                    i = pos + (y * size + x) * 4
                    body[i:i + 3] = bytes(tint(*body[i:i + 3], v))
        pos += size * size * 4
        size //= 2
    os.makedirs(os.path.join(out, "Textures/PAX/Sentry"), exist_ok=True)
    open(os.path.join(out, "Textures/PAX/Sentry/PA_palette_hazard.dds"), "wb").write(dds[:HEADER] + bytes(body))
    old = struct.pack("<I", len(OLD) + 1) + OLD + b"\0"
    os.makedirs(os.path.join(out, "Materials/PAX/Sentry"), exist_ok=True)
    for source, target in MATERIALS:
        bgsm = open(os.path.join(materials, "materials/actors/powerarmor/%s.bgsm" % source), "rb").read()
        if bgsm.count(old) != 1:
            raise SystemExit("FAIL: the palette string is not in %s exactly once" % source)
        open(os.path.join(out, "Materials/PAX/Sentry/%s.bgsm" % target), "wb").write(
            bgsm.replace(old, struct.pack("<I", len(NEW) + 1) + NEW + b"\0"))
    print("wrote the %s palette and four materials under %s" % (name, out))


def recolor_nif(src, dst):
    """Copy a nif with only its T-60 material names swapped (the blocks are byte for byte as in the source)."""
    here = os.path.dirname(os.path.abspath(__file__))
    claw = runpy.run_path(os.path.join(here, "writeclaw.py"))
    header_parts = runpy.run_path(os.path.join(here, "writeshield.py"))["header_parts"]
    Nif, block_of = claw["Nif"], claw["block_of"]
    arm = Nif(src)
    strings = list(arm.strings)
    hits = [i for i, s in enumerate(strings) if s.lower() in SWAP]
    if not hits:
        raise SystemExit("FAIL: no T-60 material name in %s: %s" % (src, strings))
    for i in hits:
        strings[i] = SWAP[strings[i].lower()]
    blocks = [bytes(block_of(arm, i)) for i in range(len(arm.blocks))]
    names = [b[0] for b in arm.blocks]
    (before, after), _ = header_parts(arm.d)
    types = list(dict.fromkeys(names))
    out = bytearray(before + struct.pack("<I", len(blocks)) + after)
    out += struct.pack("<H", len(types))
    for t in types:
        out += struct.pack("<I", len(t)) + t.encode()
    out += struct.pack("<%dH" % len(names), *(types.index(t) for t in names))
    out += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    out += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        out += struct.pack("<I", len(s)) + s.encode("latin1")
    out += struct.pack("<I", 0)
    for b in blocks:
        out += b
    end = arm.blocks[-1][1] + arm.blocks[-1][2]
    out += arm.d[end:]
    with open(dst, "xb") as f:
        f.write(out)
    check = Nif(dst)
    if len(check.blocks) != len(arm.blocks) or any(bytes(block_of(check, i)) != blocks[i] for i in range(len(blocks))):
        raise SystemExit("FAIL: a block changed")
    if [s.lower() for s in check.strings if s.lower() in {v.lower() for v in SWAP.values()}] == []:
        raise SystemExit("FAIL: the swapped names did not read back")
    print("wrote %s, %d bytes; %d name(s) swapped" % (dst, len(out), len(hits)))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--nif":
        recolor_nif(sys.argv[2], sys.argv[3])
    elif len(sys.argv) in (4, 5):
        write_materials(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else DEFAULT)
    else:
        raise SystemExit(__doc__)
