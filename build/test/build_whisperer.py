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
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
    return omod, record("ARMO", own, b"".join(body)), cobj


def build():
    made = [piece(*p) for p in PIECES]
    groups = [("OMOD", [m[0] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made])]
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, 6, 0x822)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    Path(sys.argv[1]).write_bytes(build())
    print("wrote", sys.argv[1])
