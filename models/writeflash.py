#!/usr/bin/env python3
"""Pharos's flash effect: the pulse grenade's explosion without its electricity, in warm white. Standard library.

  python3 -I writeflash.py explosiongrenadeemp.nif OUT.nif

Played 2026-12-25 with the vanilla model: bright, but the electric arcs were a bit much (owner). The six lightning strips and the flying arcs are
hidden, not cut out (the "hidden" flag, which the file's own strip shapes already use), so the animation's links stay whole; the blue smoke, sparkles
and inner light turn warm. Every change is made in place, so no block changes size. The output is derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
Nif = leg["claw"]["Nif"]
HIDE = ["LightningV"] + ["LightningV%03d" % n for n in range(1, 6)] + ["PArrayArcs"]
SMOKE, LIGHT, SPARKLE = (0.95, 0.88, 0.74), (1.0, 0.94, 0.82), (1.0, 0.80, 0.50)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    nif = Nif(sys.argv[1])
    d = bytearray(nif.d)
    hidden, warmed = [], []

    def keys(at, size, old, new):
        """Color keys: count, kind (2: ten floats a key), then time, red, green, blue, ... Recolor those that hold `old`."""
        count, kind = struct.unpack_from("<2I", d, at)
        if kind != 2 or size != 8 + 40 * count:
            return 0
        done = 0
        for k in range(count):
            place = at + 8 + 40 * k + 4
            if all(abs(a - b) < 0.02 for a, b in zip(struct.unpack_from("<3f", d, place), old)):
                struct.pack_into("<3f", d, place, *new)
                done += 1
        return done

    for kind, at, size in nif.blocks:
        name = nif.string(struct.unpack_from("<i", d, at)[0]) if kind in ("NiNode", "NiParticleSystem") else None
        if name in HIDE:
            flags = at + 8 + 4 * struct.unpack_from("<I", d, at + 4)[0] + 4
            if struct.unpack_from("<I", d, flags)[0] != 0xE:
                raise SystemExit("FAIL: %s is not laid out as expected" % name)
            struct.pack_into("<I", d, flags, 0xF)
            hidden.append(name)
        elif kind == "NiPosData":
            if keys(at, size, (0.33, 0.49, 0.85), SMOKE):
                warmed.append("smoke animation")
            if keys(at, size, (0.0, 0.68, 1.0), LIGHT):
                warmed.append("light")
        elif kind == "BSEffectShaderProperty":
            length = struct.unpack_from("<I", d, at + 36)[0]
            color = at + 44 + length + 16
            texture = bytes(d[at + 40:at + 40 + length]).lower()
            now = struct.unpack_from("<3f", d, color)
            if b"smokepuff04anim" in texture and abs(now[2] - 0.85) < 0.02:
                struct.pack_into("<3f", d, color, *SMOKE)
                warmed.append("smoke")
            elif b"bitsglowybits01atlas" in texture and now == (1.0, 1.0, 1.0):
                struct.pack_into("<3f", d, color, *SPARKLE)
                warmed.append("sparkles")
    if sorted(hidden) != sorted(HIDE) or sorted(warmed) != ["light", "smoke", "smoke animation", "sparkles"]:
        raise SystemExit("FAIL: hid %r, warmed %r" % (hidden, warmed))
    with open(sys.argv[2], "xb") as f:
        f.write(d)
    print("wrote %s; hid %s; warmed %s" % (sys.argv[2], ", ".join(hidden), ", ".join(warmed)))


if __name__ == "__main__":
    main()
