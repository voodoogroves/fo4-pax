#!/usr/bin/env python3
"""Build PAX.esp with the bash test in it: the whole normal plugin plus one hidden ability (0x020009DF) whose effect (0x020009DE) runs PAX:BashTest.
In PAX itself, so there is no second test mod to tick. Standard library. Game-derived output: keep it out of git.

  python3 -I build/test/build_bash.py OUT.esp
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_plugin  # noqa: E402
import esp  # noqa: E402
from build_plugin import GAME, MEDIC_ABILITY, record, script_effect, sub, text, u32  # noqa: E402

EFFECT, SPELL = 0x020009DE, 0x020009DF


def ability():
    spit = next(dict(f)["SPIT"] for _, i, f in esp.records(str(GAME), {"SPEL"}) if i == MEDIC_ABILITY)
    return record("SPEL", SPELL, b"".join([text("EDID", "PAXBashTest"), sub("OBND", bytes(12)), text("FULL", "PAX Bash Test"), text("DESC", ""),
                                           sub("SPIT", spit), u32("EFID", EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build_plugin.build([("MGEF", [script_effect(EFFECT, "PAXBashTestEffect", "PAX:BashTest", "PAX Bash Test")]), ("SPEL", [ability()])]))
    print(sys.argv[1])
