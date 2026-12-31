#!/usr/bin/env python3
"""Build PAXAtEase.esp, a throwaway test for two trainings: At Ease (beds and chairs in power armor) and Fine Manipulation (crafting benches).

  python3 -I build/test/build_atease.py OUT.esp

Power armor is its own race, and a race can use furniture only through an animation entry that names that furniture's keyword. This copies the human
entries (HumanRaceSubGraphData) into PowerArmorRace, each asking for a keyword of ours on the actor, which PAX:AtEaseTest.Learn gives the player.
Sitting uses the human animations, which tear the shoulders off the suit (played 2026-12-31); the game has no sitting one for power armor.
The benches use the game's own power armor animations instead (BENCHES), a different one each to compare, with the behavior the game pairs them with: the crafting
behavior on those folders was refused (played 2026-12-31), probably because the game has a prebuilt index (AnimTextData) only for pairs it uses itself.
The armor bench keeps the human entry, which is known to work, as the control. Learn also gives an ability that puts you back in first person after using furniture, if you were in it before (PAX:AtEaseEye and PAX:AtEaseCamera).
Needs only Fallout4.esm. It edits the power armor race: only one mod's edit
of that counts, so never a part of PAX.esp. Design: docs/training/always-armored.md. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_plugin import MEDIC_ABILITY, english_strings, group, record, script_effect, sub, text, u32  # noqa: E402
from cherrybomb import GAME, esp, vanilla  # noqa: E402

AT_EASE, FINE = 0x01000800, 0x01000801                   # our keywords
EYE_TIME, EYE, CAMERA, CAMERA_ABILITY = 0x01000802, 0x01000803, 0x01000804, 0x01000805      # GLOB, two MGEF, SPEL
IS_PC_1ST_PERSON = 391                                   # condition function; vanilla's teleport spells use it on an effect too
POWER_ARMOR_RACE, HUMAN_ENTRIES = 0x0001D31E, 0x00166729
LOCKED = {
    AT_EASE: {"AnimFurnBedAnims", "AnimFurnFloorBedAnims", "AnimFurnChairSitAnims", "AnimFurnChairWithTable", "AnimFurnBarStool", "AnimFurnStoolWithBar", "AnimFurnCouch"},
    FINE: {"AnimFurnWorkbenchWeapons", "AnimFurnWorkbenchArmorA", "AnimFurnWorkbenchChemistryA", "AnimFurnCookingGroundPot", "AnimFurnWorkbenchCookingSpit",
           "AnimFurnWorkbenchCookingStove", "AnimFurnWoodCookingFire"},
}
MOVES = "Actors\\PowerArmor\\Animations\\Furniture\\"
BENCHES = {                                              # each has EnterFromStand, PoseA_Idle1 and ExitToStand, the three a bench needs
    "AnimFurnWorkbenchWeapons": "FixFurniture\\Stand_Hammer_Horizontal", "AnimFurnWorkbenchChemistryA": "WallTerminal",
    "AnimFurnCookingGroundPot": "WeldingMedium", "AnimFurnWorkbenchCookingSpit": "FixFurniture\\Stand_Wrench_Horizontal", "AnimFurnWorkbenchCookingStove": "RepairPowerArmor",
    "AnimFurnWoodCookingFire": "RepairPowerArmor",
}
ENTRY = ("SAKD", "STKD", "SGNM", "SAPT", "SRAF")         # one animation entry: actor keywords, furniture keywords, behavior, folders, flags (last)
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
    """The human entries we want: third person, for anyone or for women, with our keyword in front."""
    keywords = {i: esp.edid(f) for _, i, f in esp.records(str(GAME), {"KYWD"})}
    races = {i: f for _, i, f in esp.records(str(GAME), {"RACE"})}
    own = {tuple(d for t, d in item if t == "SAPT"): next(d for t, d in item if t == "SGNM") for item in entries(races[POWER_ARMOR_RACE]) if item[-1][1] == THIRD_PERSON}
    out, found = [], set()
    for item in entries(races[HUMAN_ENTRIES]):
        actor, target = ([keywords.get(struct.unpack("<I", d)[0]) for t, d in item if t == tag] for tag in ("SAKD", "STKD"))
        if len(target) != 1 or item[-1][1] != THIRD_PERSON or actor not in ([], ["Female"]):
            continue
        lock = next((k for k, names in LOCKED.items() if target[0] in names), None)
        if target[0] in BENCHES:
            folder = (MOVES + BENCHES[target[0]]).encode() + b"\0"
            item = [(t, {"SAPT": folder, "SGNM": own[(folder,)]}.get(t, d)) for t, d in item]      # a pair the game has: KeyError if not
        if lock:
            out += [("SAKD", struct.pack("<I", lock))] + item
            found.add(target[0])
    missing = set().union(*LOCKED.values()) - found
    if missing:
        raise SystemExit("FAIL: no human entry for %s" % sorted(missing))
    return races[POWER_ARMOR_RACE], out


def camera():
    """Back to first person: a global, an effect that is on only in first person, one that listens for sitting and getting up, and the ability with both."""
    nothing = sub("EFIT", struct.pack("<fII", 0.0, 0, 0))
    spell = b"".join([
        text("EDID", "PAXTestCamera"), sub("OBND", bytes(12)), text("FULL", "At Ease camera (test)"), text("DESC", ""), sub("SPIT", dict(vanilla("SPEL", MEDIC_ABILITY))["SPIT"]),
        u32("EFID", EYE), nothing, sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0, 1.0, IS_PC_1ST_PERSON, 0, 0, 0, 0, -1)), u32("EFID", CAMERA), nothing])
    return [group("GLOB", [record("GLOB", EYE_TIME, text("EDID", "PAXTestEye") + sub("FNAM", b"f") + sub("FLTV", struct.pack("<f", 0.0)))]),
            group("MGEF", [script_effect(EYE, "PAXTestEyeEffect", "PAX:AtEaseEye", "First person (test)"), script_effect(CAMERA, "PAXTestCameraEffect", "PAX:AtEaseCamera", "Camera (test)")]),
            group("SPEL", [record("SPEL", CAMERA_ABILITY, spell)])]


def build():
    race, new = added()
    strings = english_strings()
    last = max(n for n, (tag, _) in enumerate(race) if tag == "SRAF") + 1
    body = b""
    for tag, data in race[:last] + new + race[last:]:
        if tag in LOCALIZED and len(data) == 4:          # the game's file keeps these words in a string table; ours has none
            key = struct.unpack("<I", data)[0]
            data = strings[key] + b"\0" if key else b"\0"
        body += sub(tag, data)
    words = [record("KYWD", form, text("EDID", edid) + u32("CNAM", 0x00FFFFFF) + u32("TNAM", 0)) for form, edid in ((AT_EASE, "PAXTestAtEase"), (FINE, "PAXTestFineManipulation"))]
    groups = [group("KYWD", words), *camera(), group("RACE", [record("RACE", POWER_ARMOR_RACE, body)])]
    header = record("TES4", 0, sub("HEDR", struct.pack("<fiI", 1.0, 12, 0x806)) + text("CNAM", "voodoogroves") + text("MAST", "Fallout4.esm") + sub("DATA", bytes(8)), flags=0x200)
    return header + b"".join(groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
