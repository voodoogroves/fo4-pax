#!/usr/bin/env python3
"""Build PAX2.esp, the test plugin: now only the scavenger hunt's marker test (hunt.py), beside PAX. Its own plugin, only Fallout4.esm as master. Standard library.

  python3 -I build/test/build_pax2.py OUT.esp

Pax's Place was tried here first and moved into PAX on 2026-12-29 (build/paxsplace.py). Its ids here, 0x01000800 to 0x0100081F, 0x01000830 to 0x010008AF, 0x010008C0 to
0x010008FF and 0x01000900 to 0x0100176C, are used up: saves know them as the room's.
Nothing vanilla is changed: the plugin holds copies of the Commonwealth's record and of its persistent cell, with our two markers under that.
How to play it: docs/collection/hunt.md, "The marker test". Game-derived output: keep it out of git.
"""
import mmap
import struct
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import hunt  # noqa: E402
import places  # noqa: E402
from build_plugin import GAME, group, record, sub, text  # noqa: E402


def commonwealth():
    """The worldspace's record and its persistent cell's, as they are."""
    found = {}
    with open(GAME, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        def walk(at, end):
            while at + 24 <= end and len(found) < 2:
                size, = struct.unpack_from("<I", m, at + 4)
                if m[at:at + 4] == b"GRUP":
                    label, kind = struct.unpack_from("<II", m, at + 8)
                    if kind == 0 and m[at + 8:at + 12] == b"WRLD" or kind == 1 and label == places.COMMONWEALTH:
                        walk(at + 24, at + size)
                    at += size
                    continue
                form, = struct.unpack_from("<I", m, at + 12)
                if form in (places.COMMONWEALTH, places.PERSISTENT_CELL):
                    found[form] = m[at:at + 24 + size]
                at += 24 + size
        walk(0, len(m))
    return places.copied(found[places.COMMONWEALTH], ("OFST", "RNAM", "CLSZ")), places.copied(found[places.PERSISTENT_CELL])


def build():
    world, everywhere = commonwealth()
    markers = hunt.markers()
    cell = everywhere + places.children(6, places.PERSISTENT_CELL, places.children(8, places.PERSISTENT_CELL, b"".join(markers)))
    outside = world + places.children(1, places.COMMONWEALTH, cell)
    outside = b"GRUP" + struct.pack("<I4sIII", len(outside) + 24, b"WRLD", 0, 0, 0) + outside
    count = 6 + len(markers) + 2                         # four groups and two records outdoors, the markers, the quest and its group
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x2000)), text("CNAM", "voodoogroves"),
                                         text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]))
    return header + outside + group("QUST", [hunt.quest()])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
