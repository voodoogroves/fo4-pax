"""Beds and crafting benches in power armor: the records behind the trainings At Ease and Fine Manipulation. Imported by training.py.

Power armor is its own race, and a race can use furniture only through an animation entry that names that furniture's keyword. PowerArmorRace has none for
beds or benches, so this adds them, each asking for a keyword of ours on whoever wears the suit. The training's perk carries an ability, its script
(PAX:AtEase, PAX:FineManipulation) gives the player the keyword, and everyone else in power armor is refused as before.
It is an override of the power armor race: only one mod's edit of that counts. If another mod's wins, only these two trainings stop working. Of the plugins
on the owner's Deck only WarFist.esp has one, with no real change (2026-12-31). In PAX.esp and not beside it: the owner's call.
Played as a test, 2026-12-31: beds need no animation and give the rest bonus; human animations tear the shoulders off the suit, so the benches use the
game's own power armor ones. An entry must be a pair of behavior and folder the game has itself (the crafting behavior on these folders was refused).
Not covered: chairs (no sitting animation), the power armor station (it works on a parked suit) and benches of other mods.
The robot workbench is why DLCRobot.esm is a master of PAX (owner, 2026-12-31). Ids: 0x04000C7E to 0x04000C87 with the perks and pages in training.py.
"""
import struct
from pathlib import Path

from build_plugin import MEDIC_ABILITY, english_strings, record, script_effect, sub, text, u32
from cherrybomb import GAME, esp, vanilla

AT_EASE, FINE = 0x04000C82, 0x04000C83                   # the keywords
EFFECTS, ABILITIES = (0x04000C84, 0x04000C85), (0x04000C86, 0x04000C87)      # by place in ROWS
ROWS = (("AtEase", "At Ease", AT_EASE), ("FineManipulation", "Fine Manipulation", FINE))      # script and editor name, name, keyword
RACE, HUMAN_ENTRIES = 0x0001D31E, 0x00166729             # PowerArmorRace, HumanRaceSubGraphData
BED_NAMES = ("AnimFurnBedAnims", "AnimFurnFloorBedAnims", "AnimFurnHospitalBed")
MOVES = "Actors\\PowerArmor\\Animations\\Furniture\\"
BENCHES = {                                              # furniture keyword: the power armor animation (owner, 2026-12-31: all good enough)
    "AnimFurnWorkbenchWeapons": "FixFurniture\\Stand_Hammer_Horizontal", "AnimFurnWorkbenchArmorA": "WeldingMedium", "AnimFurnWorkbenchChemistryA": "WallTerminal",
    "AnimFurnCookingGroundPot": "WeldingMedium", "AnimFurnWorkbenchCookingSpit": "FixFurniture\\Stand_Wrench_Horizontal",
    "AnimFurnWorkbenchCookingStove": "RepairPowerArmor", "AnimFurnWoodCookingFire": "RepairPowerArmor",
}
# DLC benches: (file, the keyword's id there, its name, its id in ours by the order of our masters, the animation)
DLC_BENCHES = (("DLCNukaWorld.esm", 0x010163FC, "AnimFurnSodaMixingMachine", 0x010163FC, "WallTerminal"),
               ("DLCRobot.esm", 0x0100283F, "AnimsFurnWorkbenchRobot", 0x0300283F, "WeldingMedium"))
ENTRY = ("SAKD", "STKD", "SGNM", "SAPT", "SRAF")         # one entry: actor keywords, furniture keywords, behavior, folders, flags (last)
THIRD_PERSON = bytes.fromhex("02000000")
LOCALIZED = ("FULL", "DESC", "FMRN")


def entries(fields):
    out, now = [], []
    for tag, data in fields:
        if tag in ENTRY:
            now.append((tag, data))
            if tag == "SRAF":
                out.append(now)
                now = []
    return out


def added():
    """The vanilla race and our entries. Beds: the human entry as it is. Benches: a power armor folder with the behavior the game pairs it with."""
    names = {esp.edid(f): i for _, i, f in esp.records(str(GAME), {"KYWD"})}
    races = {i: f for _, i, f in esp.records(str(GAME), {"RACE"})}
    for file, form, name, _, _ in DLC_BENCHES:
        if {i: esp.edid(f) for _, i, f in esp.records(str(Path(GAME).with_name(file)), {"KYWD"})}.get(form) != name:
            raise SystemExit("FAIL: %06X in %s is not %s" % (form, file, name))
    race, key = races[RACE], lambda tag, form: (tag, struct.pack("<I", form))
    human = [e for e in entries(races[HUMAN_ENTRIES]) if e[-1][1] == THIRD_PERSON]
    out = []
    for name in BED_NAMES:
        found = [e for e in human if [x for x in e if x[0] in ("SAKD", "STKD")] == [key("STKD", names[name])]]
        if len(found) != 1:
            raise SystemExit("FAIL: %d human entries for %s" % (len(found), name))
        out += [key("SAKD", AT_EASE)] + found[0]
    own = {tuple(d for t, d in e if t == "SAPT"): next(d for t, d in e if t == "SGNM") for e in entries(race) if e[-1][1] == THIRD_PERSON}
    for target, folder in [(names[n], f) for n, f in BENCHES.items()] + [(ours, f) for *_, ours, f in DLC_BENCHES]:
        folder = (MOVES + folder).encode() + b"\0"
        out += [key("SAKD", FINE), key("STKD", target), ("SGNM", own[(folder,)]), ("SAPT", folder), ("SRAF", THIRD_PERSON)]      # KeyError: not a pair the game has
    return race, out


def power_armor_race():
    race, new = added()
    strings = english_strings()
    last = max(n for n, (tag, _) in enumerate(race) if tag == "SRAF") + 1
    body = b""
    for tag, data in race[:last] + new + race[last:]:
        if tag in LOCALIZED and len(data) == 4:          # the game's file keeps these words in a string table; ours has none
            form = struct.unpack("<I", data)[0]
            data = strings[form] + b"\0" if form else b"\0"
        body += sub(tag, data)
    return record("RACE", RACE, body)


def perk_entry(n):
    """What goes in the training's perk: the ability."""
    return sub("PRKE", bytes((1, 0, 0))) + u32("DATA", ABILITIES[n]) + sub("PRKF", b"")


def groups():
    settings = dict(vanilla("SPEL", MEDIC_ABILITY))["SPIT"]
    words = [record("KYWD", form, text("EDID", "PAXCan" + edid) + u32("CNAM", 0x00FFFFFF) + u32("TNAM", 0)) for edid, _, form in ROWS]
    effects = [script_effect(EFFECTS[n], "PAX%sEffect" % edid, "PAX:" + edid, name) for n, (edid, name, _) in enumerate(ROWS)]
    spells = [record("SPEL", ABILITIES[n], b"".join([text("EDID", "PAX%sAbility" % edid), sub("OBND", bytes(12)), text("FULL", name), text("DESC", ""), sub("SPIT", settings),
                                                     u32("EFID", EFFECTS[n]), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))])) for n, (edid, name, _) in enumerate(ROWS)]
    return [("KYWD", words), ("MGEF", effects), ("SPEL", spells), ("RACE", [power_armor_race()])]
