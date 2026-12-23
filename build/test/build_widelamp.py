#!/usr/bin/env python3
"""Build PAXWideLampTest.esp, a throwaway test: widen the power armor helmet lamp. Overrides the T-51 headlamp's light
(PAT45HeadlampLight 0x0013A141, the one the lamp's addon node points at), every other headlamp light, and the default power
armor headlamp light (0x000B48A0, which first person may use) so each is omnidirectional, warm amber, radius 1800, steady. Standard library.

  python3 -I build/test/build_widelamp.py OUT.esp

Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import GAME, group, record, sub, text  # noqa: E402

EXTRA = (0x000B48A0,)         # the default power armor headlamp light, which first person may use
RADIUS = 1800
AMBER = (255, 190, 100)
OMNI = 0x8000                 # the vanilla lamp's 0x4000 (a spotlight) swapped for this


def vanilla(wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {"LIGH"}) if formid == wanted)


def lights():
    """Every headlamp light in the game (the lights of all the lamp colours and frames, not just the plain T-51 one: the
    player's helmet may wear any of them) and EXTRA."""
    out = {formid for _, formid, fields in esp.records(str(GAME), {"LIGH"})
           if b"headlamp" in dict(fields).get("EDID", b"").lower()}
    return sorted(out | set(EXTRA))


def wide(formid):
    body = []
    for tag, data in vanilla(formid):
        if tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<I", d, 4, RADIUS)
            struct.pack_into("<I", d, 8, AMBER[0] | AMBER[1] << 8 | AMBER[2] << 16)
            flags = struct.unpack_from("<I", d, 12)[0]
            struct.pack_into("<I", d, 12, (flags & ~0x4000) | OMNI)
            data = bytes(d)
        body.append(sub(tag, data))
    return record("LIGH", formid, b"".join(body))


def build():
    records = [wide(f) for f in lights()]
    count = len(records) + 1
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x800)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + group("LIGH", records)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
