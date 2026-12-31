#!/usr/bin/env python3
"""Build PAX2.esp, a throwaway test: Mercury, the white X-01 with its Institute parts and lights, and a first try at three of its abilities (docs/x01/notes.md).

  python3 -I -B build/test/build_mercury.py OUT.esp

Six pieces copied from the vanilla X-01. Built in: the chest cloaks while you sneak and drains AP while you move, the left leg lengthens melee reach in VATS while you are not in combat, with or without the Blitz perk. The right leg has nothing
yet: its Recall is tried by hand with two aid items, a beacon to set and a recall to use (papyrus/PAX/MercuryTest.psc has their ids). The rest are plain.
 Each costs 1 steel, in the "PAX2" tab of the chemistry station.
A light plugin on Fallout4.esm alone. Ids 0x0100081A to 0x0100082F and 0x01000840 to 0x0100084F; build_pax2.py (Pax's Place) had this mod before and never used those. Standard library.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build_plugin import CHEMLAB, STEEL, attached_script, group, record, sub, text, u32
from cherrybomb import includes, vanilla
from training import asked, entry

CATEGORY, FIRST = 0x0100081A, 0x0100081B                   # three ids a piece: model mod, piece, recipe
MATERIAL = 0x18DFCB                                        # ma_PA_Material: without it no paint can be put over the white
LIGHT, NODE, LAMP = 0x0100082D, 0x0100082E, 0x0100082F     # the green helmet lamp: its light, the node that makes it, and the helmet's lamp mod
NODE_NUMBER, GREEN = 3521, (87, 217, 120)                  # the number in MercuryLamp.nif (models/writemercury.py); the blue lamp's color with green on top
CLOAK, BLITZ_PERK, BLITZ_EFFECT, BLITZ = 0x01000840, 0x01000841, 0x01000842, 0x01000843
BEACON_EFFECT, RECALL_EFFECT, BEACON_RECIPE, RECALL_RECIPE, BEACONS, BEACON_ITEM, RECALL_ITEM = (0x01000844 + n for n in range(7))
WORN = {"Torso": CLOAK, "LeftLeg": BLITZ}                  # the worn enchantment of each piece that has one
BLITZ_REACH, BLITZ_DISTANCE, MULTIPLY = 2.0, 151, 3        # multiplies the game's own distance, and on top of Blitz's 2 or 3 if you have it; 151: the perk entry "Mod VATS Blitz Max Distance"
CLOAK_STRENGTH, CLOAK_DRAIN = 50.0, 2.0                    # the Chinese Stealth Suit's, as in fo4-assault-frame's stealth_ench(): the drain only while sneaking and moving
CHAMELEON, AP_DRAIN, ACTION_POINTS = 0x0976E0, 0x03E060, 0x2D5
ACTOR_VALUE, IS_MOVING, IS_SNEAKING, IS_IN_COMBAT = 14, 25, 286, 289
CHAMELEON_ENCH, ADD_PERK_EFFECT, LESS_STAGGER = 0x1F4D16, 0x245AFF, 0x245AFE      # the Chameleon legendary; an effect that gives a perk, and that perk
STEALTH_BOY, SCRIPT_EFFECT = 0x4F4A6, 0x249F2F             # the item the two are copied from; an aid item's script effect, for its settings
PIECES = [("Torso", 0x154AC8, 0x1681E9), ("LeftArm", 0x154AC3, 0x1681EB), ("RightArm", 0x154AC4, 0x1681ED),
          ("Helmet", 0x154AC5, 0x1681EA), ("LeftLeg", 0x154AC6, 0x1681EC), ("RightLeg", 0x154AC7, 0x1681EE)]


SETS = [("Mercury", "Mercury", FIRST), ("MercUnd", "Mercury Chrome Under", 0x0100084B), ("MercOvr", "Mercury Chrome Over", 0x0100085D)]      # models' folder, name, first id; two test sets with more chrome (models/mercuryplates.py), same helmet


def piece(n, part, armor, vmod, look="Mercury", called="Mercury", first=FIRST):
    own_mod, own, recipe = (first + 3 * n + k for k in range(3))
    name = called + " " + part.replace("Left", "Left ").replace("Right", "Right ")
    omod = record("OMOD", own_mod, b"".join([text("EDID", "PAX2%s%sModel" % (look, part)), text("FULL", name), text("DESC", ""),
                                             text("MODL", "PAX2\\%s\\%s.nif" % (look, part)), sub("DATA", dict(vanilla("OMOD", vmod))["DATA"])]))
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
            body.append(text("EDID", "PAX2" + look + part))
        elif tag == "DESC":
            body.append(text("DESC", {"Torso": "Test: cloaks while sneaking. Moving while sneaking drains action points.", "LeftLeg": "Test: melee attacks in VATS reach twice as far out of combat. Stacks with Blitz."}.get(part, "No ability yet.")))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
            if part in WORN:
                body.append(u32("EITM", WORN[part]))
        elif tag == "KSIZ" or tag == "INRD":              # no naming rules: it keeps the name above
            pass
        elif tag == "KWDA":
            keys = [k for (k,) in struct.iter_unpack("<I", data) if k != MATERIAL]
            body += [u32("KSIZ", len(keys)), sub("KWDA", struct.pack("<%dI" % len(keys), *keys))]
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    cobj = record("COBJ", recipe, b"".join([text("EDID", "PAX2%s%sRecipe" % (look, part)), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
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


def worn_abilities():
    """The chest's cloak and the left leg's Long Blitz, both without a script: as (tag, [records]) groups."""
    def when(function, value, of=0, compare=0x00):         # compare: 0x00 equal, 0x40 greater than
        return sub("CTDA", struct.pack("<B3xfH2xIIIIi", compare, value, function, of, 0, 0, 0, -1))
    cloak = record("ENCH", CLOAK, b"".join([text("EDID", "PAX2MercuryCloak"), sub("OBND", bytes(12)), text("FULL", "Courser Stealth"), sub("ENIT", dict(vanilla("ENCH", CHAMELEON_ENCH))["ENIT"]),
                                            u32("EFID", CHAMELEON), sub("EFIT", struct.pack("<fII", CLOAK_STRENGTH, 0, 0)), when(ACTOR_VALUE, 1.0, ACTION_POINTS, 0x40), when(IS_SNEAKING, 1.0),
                                            u32("EFID", AP_DRAIN), sub("EFIT", struct.pack("<fII", CLOAK_DRAIN, 0, 0)), when(IS_MOVING, 1.0), when(IS_SNEAKING, 1.0)]))
    perk = record("PERK", BLITZ_PERK, b"".join([text("EDID", "PAX2MercuryLongBlitz"), text("FULL", "Long Blitz"), text("DESC", ""), sub("DATA", bytes((0, 0, 1, 0, 1))),
                                                entry(BLITZ_DISTANCE, MULTIPLY, 2, BLITZ_REACH, first=[asked(IS_IN_COMBAT, 0, 0.0)])]))
    data = dict(vanilla("MGEF", ADD_PERK_EFFECT))["DATA"]
    if data.count(struct.pack("<I", LESS_STAGGER)) != 1:
        raise SystemExit("FAIL: the add-perk effect is not as expected")
    effect = record("MGEF", BLITZ_EFFECT, b"".join([text("EDID", "PAX2MercuryLongBlitzEffect"), text("FULL", "Long Blitz"),
                                                    sub("DATA", data.replace(struct.pack("<I", LESS_STAGGER), struct.pack("<I", BLITZ_PERK))), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    blitz = record("ENCH", BLITZ, b"".join([text("EDID", "PAX2MercuryLongBlitzEnch"), sub("OBND", bytes(12)), text("FULL", "Long Blitz"),
                                            sub("ENIT", dict(vanilla("ENCH", CHAMELEON_ENCH))["ENIT"]), u32("EFID", BLITZ_EFFECT), sub("EFIT", struct.pack("<fII", 1.0, 0, 0))]))
    return [("PERK", [perk]), ("MGEF", [effect]), ("ENCH", [cloak, blitz])]


def recall_items():
    """The beacon and the recall as aid items (so they fit on a favorites key), their script effects, their recipes and the list that remembers the beacon."""
    data = dict(vanilla("MGEF", SCRIPT_EFFECT))["DATA"]
    if struct.unpack_from("<I", data, 64)[0] != 1 or struct.unpack_from("<2I", data, 80) != (1, 0):
        raise SystemExit("FAIL: the script effect should be fire and forget, on oneself")
    data = struct.pack("<I", 0x8000) + data[4:]            # no line of its own in the effects list
    effects, items, recipes = [], [], []
    for effect, item, recipe, name, script, says in (
            (BEACON_EFFECT, BEACON_ITEM, BEACON_RECIPE, "Mercury Beacon (test)", "PAX:MercuryBeaconItem", "Marks where you stand."),
            (RECALL_EFFECT, RECALL_ITEM, RECALL_RECIPE, "Mercury Recall (test)", "PAX:MercuryRecallItem", "Takes you to the beacon.")):
        edid = "PAX2" + name.split(" (")[0].replace(" ", "")
        effects.append(record("MGEF", effect, b"".join([text("EDID", edid + "Effect"), attached_script(script), text("FULL", name), sub("DATA", data), sub("SNDD", b""), sub("DNAM", bytes(4))])))
        own = {"EDID": edid.encode() + b"\0", "FULL": name.encode() + b"\0", "DESC": says.encode() + b"\0"}
        items.append(record("ALCH", item, b"".join([sub(t, own.get(t, d)) for t, d in vanilla("ALCH", STEALTH_BOY) if t not in ("KSIZ", "KWDA", "EFID", "EFIT", "CTDA")]
                                                   + [u32("EFID", effect), sub("EFIT", struct.pack("<fII", 0.0, 0, 1))])))
        recipes.append(record("COBJ", recipe, b"".join([text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
                                                        u32("CNAM", item), u32("BNAM", CHEMLAB), u32("FNAM", CATEGORY), u32("INTV", 5)])))      # five: the last one used would leave its favorites key
    return [("MGEF", effects), ("ALCH", items), ("COBJ", recipes), ("FLST", [record("FLST", BEACONS, text("EDID", "PAX2MercuryBeacons"))])]


def main():
    omods, armors, recipes = (list(x) for x in zip(*(piece(n, *p, *s) for s in SETS for n, p in enumerate(PIECES) if s[2] == FIRST or p[0] != "Helmet")))
    tab = record("KYWD", CATEGORY, b"".join([text("EDID", "PAX2RecipeCategory"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "PAX2")]))
    light, node, (_, lamps) = lamp()
    made = [("KYWD", [tab]), ("ARMO", armors), light, ("COBJ", recipes), node, ("OMOD", omods + lamps)]
    merged = {}
    for tag, records in made + worn_abilities() + recall_items():
        merged.setdefault(tag, []).extend(records)
    made = list(merged.items())
    count = sum(len(r) for _, r in made) + len(made)
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"), text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    with open(sys.argv[1], "wb") as f:
        f.write(header + b"".join(group(tag, records) for tag, records in made))
    print(sys.argv[1])


if __name__ == "__main__":
    main()
