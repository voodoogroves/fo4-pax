#!/usr/bin/env python3
"""Brighter copies of the plants' materials for the Dark Whisperer. Standard library.

    writeglow.py PLANTS_DIR OUT_DIR FACTOR

PLANTS_DIR holds materials/ (the extracted vanilla .bgsm files); OUT_DIR gets Materials/PAX/Whisperer/Glow<Name>.bgsm with the emittance
multiple times FACTOR (an `--only name=factor` pair overrides one). Layout (BGSM v2, found by comparing the three plants): the six -1.0
wetness floats, then the root material string, then anisotropic (u8), emit enabled (u8), emit colour (3 floats), emit multiple (float).
"""
import os
import struct
import sys

# vanilla material (lower case, no extension) -> name of our copy
PLANTS = {
    "landscape/plants/wastelandfungusstalk01": "GlowStalk",
    "landscape/plants/fungusbrain01": "GlowBrain",
    "dlc04/landscape/plants/feverblossom01": "GlowFever",
}
NIF_PATH = "Materials\\PAX\\Whisperer\\%s.bgsm"


def swap(vanilla):
    """The material path to write into a nif for `vanilla` (as the nif spells it), or the same path when it has no glow copy."""
    key = vanilla.replace("\\", "/").lower()
    key = key[len("materials/"):] if key.startswith("materials/") else key
    key = key[:-5] if key.endswith(".bgsm") else key
    return NIF_PATH % PLANTS[key] if key in PLANTS else vanilla


def brighten(data, factor, colour=None):
    """A copy of one BGSM with the emittance multiple scaled (and the colour replaced when `colour` is given)."""
    d = bytearray(data)
    if d[:4] != b"BGSM" or struct.unpack_from("<I", d, 4)[0] != 2:
        raise SystemExit("not a BGSM version 2 file")
    marker = struct.pack("<6f", *([-1.0] * 6))
    at = d.find(marker)
    if at < 0 or d.find(marker, at + 1) >= 0:
        raise SystemExit("wetness floats not found exactly once")
    at += len(marker)
    at += 4 + struct.unpack_from("<I", d, at)[0]       # the root material string
    if d[at + 1] != 1:
        raise SystemExit("this material has no emittance")
    mult = struct.unpack_from("<f", d, at + 14)[0]
    struct.pack_into("<f", d, at + 14, mult * factor)
    if colour:
        struct.pack_into("<3f", d, at + 2, *colour)
    return bytes(d), mult


def main(plants, out, factor):
    os.makedirs(os.path.join(out, "Materials/PAX/Whisperer"), exist_ok=True)
    for key, name in PLANTS.items():
        data = open(os.path.join(plants, "materials", key + ".bgsm"), "rb").read()
        new, was = brighten(data, factor)
        open(os.path.join(out, "Materials/PAX/Whisperer", name + ".bgsm"), "wb").write(new)
        print("%s: emittance %.2f -> %.2f" % (name, was, was * factor))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]))
