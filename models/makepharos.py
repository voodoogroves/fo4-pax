#!/usr/bin/env python3
"""Make Pharos's paint: bronze with verdigris, matched to the Far Harbor diving suit he borrows from. Standard library.

  python3 -I makepharos.py EXTRACTED OUTDIR

EXTRACTED holds the T-51's materials and palettes (as makecherry.py), textures/actors/sentrybot/shoulderlauncher_d.dds with its material, and
textures/architecture/unique/lighthouse/lighthousedetails01_d.dds with its material. Writes OUTDIR/Materials/PAX/Pharos*.bgsm and OUTDIR/Textures/PAX/Pharos*.dds.
The T-51's texture is a grey mask: a palette column is its grey halved. Clean plate is nearly white (column 120 and up) and becomes bronze; the clouded and
shaded plate just under it (96 to 119) becomes verdigris, as if it had grown in the hollows; the trim (28 to 95) is dark bronze; rubber stays as it is.
Other scripts load this with runpy for `swap`. The output is derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
cherry = runpy.run_path(os.path.join(HERE, "makecherry.py"))
chrome = runpy.run_path(os.path.join(HERE, "makechrome.py"))
MATERIALS, PALETTES, HEADER = cherry["MATERIALS"], cherry["PALETTES"], cherry["HEADER"]
BRONZE, VERDIGRIS = (140, 93, 56), (92, 144, 120)         # a little under the diving helmet's own, since the T-51's metal shines more
# palette column -> color, straight lines between
RAMP = ((28, (40, 29, 21)), (60, (74, 50, 32)), (95, (104, 70, 43)), (96, (52, 84, 72)), (108, VERDIGRIS), (115, (112, 122, 90)), (121, BRONZE), (127, (158, 108, 66)))
FIRST_COLUMN = RAMP[0][0]
# our name, the vanilla material, its diffuse (as the material spells it)
TINTED = (("Launcher", "actors/robot/sentry/sentryshoulderlauncher", "Actors/SentryBot/ShoulderLauncher_d.dds"),
          ("Lantern", "architecture/unique/lighthouse/lighthousedetails01", "Architecture/Unique/Lighthouse/LighthouseDetails01_d.dds"))


def swap(strings):
    """A model's string table with the materials we painted replaced by ours."""
    ours = {"materials\\actors\\powerarmor\\%s.bgsm" % k: "materials\\PAX\\PharosT51%s.bgsm" % v for k, v in MATERIALS.items()}
    ours.update({"materials\\%s.bgsm" % old.replace("/", "\\"): "materials\\PAX\\Pharos%s.bgsm" % name for name, old, _ in TINTED})
    return [ours.get(s.lower().replace("/", "\\"), s) for s in strings]


def ramp(column):
    for (a, ca), (b, cb) in zip(RAMP, RAMP[1:]):
        if column <= b:
            t = (column - a) / (b - a)
            return tuple(ca[k] + (cb[k] - ca[k]) * t for k in range(3))
    return RAMP[-1][1]


def renamed(bgsm, old, new):
    o = struct.pack("<I", len(old) + 1) + old.encode() + b"\0"
    if bgsm.count(o) != 1:
        raise SystemExit("FAIL: %s is not in the material exactly once" % old)
    return bgsm.replace(o, struct.pack("<I", len(new) + 1) + new.encode() + b"\0")


def palette(dds):
    if struct.unpack_from("<I", dds, 128)[0] != cherry["DXGI_B8G8R8A8"]:
        raise SystemExit("FAIL: the palette is not uncompressed B8G8R8A8")
    height, width = struct.unpack_from("<II", dds, 12)
    body, at, w, h = bytearray(dds[HEADER:]), 0, width, height
    while at < len(body):                                  # every mip level: columns shrink with the width
        for x in range(w):
            column = x * width / w
            if column >= FIRST_COLUMN:
                r, g, b = (round(c) for c in ramp(column))
                for y in range(h):
                    i = at + (y * w + x) * 4
                    body[i:i + 3] = bytes((b, g, r))
        at += w * h * 4
        w, h = max(1, w // 2), max(1, h // 2)
    return dds[:HEADER] + bytes(body)


def tint(p, name):
    """One texel of the launcher or the lantern: its light and dark stay, its color goes to bronze where the metal is worn or bare and verdigris where it is grey."""
    r, g, b = p
    light = (r + g + b) / 3
    warm = min(1.0, max(0.0, (r - b) / max(18.0, light * 0.55)))      # 0 grey, 1 rust or gold
    if name == "Launcher":                                 # clean plate bronze; the brown grime along its seams verdigris
        warm = 1.0 - warm if light < 85 else 1.0
    k = light / (62.0 if name == "Launcher" else 78.0)
    return tuple(max(0, min(255, round((BRONZE[c] * warm + VERDIGRIS[c] * (1 - warm)) * k * 0.92))) for c in range(3))


def main():
    root, out = sys.argv[1:3]
    rd = lambda p: open(os.path.join(root, p), "rb").read()
    for d in ("Textures/PAX", "Materials/PAX"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    put = lambda p, data: open(os.path.join(out, p), "wb").write(data)
    for old, stem in PALETTES.items():
        put("Textures/PAX/Pharos%s.dds" % stem, palette(rd("textures/" + old.lower())))
    for source, name in MATERIALS.items():
        bgsm = rd("materials/actors/powerarmor/%s.bgsm" % source)
        old = next(p for p in PALETTES if p.encode() in bgsm)
        put("Materials/PAX/PharosT51%s.bgsm" % name, renamed(bgsm, old, "PAX/Pharos%s.dds" % PALETTES[old]))
    template = rd("textures/actors/powerarmor/pa_palette_d.dds")
    for name, material, diffuse in TINTED:
        dds = rd("textures/" + diffuse.lower())
        size, fmt = struct.unpack_from("<I", dds, 12)[0], struct.unpack_from("<I", dds, 128)[0]
        img = chrome["decode"](dds, size, fmt)
        if size > 512:                                     # shown at a 26th of its size: half the texels are plenty
            img = chrome["mips"](img, size)[1]
        chrome["write_bgra"](os.path.join(out, "Textures/PAX/Pharos%s_d.dds" % name), template, [[tint(p, name) for p in row] for row in img])
        put("Materials/PAX/Pharos%s.bgsm" % name, renamed(rd("materials/%s.bgsm" % material), diffuse, "PAX/Pharos%s_d.dds" % name))
    print("wrote Pharos's %d palettes, %d materials and %d textures under %s" % (len(PALETTES), len(MATERIALS) + len(TINTED), len(TINTED), out))


if __name__ == "__main__":
    main()
