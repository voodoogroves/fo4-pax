#!/usr/bin/env python3
"""Pax's office: rusty things somebody has been looking after. Turns the rust of a few vanilla textures back towards the metal or paint under it; chips, scratches and
shading stay (owner: old, with wear and tear, but cleaner). Standard library plus ffmpeg.

  python3 -I makeclean.py EXTRACTED OUTDIR

EXTRACTED holds the vanilla materials/ and textures/ of LOOKS. Writes OUTDIR/Materials/PAX/Office/*.bgsm and OUTDIR/Textures/PAX/Office/*_d.dds; build/test/build_pax2.py
swaps them in on the office's own things, so the rest of the game stays rusty. Derived from game files: keep the output out of every repo.
"""
import os
import runpy
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
# material: (its texture, ours, the clean color under the rust, how much of the rust goes, how far dark rust is lifted to that color's lightness, how much grime is lifted)
LOOKS = {
    "setdressing/garage/garagecabinet01": ("GarageCabinet", (160, 159, 142), 0.45, 0.3, 0.0),
    "setdressing/workstations/workstationcookinga01": ("Stove", (118, 117, 115), 0.8, 0.45, 0.2),
    "setdressing/workstations/workstationcookingb01": ("StoveTop", (118, 118, 116), 0.75, 0.4, 0.15),
    "setdressing/workstations/workstationchemistrya01": ("ChemistryBench", (128, 126, 122), 0.8, 0.5, 0.1),
    "setdressing/workstations/workstationchemistrya02": ("ChemistrySet", (128, 126, 124), 0.65, 0.4, 0.1),
    "dlc05/setdressing/padisplay/dlc05_padisplay01": ("Display", (134, 130, 124), 0.8, 0.5, 0.15),
    "dlc05/setdressing/padisplay/dlc05_padisplay02": ("DisplayBase", (104, 102, 98), 0.8, 0.4, 0.15)}


def ramp(v, lo, hi):
    return max(0.0, min(1.0, (v - lo) / (hi - lo)))


def wiped(c, clean, gone, lift, grime):
    """Rust is told by its hue, between red and yellow, and by how colorful it is: red paint, brass and cream stay as they are."""
    r, g, b = c
    if r > b and r:
        hue = (r - g) / (r - b)
        rust = ramp((r - b) / r, 0.12, 0.4) * ramp(hue, 0.2, 0.35) * (1 - ramp(hue, 0.8, 0.92))
    else:
        rust = 0.0
    light = 0.3 * r + 0.59 * g + 0.11 * b
    base = 0.3 * clean[0] + 0.59 * clean[1] + 0.11 * clean[2]
    goal = light + (base - light) * lift
    k = rust * gone
    out = [v + (clean[i] / base * goal - v) * k for i, v in enumerate(c)]
    up = grime * (1 - k) * ramp(base - light, 0, base)
    dim = ramp(48 - light, 0, 20)                          # what is nearly black keeps no color: it only shows as blotches
    out = [v + (light - v) * dim * (1 - k) for v in out]
    return bytes(max(0, min(255, round(v + (clean[i] / base * light * 1.0 + (base - light) * 0.5 - v) * up))) for i, v in enumerate(out))


def make(job):
    material, (name, *how), src, out = job
    kaiju, strings_of = runpy.run_path(os.path.join(HERE, "makekaiju.py")), runpy.run_path(os.path.join(HERE, "texpreview.py"))["strings_of"]
    bgsm = open(os.path.join(src, "materials", material + ".bgsm"), "rb").read()
    path = os.path.join(src, "textures", strings_of(bgsm)[0].replace("\\", "/").lower())
    old = open(path, "rb").read()
    size, wide = struct.unpack_from("<2I", old, 12)
    if size != wide:
        raise SystemExit("FAIL: %s is not square" % path)
    rgb = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    known = {}
    new = b"".join([known.get(c) or known.setdefault(c, wiped(c, *how)) for c in (rgb[i:i + 3] for i in range(0, len(rgb), 3))])
    dds = kaiju["dds"](new, size)
    if bgsm[42]:                                           # it has holes: keep the vanilla ones, which BC3 stores beside each color block
        if struct.unpack_from("<I", old, 128)[0] != 77 or len(old) - 148 != 2 * (len(dds) - 148):
            raise SystemExit("FAIL: %s has holes and is not BC3 with all its mip levels" % path)
        body = b"".join([old[148 + 2 * i:156 + 2 * i] + dds[148 + i:156 + i] for i in range(0, len(dds) - 148, 8)])
        dds = dds[:20] + struct.pack("<I", 2 * struct.unpack_from("<I", dds, 20)[0]) + dds[24:128] + struct.pack("<I", 77) + dds[132:148] + body
    for path, data in (("Materials/PAX/Office/%s.bgsm" % name, kaiju["material"](bgsm, {0: "PAX/Office/%s_d.dds" % name}, strings_of)),
                       ("Textures/PAX/Office/%s_d.dds" % name, dds)):
        path = os.path.join(out, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
    return name


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    with ProcessPoolExecutor(4) as pool:
        for name in pool.map(make, [(m, how, *sys.argv[1:3]) for m, how in LOOKS.items()]):
            print("wiped", name)
