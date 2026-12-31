#!/usr/bin/env python3
"""Build PAX.esp with the test of Sapper's new right arm in it: the whole normal plugin plus a perk like Dense's (half damage from explosions), the effect that
gives it, and a spell of 8 seconds a script can cast on a friend (as Pharos's shelter). Played by papyrus/PAX/BlanketTest.psc. Standard library.
Ids from Sapper's block, kept for the real arm if it passes: 0x030009FB (perk), 0x030009FC (effect), 0x030009FD (spell). Game-derived output: keep it out of git.

  python3 -I build/test/build_blanket.py OUT.esp
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_plugin  # noqa: E402
from build_plugin import record, sub, text, u32  # noqa: E402
from cherrybomb import vanilla  # noqa: E402

PERK, EFFECT, SPELL = 0x030009FB, 0x030009FC, 0x030009FD
DENSE_PERK, DENSE_EFFECT, FRIEND_EFFECT, PLAIN_SPELL = 0x245B04, 0x245B01, 0x36940, 0x1FE6AE      # the last two as in build/pharos.py
SECONDS = 8


def groups():
    fields = vanilla("PERK", DENSE_PERK)
    if [d for t, d in fields if t in ("DATA", "EPFD")][1:] != [bytes((124, 3, 1)), struct.pack("<f", 0.5)]:
        raise SystemExit("FAIL: Dense's perk is not as expected")
    words = {"EDID": b"PAXSapperBlanketPerk\0", "FULL": b"Blast Blanket\0", "DESC": b"Explosions hurt less.\0"}
    perk = record("PERK", PERK, b"".join(sub(t, words.get(t, d)) for t, d in fields))
    data, friend = bytearray(dict(vanilla("MGEF", DENSE_EFFECT))["DATA"]), dict(vanilla("MGEF", FRIEND_EFFECT))["DATA"]
    if struct.unpack_from("<I", data, 136)[0] != DENSE_PERK or struct.unpack_from("<I", data, 80)[0] != 0 or struct.unpack_from("<I", friend, 80)[0] != 1:
        raise SystemExit("FAIL: Dense's effect is not as expected")
    data[:4], data[80:84] = friend[:4], friend[80:84]           # cast for a time, not worn
    struct.pack_into("<I", data, 136, PERK)
    effect = record("MGEF", EFFECT, b"".join([text("EDID", "PAXSapperBlanketEffect"), text("FULL", "Blast Blanket"), sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    spell = record("SPEL", SPELL, b"".join([
        text("EDID", "PAXSapperBlanket"), sub("OBND", bytes(12)), text("FULL", "Blast Blanket"), sub("SPIT", dict(vanilla("SPEL", PLAIN_SPELL))["SPIT"]),
        u32("EFID", EFFECT), sub("EFIT", struct.pack("<fII", 1.0, 0, SECONDS))]))
    return [("PERK", [perk]), ("MGEF", [effect]), ("SPEL", [spell])]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build_plugin.build(groups()))
    print(sys.argv[1])
