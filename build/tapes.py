"""The nine suit tapes: a tape and a flag per suit, the suit's section on the master tape, and Spoilers. Imported by build_plugin.build().

A tape lying in the world looks like a holotape. Taken, its script (PAX:SuitTape) sets the suit's flag, gives the master tape if you have none, and removes
the tape. The flag shows the suit's section and its recipes: `gate` puts it on every recipe of the suit. Spoilers can set the same flag without the tape
(PAX:Tapes.Unlock), so a set unlocked that way counts as found: the simpler of the two (owner: either is fine).
Words: docs/tapes/text.md. Plan: docs/collection/tape-plan.md. The master tape's own record and the training are in training.py.
Ids: 0x02000C10 to 0x02000C3E, never reused. **Never change the order of SUITS:** the ids and the scripts count by it.
"""
import re
import struct

import settext
from build_plugin import BACKUPS, attached_script, condition, fields_of, record, sub, text
from cherrybomb import vanilla
from training import COMMON_HOLOTAPE, SOURCES, fragment, terminal, u32

SUITS = (("bulwark", "PAXSentry"), ("berserker", "PAXBerserker"), ("super t-45", "PAXSuper"), ("cherry bomb", "PAXCherryBomb"), ("pack pouncer", "PAXBearOwl"),
         ("dark whisperer", "PAXWhisp"), ("scrappy raider", "PAXScrap"), ("sapper", "PAXSapper"), ("pharos", "PAXPharos"))      # section in text.md, how its pieces' editor ids start
FIRST_TAPE, FIRST_FLAG, FIRST_SECTION, INTRO, SPOILERS, FIRST_SPOILER, FIRST_SPOT = (
    0x02000C10, 0x02000C19, 0x02000C22, 0x02000C2B, 0x02000C2C, 0x02000C2D, 0x02000C36)
GET_GLOBAL_VALUE, RETURN = 74, ("Return", 5, 10, 0, [])
NOT_SOLD = ("PAXJuggernaut", "PAXKaiju")                 # no tape: hidden from players by PAXShowSingleSets
SCRIPT = "Fragments:Terminals:PAXTapes"
WORDS = settext.read_text("tapes", tuple(key for key, _ in SUITS))


def flag(n, value=1.0):
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0, value, GET_GLOBAL_VALUE, FIRST_FLAG + n, 0, 0, 0, -1))


def label(n):
    return WORDS[SUITS[n][0]]["name"].replace("PAX Tape - ", "")


def check():
    """The scripts count the same ids and the same nine suits, in this order."""
    source = (SOURCES / "PAX/Tapes.psc").read_text()
    names = re.findall(r'return "([^"]+)"', source)
    if names != [label(n) for n in range(len(SUITS))]:
        raise SystemExit("FAIL: PAX:Tapes names %s" % names)
    for number in (FIRST_TAPE, FIRST_FLAG):
        if "0x%X + n" % (number & 0xFFF) not in source:
            raise SystemExit("FAIL: PAX:Tapes does not count from %X" % (number & 0xFFF))
    calls = re.findall(r"Function Fragment_Terminal_(\d\d)\(.*?PAX:Tapes\.Unlock\((\d)\)", (SOURCES / "Fragments/Terminals/PAXTapes.psc").read_text(), re.S)
    if [(int(a), int(b)) for a, b in calls] != [(n + 1, n) for n in range(len(SUITS))]:
        raise SystemExit("FAIL: PAXTapes.psc does not match the nine suits")


def menu_items(training):
    """The master tape's entries: two that are always there, the training, then a section for each suit found."""
    return ([("Read This First", 4, 1, INTRO, []), (training[0], 4, 2, training[1], []), ("Spoilers", 4, 3, SPOILERS, [])]
            + [(label(n), 4, 11 + n, FIRST_SECTION + n, [flag(n)]) for n in range(len(SUITS))])


def gate(parts):
    """Every recipe of a suit shows only once its flag is set; Scrappy's backup junk goes with Scrappy."""
    own = {struct.unpack_from("<I", r, 12)[0]: dict(fields_of(r))["EDID"].rstrip(b"\0").decode() for r in parts["ARMO"]}
    junk, seen = {item for _, item, _ in BACKUPS}, [0] * len(SUITS)
    for at, rec in enumerate(parts["COBJ"]):
        made, = struct.unpack("<I", dict(fields_of(rec))["CNAM"])
        edid = "PAXScrap" if made in junk else own.get(made, "")
        n = next((n for n, (_, start) in enumerate(SUITS) if edid.startswith(start)), None)
        if n is None:
            if edid.startswith(NOT_SOLD):
                continue
            raise SystemExit("FAIL: a recipe for %s (%08X) belongs to no tape" % (edid, made))
        seen[n] += edid in own.values()
        parts["COBJ"][at] = record("COBJ", struct.unpack_from("<I", rec, 12)[0], rec[24:] + condition(GET_GLOBAL_VALUE, FIRST_FLAG + n))
    if set(seen) != {6}:
        raise SystemExit("FAIL: every tape needs its suit's six recipes: %s" % seen)


def groups():
    """The records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    check()
    look, tapes, flags, pages = vanilla("NOTE", COMMON_HOLOTAPE), [], [], []
    for n, (key, _) in enumerate(SUITS):
        words, name, edid = WORDS[key], label(n), re.sub(r"\W", "", key.title())
        for step in ("hint", "spot"):
            if not words.get(step):
                raise SystemExit("FAIL: docs/tapes/text.md: %s has no %s" % (key, step))
        body = []
        for tag, data in look:
            if tag == "EDID":
                body += [text("EDID", "PAXTape" + edid), attached_script("PAX:SuitTape")]
            elif tag == "FULL":
                body.append(text("FULL", words["name"]))
            elif tag not in ("VMAD", "SNAM"):
                body.append(sub(tag, data))
        tapes.append(record("NOTE", FIRST_TAPE + n, b"".join(body + [u32("SNAM", FIRST_SECTION + n)])))      # Play, without taking it, reads its section
        flags.append(record("GLOB", FIRST_FLAG + n, b"".join([text("EDID", "PAXFound" + edid), sub("FNAM", b"f"), sub("FLTV", struct.pack("<f", 0.0))])))
        pages += [
            terminal(FIRST_SECTION + n, "PAXSection" + edid, name, name, [(words["description"], [])], [RETURN]),
            terminal(FIRST_SPOILER + n, "PAXSpoiler" + edid, name, "Spoilers", [("Hint: " + words["hint"], [flag(n, 0.0)]), ("Found. Its recipes are on the PAX tab.", [flag(n)])],
                     [("Show me the exact spot", 4, 20, FIRST_SPOT + n, []), ("Unlock this set", 6, n + 1, 0, [flag(n, 0.0)]), RETURN], fragment(n + 1, SCRIPT)),
            terminal(FIRST_SPOT + n, "PAXSpot" + edid, name, "Spoilers", [(words["spot"], [])], [RETURN])]
    general = WORDS["general"]
    pages += [terminal(INTRO, "PAXReadThisFirst", "Read This First", "Read This First", [(general["read this first"], [])], [RETURN]),
              terminal(SPOILERS, "PAXSpoilers", "Spoilers", "Spoilers", [(general["spoilers"], [])],
                       [(label(n), 4, n + 1, FIRST_SPOILER + n, []) for n in range(len(SUITS))] + [RETURN])]
    return [("NOTE", tapes), ("GLOB", flags), ("TERM", pages)]
