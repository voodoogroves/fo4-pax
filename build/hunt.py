"""The scavenger hunt: the quest that leads to Pax's Place, then to the closest suit still missing. Imported by build_plugin.build(); its script is papyrus/PAX/Hunt.psc.

What it does and the agreed rules: docs/collection/hunt.md. No plot and no people; the tapes' flags (build/tapes.py) say what is found, the quest only reads them.
- One objective per suit, each with its own alias: the script shows the closest one's and hides the rest.
- **The marker leads to the tape itself, the words name only the area** (owner, 2026-12-29, after playing it: the game's own map markers were too far off, out front
  of the place). The targets are markers of ours at each tape, read from PLACES in build/places.py, in each land's persistent cell: a tape itself is not loaded from afar.
- **The script fills every alias.** Targets set in the plugin came up empty after a restart, and no marker showed (played 2026-12-29).
- It has stages, as 431 of the game's 432 quests with objectives do.
- The order is that of SUITS in build/tapes.py.
- Finishing it gives a small quest's XP, the game's own amount and way, and a message (docs/tapes/text.md, `hunt done`).
Ids: 0x03000C6F, 0x03000C71, 0x03000C73 to 0x03000C7C. 0x03000C70, a marker at Ticonderoga, is retired.
"""
import re
import struct
from pathlib import Path

import places
import tapes
from build_plugin import attached_script, record, sub, text, u32

QUEST, HOME_MARKER, FIRST_MARKER = 0x03000C6F, 0x03000C71, 0x03000C74         # a suit's marker is the first one's id and its number
DONE_MESSAGE = 0x03000C73
SMALL_QUEST_XP = 0x000AEF8B                               # XPMiscQuestLowLvl, 200; the game's side quests give 150 to 450
XMARKER = 0x0000003B
LADDER = (-7285.27, -17507.6, 1108.0)                    # LADDER_AT in build/paxsplace.py
HOME, FIRST_SUIT = 10, 20                                # objectives: Pax's Place, then a suit's is 20 and its number
# number, 1 for the one that completes the quest, the words in the Pip-Boy (placeholders, like the tapes')
STAGES = ((10, 0, "Something of Pax's turned up. There may be more at Pax's Place, in Back Bay."), (20, 0, "The rest of the suits are out there somewhere."),
          (100, 1, "Every suit is found."))
AREAS = ("Fort Hagen", "Big John's Salvage", "Weston Water Treatment Plant", "Atom Cats Garage", "Nuka-Town USA", "Grandchester Mystery Mansion", "Outpost Zimonja",
         "Ticonderoga", "Far Harbor")
SCRIPT = Path(__file__).resolve().parents[1] / "papyrus/PAX/Hunt.psc"


def check():
    """The script and this file name the same quest, markers and number of suits."""
    script = SCRIPT.read_text()
    if len(AREAS) != len(tapes.SUITS):
        raise SystemExit("FAIL: the hunt needs an area's name for every suit")
    for call in ['GetFormFromFile(0x%X, "PAX.esp")' % (form & 0xFFF) for form in (QUEST, HOME_MARKER, DONE_MESSAGE)] + ['GetFormFromFile(0x%X + n, "PAX.esp")' % (FIRST_MARKER & 0xFFF)]:
        if call not in script:
            raise SystemExit("FAIL: PAX:Hunt has no " + call)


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
        + [objective(FIRST_SUIT + n, "Search near " + area, 1 + n) for n, area in enumerate(AREAS)]
        + [u32("ANAM", len(names))] + [alias(n, name) for n, name in enumerate(names)]))]),
            ("MESG", [record("MESG", DONE_MESSAGE, text("EDID", "PAXHuntDone") + text("DESC", tapes.WORDS["general"]["hunt done"]) + text("FULL", "Pax's Scavenger Hunt")
                             + u32("INAM", 0) + u32("DNAM", 1))])]            # 1: a box, not a corner note


def markers():
    """{persistent cell: its markers}: they must exist wherever the player is. One at the ladder to Pax's Place, one at each suit's tape."""
    out = {cell: [] for cell in places.ALWAYS_LOADED.values()}

    def put(own, land, at):
        out[places.ALWAYS_LOADED[land]].append(record("REFR", own, u32("NAME", XMARKER) + sub("DATA", struct.pack("<6f", *at, 0, 0, 0)), places.PERSISTENT))
    put(HOME_MARKER, 0, LADDER)
    for n in range(len(AREAS)):
        (cell, at), = [(cell, row[2:5]) for cell, rows in places.PLACES.items() for row in rows if row[1] == tapes.FIRST_TAPE + n]
        put(FIRST_MARKER + n, cell >> 24, at)
    return out
