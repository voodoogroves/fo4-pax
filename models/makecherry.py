#!/usr/bin/env python3
"""Make the Cherry Bomb's paint: palettes and materials in the colour of the pre-war sports car. Standard library.

  python3 -I makecherry.py EXTRACTED OUTDIR

EXTRACTED holds materials/actors/powerarmor/t51{arm,armg,body,helmet,leg}01.bgsm and textures/actors/powerarmor/{pa,pat51}_palette_d.dds.
Writes OUTDIR/Materials/PAX/PA_T51_Cherry*.bgsm and the two palettes under OUTDIR/Textures/PAX/.
The T-51's diffuse is a grey mask (palette column = grey halved): the plates read grey 192 and up (columns 96 to 127), the metal plates and lips grey 56 to 190. Round 1 painted only the plates and left the trim unpainted.
The car (Sportscar01_d.dds, sampled 2026-12-13): median 189, 32, 43; worn patches about 160, 54, 63.
Other scripts load this with runpy for `swap`. The output is derived from game files: keep it out of every repo.
"""
import colorsys
import os
import struct
import sys

CAR = (189, 32, 43)           # the car's paint
CAR_WORN = (160, 54, 63)      # its scuffed patches
FIRST_COLUMN = 28             # grey 56 and up: the plates (grey 192 and up) and the metal trim and edges (56 to 190); only the darkest rubber stays vanilla
PLATE_COLUMN = 96             # where the plates start; the mean lightness there is the reference
HEADER, DXGI_B8G8R8A8 = 148, 87
# vanilla material -> our name stem; the arm, leg and helmet read PA_palette_d, the body and the armG shape read PAT51_palette_d
MATERIALS = {"t51arm01": "Arm", "t51armg01": "ArmG", "t51body01": "Body", "t51helmet01": "Helmet", "t51leg01": "Leg"}
PALETTES = {"Actors/PowerArmor/PA_palette_d.dds": "PA_palette", "Actors/PowerArmor/PAT51_palette_d.dds": "PAT51_palette"}
VARIANTS = {"": dict(damp=0.5, vanilla=0.0)}     # a lighter, duller "Worn" variant (damp 1.0, vanilla 0.3) lost to this one in game, 2026-12-13


def swap(strings, variant=""):
    """The model's string table with the T-51 material names replaced by ours (variant "" or "Worn")."""
    out = []
    for s in strings:
        key = s.lower().replace("/", "\\")
        stem = key.rsplit("\\", 1)[-1][:-5] if key.startswith("materials\\actors\\powerarmor\\t51") and key.endswith(".bgsm") else None
        out.append("materials\\PAX\\PA_T51_Cherry%s%s.bgsm" % (variant, MATERIALS[stem]) if stem in MATERIALS else s)
    return out


def main():
    root, out = sys.argv[1:3]
    os.makedirs(os.path.join(out, "Textures/PAX"), exist_ok=True)
    os.makedirs(os.path.join(out, "Materials/PAX"), exist_ok=True)
    for vname, v in VARIANTS.items():
        for old, stem in PALETTES.items():
            dds = open(os.path.join(root, "textures", old.lower()), "rb").read()
            if struct.unpack_from("<I", dds, 128)[0] != DXGI_B8G8R8A8:
                raise SystemExit("FAIL: the palette is not uncompressed B8G8R8A8")
            width, height = struct.unpack_from("<II", dds, 16)[0], struct.unpack_from("<II", dds, 12)[0]
            body = bytearray(dds[HEADER:])
            base, worn = [colorsys.rgb_to_hls(*(x / 255 for x in c)) for c in (CAR, CAR_WORN)]
            at, w, h = 0, width, height          # walk every mip level: columns are scaled with the width
            first = [colorsys.rgb_to_hls(body[(c * 4) + 2] / 255, body[(c * 4) + 1] / 255, body[c * 4] / 255)[1]
                     for c in range(PLATE_COLUMN, width)]
            ref = sum(first) / len(first)
            while at < len(body):
                for y in range(h):
                    for x in range(w):
                        i = at + (y * w + x) * 4
                        if x * width // w < FIRST_COLUMN:
                            continue
                        b, g, r = body[i:i + 3]
                        light = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[1]
                        t = (light / ref - 1.0) * v["damp"]        # lighter than the plates' mean: toward the worn tone; darker: deeper red
                        t = max(-0.6, min(0.6, t))
                        if t >= 0:
                            hh, ll, ss = (base[k] + (worn[k] - base[k]) * t / 0.6 for k in range(3))
                        else:
                            hh, ll, ss = base[0], base[1] * (1 + t * 0.9), base[2]
                        nr, ng, nb = colorsys.hls_to_rgb(hh, max(0.0, min(1.0, ll)), min(1.0, ss))
                        m = lambda new, old: round(255 * new * (1 - v["vanilla"]) + old * v["vanilla"])
                        body[i:i + 3] = bytes((m(nb, b), m(ng, g), m(nr, r)))
                at += w * h * 4
                w, h = max(1, w // 2), max(1, h // 2)
            open(os.path.join(out, "Textures/PAX/%s_cherry%s.dds" % (stem, vname.lower())), "wb").write(dds[:HEADER] + bytes(body))
        for source, name in MATERIALS.items():
            bgsm = open(os.path.join(root, "materials/actors/powerarmor/%s.bgsm" % source), "rb").read()
            for old, stem in PALETTES.items():
                o = struct.pack("<I", len(old) + 1) + old.encode() + b"\0"
                if bgsm.count(o) == 1:
                    new = ("PAX/%s_cherry%s.dds" % (stem, vname.lower())).encode()
                    bgsm = bgsm.replace(o, struct.pack("<I", len(new) + 1) + new + b"\0")
                    break
            else:
                raise SystemExit("FAIL: no known palette string in %s" % source)
            open(os.path.join(out, "Materials/PAX/PA_T51_Cherry%s%s.bgsm" % (vname, name)), "wb").write(bgsm)
    print("wrote the cherry palettes and materials under %s" % out)


if __name__ == "__main__":
    main()
