"""The scavenger hunt: the quest that leads to Pax's Place, then to the closest suit still missing. Imported by build_plugin.build(); its script is papyrus/PAX/Hunt.psc.

What it does and the agreed rules: docs/collection/hunt.md. No plot and no people; the tapes' flags (build/tapes.py) say what is found, the quest only reads them.
- One objective per suit, each with its own alias: the script shows the closest one's and hides the rest.
- **The targets are the game's own map markers**, so the quest names an area and never the tape. They are 535 to 6300 from their tapes. Ticonderoga's starts
  disabled, so that one is a marker of ours in the same place; so is the one at the ladder to Pax's Place.
- **The script fills every alias.** Targets set in the plugin came up empty after a restart, and no marker showed (played 2026-12-29).
- It has stages, as 431 of the game's 432 quests with objectives do.
- The order is that of SUITS in build/tapes.py. **AREAS must match `Place` in the script;** the build checks it.
- Finishing it gives a small quest's XP, the game's own amount and way, and a message (docs/tapes/text.md, `hunt done`).
Ids: 0x03000C6F to 0x03000C71, 0x03000C73.
"""
import re
import struct
from pathlib import Path

import places
import tapes
from build_plugin import attached_script, record, sub, text, u32

QUEST, OUR_MARKER, HOME_MARKER = 0x03000C6F, 0x03000C70, 0x03000C71
DONE_MESSAGE = 0x03000C73
SMALL_QUEST_XP = 0x000AEF8B                               # XPMiscQuestLowLvl, 200; the game's side quests give 150 to 450
XMARKER, TICONDEROGA = 0x0000003B, (5023.0, 3700.0, 624.0)
LADDER = (-7285.27, -17507.6, 1108.0)                    # LADDER_AT in build/paxsplace.py
HOME, FIRST_SUIT = 10, 20                                # objectives: Pax's Place, then a suit's is 20 and its number
# number, 1 for the one that completes the quest, the words in the Pip-Boy (placeholders, like the tapes')
STAGES = ((10, 0, "Something of Pax's turned up. There may be more at Pax's Place, in Back Bay."), (20, 0, "The rest of the suits are out there somewhere."),
          (100, 1, "Every suit is found."))
AREAS = (("Fort Hagen", 0x024F9A, "Fallout4.esm"), ("Big John's Salvage", 0x02BDEB, "Fallout4.esm"), ("Weston Water Treatment Plant", 0x10985E, "Fallout4.esm"),
         ("Atom Cats Garage", 0x02C71D, "Fallout4.esm"), ("Nuka-Town USA", 0x02446D, "DLCNukaWorld.esm"), ("Grandchester Mystery Mansion", 0x04C76A, "DLCNukaWorld.esm"),
         ("Outpost Zimonja", 0x02495A, "Fallout4.esm"), ("Ticonderoga", OUR_MARKER & 0xFFF, "PAX.esp"), ("Far Harbor", 0x005C7A, "DLCCoast.esm"))
SCRIPT = Path(__file__).resolve().parents[1] / "papyrus/PAX/Hunt.psc"


def check():
    """The script and this file name the same quest, markers, areas and number of suits."""
    script = SCRIPT.read_text()
    body = script[script.index("ObjectReference Function Place("):].split("EndFunction")[0]
    filled = [(int(form, 16), name) for form, name in re.findall(r'GetFormFromFile\((0x\w+), "([^"]+)"', body)]
    if filled != [(form, name) for _, form, name in AREAS] or len(AREAS) != len(tapes.SUITS):
        raise SystemExit("FAIL: PAX:Hunt does not know the same areas")
    for form in (QUEST, HOME_MARKER, DONE_MESSAGE):
        if 'GetFormFromFile(0x%X, "PAX.esp")' % (form & 0xFFF) not in script:
            raise SystemExit("FAIL: PAX:Hunt does not use %X" % (form & 0xFFF))


def stage(number, completes, words):
    return sub("INDX", struct.pack("<HBB", number, 0, 0)) + sub("QSDT", bytes([completes])) + text("CNAM", words)


def objective(number, words, alias):
    return sub("QOBJ", struct.pack("<H", number)) + u32("FNAM", 0) + text("NNAM", words) + sub("QSTA", struct.pack("<iII", alias, 0, 0))


def alias(number, name):
    """A reference alias the script fills: optional and nothing else, as 141 of the game's own are."""
    return u32("ALST", number) + text("ALID", name) + u32("FNAM", 2) + u32("VTCK", 0) + sub("ALED", b"")


def groups():
    check()
    names = ["PaxsPlace"] + ["Suit%d" % n for n in range(len(AREAS))]
    return [("QUST", [record("QUST", QUEST, b"".join(
        [text("EDID", "PAXHunt"), attached_script("PAX:Hunt"), text("FULL", "Pax's Scavenger Hunt"),
         sub("DNAM", struct.pack("<HBBfB3x", 0x19, 45, 0, 0.0, 7)) + u32("XNAM", SMALL_QUEST_XP),       # runs from the start, stages can repeat; a side quest
         sub("NEXT", b"")] + [stage(*row) for row in STAGES] + [objective(HOME, "Find Pax's Place", 0)]
        + [objective(FIRST_SUIT + n, "Search near " + area, 1 + n) for n, (area, _, _) in enumerate(AREAS)]
        + [u32("ANAM", len(names))] + [alias(n, name) for n, name in enumerate(names)]))]),
            ("MESG", [record("MESG", DONE_MESSAGE, text("EDID", "PAXHuntDone") + text("DESC", tapes.WORDS["general"]["hunt done"]) + text("FULL", "Pax's Scavenger Hunt")
                             + u32("INAM", 0) + u32("DNAM", 1))])]            # 1: a box, not a corner note


def markers():
    """For the Commonwealth's persistent cell: they must exist wherever the player is."""
    return [record("REFR", own, u32("NAME", XMARKER) + sub("DATA", struct.pack("<6f", *at, 0, 0, 0)), places.PERSISTENT) for own, at in ((OUR_MARKER, TICONDEROGA), (HOME_MARKER, LADDER))]
