#!/usr/bin/env python3
"""Build a test copy of PAX.esp in which Looming Presence gives +100 at every step, so a speech check should always work in power armor.

  python3 -I build/test/build_looming.py OUT.esp

Same file name, ids and records as the real plugin; only that perk's numbers, and the training's name and text, differ. It goes in the MO2 mod "PAX Training Test",
above PAX in MO2's priority, so its PAX.esp wins while the mod is ticked. Never in a release. Game-derived output: keep it out of git.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_plugin  # noqa: E402
import training  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    training.check()                                     # against the real numbers, before they change
    training.check = lambda: None
    training.LOOMING = (100.0, 100.0, 100.0)
    training.WORDS["looming presence"].update(name="Looming Presence TEST", description="TEST COPY: +100 to persuasion in power armor.")
    with open(sys.argv[1], "xb") as f:
        f.write(build_plugin.build())
    print(sys.argv[1])
