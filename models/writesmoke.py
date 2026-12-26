#!/usr/bin/env python3
"""Juggernaut's countermeasure smoke: the game's small smokestack plume, lighter. Standard library.

  python3 -I writesmoke.py smokestacksmall.nif OUT.nif

Played 2026-12-26 as the game has it: the best of four, "if a bit dark" (owner). Its dark layer gets nearly the color of the other two (DARK), and all three are
brightened (BRIGHT, the shader's own factor). Every change is made in place. The output is derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
Nif = runpy.run_path(os.path.join(HERE, "writeleg.py"))["claw"]["Nif"]
DARK, BRIGHT = (0.9, 0.9, 0.9), 1.4


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    nif = Nif(sys.argv[1])
    d, dark, bright = bytearray(nif.d), 0, 0
    for kind, at, size in nif.blocks:
        if kind != "BSEffectShaderProperty":
            continue
        length = struct.unpack_from("<I", d, at + 36)[0]
        if not length:                                     # the plume's invisible middle piece
            continue
        color = at + 44 + length + 16
        now = struct.unpack_from("<5f", d, color)          # red, green, blue, how solid, the factor
        if now[4] != 1.0 or now[0] != now[1] or now[1] != now[2]:
            raise SystemExit("FAIL: the smoke is not laid out as expected: %r" % (now,))
        if now[0] < 0.6:
            struct.pack_into("<3f", d, color, *DARK)
            dark += 1
        struct.pack_into("<f", d, color + 16, BRIGHT)
        bright += 1
    if (dark, bright) != (1, 3):
        raise SystemExit("FAIL: %d dark layers and %d in all" % (dark, bright))
    with open(sys.argv[2], "xb") as f:
        f.write(d)
    print("wrote %s" % sys.argv[2])


if __name__ == "__main__":
    main()
