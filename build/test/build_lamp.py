#!/usr/bin/env python3
"""Build PAXLampTest.esp, a throwaway test: can a script hear the Pip-Boy light (the power armor helmet
lamp) switch on and off? One hidden ability whose script (PAX:LampTest) listens for the animation events
pipboyLightOn and pipboyLightOff. Standard library.

  python3 -I build/test/build_lamp.py OUT.esp

Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (GAME, MEDIC_ABILITY, MEDIC_EFFECT, attached_script, group, record, sub, text,  # noqa: E402
                          u32)

EFFECT, SPELL = 0x01000801, 0x01000800


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def build():
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    effect = record("MGEF", EFFECT, b"".join([
        text("EDID", "PAXLampTestEffect"), attached_script("PAX:LampTest"), text("FULL", "PAX Lamp Test"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    source = dict(vanilla("SPEL", MEDIC_ABILITY))
    spell = record("SPEL", SPELL, b"".join([
        text("EDID", "PAXLampTest"), sub("OBND", bytes(12)), text("FULL", "PAX Lamp Test"),
        text("DESC", ""), sub("SPIT", source["SPIT"]), u32("EFID", EFFECT),
        sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    groups = [("MGEF", [effect]), ("SPEL", [spell])]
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
