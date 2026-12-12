#!/usr/bin/env python3
"""Build PAXBearOwlTest.esp, a throwaway test of the Bear-Owl right arm's fur and feathers. Standard library.

  python3 -I build/test/build_bearowl.py OUT.esp

Six craftable pieces (chem lab, Utility tab; each uses up the matching X-01 piece): both arms, the torso,
both legs and the helmet. Their models are PAX\\Armor\\BearOwl*.nif
(models/writebearowl.py). The first three test builds (full fur, light fur, plain) are gone; light stayed.
Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (CHEMLAB, GAME, RECIPE_UTILITY, group, naming, record, sub, text, u32)  # noqa: E402

# The vanilla X-01 right arm and torso, and each one's model mod. Our records per piece: model mod,
# piece, recipe, naming rules; editor id, name, model, and what "X-01" reads as. IDs are never reused.
VARIANTS = ((0x00154AC4, 0x001681ED, (0x01000903, 0x01000904, 0x01000905, 0x0100090A), "PAXBearOwlArm",
             "Bear-Owl Right Arm", r"PAX\Armor\BearOwlRightArm.nif", "Bear-Owl", "right arm"),
            (0x00154AC8, 0x001681E9, (0x0100090C, 0x0100090D, 0x0100090E, 0x0100090F), "PAXBearOwlTorso",
             "Bear-Owl Torso", r"PAX\Armor\BearOwlTorso.nif", "Bear-Owl", "torso"),
            (0x00154AC3, 0x001681EB, (0x01000910, 0x01000911, 0x01000912, 0x01000913), "PAXBearOwlArmLeft",
             "Bear-Owl Left Arm", r"PAX\Armor\BearOwlLeftArm.nif", "Bear-Owl", "left arm"),
            (0x00154AC6, 0x001681EC, (0x01000914, 0x01000915, 0x01000916, 0x01000917), "PAXBearOwlLegLeft",
             "Bear-Owl Left Leg", r"PAX\Armor\BearOwlLeftLeg.nif", "Bear-Owl", "left leg"),
            (0x00154AC7, 0x001681EE, (0x01000918, 0x01000919, 0x0100091A, 0x0100091B), "PAXBearOwlLegRight",
             "Bear-Owl Right Leg", r"PAX\Armor\BearOwlRightLeg.nif", "Bear-Owl", "right leg"),
            (0x00154AC5, 0x001681EA, (0x0100091C, 0x0100091D, 0x0100091E, 0x0100091F), "PAXBearOwlHelmet",
             "Bear-Owl Helmet", r"PAX\Armor\BearOwlHelmet.nif", "Bear-Owl", "helmet"))


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def includes(armo, model_mod):
    """The default combination's mods: every number in it that names a vanilla mod, in order."""
    omods = {formid for _, formid, _ in esp.records(str(GAME), {"OMOD"})}
    data = next(d for t, d in vanilla("ARMO", armo) if t == "OBTS")
    # The first entry is not always a mod (the arm's is some other record), and sits at byte 16.
    found, at = [struct.unpack_from("<I", data, 16)[0]], 20
    while at + 4 <= len(data):
        n = struct.unpack_from("<I", data, at)[0]
        if n in omods:
            found.append(n)
            at += 4
        else:
            at += 1
    if model_mod not in found:
        raise SystemExit("FAIL: the model mod is not in the default combination: %s" % [hex(i) for i in found])
    return found


def variant(piece, vanilla_mod, ids, edid, name, model, word, part):
    own_mod, own, recipe, rules_id = ids
    mod = dict(vanilla("OMOD", vanilla_mod))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    # One default combination written out as the Scrappy pieces do (no keywords, 7 bytes per mod),
    # with our model mod in place of the vanilla one.
    included = [own_mod if m == vanilla_mod else m for m in includes(piece, vanilla_mod)]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", piece):
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", rules_id))
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    armo = record("ARMO", own, b"".join(body))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", piece, 1)),
        text("DESC", "Uses up an X-01 %s. Test of fur and feathers." % part),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
    return omod, armo, cobj, naming(rules_id, edid + "Naming", {"X-01": word})


def build():
    made = [variant(*v) for v in VARIANTS]
    groups = [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
              ("OMOD", [m[0] for m in made])]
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
