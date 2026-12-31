#!/usr/bin/env python3
"""The Dark Whisperer's fixed very dark paint: a palette and four materials, from the player's game files. Standard library.

  python3 -I makedark.py X01MATERIALS PALETTE.dds OUTDIR [bark|green|purple]      write the palette and the four materials
  python3 -I makedark.py --nif IN.nif OUT.nif                               swap the X-01 material names in a plain nif (first-person arms)

X01MATERIALS holds materials/actors/powerarmor/x1{arm,leg,body,helmet}01.bgsm (baunpack from Fallout4 - Materials.ba2); PALETTE.dds is
the vanilla textures/actors/powerarmor/pa_palette_d.dds. Writes OUTDIR/Textures/PAX/Whisperer/PA_palette_dark.dds (every palette
entry kept at its own relative brightness but squeezed into a near-black range with one hue) and OUTDIR/Materials/PAX/Whisperer/PA_X01_Dark*.bgsm
(the vanilla materials with our palette). The models name these materials (`SWAP`, used by writewhisperer.py), so a vanilla paint's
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
    "green": dict(hue=145, lo=0.016, hi=0.12, gamma=1.5, sat=0.50),       # about #0b1a12 in the middle
    "purple": dict(hue=275, lo=0.018, hi=0.13, gamma=1.5, sat=0.45),      # about #1a0d26 in the middle
    "bark": dict(hue=26, lo=0.03, hi=0.24, gamma=1.15, sat=0.24),        # near-black brown, the second look (owner, 2026-12-30)
}
DEFAULT = "bark"
MATERIALS = (("x1arm01", "PA_X01_DarkArm"), ("x1leg01", "PA_X01_DarkLeg"), ("x1body01", "PA_X01_DarkBody"),
             ("x1helmet01", "PA_X01_DarkHelmet"))        # vanilla material, ours
# the name each nif spells (lower case), and ours
SWAP = {"materials\\actors\\powerarmor\\x1arm01.bgsm": "Materials\\PAX\\Whisperer\\PA_X01_DarkArm.bgsm",
        "materials\\actors\\powerarmor\\x1leg01.bgsm": "Materials\\PAX\\Whisperer\\PA_X01_DarkLeg.bgsm",
        "materials\\actors\\powerarmor\\x1body01.bgsm": "Materials\\PAX\\Whisperer\\PA_X01_DarkBody.bgsm",
        "materials\\actors\\powerarmor\\x1helmet01.bgsm": "Materials\\PAX\\Whisperer\\PA_X01_DarkHelmet.bgsm"}
OLD, NEW = b"Actors/PowerArmor/PA_palette_d.dds", b"PAX/Whisperer/PA_palette_dark.dds"
HEADER, DXGI_B8G8R8A8 = 148, 87        # 128-byte DDS header, then the DX10 one


def tint(b, g, r, v):
    """One palette entry (blue, green, red) squeezed into variant `v`'s dark range, keeping its relative brightness."""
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
    for i in range(0, len(body), 4):               # every mip level, pixel by pixel (alpha untouched)
        body[i:i + 3] = bytes(tint(*body[i:i + 3], v))
    os.makedirs(os.path.join(out, "Textures/PAX/Whisperer"), exist_ok=True)
    open(os.path.join(out, "Textures/PAX/Whisperer/PA_palette_dark.dds"), "wb").write(dds[:HEADER] + bytes(body))
    old = struct.pack("<I", len(OLD) + 1) + OLD + b"\0"
    os.makedirs(os.path.join(out, "Materials/PAX/Whisperer"), exist_ok=True)
    for source, target in MATERIALS:
        bgsm = open(os.path.join(materials, "materials/actors/powerarmor/%s.bgsm" % source), "rb").read()
        if bgsm.count(old) != 1:
            raise SystemExit("FAIL: the palette string is not in %s exactly once" % source)
        open(os.path.join(out, "Materials/PAX/Whisperer/%s.bgsm" % target), "wb").write(
            bgsm.replace(old, struct.pack("<I", len(NEW) + 1) + NEW + b"\0"))
    print("wrote the %s palette and four materials under %s" % (name, out))


def recolor_nif(src, dst):
    """Copy a nif with only its X-01 material names swapped (the blocks are byte for byte as in the source)."""
    here = os.path.dirname(os.path.abspath(__file__))
    claw = runpy.run_path(os.path.join(here, "writeclaw.py"))
    header_parts = runpy.run_path(os.path.join(here, "writeshield.py"))["header_parts"]
    Nif, block_of = claw["Nif"], claw["block_of"]
    arm = Nif(src)
    strings = list(arm.strings)
    hits = [i for i, s in enumerate(strings) if s.lower() in SWAP]
    if not hits:
        raise SystemExit("FAIL: no X-01 material name in %s: %s" % (src, strings))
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
