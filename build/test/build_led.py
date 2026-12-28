#!/usr/bin/env python3
"""Build a test copy of PAX.esp in which two tapes wear a pulsing light: Bulwark's the pinpoint (A), Berserker's the one with a halo (B).

  python3 -I build/test/build_led.py OUT.esp

Same file name, ids and records as the real plugin; only those two tapes' models and names differ. It goes in the MO2 mod "PAX Training Test", above PAX in
MO2's priority. Never in a release. Game-derived output: keep it out of git.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_plugin  # noqa: E402
import tapes  # noqa: E402

LED = {tapes.FIRST_TAPE: ("PAX\\Tapes\\TapeLedPin.nif", " (LED A)"), tapes.FIRST_TAPE + 1: ("PAX\\Tapes\\TapeLedHalo.nif", " (LED B)")}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    plain, model = tapes.tape, tapes.MODEL

    def tape(form, edid, name):
        tapes.MODEL, extra = LED.get(form, (model, ""))
        return plain(form, edid, name + extra)
    tapes.tape = tape
    with open(sys.argv[1], "xb") as f:
        f.write(build_plugin.build())
    print(sys.argv[1])
