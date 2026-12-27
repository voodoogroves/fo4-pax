#!/usr/bin/env python3
"""Build PAXKaijuTest.esp: Kaiju's look, to wear and judge. Standard library.

  python3 -I build/test/build_kaiju.py OUT.esp

Six copies of the vanilla T-45 pieces (and a second helmet with yellow eyes) with our models (models/writekaiju.py) and nothing else: vanilla stats, lining and mod slots. The torso wears the game's poisoned look, which does nothing to anyone.
Each costs one steel on a "KAIJU TEST" tab at the Chemistry Station. Its own plugin with only Fallout4.esm as master, so it leaves PAX.esp alone;
the trapper and robot parts need Far Harbor and Automatron for their textures. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_plugin import CHEMLAB, group, naming, record, sub, text, u32  # noqa: E402
from cherrybomb import includes, vanilla  # noqa: E402
from supert45 import OMODS, PIECES as T45  # noqa: E402

TAB, NAMING, FIRST = 0x01000800, 0x01000801, 0x01000810
STEEL = 0x000731A4                                         # c_Steel
POISONED = 0x0006F123                                      # PoisonDamageFXS, what the game shows on anyone poisoned
HAZE, HAZE_WORN = 0x01000841, 0x01000842
MODELS = {"left arm": "LeftArm", "right arm": "RightArm", "left leg": "LeftLeg", "right leg": "RightLeg", "torso": "Torso", "helmet": "Helmet"}


def haze():
    """The game's own poisoned look, worn all the time and harmless: an effect that shows the shader and the enchantment that carries it
    (docs/whisperer/notes.md, "Aura effects")."""
    effect = []
    for tag, data in vanilla("MGEF", 0x001FE6AF):
        if tag == "EDID":
            data = b"PAXKaijuTestPoisonedEffect\0"
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<II", d, 32, POISONED, POISONED)
            struct.pack_into("<I", d, 136, 0)              # the legendary effect's perk, radiation to those nearby: off
            data = bytes(d)
        effect.append(sub(tag, data))
    worn = [text("EDID", "PAXKaijuTestPoisonedEnch"), sub("OBND", bytes(12)), text("FULL", "Poisonous"), sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]),
            u32("EFID", HAZE), sub("EFIT", struct.pack("<fII", 1.0, 0, 900))]
    return record("MGEF", HAZE, b"".join(effect)), record("ENCH", HAZE_WORN, b"".join(worn))


def piece(at, vanilla_piece, model_mod, part, variant=""):
    """variant: another model of the same piece, Kaiju<piece><variant>.nif."""
    stem = MODELS[part] + variant
    own_mod, own, recipe = at, at + 1, at + 2
    name = "Kaiju " + part.title() + (" (%s Eyes)" % variant if variant else "")
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", "PAXKaijuTest%sModel" % stem), text("FULL", name), text("DESC", ""), text("MODL", "PAX\\Armor\\Kaiju%s.nif" % stem),
        sub("DATA", dict(vanilla("OMOD", model_mod))["DATA"])]))
    mods = [own_mod if m == model_mod else m for m in includes(vanilla_piece, model_mod) if m in OMODS]
    if mods.count(own_mod) != 1:
        raise SystemExit("FAIL: %s: no model to swap" % part)
    combination = (struct.pack("<II", len(mods), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0) + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in mods))
    body, named = [], False
    for tag, data in vanilla("ARMO", vanilla_piece):
        if tag == "EDID":
            body.append(text("EDID", "PAXKaijuTest" + stem))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
            if part == "torso":
                body.append(u32("EITM", HAZE_WORN))
        elif tag == "DESC":
            body.append(text("DESC", "Test piece: looks only."))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", NAMING))
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", "PAXKaijuTest%sRecipe" % stem), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", "Test piece: looks only."),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", TAB), u32("INTV", 1)]))
    return omod, record("ARMO", own, b"".join(body)), cobj


def build():
    omods, armors, recipes = zip(*(piece(FIRST + 4 * n, p[1], p[2], p[6]) for n, p in enumerate(T45)), *(piece(FIRST + 4 * len(T45), p[1], p[2], p[6], "Yellow") for p in T45 if p[6] == "helmet"))
    effect, worn = haze()
    tab = record("KYWD", TAB, b"".join([text("EDID", "PAXKaijuTestTab"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "KAIJU TEST")]))
    groups = [("KYWD", [tab]), ("ARMO", armors), ("COBJ", recipes), ("OMOD", omods), ("MGEF", [effect]), ("ENCH", [worn]),
              ("INNR", [naming(NAMING, "PAXKaijuTestNaming", {"T-45": "Kaiju"}, mod_words=False)])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x850)), text("CNAM", "voodoogroves"), text("MAST", "Fallout4.esm"),
                                         sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
