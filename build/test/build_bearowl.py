#!/usr/bin/env python3
"""Build PAXBearOwlTest.esp, a throwaway test of the Bear-Owl right arm's fur and feathers. Standard library.

  python3 -I build/test/build_bearowl.py OUT.esp

Three craftable X-01 right arms (chem lab, Utility tab; each uses up one X-01 right arm): "Bear-Owl Arm"
with the full fur cover and "Bear-Owl Arm (Light)" with a third of it, to compare looks and frame rate, and "Bear-Owl Arm (Plain)", the unchanged X-01 model under our
path, to tell a record problem from a model problem.
Their models are PAX\\Armor\\BearOwlRightArm.nif and BearOwlRightArmLight.nif (models/writebearowl.py).
Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (CHEMLAB, GAME, RECIPE_UTILITY, group, naming, record, sub, text, u32)  # noqa: E402

X01_ARM, X01_ARM_MOD = 0x00154AC4, 0x001681ED     # the vanilla X-01 right arm and its model mod
NAMING = (0x01000909, 0x0100090A, 0x0100090B)      # the X-01 naming rules with "X-01" read "Bear-Owl", "Bear-Owl Light", "Bear-Owl Plain"
WORDS = ("Bear-Owl", "Bear-Owl Light", "Bear-Owl Plain")
# Our records: model mod, piece, recipe; editor id, name, model.
VARIANTS = (((0x01000900, 0x01000901, 0x01000902), "PAXBearOwlArm", "Bear-Owl Arm", r"PAX\Armor\BearOwlRightArm.nif"),
            ((0x01000903, 0x01000904, 0x01000905), "PAXBearOwlArmLight", "Bear-Owl Arm (Light)",
             r"PAX\Armor\BearOwlRightArmLight.nif"),
            ((0x01000906, 0x01000907, 0x01000908), "PAXBearOwlArmPlain", "Bear-Owl Arm (Plain)",
             r"PAX\Armor\BearOwlRightArmPlain.nif"))


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def variant(number, ids, edid, name, model):
    own_mod, own, recipe = ids
    mod = dict(vanilla("OMOD", X01_ARM_MOD))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    # One default combination written out as the Scrappy pieces do (no keywords, 7 bytes per mod),
    # with the vanilla arm's other mods and ours in place of its model mod.
    included = (0x00197DEE, own_mod, 0x00077D3B, 0x00077D3A, 0x00077DA5)
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", X01_ARM):
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", NAMING[number]))
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    armo = record("ARMO", own, b"".join(body))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", X01_ARM, 1)),
        text("DESC", "Uses up an X-01 right arm. Test of fur and feathers."),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
    return omod, armo, cobj


def build():
    made = [variant(n, *v) for n, v in enumerate(VARIANTS)]
    rules = [naming(NAMING[n], "PAXBearOwlNaming%d" % n, {"X-01": WORDS[n]}) for n in range(3)]
    groups = [("INNR", rules), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]), ("OMOD", [m[0] for m in made])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
