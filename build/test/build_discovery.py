#!/usr/bin/env python3
"""Build PAXDiscovery.esp, a throwaway test: which conditions hide our recipes, and whether a tape
unlocks one on pickup. Standard library.

  python3 -I build/test/build_discovery.py OUT.esp

Four chemistry station recipes (Utility), one steel each: A has no condition (the control), B needs
a global to be 1, C needs stage 10 of a quest to be done, D needs the player to hold a token. The
pickup tape (script PAX:DiscoveryTape) sets B's global. The console helpers are PAX:DiscoveryTest.
Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (CHEMLAB, GAME, RECIPE_UTILITY, STEEL, attached_script, group, record, sub,  # noqa: E402
                          text, u32)

# Record IDs; the scripts look them up by these numbers.
GLOBAL, QUEST, TOKEN, TAPE, BOX = 0x01000800, 0x01000801, 0x01000802, 0x01000807, 0x01000808
LOCKET, COMMON_TAPE, METAL_BOX = 0x00059B34, 0x0021C986, 0x000CD29D     # vanilla records copied
STAGE = 10
GET_ITEM_COUNT, GET_STAGE_DONE, GET_GLOBAL_VALUE = 47, 59, 74           # condition functions
EQUAL, GREATER = 0x00, 0x40
PLAYER = 0x00000014


def condition(function, first, second=0, op=EQUAL, value=1.0, on_player=False):
    run_on, reference = (2, PLAYER) if on_player else (0, 0)
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", op, value, function, first, second, run_on, reference, -1))


def copy(kind, source, formid, edid, name, drop=(), extra=()):
    """A vanilla record under our ID, editor ID and name, with extra fields after the editor ID."""
    fields = next(fields for _, found, fields in esp.records(str(GAME), {kind}) if found == source)
    body = []
    for tag, data in fields:
        if tag == "EDID":
            body += [text("EDID", edid), *extra]
        elif tag == "FULL":
            body.append(text("FULL", name))
        elif tag not in drop:
            body.append(sub(tag, data))
    return body


def item(formid, edid, name):
    return record("MISC", formid, b"".join(copy("MISC", LOCKET, formid, edid, name, drop=("CVPA", "CDIX"))))


def recipe(formid, edid, made, gate=b""):
    return record("COBJ", formid, b"".join([
        text("EDID", edid), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""), gate,
        u32("CNAM", made), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))


def build():
    flag = record("GLOB", GLOBAL, text("EDID", "PAXTestFlag") + sub("FLTV", struct.pack("<f", 0.0)))
    # A bare quest, not started with the game: one stage, no aliases, objectives or script.
    quest = record("QUST", QUEST, b"".join([
        text("EDID", "PAXTestQuest"), sub("DNAM", bytes(12)), sub("NEXT", b""),
        sub("INDX", struct.pack("<HBB", STAGE, 0, 0)), sub("QSDT", bytes(1)), u32("ANAM", 0)]))
    results = [(0x01000803 + n, "PAXTestResult" + letter, "PAX Test %s %s" % (letter, word))
               for n, (letter, word) in enumerate((("A", "Control"), ("B", "Global"), ("C", "Stage"),
                                                   ("D", "Item")))]
    items = [item(TOKEN, "PAXTestToken", "PAX Test Token")] + [item(*result) for result in results]
    gates = [b"", condition(GET_GLOBAL_VALUE, GLOBAL),
             condition(GET_STAGE_DONE, QUEST, STAGE),
             condition(GET_ITEM_COUNT, TOKEN, op=GREATER, value=0.0, on_player=True)]
    recipes = [recipe(0x01000810 + n, edid + "Recipe", made, gate)
               for n, ((made, edid, _), gate) in enumerate(zip(results, gates))]
    tape = record("NOTE", TAPE, b"".join(copy(
        "NOTE", COMMON_TAPE, TAPE, "PAXTestTape", "PAX Test Tape",
        extra=[attached_script("PAX:DiscoveryTape")])))
    box_fields = copy("CONT", METAL_BOX, BOX, "PAXTestBox", "PAX Test Box", drop=("COCT", "CNTO"))
    at = next(n for n, field in enumerate(box_fields) if field.startswith(b"DATA"))
    box_fields[at:at] = [u32("COCT", 1), sub("CNTO", struct.pack("<II", TAPE, 1))]
    box = record("CONT", BOX, b"".join(box_fields))
    groups = [("GLOB", [flag]), ("CONT", [box]), ("MISC", items), ("COBJ", recipes), ("NOTE", [tape]),
              ("QUST", [quest])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x820)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
