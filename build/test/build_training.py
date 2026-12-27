#!/usr/bin/env python3
"""Build PAXTraining.esp, a throwaway test of the training menu: a holotape terminal with one option
whose page changes with what the player has. Standard library.

  python3 -I build/test/build_training.py OUT.esp

The tape (a terminal holotape) opens a menu with one entry, "Stability Compensators I (test)". Its page
shows: the description until the perk is owned, "Learned" once it is, "Not enough Agility" at Agility 1,
and a Confirm item only when the perk is missing and Agility is above 1. Confirm runs the fragment, which
lowers Agility by 1 and adds the test perk, then redraws.

The second entry, "Power Armor Check (test)", is free and gives a perk that should work only in power armor, two ways:
weapon damage x3 (a perk entry) and +5 Luck (an ability). Its page refuses to train you while you wear power armor. Console helpers are PAX:TrainingTest.
Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_discovery import condition, copy  # noqa: E402
from build_plugin import ATTACK_DAMAGE, UNARMED, group, record, sub, text, u32  # noqa: E402,F401
from build_plugin import HAS_KEYWORD  # noqa: E402
from build_plugin import condition as keyword_condition  # noqa: E402

PERK, PAGE, MENU, TAPE = 0x01000800, 0x01000801, 0x01000802, 0x01000803
ARMOR_PERK, ARMOR_PAGE, ARMOR_SPELL = 0x01000804, 0x01000805, 0x01000806
HAS_PERK, GET_BASE_VALUE, WORN_HAS_KEYWORD = 448, 277, 682   # condition functions
POWER_ARMOR = 0x0004D8A1                                 # ArmorTypePower, on every piece and on the bare frame; vanilla's Nuclear Physicist asks for it the same way
FORTIFY_LUCK = 0x00192191                                # AbFortifyLuck, the Well Rested bonus's effect
AGILITY = 0x2C7                                          # the Agility actor value
EQUAL, GREATER, LESS_EQUAL = 0x00, 0x40, 0xA0
FRAGMENT_SCRIPT = "Fragments:Terminals:PAXTrainingTest"
COMMON_HOLOTAPE = 0x0020B00E                             # a vanilla terminal holotape, copied for its look

TITLE = "Stability Compensators I (test)"
ARMOR_TITLE = "Power Armor Check (test)"
ARMOR_TEXT = "Power Armor Check. In power armor only: weapon damage x3 and +5 Luck. Free."
DESCRIPTION = ("Stability Compensators I. Incoming stagger drops one step. "
               "Cost: 1 point of Agility, which you can buy back with a perk point.")


def lenstr(value):
    return struct.pack("<H", len(value)) + value.encode("ascii")


def fragments(indexes):
    """VMAD for a terminal: no attached scripts, one fragment script with a function per menu item."""
    body = struct.pack("<hhH", 6, 2, 0) + struct.pack("<b", 3)
    body += lenstr(FRAGMENT_SCRIPT) + struct.pack("<BH", 0, 0)
    body += struct.pack("<H", len(indexes))
    for index in indexes:
        body += struct.pack("<IB", index, 1) + lenstr(FRAGMENT_SCRIPT) + lenstr("Fragment_Terminal_%02d" % index)
    return sub("VMAD", body)


def terminal(formid, edid, title, welcome, bodies, items, indexes=()):
    """bodies: [(text, [conditions])]; items: [(text, type, id, submenu, [conditions])]."""
    fields = [text("EDID", edid)]
    if indexes:
        fields.append(fragments(indexes))
    fields += [sub("OBND", bytes(12)), text("WNAM", welcome), text("FULL", title),
               sub("PNAM", bytes.fromhex("cc4c3300")), sub("FNAM", bytes(2)),
               sub("MNAM", bytes.fromhex("01000040")), sub("WBDT", bytes(1)),
               sub("SNAM", bytes(20) + b"\xff\xff\xff\xff"), u32("BSIZ", len(bodies))]
    for words, conditions in bodies:
        fields += [text("BTXT", words), *conditions]
    fields.append(u32("ISIZ", len(items)))
    for words, kind, number, submenu, conditions in items:
        fields += [text("ITXT", words), sub("ANAM", bytes((kind,))), sub("ITID", struct.pack("<H", number))]
        if submenu:
            fields.append(u32("TNAM", submenu))
        fields += conditions
    return record("TERM", formid, b"".join(fields))


def build():
    has = lambda value: condition(HAS_PERK, PERK, op=EQUAL, value=value, on_player=True)       # noqa: E731
    agility = lambda op, value: condition(GET_BASE_VALUE, AGILITY, op=op, value=value, on_player=True)  # noqa: E731
    page = terminal(PAGE, "PAXTrainingTestPage", TITLE, "PAX training test", [
        # One text at a time: with two that fit, only the first showed (played 2026-12-27). So each has conditions no other shares.
        (DESCRIPTION, [has(0.0), agility(GREATER, 1.0)]),
        ("Learned. See Perks in your Pip-Boy.", [has(1.0)]),
        (DESCRIPTION + " Not enough Agility to train this.", [has(0.0), agility(LESS_EQUAL, 1.0)]),
    ], [
        ("Confirm training (-1 Agility)", 6, 1, 0, [has(0.0), agility(GREATER, 1.0)]),
        ("Return", 5, 2, 0, []),
    ], indexes=(1,))
    armored = lambda value: condition(WORN_HAS_KEYWORD, POWER_ARMOR, op=EQUAL, value=value, on_player=True)   # noqa: E731
    checked = lambda value: condition(HAS_PERK, ARMOR_PERK, op=EQUAL, value=value, on_player=True)       # noqa: E731
    armor_page = terminal(ARMOR_PAGE, "PAXTrainingTestArmorPage", ARMOR_TITLE, "PAX training test", [
        (ARMOR_TEXT, [checked(0.0), armored(0.0)]),
        (ARMOR_TEXT + " Remove your power armor first.", [checked(0.0), armored(1.0)]),
        ("Learned. Now compare weapon damage and Luck in and out of power armor.", [checked(1.0)]),
    ], [
        ("Confirm training (free)", 6, 2, 0, [checked(0.0), armored(0.0)]),
        ("Return", 5, 3, 0, []),
    ], indexes=(2,))
    worn = condition(WORN_HAS_KEYWORD, POWER_ARMOR)          # on whoever has the perk
    spell = record("SPEL", ARMOR_SPELL, b"".join([
        text("EDID", "PAXTestArmorLuck"), sub("OBND", bytes(12)), text("FULL", ARMOR_TITLE), u32("ETYP", 0x00013F44), text("DESC", ""),
        sub("SPIT", bytes(8) + struct.pack("<I", 4) + bytes(24)), u32("EFID", FORTIFY_LUCK), sub("EFIT", struct.pack("<fII", 5.0, 0, 0)), worn]))
    armor_perk = record("PERK", ARMOR_PERK, b"".join([
        text("EDID", "PAXTestArmorPerk"), text("FULL", ARMOR_TITLE),
        text("DESC", "In power armor only: weapon damage x3 and +5 Luck."), sub("DATA", bytes((0, 0, 1, 0, 0))),
        sub("PRKE", bytes((1, 0, 0))), u32("DATA", ARMOR_SPELL), sub("PRKF", b""),
        sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((ATTACK_DAMAGE, 3, 3))),
        sub("PRKC", bytes((0,))), worn,
        sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", 0)), sub("EPFD", struct.pack("<f", 3.0)), sub("PRKF", b"")]))
    menu = terminal(MENU, "PAXTrainingTestMenu", "PAX field notes (test)", "Advanced Training", [
        ("Choose a training.", []),
    ], [(TITLE, 4, 1, PAGE, []), (ARMOR_TITLE, 4, 2, ARMOR_PAGE, [])])
    # The perk's entry changes nothing (unarmed damage times 1); it exists so the perk is real.
    perk = record("PERK", PERK, b"".join([
        text("EDID", "PAXTestTrainingPerk"), text("FULL", TITLE),
        text("DESC", "Incoming stagger drops one step."), sub("DATA", bytes((0, 0, 1, 0, 0))),
        sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((ATTACK_DAMAGE, 3, 3))),
        sub("PRKC", bytes((1,))), keyword_condition(HAS_KEYWORD, UNARMED),
        sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", 1)),
        sub("EPFD", struct.pack("<f", 1.0)), sub("PRKF", b"")]))
    tape = record("NOTE", TAPE, b"".join(copy(
        "NOTE", COMMON_HOLOTAPE, TAPE, "PAXTestTrainingTape", "PAX Training Test Tape",
        drop=("VMAD", "SNAM")) + [u32("SNAM", MENU)]))
    groups = [("PERK", [perk, armor_perk]), ("SPEL", [spell]), ("NOTE", [tape]), ("TERM", [page, armor_page, menu])]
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
