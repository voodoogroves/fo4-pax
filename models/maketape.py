#!/usr/bin/env python3
"""The PAX tapes' own look: the vanilla holotape in Bulwark's hazard orange and bone. Standard library plus ffmpeg (which reads the game's texture).

  python3 -I maketape.py EXTRACTED OUTDIR

EXTRACTED holds the vanilla meshes/props/holotape_prop.nif and textures/animobjects/pipboy/holotape01_d.dds. Writes OUTDIR/Meshes/PAX/Tapes/Tape.nif and
OUTDIR/Textures/PAX/Tapes/PAXTapes_HazardBone_d.dds. The model has no material file: it names its texture itself, and our name is exactly as long as the
vanilla one, so nothing else in the file moves. Vanilla holotapes are untouched. Derived from game files: keep the output out of every repo.
"""
import os
import runpy
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 512
OLD, NEW = b"textures\\animobjects\\pipboy\\HoloTape01_d.dds", b"textures\\PAX\\Tapes\\PAXTapes_HazardBone_d.dds"
ORANGE, CREAM = (203, 138, 64), (230, 216, 163)          # the vanilla panel and case
HAZARD, BONE = (250, 98, 8), (244, 239, 222)             # ours


def colorful(c):
    return (max(c) - min(c)) / max(c) if max(c) else 0


def repaint(c, middle=colorful(CREAM), full=colorful(ORANGE)):
    """How colorful a texel is says what it belongs to: grey stays, cream turns bone, orange turns hazard, the edges between them blend. Shading is kept."""
    s = colorful(c)
    if s <= middle:
        a, b, k = c, [c[i] / CREAM[i] * BONE[i] for i in range(3)], s / middle
    else:
        k = min(1, (s - middle) / (full - middle))
        light = max(c) / (CREAM[0] + (ORANGE[0] - CREAM[0]) * k)
        a, b = [light * v for v in BONE], [light * v for v in HAZARD]
    return bytes(max(0, min(255, round(p + (q - p) * k))) for p, q in zip(a, b))


def main():
    src, out = sys.argv[1:3]
    model = open(os.path.join(src, "meshes/props/holotape_prop.nif"), "rb").read()
    if len(OLD) != len(NEW) or model.count(OLD) != 1:
        raise SystemExit("FAIL: the tape's texture name is not in the model exactly once, or ours has another length")
    rgb = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(src, "textures/animobjects/pipboy/holotape01_d.dds"), "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    if len(rgb) != SIZE * SIZE * 3:
        raise SystemExit("FAIL: the tape's texture is not %d x %d" % (SIZE, SIZE))
    known = {}
    texels = [rgb[i:i + 3] for i in range(0, len(rgb), 3)]
    new = b"".join(known.get(c) or known.setdefault(c, repaint(c)) for c in texels)
    dds = runpy.run_path(os.path.join(HERE, "makekaiju.py"))["dds"](new, SIZE)
    for path, data in (("Meshes/PAX/Tapes/Tape.nif", model.replace(OLD, NEW)), (NEW.decode().replace("\\", "/").replace("textures", "Textures", 1), dds)):
        path = os.path.join(out, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(data)
        print("wrote %s, %d bytes" % (path, len(data)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main()
