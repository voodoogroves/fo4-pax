#!/usr/bin/env python3
"""Build PAX2.esp, the shared test plugin. **Free since 2026-12-29: it is empty.** Standard library.

  python3 -I build/test/build_pax2.py OUT.esp

To try something: say so in docs/handoff.md, add its records to RECORDS here, and its scripts to pax2.sh. Clear both again when it passes or is dropped.
Its own plugin, only Fallout4.esm as master, ticked beside PAX. Ids 0x01000800 to 0x0100176C are used up (Pax's Place and the hunt's marker test were here): start at 0x01001800.
For a thing in the world, places.py has the helpers. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_plugin import group, record, sub, text  # noqa: E402

RECORDS = []                                             # (tag, [records])


def build():
    count = sum(len(records) + 1 for _, records in RECORDS)
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x2000)), text("CNAM", "voodoogroves"),
                                         text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]))
    return header + b"".join(group(tag, records) for tag, records in RECORDS)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
