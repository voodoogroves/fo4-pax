#!/usr/bin/env python3
"""Build PAXLightTest.esp, a throwaway test: does a light that a script places and pins to the player's head shine in
first person? One light (0x802, a copy of the Generic Fire Glow light: warm, omnidirectional, radius 1500), one hidden
ability (0x800) whose effect (0x801) runs PAX:LightTest. Standard library.

  python3 -I build/test/build_light.py OUT.esp

Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (GAME, MEDIC_ABILITY, MEDIC_EFFECT, attached_script, group, record, sub, text,  # noqa: E402
                          u32)

SPELL, EFFECT, LIGHT = 0x01000800, 0x01000801, 0x01000802
FIRE_LIGHT = 0x000C954A
RADIUS = 1500
AMBER = (255, 190, 100)
FLICKER = 0.06


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def light():
    body = []
    for tag, data in vanilla("LIGH", FIRE_LIGHT):
        if tag == "EDID":
            data = b"PAXLightTestLight\0"
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<I", d, 4, RADIUS)
            struct.pack_into("<I", d, 8, AMBER[0] | AMBER[1] << 8 | AMBER[2] << 16)
            struct.pack_into("<ff", d, 32, FLICKER, 0.0)
            data = bytes(d)
        body.append(sub(tag, data))
    return record("LIGH", LIGHT, b"".join(body))


def build():
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    effect = record("MGEF", EFFECT, b"".join([
        text("EDID", "PAXLightTestEffect"), attached_script("PAX:LightTest"), text("FULL", "PAX Light Test"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    source = dict(vanilla("SPEL", MEDIC_ABILITY))
    spell = record("SPEL", SPELL, b"".join([
        text("EDID", "PAXLightTest"), sub("OBND", bytes(12)), text("FULL", "PAX Light Test"),
        text("DESC", ""), sub("SPIT", source["SPIT"]), u32("EFID", EFFECT),
        sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    groups = [("MGEF", [effect]), ("SPEL", [spell]), ("LIGH", [light()])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x803)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
