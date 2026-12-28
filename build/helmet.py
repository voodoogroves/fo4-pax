"""The training helmet: a wearable T-45 helmet on a human head. Picking it up opens Advanced Training on PAX Field Notes (script PAX:TrainingHelmet).

Imported by tapes.py. A copy of the flight helmet's two records with our models (models/writehat.py, by build/hat-models.sh); lying in the world it is the
base game's T-45 helmet. It passed as a model in build/test/build_hat.py. Name: docs/tapes/text.md, "training helmet". Notes: docs/lore/notes.md.
"""
import struct

from build_plugin import attached_script, record, sub, text, u32
from cherrybomb import vanilla

HELMET, ADDON = 0x02000C4C, 0x02000C4D
FLIGHT_HELMET, FLIGHT_ADDON = 0x00042565, 0x00042564
MODELS = {"MOD2": r"PAX\Hats\TrainingHelmet.nif", "MOD3": r"PAX\Hats\TrainingHelmetF.nif"}
IN_WORLD = r"Actors\PowerArmor\CharacterAssets\Mods\GO_T45_Helmet.nif"
SLOTS = 0x000F0003                                       # the whole head is covered: hair (30, 31), 46, eyes, beard, mouth


def groups(name):
    addon, body, addons = [], [], 0
    for tag, data in vanilla("ARMA", FLIGHT_ADDON):
        if tag not in ("MO2T", "MO3T"):
            new = {"EDID": b"PAXTrainingHelmetAddon\0", "BOD2": struct.pack("<I", SLOTS)}
            addon.append(text(tag, MODELS[tag]) if tag in MODELS else sub(tag, new.get(tag, data)))
    for tag, data in vanilla("ARMO", FLIGHT_HELMET):
        if tag in ("EITM", "KSIZ", "KWDA", "DAMA", "INDX", "MO2T"):
            continue
        if tag == "MODL":                                # its two addons: ours in place of the first, no flight cap under it
            if addons == 0:
                body += [sub("INDX", bytes(2)), u32("MODL", ADDON)]
            addons += 1
        elif tag == "EDID":
            body += [text("EDID", "PAXTrainingHelmet"), attached_script("PAX:TrainingHelmet")]
        else:
            new = {"FULL": name.encode() + b"\0", "MOD2": IN_WORLD.encode() + b"\0", "BOD2": struct.pack("<I", SLOTS)}
            body.append(sub(tag, new.get(tag, data)))
    if addons != 2:
        raise SystemExit("FAIL: the flight helmet record is not as expected")
    return [("ARMO", [record("ARMO", HELMET, b"".join(body))]), ("ARMA", [record("ARMA", ADDON, b"".join(addon))])]
