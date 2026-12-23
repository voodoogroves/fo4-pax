#!/usr/bin/env python3
"""Build PAXBeaconTest.esp, a throwaway test: does a light node in a worn power armor model shine all the time,
all around? One light (a copy of the Generic Fire Glow light: warm, omnidirectional, no shadows, radius 1500,
a faint flicker) and one addon node (ADDN, number INDEX) that points at it. The model side is
models/writebeacon.py. Standard library.

  python3 -I build/test/build_beacon.py OUT.esp

Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import GAME, group, record, sub, text  # noqa: E402

LIGHT, NODE, INDEX = 0x01000800, 0x01000801, 3500
FIRE_LIGHT, FIRE_NODE = 0x000C954A, 0x000C9549       # Generic Fire Glow: the light and its addon node
RADIUS = 1500
AMBER = (255, 190, 100)
FLICKER = 0.06                                       # how much the light breathes (the vanilla fire glow: 0.45)


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def light():
    body = []
    for tag, data in vanilla("LIGH", FIRE_LIGHT):
        if tag == "EDID":
            data = b"PAXBeaconLight\0"
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<I", d, 4, RADIUS)
            struct.pack_into("<I", d, 8, AMBER[0] | AMBER[1] << 8 | AMBER[2] << 16)
            struct.pack_into("<ff", d, 32, FLICKER, 0.0)
            data = bytes(d)
        body.append(sub(tag, data))
    return record("LIGH", LIGHT, b"".join(body))


def node():
    body = []
    for tag, data in vanilla("ADDN", FIRE_NODE):
        if tag == "EDID":
            data = b"PAXBeaconNode\0"
        elif tag == "DATA":
            data = struct.pack("<i", INDEX)
        elif tag == "LNAM":
            data = struct.pack("<I", LIGHT)
        body.append(sub(tag, data))
    return record("ADDN", NODE, b"".join(body))


def build():
    groups = [("LIGH", [light()]), ("ADDN", [node()])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x801)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
