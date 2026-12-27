#!/usr/bin/env python3
"""Build PAL.esp, the Settlement PAL plugin: the Construction PAL, six craftable pieces made from the vanilla Raider ones (docs/pal/). Standard library.

  python3 -I build/pal.py OUT.esp

A mod of its own that works without PAX (docs/decisions.md, 2026-12-27); it only shares PAX's build tools. A light plugin with one master, Fallout4.esm,
so its own ids read 01xxxxxx. No DLC record or file may get in: `check` stops the build on an id from anywhere else.
Our models (models/writepal.py) on a plain Raider II (owner, 2026-12-27): the vanilla pieces' own health, armor and energy, with Welded Plate on. `normal` stops the build if they differ.
He is sold plain and takes two mods at the power armor station and no others (owner, 2026-12-27; `ADDS`): our own copies of the Raider ones, without the perk,
because unlocking the vanilla slot would offer the whole Raider list.
The locked mods, recipe and record layout are Scrappy's (`crafted_leg` in build_plugin.py).
Ids, never reused: 0x01000800 to 0x0100083F Construction PAL (0x01000814 to 0x0100081B the mods, 0x01000820 to 0x01000825 repair recipes); 0x010008FF the crafting tab.
"""
import os
import struct

import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))      # run with -I, Python leaves this folder out
import settext
from build_plugin import ARM, ENERGY, HELM, LIMB, TORSO, crafted_leg, fields_of, group, naming, record, repairs, sub, text, u32
from build_plugin import english_strings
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

# The mods he takes: name, what it says, the pieces, then the vanilla mod, its loose box, its recipe and the keyword to copy; our ids for keyword, mod, box and recipe
MISC_SLOT, ANY_MISC = 0x17DAA7, 0x18DFC7                   # ap_PowerArmor_Misc; ma_PA_Misc, which offers only "No Misc Mod" without a body part's own keyword
ADDS = [
    ("Motion-Assist Servos", "+2 Strength.", ("Torso",), (0x20374E, 0x20373C, 0x203738, 0x18DFCE), (0x01000814, 0x01000816, 0x01000818, 0x0100081A)),
    ("Hydraulic Bracers", "Increases unarmed damage.", ("ArmLeft", "ArmRight"), (0x20374A, 0x20373B, 0x203734, 0x18DFC6), (0x01000815, 0x01000817, 0x01000819, 0x0100081B)),
]


def adds():
    """Our copies of the mods, by kind, and the keywords each piece needs to take them."""
    made, keys, words = {"KYWD": [], "OMOD": [], "MISC": [], "COBJ": []}, {}, english_strings()
    for name, says, pieces, (mod, box, recipe, like), (key, own_mod, own_box, own_recipe) in ADDS:
        short = name.replace("-", "").replace(" ", "")
        fields = vanilla("OMOD", mod)
        if words[struct.unpack("<I", dict(fields)["FULL"])[0]].decode("cp1252") != name or struct.unpack_from("<I", dict(fields)["DATA"], 16)[0] != MISC_SLOT:
            raise SystemExit("FAIL: %08X is not the mod %s" % (mod, name))
        # the plugin holds its words itself, so every text of the game's, a number there, is written out
        def copy(kind, source, own, new):
            return record(kind, own, b"".join(sub(t, new.get(t, d)) for t, d in source if new.get(t, d) is not None))
        said = lambda s: s.encode("cp1252") + b"\0"
        made["KYWD"].append(copy("KYWD", vanilla("KYWD", like), key, {"EDID": said("ma_%s_%s" % (EDID, short))}))
        made["OMOD"].append(copy("OMOD", fields, own_mod, {"EDID": said(EDID + short), "FULL": said(name), "DESC": said(says),
                                                              "MNAM": struct.pack("<I", key), "LNAM": struct.pack("<I", own_box)}))
        made["MISC"].append(copy("MISC", vanilla("MISC", box), own_box, {"EDID": said(EDID + short + "Loose"), "FULL": said("PAL " + name)}))
        made["COBJ"].append(copy("COBJ", vanilla("COBJ", recipe), own_recipe, {"EDID": said(EDID + short + "Recipe"), "DESC": said(""), "CTDA": None,
                                                                                  "CNAM": struct.pack("<I", own_mod)}))
        for piece in pieces:
            keys[piece] = (key, ANY_MISC)
    return made, keys


PAINT = 0x1979A8                                           # PA_T60_Material_Military: wear all six for +1 Strength. The T-45's is the same
PAINT_KEPT = {0: 0x238383, 10: 0x23C9E2}                   # what is taken from it: the enchantment (EnchPA_Strength) and the count of pieces it checks (PA_Strength_AV)


def painted(mods):
    """The paint's effect on every piece's own model mod: Raider armor has no paint slot to put a paint in (owner, 2026-12-27: +1 Strength on the paint)."""
    data = dict(vanilla("OMOD", PAINT))["DATA"]
    kept = [p for p in (data[n:n + 24] for n in range(28, len(data), 24)) if PAINT_KEPT.get(struct.unpack_from("<H", p, 8)[0]) == struct.unpack_from("<I", p, 12)[0]]
    if len(kept) != len(PAINT_KEPT):
        raise SystemExit("FAIL: the Military paint is not laid out as expected")
    out = []
    for mod in mods:
        fields = []
        for tag, d in fields_of(mod):
            if tag == "DATA":
                slots, count = struct.unpack_from("<I", d, 20)[0], struct.unpack_from("<I", d, 4)[0]
                if len(d) != 28 + 4 * slots + 24 * count:
                    raise SystemExit("FAIL: a model mod's DATA is not laid out as expected")
                d = d[:4] + struct.pack("<I", count + len(kept)) + d[8:] + b"".join(kept)
            fields.append(sub(tag, d))
        out.append(record("OMOD", struct.unpack_from("<I", mod, 12)[0], b"".join(fields)))
    return out


def with_keywords(armor, more):
    """The piece with these keywords added."""
    out = []
    for tag, data in fields_of(armor):
        if tag == "KSIZ":
            data = struct.pack("<I", struct.unpack("<I", data)[0] + len(more))
        elif tag == "KWDA":
            data += struct.pack("<%dI" % len(more), *more)
        out.append(sub(tag, data))
    return record("ARMO", struct.unpack_from("<I", armor, 12)[0], b"".join(out))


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


def told(part):
    """A piece's words; the torso's end with what the paint does, as in PAX."""
    words = TEXT[part]
    return dict(words, description=words["description"] + " " + TEXT["general"]["material"]) if part == "torso" else words


def normal(piece, numbers):
    """Scrappy's numbers (build_plugin.py) with the vanilla piece's own health; armor and energy are vanilla's already, which is checked."""
    d = dict(vanilla("ARMO", piece))
    health = struct.unpack("<IfI", d["DATA"])[2]
    armor, energy = struct.unpack_from("<H", d["FNAM"])[0], dict(struct.iter_unpack("<II", d["DAMA"]))[ENERGY]
    if (armor, energy) != numbers[1:3]:
        raise SystemExit("FAIL: %08X has armor %d and energy %d in the game, not %s" % (piece, armor, energy, numbers[1:3]))
    return (health,) + numbers[1:]


def groups():
    """The plugin's records as (tag, [records]) groups."""
    made = []
    for n, (part, model, edid, piece, mod, numbers, kept) in enumerate(PIECES):
        at = FIRST + 3 * n
        made.append(crafted_leg((at, at + 1, at + 2), piece, mod, "PAL\\Construction\\%s.nif" % model, tuple("%s%s%s" % (EDID, edid, end) for end in ("Model", "", "Recipe")),
                                "pal " + part, (), normal(piece, numbers), kept, words=told(part), names=NAMING, warning=TEXT["general"]["recipe"], category=CATEGORY))
    omods, armors, recipes = (list(x) for x in zip(*made))
    armors[-1], addon = see_through(armors[-1])
    extra, keys = adds()
    armors = [with_keywords(a, keys[p[2]]) if p[2] in keys else a for a, p in zip(armors, PIECES)]
    word = TEXT["general"]["word"]
    tab = record("KYWD", CATEGORY, b"".join([text("EDID", "PALRecipeCategory"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "PAL")]))      # as PAX's own tab
    fixes = repairs(armors, recipes, {"%s%s" % (EDID, p[2]): FIRST_REPAIR + n for n, p in enumerate(PIECES)})
    return [("KYWD", [tab] + extra["KYWD"]), ("ARMO", armors), ("MISC", extra["MISC"]), ("COBJ", fixes + recipes + extra["COBJ"]), ("OMOD", painted(omods) + extra["OMOD"]), ("ARMA", [addon]), ("INNR", [naming(NAMING, EDID + "Naming", {"Raider Power": word, "Raider Power II": word}, mod_words=False)])]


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
