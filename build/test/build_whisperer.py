#!/usr/bin/env python3
"""Build PAXWhispererTest.esp, a throwaway look test of the Dark Whisperer: six X-01 pieces (torso, both arms, helmet, both legs)
wearing models/writewhisperer.py's output, each a one-steel recipe on the chemistry station's Utility tab. Standard library.

  python3 -I build/test/build_whisperer.py OUT.esp

Each armor is a copy of the vanilla X-01 piece; its default combination swaps the vanilla model mod for our own mod
(vanilla OMOD data, our model path). No locks, no stats changed. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_plugin import CHEMLAB, RECIPE_UTILITY, STEEL, group, record, sub, text, u32  # noqa: E402
from cherrybomb import includes, vanilla  # noqa: E402

# (vanilla armor, its model mod, own mod id, own armor id, own recipe id, edid, name, model)
PIECES = ((0x00154AC8, 0x001681E9, 0x01000810, 0x01000811, 0x01000812, "PAXWhispTorso", "Whisperer X-01 Torso (test)", r"PAX\Whisperer\Torso.nif"),
          (0x00154AC3, 0x001681EB, 0x01000813, 0x01000814, 0x01000815, "PAXWhispLArm", "Whisperer X-01 Left Arm (test)", r"PAX\Whisperer\LeftArm.nif"),
          (0x00154AC4, 0x001681ED, 0x01000816, 0x01000817, 0x01000818, "PAXWhispRArm", "Whisperer X-01 Right Arm (test)", r"PAX\Whisperer\RightArm.nif"),
          (0x00154AC5, 0x001681EA, 0x01000819, 0x0100081A, 0x0100081B, "PAXWhispHelmet", "Whisperer X-01 Helmet (test)", r"PAX\Whisperer\Helmet.nif"),
          (0x00154AC6, 0x001681EC, 0x0100081C, 0x0100081D, 0x0100081E, "PAXWhispLLeg", "Whisperer X-01 Left Leg (test)", r"PAX\Whisperer\LeftLeg.nif"),
          (0x00154AC7, 0x001681EE, 0x0100081F, 0x01000820, 0x01000821, "PAXWhispRLeg", "Whisperer X-01 Right Leg (test)", r"PAX\Whisperer\RightLeg.nif"))


def piece(armor, vmod, own_mod, own, recipe, edid, name, model):
    mod = dict(vanilla("OMOD", vmod))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    included = [own_mod if m == vmod else m for m in includes(armor, vmod)]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", armor):
        if tag == "DESC":
            body.append(text("DESC", "Look test."))
        elif tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "EITM":
            pass
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    if own in WEARS:
        body.append(u32("EITM", AURAS[WEARS[own]] + 2))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
    return omod, record("ARMO", own, b"".join(body)), cobj


NEAR_BLACK = (10, 10, 12)
AURAS = {"A": 0x01000822, "B": 0x01000825, "C": 0x01000828, "D": 0x0100082B, "F": 0x0100082F, "G": 0x01000832, "H": 0x01000835}      # first id of each (shader, effect, enchantment)
WEARS = {piece[3]: ("G" if piece[3] == 0x01000811 else "H") for piece in PIECES}      # the vanilla green radiation shader on the torso (G: motes and cloud), a motes-only copy on the other pieces (H) (the smoke, fire and ability tests are kept below, unused: LIVE)
LIVE = ("G", "H")


def aura(letter):
    """A near-black wisp: a copy of the legendary poison shader recoloured and pointed at the particle file for this variant
    (models/writeaura.py), a copy of the legendary radioactive effect that plays it, and a constant-effect armor enchantment.
    The DNAM colour offsets (12 fill, 52 edge, 112/116/120 keys) were found by comparing vanilla shaders."""
    first = AURAS[letter]
    shader = first
    efsh = []
    if letter in ("G", "H"):
        # the radiation shader in purple (#aa55ff): the edge colour set, the colour keys tinted at their own brightness, our particle file
        efsh = []
        for t, data in vanilla("EFSH", 0x0022579E):
            if t == "EDID":
                data = ("PAXWhispAuraShader" + letter + "\0").encode()
            elif t == "MODL":
                data = ("PAX\\Whisperer\\AuraParticles" + letter + ".nif\0").encode()
            elif t == "DNAM":
                d = bytearray(data)
                d[52:55] = bytes((0xAA, 0x55, 0xFF))
                for off in (12, 112, 116):
                    top = max(d[off:off + 3])
                    d[off:off + 3] = bytes(round(top * c) for c in (0.667, 0.333, 1.0))
                data = bytes(d)
            efsh.append(sub(t, data))
    for tag, data in vanilla("EFSH", 0x000303B0 if letter == "F" else 0x0022579D) if letter not in ("G", "H") else ():      # F: the vanilla fire shader FireFXS01
        if tag == "EDID":
            data = ("PAXWhispAuraShader" + letter + "\0").encode()
        elif tag == "MODL":
            data = ("PAX\\Whisperer\\AuraParticles" + letter + ".nif\0").encode()
        elif tag == "NAM8":
            data = b"PAX\\Whisperer\\AuraGrad.dds\0"       # the colour ramp: vanilla is yellow-green
        elif tag == "DNAM":
            d = bytearray(data)
            for off in (12, 52, 108, 112, 116):   # fill, edge, then the three colour keys (108 is green in the poison shader)
                d[off:off + 3] = bytes(NEAR_BLACK)
            for off in (28, 68, 80, 84):       # fill and edge alpha ratios: no membrane (the glow skin over the armor), particles only
                struct.pack_into("<f", d, off, 0.0)
            data = bytes(d)
        efsh.append(sub(tag, data))
    mgef = []
    for tag, data in vanilla("MGEF", 0x001FE6AF):
        if tag == "EDID":
            data = ("PAXWhispAuraEffect" + letter + "\0").encode()
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<II", d, 32, shader, shader)
            struct.pack_into("<I", d, 136, 0)          # the perk the legendary effect applies (radiation to those near)       # hit shader and enchant shader slots: the first is timed, the second persists
            data = bytes(d)
        mgef.append(sub(tag, data))
    enit = dict(vanilla("ENCH", 0x00245BDE))["ENIT"]
    ench = b"".join([text("EDID", "PAXWhispAuraEnch" + letter), sub("OBND", bytes(12)), text("FULL", "Shadow " + letter),
                     sub("ENIT", enit), u32("EFID", first + 1), sub("EFIT", struct.pack("<fII", 1.0, 0, 900))])
    return (record("EFSH", first, b"".join(efsh)) if efsh else b""), record("MGEF", first + 1, b"".join(mgef)), record("ENCH", first + 2, ench)


SPELL_A = 0x0100082E


def ability():
    """The A shader as an ability, to test whether the effect lasts: a copy of the legendary radioactive spell with only
    the shader effect (duration 900 as vanilla). Add it from the console: player.addspell <id>."""
    spit = dict(vanilla("SPEL", 0x001FE6AE))["SPIT"]
    return record("SPEL", SPELL_A, b"".join([text("EDID", "PAXWhispAuraAbility"), sub("OBND", bytes(12)), text("FULL", "Shadow ability"),
                                             sub("SPIT", spit), u32("EFID", AURAS["A"] + 1),
                                             sub("EFIT", struct.pack("<fII", 1.0, 0, 900))]))


def build():
    made = [piece(*p) for p in PIECES]
    auras = [aura(letter) for letter in LIVE]
    groups = [("OMOD", [m[0] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
              ("EFSH", [a[0] for a in auras]), ("MGEF", [a[1] for a in auras]), ("ENCH", [a[2] for a in auras])]
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, 34, 0x838)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    Path(sys.argv[1]).write_bytes(build())
    print("wrote", sys.argv[1])
