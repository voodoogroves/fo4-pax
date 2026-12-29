"""The scavenger hunt's marker test, part of the PAX2 test plugin (build_pax2.py): a small quest that marks the area of the closest suit still missing.

**The script fills every alias.** The targets set here came up empty after a restart, so no marker showed (played 2026-12-29); those from the script worked.
It has stages, as 431 of the game's 432 quests with objectives do.
One objective per suit, each with its own alias, so nothing has to move: the script (papyrus/PAX/HuntTest.psc) shows the closest one's objective and hides the rest.
**The targets are the game's own map markers**, so the quest names an area and never the tape, and needs no new references. They are 535 to 6300 from their tapes.
Ticonderoga's marker starts disabled, so that one is a marker of ours in the same place.
- The script takes them all from their files. Nuka-World's and Far Harbor's are 0 here: PAX2 has only Fallout4.esm as master.
- When the closest one is in another land, its marker is the way there instead (the transit center, the Nakanos' boat, or the way back), until you arrive.
- The order is that of SUITS in build/tapes.py, which the flags count by. The flags are PAX's own (PAX:Tapes), so PAX must be ticked too.
How to play it: docs/collection/hunt.md, "The marker test".
"""
import re
import struct
from pathlib import Path

from build_plugin import attached_script, record, sub, text, u32

QUEST, OUR_MARKER, HOME_MARKER = 0x010008B0, 0x01000820, 0x01000821
XMARKER, TICONDEROGA = 0x0000003B, (5023.0, 3700.0, 624.0)
LADDER = (-7285.27, -17507.6, 1108.0)                    # the ladder up to Pax's Place (LADDER_AT in build/paxsplace.py), which is in PAX and not in this plugin
STAGES = ((10, 0, "Something of Pax's turned up. There may be more at Pax's Place, in Back Bay."), (20, 0, "The rest of the suits are out there somewhere."),
          (100, 1, "Every suit is found."))              # number, 1 for the one that completes the quest, the words in the Pip-Boy
HOME = 10                                                # the objective for Pax's Place; a suit's is 20 and its number
TARGETS = (("Fort Hagen", 0x00024F9A), ("Big John's Salvage", 0x0002BDEB), ("Weston Water Treatment Plant", 0x0010985E), ("Atom Cats Garage", 0x0002C71D),
           ("Nuka-Town USA", 0), ("Grandchester Mystery Mansion", 0), ("Outpost Zimonja", 0x0002495A), ("Ticonderoga", OUR_MARKER), ("Far Harbor", 0))
SCRIPT = Path(__file__).resolve().parents[2] / "papyrus/PAX/HuntTest.psc"


def objective(number, words, alias):
    return sub("QOBJ", struct.pack("<H", number)) + u32("FNAM", 0) + text("NNAM", words) + sub("QSTA", struct.pack("<iII", alias, 0, 0))


def stage(number, completes, words):
    return sub("INDX", struct.pack("<HBB", number, 0, 0)) + sub("QSDT", bytes([completes])) + text("CNAM", words)


def alias(number, name, target):
    """A reference alias with a fixed target: optional, and a reserved or disabled one is fine."""
    return u32("ALST", number) + text("ALID", name) + u32("FNAM", 0x282) + u32("ALFR", target) + u32("VTCK", 0) + sub("ALED", b"")


def quest():
    home = HOME_MARKER                                   # the first objective points to it, and an alias that waits for the script does too
    script = SCRIPT.read_text()
    body = script[script.index("ObjectReference Function Place("):].split("EndFunction")[0]
    filled = [(int(form, 16), name) for form, name in re.findall(r'GetFormFromFile\((0x\w+), "([^"]+)"', body)]
    if len(filled) != len(TARGETS) or any(t and (t & 0xFFFFFF, "PAX2.esp" if t >> 24 else "Fallout4.esm") != got for (_, t), got in zip(TARGETS, filled)):
        raise SystemExit("FAIL: PAX:HuntTest does not fill the same areas")
    aliases = [("PaxsPlace", home)] + [("Suit%d" % n, target or home) for n, (_, target) in enumerate(TARGETS)]
    return record("QUST", QUEST, b"".join(
        [text("EDID", "PAX2Hunt"), attached_script("PAX:HuntTest"), text("FULL", "Pax's Scavenger Hunt"),
         sub("DNAM", struct.pack("<HBBfB3x", 0x19, 45, 0, 0.0, 7)),             # runs from the start, stages can repeat; a side quest
         sub("NEXT", b"")] + [stage(*row) for row in STAGES] + [objective(HOME, "Find Pax's Place", 0)]
        + [objective(20 + n, "Search near " + area, 1 + n) for n, (area, _) in enumerate(TARGETS)]
        + [u32("ANAM", len(aliases))] + [alias(n, *row) for n, row in enumerate(aliases)]))


def markers():
    return [record("REFR", own, u32("NAME", XMARKER) + sub("DATA", struct.pack("<6f", *at, 0, 0, 0)), 0x400) for own, at in ((OUR_MARKER, TICONDEROGA), (HOME_MARKER, LADDER))]
