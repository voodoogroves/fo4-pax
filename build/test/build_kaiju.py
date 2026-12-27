#!/usr/bin/env python3
"""Build PAXKaijuTest.esp: Kaiju's look, to wear and judge. Standard library.

  python3 -I build/test/build_kaiju.py OUT.esp

Six copies of the vanilla T-45 pieces (and a second helmet with yellow eyes, and two more torsos in a green haze) with our models (models/writekaiju.py) and nothing else: vanilla stats, lining and mod slots. The haze does nothing to anyone.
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
AURAS = {"Glow": (0x01000840, 0x0022579E), "Smoke": (0x01000844, 0x0022579D)}      # first own id; the vanilla legendary radiation and poison shaders
GREEN = (0x59, 0xFF, 0x26)
MODELS = {"left arm": "LeftArm", "right arm": "RightArm", "left leg": "LeftLeg", "right leg": "RightLeg", "torso": "Torso", "helmet": "Helmet"}


def aura(look):
    """Poison haze, looks only: the shader, the effect that shows it and the worn enchantment, built as the Dark Whisperer's (build/whisperer.py `aura`,
    docs/whisperer/notes.md "Aura effects"). Particles: models/writeaura.py."""
    shader, source = AURAS[look]
    efsh, mgef = [], []
    for tag, data in vanilla("EFSH", source):
        if tag == "EDID":
            data = ("PAXKaijuTestAuraShader%s\0" % look).encode()
        elif tag == "MODL":
            data = ("PAX\\KaijuAura%s.nif\0" % look).encode()
        elif tag == "DNAM":
            d = bytearray(data)
            for off in (12, 112, 116) if look == "Glow" else (12, 52, 108, 112, 116):      # fill, edge, the colour keys: green at their own brightness
                top = max(d[off:off + 3])
                d[off:off + 3] = bytes(round(top * c / 255) for c in GREEN)
            if look == "Glow":
                d[52:55] = bytes(GREEN)
            else:
                for off in (28, 68, 80, 84):               # no sheen over the armor, particles only
                    struct.pack_into("<f", d, off, 0.0)
            data = bytes(d)
        efsh.append(sub(tag, data))
    for tag, data in vanilla("MGEF", 0x001FE6AF):
        if tag == "EDID":
            data = ("PAXKaijuTestAuraEffect%s\0" % look).encode()
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<II", d, 32, shader, shader)
            struct.pack_into("<I", d, 136, 0)              # the legendary effect's perk, radiation to those nearby: off
            data = bytes(d)
        mgef.append(sub(tag, data))
    ench = [text("EDID", "PAXKaijuTestAuraEnch" + look), sub("OBND", bytes(12)), text("FULL", "Poison " + look), sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]),
            u32("EFID", shader + 1), sub("EFIT", struct.pack("<fII", 1.0, 0, 900))]
    return record("EFSH", shader, b"".join(efsh)), record("MGEF", shader + 1, b"".join(mgef)), record("ENCH", shader + 2, b"".join(ench))


def piece(at, vanilla_piece, model_mod, part, variant="", haze=""):
    """variant: another model of the same piece, Kaiju<piece><variant>.nif. haze: the piece carries this aura."""
    model = MODELS[part] + variant
    stem = model + haze
    own_mod, own, recipe = at, at + 1, at + 2
    name = "Kaiju " + part.title() + (" (%s Eyes)" % variant if variant else " (Poison %s)" % haze if haze else "")
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", "PAXKaijuTest%sModel" % stem), text("FULL", name), text("DESC", ""), text("MODL", "PAX\\Armor\\Kaiju%s.nif" % model),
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
            if haze:
                body.append(u32("EITM", AURAS[haze][0] + 2))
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
    omods, armors, recipes = zip(*(piece(FIRST + 4 * n, p[1], p[2], p[6]) for n, p in enumerate(T45)), *(piece(FIRST + 4 * len(T45), p[1], p[2], p[6], "Yellow") for p in T45 if p[6] == "helmet"),
                                *(piece(FIRST + 4 * (len(T45) + 1 + k), p[1], p[2], p[6], haze=look) for p in T45 if p[6] == "torso" for k, look in enumerate(AURAS)))
    shaders, effects, enchantments = zip(*(aura(look) for look in AURAS))
    tab = record("KYWD", TAB, b"".join([text("EDID", "PAXKaijuTestTab"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "KAIJU TEST")]))
    groups = [("KYWD", [tab]), ("ARMO", armors), ("COBJ", recipes), ("OMOD", omods), ("EFSH", shaders), ("MGEF", effects), ("ENCH", enchantments),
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
