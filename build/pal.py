#!/usr/bin/env python3
"""Build PAL.esp, the Settlement PAL plugin: the Construction PAL, six craftable pieces made from the vanilla Raider ones (docs/pal/). Standard library.

  python3 -I build/pal.py OUT.esp

A mod of its own that works without PAX (docs/decisions.md, 2026-12-27); it only shares PAX's build tools. A light plugin with one master, Fallout4.esm,
so its own ids read 01xxxxxx. No DLC record or file may get in: `check` stops the build on an id from anywhere else.
First fit: our models (models/writepal.py), Scrappy's health, armor and lining as stand-ins, and no effects yet: what each piece does is the owner's to decide.
The locked mods, recipe and record layout are Scrappy's (`crafted_leg` in build_plugin.py).
Ids, never reused: 0x01000800 to 0x0100083F Construction PAL (0x01000820 to 0x01000825 repair recipes); 0x010008FF the crafting tab.
"""
import os
import struct

import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))      # run with -I, Python leaves this folder out
import settext
from build_plugin import ARM, HELM, LIMB, TORSO, crafted_leg, fields_of, group, naming, record, repairs, sub, text, u32
from cherrybomb import HELMET_SLOTS, vanilla

TEXT = settext.read_text("pal/construction")               # docs/pal/construction/text.md, the owner's words
NAMING, FIRST = 0x01000800, 0x01000801                     # six pieces, three ids each: model mod, piece, recipe
ADDON, VANILLA_ADDON = 0x01000813, 0x140C48              # what the game wears the helmet by; ours leaves the wearer's head and hair on, as Pharos's does
LAMP_MOD = 0x16B6E6                                        # the game's own T-51 headlamp, as on Aegis and Sapper: the raider's own never showed in game (owner, 2026-12-27)
CATEGORY, FIRST_REPAIR = 0x010008FF, 0x01000820
EDID = "PALConstruction"
PIECES = [  # part, model and editor id, vanilla piece and its model mod, numbers, mods kept
    ("torso", "Torso", "Torso", 0x00140C57, 0x00137B7C, TORSO, ()),
    ("left arm", "LeftArm", "ArmLeft", 0x00140C52, 0x00137B7D, ARM, ()),
    ("right arm", "RightArm", "ArmRight", 0x00140C53, 0x00137B7F, ARM, ()),
    ("left leg", "LeftLeg", "LegLeft", 0x00140C55, 0x00137B7E, LIMB, ()),
    ("right leg", "RightLeg", "LegRight", 0x00140C56, 0x00137B80, LIMB, ()),
    ("helmet", "Helmet", "Helmet", 0x00140C54, 0x00137B7B, HELM, (LAMP_MOD,)),
]


def see_through(helmet):
    """The helmet record without the slots that hide the head."""
    out, done = [], []
    for tag, data in fields_of(helmet):
        if tag == "BOD2":
            data = struct.pack("<I", HELMET_SLOTS) + data[4:]
            done.append(tag)
        elif tag == "MODL":
            if data != struct.pack("<I", VANILLA_ADDON):
                raise SystemExit("FAIL: the Raider helmet's addon is not as expected")
            data = struct.pack("<I", ADDON)
            done.append(tag)
        out.append(sub(tag, data))
    if sorted(done) != ["BOD2", "MODL"]:
        raise SystemExit("FAIL: the Raider helmet record is not laid out as expected")
    addon = b"".join(sub(t, {"EDID": EDID.encode() + b"HelmetAddon\0", "BOD2": struct.pack("<I", HELMET_SLOTS) + d[4:]}.get(t, d)) for t, d in vanilla("ARMA", VANILLA_ADDON))
    return record("ARMO", struct.unpack_from("<I", helmet, 12)[0], b"".join(out)), record("ARMA", ADDON, addon)


def groups():
    """The plugin's records as (tag, [records]) groups."""
    made = []
    for n, (part, model, edid, piece, mod, numbers, kept) in enumerate(PIECES):
        at = FIRST + 3 * n
        made.append(crafted_leg((at, at + 1, at + 2), piece, mod, "PAL\\Construction\\%s.nif" % model, tuple("%s%s%s" % (EDID, edid, end) for end in ("Model", "", "Recipe")),
                                "pal " + part, (), numbers, kept, words=TEXT[part], names=NAMING, warning=TEXT["general"]["recipe"], category=CATEGORY))
    omods, armors, recipes = (list(x) for x in zip(*made))
    armors[-1], addon = see_through(armors[-1])
    word = TEXT["general"]["word"]
    tab = record("KYWD", CATEGORY, b"".join([text("EDID", "PALRecipeCategory"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "PAL")]))      # as PAX's own tab
    fixes = repairs(armors, recipes, {"%s%s" % (EDID, p[2]): FIRST_REPAIR + n for n, p in enumerate(PIECES)})
    return [("KYWD", [tab]), ("ARMO", armors), ("COBJ", fixes + recipes), ("OMOD", omods), ("ARMA", [addon]), ("INNR", [naming(NAMING, EDID + "Naming", {"Raider Power": word, "Raider Power II": word}, mod_words=False)])]


def check(made):
    """Every id a record points at must be the base game's or our own: list the fields that hold ids, and refuse anything else."""
    single = {"RNAM", "YNAM", "ZNAM", "TNAM", "LNAM", "INRD", "EITM", "CNAM", "BNAM", "FNAM", "MODL", "PTRN"}
    own = {struct.unpack_from("<I", r, 12)[0] for _, records in made for r in records}
    if len(own) != sum(len(records) for _, records in made):
        raise SystemExit("FAIL: two records share an id")
    for tag, records in made:
        for r in records:
            for field, data in fields_of(r):
                ids = []
                if field in single and len(data) == 4 and not (tag == "KYWD"):
                    ids = [struct.unpack("<I", data)[0]]
                elif field == "KWDA" or (field == "MNAM" and tag == "OMOD"):
                    ids = [i for (i,) in struct.iter_unpack("<I", data)]
                elif field == "FVPA":
                    ids = [i for i, _ in struct.iter_unpack("<2I", data)]
                elif field == "OBTS":
                    count = struct.unpack_from("<I", data)[0]
                    ids = [struct.unpack_from("<I", data, len(data) - 7 * (count - n))[0] for n in range(count)]
                for i in ids:
                    if i >> 24 and i not in own:
                        raise SystemExit("FAIL: %s %s points at %08X, which is not in this plugin or the base game" % (tag, field, i))


def build():
    made = groups()
    check(made)
    count = sum(len(r) for _, r in made) + len(made)            # records and groups
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"),
                                         text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in made)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
