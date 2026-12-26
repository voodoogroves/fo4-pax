#!/usr/bin/env python3
"""Make the Juggernaut's paint: aged ivory T-51, dark gray sentry armor and tank parts, old gold launchers and helmet (owner, 2026-12-25). Standard library.

  python3 -I makejuggernaut.py PAINTROOT OUTDIR

PAINTROOT holds the vanilla materials/ and textures/ (build/juggernaut-quick.sh unpacks them into work/juggernaut/paint). Writes OUTDIR/Materials/PAX/Juggernaut*.bgsm
and OUTDIR/Textures/PAX/Juggernaut*.dds. The colors and the recolor itself are the approved picture's (juggernaut_scratch/colors.py, "ivory").
The T-51 gets new palettes (as makepharos.py; rubber stays as it is). The other textures are recolored inside their compressed blocks: only each block's two colors
change, so size, detail and mip levels stay the game's. Other scripts load this with runpy for `swap`. The output is derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
pharos = runpy.run_path(os.path.join(HERE, "makepharos.py"))
colors = runpy.run_path(os.path.join(HERE, "juggernaut_scratch", "colors.py"))
MATERIALS, PALETTES, HEADER, FIRST_COLUMN, renamed = (pharos[k] for k in ("MATERIALS", "PALETTES", "HEADER", "FIRST_COLUMN", "renamed"))
strings_of, tone, PAINT = colors["T"]["strings_of"], colors["tone"], colors["SCHEMES"]["ivory"]
GAIN = 1.0                                                 # the picture has 1.15; the game's metal shines by itself
# the vanilla material: its color in the scheme
SENTRY, ROBO = "actors/robot/sentry/", "dlc01/armor/roboarmor/"
TINTED = {SENTRY + "sentryhead": "cowl", SENTRY + "sentrytorsoarmor": "belly", SENTRY + "sentrylegarmor": "legs", SENTRY + "sentryarms": "arms",
          SENTRY + "sentryshoulderlauncher": "tubes", SENTRY + "sentrytorso": "neck", "setdressing/tank/tank1": "tank",
          ROBO + "robosentryhelmet": "helmet", ROBO + "roboarmorassaultronhelm": "helmet", ROBO + "roboneckcuff": "helmet"}
ours = lambda material: "Juggernaut_%s" % os.path.basename(material)


def swap(strings):
    """A model's string table with the materials we painted replaced by ours."""
    new = {"materials/actors/powerarmor/%s.bgsm" % k: k for k in MATERIALS}
    new.update({"materials/%s.bgsm" % k: k for k in TINTED})
    return ["materials\\PAX\\%s.bgsm" % ours(new[k]) if (k := s.lower().replace("\\", "/")) in new else s for s in strings]


def rgb(c):
    return ((c >> 11) * 255 + 15) // 31, ((c >> 5 & 63) * 255 + 31) // 63, ((c & 31) * 255 + 15) // 31


def pack(c):
    return (c[0] * 31 + 127) // 255 << 11 | (c[1] * 63 + 127) // 255 << 5 | (c[2] * 31 + 127) // 255


def blocks(dds):
    """The step and offset of a texture's color blocks, and where its largest mip ends."""
    height, width = struct.unpack_from("<II", dds, 12)
    fmt = struct.unpack_from("<I", dds, 128)[0]
    if dds[84:88] != b"DX10" or fmt not in (71, 77):
        raise SystemExit("FAIL: not a BC1 or BC3 texture")
    step = 8 if fmt == 71 else 16
    return step, HEADER + step - 8, HEADER + width // 4 * (height // 4) * step


def median(dds):
    step, first, end = blocks(dds)
    tops = sorted(max((a + b) // 2 for a, b in zip(rgb(c0), rgb(c1))) for at in range(first, end, step * 5) for c0, c1 in (struct.unpack_from("<2H", dds, at),))
    return max(30, tops[len(tops) // 2])


def tint(dds, to):
    step, first, _ = blocks(dds)
    out, middle, seen = bytearray(dds), median(dds), {}
    for at in range(first, len(dds), step):
        c0, c1, picks = struct.unpack_from("<2HI", dds, at)
        n0, n1 = (seen[c] if c in seen else seen.setdefault(c, pack(tone(rgb(c), to, middle, GAIN))) for c in (c0, c1))
        if step == 8 and c0 > c1:                          # BC1 with four shades: the first color has to stay the larger one
            if n0 < n1:
                n0, n1, picks = n1, n0, picks ^ 0x55555555
            elif n0 == n1:
                picks = 0
        elif step == 8 and n0 > n1:                        # three shades and a hole: the other way round
            n0, n1, picks = n1, n0, picks ^ (~picks >> 1 & 0x55555555)
        struct.pack_into("<2HI", out, at, n0, n1, picks)
    return bytes(out)


def palette(dds, column):
    """The palette with every plate and trim column in ivory, the brightest held back so the forearms match the rest; `column` is the plate's usual one."""
    if struct.unpack_from("<I", dds, 128)[0] != 87:
        raise SystemExit("FAIL: the palette is not uncompressed B8G8R8A8")
    height, width = struct.unpack_from("<II", dds, 12)
    middle = max(dds[HEADER + column * 4:][:3])
    body, at, w, h = bytearray(dds[HEADER:]), 0, width, height
    while at < len(body):                                  # every mip level: columns shrink with the width
        for x in range(w):
            if x * width / w >= FIRST_COLUMN:
                for y in range(h):
                    i = at + (y * w + x) * 4
                    b, g, r = body[i:i + 3]
                    body[i:i + 3] = tone((r, g, b), PAINT["t51"], middle, GAIN, 1.1)[::-1]
        at += w * h * 4
        w, h = max(1, w // 2), max(1, h // 2)
    return dds[:HEADER] + bytes(body)


def main():
    root, out = sys.argv[1:3]
    rd = lambda p: open(os.path.join(root, p.lower()), "rb").read()
    for d in ("Textures/PAX", "Materials/PAX"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    put = lambda p, data: open(os.path.join(out, p), "wb").write(data)
    column = median(rd("textures/actors/powerarmor/t51body01_d.dds")) // 2
    for old, stem in PALETTES.items():
        put("Textures/PAX/Juggernaut%s.dds" % stem, palette(rd("textures/" + old), column))
    for source in MATERIALS:
        bgsm = rd("materials/actors/powerarmor/%s.bgsm" % source)
        old = next(p for p in PALETTES if p.encode() in bgsm)
        put("Materials/PAX/%s.bgsm" % ours(source), renamed(bgsm, old, "PAX/Juggernaut%s.dds" % PALETTES[old]))
    made = {}                                              # two materials can share a texture and a color
    for material, group in TINTED.items():
        bgsm = rd("materials/%s.bgsm" % material)
        old = strings_of(bgsm)[0]
        look = (old.lower(), PAINT[group])
        if look not in made:
            made[look] = "PAX/%s_d.dds" % ours(material)
            put("Textures/" + made[look], tint(rd("textures/" + old.replace("\\", "/")), PAINT[group]))
        put("Materials/PAX/%s.bgsm" % ours(material), renamed(bgsm, old, made[look]))
    print("wrote the Juggernaut's %d palettes, %d materials and %d textures under %s; plate column %d" % (len(PALETTES), len(MATERIALS) + len(TINTED), len(made), out, column))


if __name__ == "__main__":
    main()
