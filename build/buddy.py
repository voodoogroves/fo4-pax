"""The buddy worker's records, for build_plugin.py: six craftable pieces made from the vanilla Raider ones (docs/buddy/sheet.md). Standard library.

First fit: our models (models/writebuddy.py), Scrappy's health, armor and lining as stand-ins, and no effects yet: what each piece does is the owner's to decide.
The locked mods, recipe and record layout are Scrappy's (`crafted_leg` in build_plugin.py). Raider armor has no paint slot, so materials.py leaves the set alone.
Ids: the buddy block, 0x02000C00 to 0x02000C3F (0x02000C20 to 0x02000C25 are the repair recipes, in build_plugin.py); never reused.
"""
import struct

import settext
from build_plugin import ARM, HELM, LIMB, TORSO, crafted_leg, fields_of, naming, record, sub
from cherrybomb import HELMET_SLOTS, vanilla

TEXT = settext.read_text("buddy")                          # docs/buddy/text.md, the owner's words
NAMING, FIRST = 0x02000C00, 0x02000C01                     # six pieces, three ids each: model mod, piece, recipe
ADDON, VANILLA_ADDON = 0x02000C13, 0x140C48              # what the game wears the helmet by; ours leaves the wearer's head and hair on, as Pharos's does
LAMP_MOD = 0x16B6E6                                        # the game's own T-51 headlamp, as on Aegis and Sapper: the raider's own never showed in game (owner, 2026-12-27)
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
    addon = b"".join(sub(t, {"EDID": b"PAXBuddyHelmetAddon\0", "BOD2": struct.pack("<I", HELMET_SLOTS) + d[4:]}.get(t, d)) for t, d in vanilla("ARMA", VANILLA_ADDON))
    return record("ARMO", struct.unpack_from("<I", helmet, 12)[0], b"".join(out)), record("ARMA", ADDON, addon)


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = []
    for n, (part, model, edid, piece, mod, numbers, kept) in enumerate(PIECES):
        at = FIRST + 3 * n
        made.append(crafted_leg((at, at + 1, at + 2), piece, mod, "PAX\\Armor\\Buddy%s.nif" % model, tuple("PAXBuddy%s%s" % (edid, end) for end in ("Model", "", "Recipe")),
                                "buddy " + part, (), numbers, kept, words=TEXT[part], names=NAMING, warning=TEXT["general"]["recipe"]))
    omods, armors, recipes = (list(x) for x in zip(*made))
    armors[-1], addon = see_through(armors[-1])
    word = TEXT["general"]["word"]
    return [("ARMO", armors), ("COBJ", recipes), ("OMOD", omods), ("ARMA", [addon]), ("INNR", [naming(NAMING, "PAXBuddyNaming", {"Raider Power": word, "Raider Power II": word}, mod_words=False)])]
