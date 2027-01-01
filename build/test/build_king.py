#!/usr/bin/env python3
"""Build PAX3.esp, a throwaway test: the King in Yellow's first rough suit (docs/king/handoff.md), to judge the look and the fit in the game. Looks only: no abilities.

  python3 -I -B build/test/build_king.py OUT.esp

The pieces are copied from the vanilla T-60 (armor list A): only the name, the words and the model differ; the legs differ in color alone. Chapel is the suit; Gold and Violet are the same with light in the cracks, to compare. The helmet has no headlamp yet: the
T-60's would stand on the hood. The armor is a fixed stone, so T-60 paint does not show. Each costs 1 steel, in the "PAX3" tab of the chemistry station. A light plugin on Fallout4.esm alone; the hood and
parts of the crown use textures from Nuka-World and Automatron. Ids 0x01000800 to 0x01000839; a piece that is dropped leaves its ids unused (None). Standard library.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build_plugin import CHEMLAB, STEEL, group, record, sub, text, u32
from cherrybomb import includes, vanilla

CATEGORY, FIRST = 0x01000800, 0x01000801                   # three ids a piece: model mod, piece, recipe
HEADLAMP = 0x1507B4                                        # PA_T60_Helmet_Headlamp
PIECES = [("Torso", 0x140C42, 0x055F8B, "Torso"), ("LeftArm", 0x140C3D, 0x055F91, "Left Arm"), ("RightArm", 0x140C45, 0x055F93, "Right Arm"),
          None, ("LeftLeg", 0x140C49, 0x055F92, "Left Leg"), ("RightLeg", 0x140C3F, 0x055F94, "Right Leg"),
          None, ("HelmetChrome", 0x140C4A, 0x03DAFD, "Crown"),      # new ones go last, so no id moves
          ("TorsoGold", 0x140C42, 0x055F8B, "Gold Cracks, Torso"), ("LeftArmGold", 0x140C3D, 0x055F91, "Gold Cracks, Left Arm"), ("RightArmGold", 0x140C45, 0x055F93, "Gold Cracks, Right Arm"),
          None, ("LeftLegGold", 0x140C49, 0x055F92, "Gold Cracks, Left Leg"), ("RightLegGold", 0x140C3F, 0x055F94, "Gold Cracks, Right Leg"),
          ("TorsoViolet", 0x140C42, 0x055F8B, "Violet Cracks, Torso"), ("LeftArmViolet", 0x140C3D, 0x055F91, "Violet Cracks, Left Arm"), ("RightArmViolet", 0x140C45, 0x055F93, "Violet Cracks, Right Arm"),
          ("LeftLegViolet", 0x140C49, 0x055F92, "Violet Cracks, Left Leg"), ("RightLegViolet", 0x140C3F, 0x055F94, "Violet Cracks, Right Leg")]


def piece(n, part, armor, vmod, words):
    own_mod, own, recipe = (FIRST + 3 * n + k for k in range(3))
    name, fields = "King in Yellow " + words, dict(vanilla("OMOD", vmod))
    model = text("MODL", "PAX3\\King\\%s.nif" % part)
    omod = record("OMOD", own_mod, b"".join([text("EDID", "PAX3King%sModel" % part), text("FULL", name), text("DESC", ""), model, sub("DATA", fields["DATA"])]))
    had = includes(armor, vmod)
    if vmod not in had:
        raise SystemExit("FAIL: %s does not wear its own model mod" % part)
    if part.startswith("Helmet") and HEADLAMP not in had:
        raise SystemExit("FAIL: the helmet has no plain lamp to leave out")
    included = [own_mod if m == vmod else m for m in had if m != HEADLAMP]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0) + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", armor):
        if tag == "EDID":
            body.append(text("EDID", "PAX3King" + part))
        elif tag == "DESC":
            body.append(text("DESC", "A look test. No abilities yet."))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "INRD":                                # no naming rules: it keeps the name above
            pass
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    cobj = record("COBJ", recipe, b"".join([text("EDID", "PAX3King%sRecipe" % part), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
                                            u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", CATEGORY), u32("INTV", 1)]))
    return omod, record("ARMO", own, b"".join(body)), cobj


def main():
    omods, armors, recipes = (list(x) for x in zip(*(piece(n, *p) for n, p in enumerate(PIECES) if p)))
    tab = record("KYWD", CATEGORY, b"".join([text("EDID", "PAX3RecipeCategory"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "PAX3")]))
    made = [("KYWD", [tab]), ("ARMO", armors), ("COBJ", recipes), ("OMOD", omods)]
    count = sum(len(r) for _, r in made) + len(made)
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"), text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    with open(sys.argv[1], "wb") as f:
        f.write(header + b"".join(group(tag, records) for tag, records in made))
    print(sys.argv[1])


if __name__ == "__main__":
    main()
