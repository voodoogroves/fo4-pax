#!/usr/bin/env python3
"""Build PAXHatTest.esp, a throwaway test of the training helmet's model: the helmet and a
one-steel chemistry station recipe for it. Standard library.

  python3 -I build/test/build_hat.py OUT.esp

The armor and its addon are copies of the flight helmet's, wearing our model; the item lying in
the world is the base game's T-45 helmet. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (CHEMLAB, GAME, RECIPE_UTILITY, STEEL, group, record, sub, text,  # noqa: E402
                          u32)

HAT, ADDON, RECIPE = 0x01000800, 0x01000801, 0x01000802
FLIGHT_HELMET, FLIGHT_ADDON = 0x00042565, 0x00042564
MODELS = {"MOD2": r"PAX\Hats\TrainingHelmet.nif", "MOD3": r"PAX\Hats\TrainingHelmetF.nif"}
IN_WORLD = r"Actors\PowerArmor\CharacterAssets\Mods\GO_T45_Helmet.nif"
SLOTS = 0x000F0003          # the whole head is covered: hair (30, 31), 46, eyes, beard, mouth


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def addon():
    body = []
    for tag, data in vanilla("ARMA", FLIGHT_ADDON):
        if tag == "EDID":
            data = b"PAXTrainingHoodAddon\0"
        elif tag in ("MOD2", "MOD3"):
            data = MODELS[tag].encode() + b"\0"
        elif tag in ("MO2T", "MO3T"):
            continue
        elif tag == "BOD2":
            data = struct.pack("<I", SLOTS)
        body.append(sub(tag, data))
    return record("ARMA", ADDON, b"".join(body))


def hat():
    body, addons = [], 0
    for tag, data in vanilla("ARMO", FLIGHT_HELMET):
        if tag in ("EITM", "KSIZ", "KWDA", "DAMA", "INDX", "MO2T"):
            continue
        if tag == "MODL" and len(data) == 4:
            if addons == 0:                     # one addon, ours: no flight cap under it
                body += [sub("INDX", bytes(2)), u32("MODL", ADDON)]
            addons += 1
            continue
        if tag == "EDID":
            data = b"PAXTrainingHood\0"
        elif tag == "FULL":
            data = b"PAX Training Helmet (test)\0"
        elif tag == "MOD2":
            data = IN_WORLD.encode() + b"\0"
        elif tag == "BOD2":
            data = struct.pack("<I", SLOTS)
        body.append(sub(tag, data))
    if addons != 2:
        raise SystemExit("FAIL: the flight helmet record is not as expected")
    return record("ARMO", HAT, b"".join(body))


def build():
    recipe = record("COBJ", RECIPE, b"".join([
        text("EDID", "PAXTrainingHoodTestRecipe"), sub("FVPA", struct.pack("<2I", STEEL, 1)),
        text("DESC", ""), u32("CNAM", HAT), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY),
        u32("INTV", 1)]))
    groups = [("ARMO", [hat()]), ("ARMA", [addon()]), ("COBJ", [recipe])]
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, 6, 0x810)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
