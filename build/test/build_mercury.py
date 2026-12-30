#!/usr/bin/env python3
"""Build PAX2.esp, a throwaway test: Mercury, the white X-01 with its Institute parts and lights (docs/x01/notes.md), to judge the look in the game. Looks only: no abilities.

  python3 -I -B build/test/build_mercury.py OUT.esp

Six pieces copied from the vanilla X-01: only the name, the words and the model differ. Each costs 1 steel, in the "PAX2" tab of the chemistry station.
A light plugin on Fallout4.esm alone. Ids 0x0100081A to 0x0100082F; build_pax2.py (Pax's Place) had this mod before and never used those. Standard library.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build_plugin import CHEMLAB, STEEL, group, record, sub, text, u32
from cherrybomb import includes, vanilla

CATEGORY, FIRST = 0x0100081A, 0x0100081B                   # three ids a piece: model mod, piece, recipe
MATERIAL = 0x18DFCB                                        # ma_PA_Material: without it no paint can be put over the white
LIGHT, NODE, LAMP = 0x0100082D, 0x0100082E, 0x0100082F     # the green helmet lamp: its light, the node that makes it, and the helmet's lamp mod
NODE_NUMBER, GREEN = 3521, (87, 217, 120)                  # the number in MercuryLamp.nif (models/writemercury.py); the blue lamp's color with green on top
PIECES = [("Torso", 0x154AC8, 0x1681E9), ("LeftArm", 0x154AC3, 0x1681EB), ("RightArm", 0x154AC4, 0x1681ED),
          ("Helmet", 0x154AC5, 0x1681EA), ("LeftLeg", 0x154AC6, 0x1681EC), ("RightLeg", 0x154AC7, 0x1681EE)]


def piece(n, part, armor, vmod):
    own_mod, own, recipe = (FIRST + 3 * n + k for k in range(3))
    name = "Mercury " + part.replace("Left", "Left ").replace("Right", "Right ")
    omod = record("OMOD", own_mod, b"".join([text("EDID", "PAX2Mercury%sModel" % part), text("FULL", name), text("DESC", ""),
                                             text("MODL", "PAX2\\Mercury\\%s.nif" % part), sub("DATA", dict(vanilla("OMOD", vmod))["DATA"])]))
    had = includes(armor, vmod)
    if vmod not in had:
        raise SystemExit("FAIL: %s does not wear its own model mod" % part)
    included = [{vmod: own_mod, 0x16B6E5: LAMP}.get(m, m) for m in had]      # 0x16B6E5: the X-01's plain lamp
    if part == "Helmet" and LAMP not in included:
        raise SystemExit("FAIL: the helmet has no plain lamp to replace")
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0) + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", armor):
        if tag == "EDID":
            body.append(text("EDID", "PAX2Mercury" + part))
        elif tag == "DESC":
            body.append(text("DESC", "A look test. No abilities yet."))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "KSIZ" or tag == "INRD":              # no naming rules: it keeps the name above
            pass
        elif tag == "KWDA":
            keys = [k for (k,) in struct.iter_unpack("<I", data) if k != MATERIAL]
            body += [u32("KSIZ", len(keys)), sub("KWDA", struct.pack("<%dI" % len(keys), *keys))]
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    cobj = record("COBJ", recipe, b"".join([text("EDID", "PAX2Mercury%sRecipe" % part), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
                                            u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", CATEGORY), u32("INTV", 1)]))
    return omod, record("ARMO", own, b"".join(body)), cobj


def lamp():
    """The game's blue X-01 lamp, in green: as (tag, [records]) groups."""
    data = dict(vanilla("LIGH", 0x1A5D28))["DATA"]
    if data[8:11] != bytes((87, 155, 217)):
        raise SystemExit("FAIL: the blue lamp's light is not laid out as expected")
    words = {"LIGH": {"EDID": b"PAX2MercuryLampLight\0", "DATA": data[:8] + bytes(GREEN) + data[11:]},
             "ADDN": {"EDID": b"PAX2MercuryLampNode\0", "MODL": b"PAX2\\Mercury\\MercuryLampGlow.nif\0", "DATA": struct.pack("<I", NODE_NUMBER), "LNAM": struct.pack("<I", LIGHT)},
             "OMOD": {"EDID": b"PAX2MercuryLamp\0", "FULL": b"Green Headlamp\0", "DESC": b"\0", "MODL": b"PAX2\\Mercury\\MercuryLamp.nif\0"}}
    return [(kind, [record(kind, own, b"".join(sub(t, words[kind].get(t, d)) for t, d in vanilla(kind, blue) if t != "MODT"))])      # MODT lists the old model's textures
            for kind, own, blue in (("LIGH", LIGHT, 0x1A5D28), ("ADDN", NODE, 0x1EC0F1), ("OMOD", LAMP, 0x1EC0EB))]


def main():
    omods, armors, recipes = (list(x) for x in zip(*(piece(n, *p) for n, p in enumerate(PIECES))))
    tab = record("KYWD", CATEGORY, b"".join([text("EDID", "PAX2RecipeCategory"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "PAX2")]))
    light, node, (_, lamps) = lamp()
    made = [("KYWD", [tab]), ("ARMO", armors), light, ("COBJ", recipes), node, ("OMOD", omods + lamps)]
    count = sum(len(r) for _, r in made) + len(made)
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"), text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    with open(sys.argv[1], "wb") as f:
        f.write(header + b"".join(group(tag, records) for tag, records in made))
    print(sys.argv[1])


if __name__ == "__main__":
    main()
