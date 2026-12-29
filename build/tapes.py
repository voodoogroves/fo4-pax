"""The nine suit tapes: a tape and a flag per suit, the suit's section on the master tape, and Spoilers. Imported by build_plugin.build().

A tape lying in the world only looks like a holotape: it is a plain item, so it can be taken but not played (owner, 2026-12-27; a real holotape offers
Play, which reads it without taking it). Taken, its script (PAX:SuitTape) sets the suit's flag, gives the master tape if you have none, and removes
the tape. The flag shows the suit's section and its recipes: `gate` puts it on every recipe of the suit. Spoilers can set the same flag without the tape
(PAX:Tapes.Unlock), so a set unlocked that way counts as found: the simpler of the two (owner: either is fine).
Words: docs/tapes/text.md. Plan: docs/collection/tape-plan.md. The master tape's own record and the training are in training.py.
A tenth tape opens Advanced Training the same way, with its own flag and its own Spoilers page.
Ids: 0x03000C10 to 0x03000C3E and 0x03000C42 to 0x03000C50, never reused. Retired: 0x03000C10 to 0x03000C18, the tapes as real holotapes, and 0x03000C4C and 0x03000C4D,
the training helmet, which did this for a day (owner, 2026-12-27: on the ground it is only a plain T-45 helmet, so a tape is simpler). **Never change the order of SUITS:** the ids and the scripts count by it.
"""
import re
import struct

import settext
from build_plugin import attached_script, condition, fields_of, record, sub, text, u32
from cherrybomb import vanilla
from training import SOURCES, fragment, terminal

SUITS = (("bulwark", "PAXSentry"), ("berserker", "PAXBerserker"), ("big brother", "PAXSuper"), ("cherry bomb", "PAXCherryBomb"), ("pack pouncer", "PAXBearOwl"),
         ("dark whisperer", "PAXWhisp"), ("scrappy raider", "PAXScrap"), ("sapper", "PAXSapper"), ("pharos", "PAXPharos"))      # section in text.md, how its pieces' editor ids start
FIRST_TAPE, FIRST_FLAG, FIRST_SECTION, INTRO, SPOILERS, FIRST_SPOILER, FIRST_SPOT = (
    0x03000C42, 0x03000C19, 0x03000C22, 0x03000C2B, 0x03000C2C, 0x03000C2D, 0x03000C36)
TRAINING_FLAG, TRAINING_SPOILER, TRAINING_SPOT, TRAINING_TAPE, TRAINING = 0x03000C4B, 0x03000C4E, 0x03000C4F, 0x03000C50, "advanced training"
LOOKS_LIKE = 0x000D3CB9                                  # RR201TomsHolotape: a vanilla plain item with a holotape's model
MODEL = "PAX\\Tapes\\Tape.nif"
GET_GLOBAL_VALUE, RETURN = 74, ("Return", 5, 10, 0, [])
SUITS_MENU, FIRST_MISSING = 0x03000C7D, 0x03000B6B        # the folder with a section for each suit found, and a page for each still missing, to 0x03000B73
NOT_SOLD = ("PAXJuggernaut", "PAXKaiju")                 # no tape: hidden from players by PAXShowSingleSets
SCRIPT = "Fragments:Terminals:PAXTapes"
WORDS = settext.read_text("tapes", (*(key for key, _ in SUITS), TRAINING))
FIRST_UNLOCKED, TRAINING_UNLOCKED = 0x03000B74, 0x03000B7D          # the corner messages, one for each suit


def say(key, **fills):
    """One of the general texts, with its words in capitals filled in. Each must be there, and nothing else may be left over."""
    words = WORDS["general"].get(key)
    if not words:
        raise SystemExit("FAIL: docs/tapes/text.md: general has no %s" % key)
    known = set(re.findall(r"\b(SUIT|AREA|HINT|COUNT|TOTAL)\b", words))
    if known != set(fills):
        raise SystemExit("FAIL: docs/tapes/text.md: %s must use %s" % (key, ", ".join(sorted(fills)) or "no word in capitals"))
    return re.sub(r"\b(%s)\b" % "|".join(fills), lambda found: fills[found[1]], words) if fills else words


def message(form, edid, words, box=False, title=None):
    """A box to close, or a line in the corner as 673 of the game's own."""
    return record("MESG", form, b"".join([text("EDID", edid), text("DESC", words)] + ([text("FULL", title)] if title else []) + [u32("INAM", 0), u32("DNAM", int(box))] + ([] if box else [u32("TNAM", 2)])))


def plain(key, **fills):
    if "%" in WORDS["general"].get(key, ""):
        raise SystemExit("FAIL: docs/tapes/text.md: %s has a percent sign" % key)
    return say(key, **fills)


def is_set(form, value=1.0, either=False):
    """either: this one or the next."""
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", int(either), value, GET_GLOBAL_VALUE, form, 0, 0, 0, -1))


def flag(n, value=1.0):
    return is_set(FIRST_FLAG + n, value)


def flag_record(form, edid):
    return record("GLOB", form, b"".join([text("EDID", edid), sub("FNAM", b"f"), sub("FLTV", struct.pack("<f", 0.0))]))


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
    for call in ("Ours(0x%X) as GlobalVariable" % (TRAINING_FLAG & 0xFFF), "return Ours(0x%X)" % (TRAINING_TAPE & 0xFFF),
                 "Ours(0x%X + n) as Message" % (FIRST_UNLOCKED & 0xFFF), "Ours(0x%X) as Message" % (TRAINING_UNLOCKED & 0xFFF)):
        if call not in source:
            raise SystemExit("FAIL: PAX:Tapes has no %s" % call)
    calls = re.findall(r"Function Fragment_Terminal_(\d\d)\(.*?PAX:Tapes\.Unlock\((\d)\)", (SOURCES / "Fragments/Terminals/PAXTapes.psc").read_text(), re.S)
    if [(int(a), int(b)) for a, b in calls] != [(n + 1, n) for n in range(len(SUITS))]:
        raise SystemExit("FAIL: PAXTapes.psc does not match the nine suits")


def by_name():
    """The suits' numbers in the order of their names, for the menus."""
    return sorted(range(len(SUITS)), key=label)


def menu_items(training):
    """The master tape's entries (owner, 2026-12-29: the suits in a folder of their own, not on the first page). The training shows once its tape is found."""
    return [(say("intro menu"), 4, 1, INTRO, []), (training[0], 4, 2, training[1], [is_set(TRAINING_FLAG)]),
            (say("suits menu"), 4, 4, SUITS_MENU, []), (say("cheats menu"), 4, 3, SPOILERS, [])]


def suits_folder():
    """Every suit in one list (owner, 2026-12-29): found, its section; missing, once the training tape is found, its area and a page with the hint."""
    last, trained, folder = len(SUITS) - 1, is_set(TRAINING_FLAG), say("suits menu")
    items, pages = [], []
    for n in by_name():
        name, words, missing = label(n), WORDS[SUITS[n][0]], [flag(n, 0.0), trained]
        items += [(name, 4, 11 + n, FIRST_SECTION + n, [flag(n)]), ("%s: %s" % (name, words["area"]), 4, 31 + n, FIRST_MISSING + n, missing)]
        pages.append(terminal(FIRST_MISSING + n, "PAXMissing" + re.sub(r"\W", "", name), name, folder,
                              [(say("missing page", AREA=words["area"], HINT=words["hint"]), [flag(n, 0.0)]), (say("missing found"), [])], [RETURN]))
    texts = [(say("suits missing"), [trained] + [is_set(FIRST_FLAG + n, 0.0, n < last) for n in range(last + 1)]),       # and at least one missing
             (say("no suits"), [flag(n, 0.0) for n in range(last + 1)]), (say("suits page"), [])]
    return [terminal(SUITS_MENU, "PAXSuitsMenu", folder, folder, texts, items + [RETURN])] + pages


def gate(parts):
    """Every recipe of a suit shows only once its flag is set."""
    own = {struct.unpack_from("<I", r, 12)[0]: dict(fields_of(r))["EDID"].rstrip(b"\0").decode() for r in parts["ARMO"]}
    seen = [0] * len(SUITS)
    for at, rec in enumerate(parts["COBJ"]):
        made, = struct.unpack("<I", dict(fields_of(rec))["CNAM"])
        edid = own.get(made, "")
        n = next((n for n, (_, start) in enumerate(SUITS) if edid.startswith(start)), None)
        if n is None:
            if edid.startswith(NOT_SOLD):
                continue
            raise SystemExit("FAIL: a recipe for %s (%08X) belongs to no tape" % (edid, made))
        seen[n] += 1
        parts["COBJ"][at] = record("COBJ", struct.unpack_from("<I", rec, 12)[0], rec[24:] + condition(GET_GLOBAL_VALUE, FIRST_FLAG + n))
    if set(seen) != {6}:
        raise SystemExit("FAIL: every tape needs its suit's six recipes: %s" % seen)


def tape(form, edid, name):
    """A plain item that looks like a holotape in our own colors (models/maketape.py), with the script that unlocks and removes it."""
    body = []
    for tag, data in vanilla("MISC", LOOKS_LIKE):
        if tag == "EDID":
            body += [text("EDID", edid), attached_script("PAX:SuitTape")]
        elif tag == "MODL":
            body.append(text("MODL", MODEL))
        elif tag != "MODT":                              # the vanilla model's texture list, which ours does not match
            body.append(text("FULL", name) if tag == "FULL" else sub(tag, data))
    return record("MISC", form, b"".join(body))


def groups():
    """The records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    check()
    cheats = say("cheats menu")
    messages = [message(TRAINING_UNLOCKED, "PAXUnlockedTraining", plain("training unlocked"))]
    tapes, flags, pages = [], [], []
    for n, (key, _) in enumerate(SUITS):
        words, name, edid = WORDS[key], label(n), re.sub(r"\W", "", key.title())
        for step in ("hint", "spot", "area"):
            if not words.get(step):
                raise SystemExit("FAIL: docs/tapes/text.md: %s has no %s" % (key, step))
        tapes.append(tape(FIRST_TAPE + n, "PAXTape" + edid, words["name"]))
        messages.append(message(FIRST_UNLOCKED + n, "PAXUnlocked" + edid, plain("suit unlocked", SUIT=name)))
        flags.append(flag_record(FIRST_FLAG + n, "PAXFound" + edid))
        pages += [
            terminal(FIRST_SECTION + n, "PAXSection" + edid, name, name, [(words["description"], [])], [RETURN]),
            terminal(FIRST_SPOILER + n, "PAXSpoiler" + edid, name, cheats, [(say("hint page", HINT=words["hint"]), [flag(n, 0.0)]), (say("found page"), [flag(n)])],
                     [(say("button spot"), 4, 20, FIRST_SPOT + n, []), (say("button unlock suit"), 6, n + 1, 0, [flag(n, 0.0)]), RETURN], fragment(n + 1, SCRIPT)),
            terminal(FIRST_SPOT + n, "PAXSpot" + edid, name, cheats, [(words["spot"], [])], [RETURN])]
    words, title = WORDS[TRAINING], "Advanced Training"
    tapes.append(tape(TRAINING_TAPE, "PAXTapeTraining", words["name"]))
    flags.append(flag_record(TRAINING_FLAG, "PAXFoundTraining"))
    pages += [
        terminal(TRAINING_SPOILER, "PAXSpoilerTraining", title, cheats, [(say("hint page", HINT=words["hint"]), [is_set(TRAINING_FLAG, 0.0)]), (words["description"], [is_set(TRAINING_FLAG)])],
                 [(say("button spot"), 4, 20, TRAINING_SPOT, []), (say("button unlock training"), 6, 10, 0, [is_set(TRAINING_FLAG, 0.0)]), ("Return", 5, 21, 0, [])], fragment(10, SCRIPT)),
        terminal(TRAINING_SPOT, "PAXSpotTraining", title, cheats, [(words["spot"], [])], [RETURN])]
    pages += [terminal(INTRO, "PAXReadThisFirst", say("intro menu"), say("intro menu"), [(say("read this first"), [])], [RETURN]),
              *suits_folder(),
              terminal(SPOILERS, "PAXSpoilers", cheats, cheats, [(say("spoilers"), [])],
                       [(label(n), 4, n + 1, FIRST_SPOILER + n, []) for n in by_name()] + [(title, 4, 11, TRAINING_SPOILER, []), RETURN])]
    return [("MESG", messages), ("MISC", tapes), ("GLOB", flags), ("TERM", pages)] 
