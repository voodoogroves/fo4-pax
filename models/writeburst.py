#!/usr/bin/env python3
"""Juggernaut's ram plate burst: the mirelurk king's sonic blast, smaller and without its particles. Standard library.

  python3 -I writeburst.py mirelurkkingexplosion.nif OUT.nif [SIZE]

Played 2026-12-26 at full size with one on every enemy too: too much and too many (owner). The ripple and the glow get smaller by their own scale (SIZE, 0.5), so the
animation stays as it is; the particle add-on is hidden. Every change is made in place. The output is derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
Nif = runpy.run_path(os.path.join(HERE, "writeleg.py"))["claw"]["Nif"]
SCALES = {"refract001:0": 0.152, "Glow001:0": 0.144}       # the game's own
ADDON = "AddOnNode165"


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    nif, by = Nif(sys.argv[1]), float(sys.argv[3]) if len(sys.argv) == 4 else 0.5
    d, done = bytearray(nif.d), []
    for kind, at, size in nif.blocks:
        name = nif.string(struct.unpack_from("<i", d, at)[0]) if kind in ("BSTriShape", "BSValueNode") else None
        flags = at + 8 + 4 * struct.unpack_from("<I", d, at + 4)[0] + 4 if name else 0
        if name in SCALES:
            scale = struct.unpack_from("<f", d, flags + 52)[0]      # flags, 3 for the place, 9 for the turn
            if abs(scale - SCALES[name]) > 0.001:
                raise SystemExit("FAIL: %s is not laid out as expected" % name)
            struct.pack_into("<f", d, flags + 52, scale * by)
            done.append(name)
        elif name == ADDON:
            struct.pack_into("<I", d, flags, struct.unpack_from("<I", d, flags)[0] | 1)
            done.append(name)
    if sorted(done) != sorted([*SCALES, ADDON]):
        raise SystemExit("FAIL: changed only %r" % done)
    with open(sys.argv[2], "xb") as f:
        f.write(d)
    print("wrote %s, size %.2f" % (sys.argv[2], by))


if __name__ == "__main__":
    main()
