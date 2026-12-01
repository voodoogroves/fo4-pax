#!/usr/bin/env python3
"""Build PAXSuperTest.esp, a throwaway test of the Super T45's disguise and shield. Standard library.

  python3 -I build/test/build_super.py OUT.esp

A perk with the shield's damage reductions, and two hidden abilities whose scripts try the disguise
(PAX:SuperDisguise) and report health lost (PAX:SuperMeter). The console helpers in PAX:SuperTest
switch each on and off. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (GAME, MEDIC_EFFECT, attached_script, group, record, sub, text,  # noqa: E402
                          u32)

# Record IDs; the helpers look them up by these numbers.
PERK, DISGUISE_EFFECT, METER_EFFECT, DISGUISE, METER = 0x01000800, 0x01000803, 0x01000804, 0x01000805, 0x01000806
ABILITY = 0x0004C93A                       # AbPerkNightPerson, an ability to copy the spell settings of
IS_BLOCKING = 569                          # condition function, as the Cavalier's legendary effect
INCOMING, EXPLOSION = (36, 3), (124, 1)    # perk entry points and their number of condition tabs
MULTIPLY = 3
# entry, factor, blocking: only while blocking, explosions x0.5 and all damage x0.8. A passive
# x0.8 on explosions was dropped: in game it took a grenade from 53 health to 11.
ENTRIES = ((EXPLOSION, 0.50, True), (INCOMING, 0.80, True))


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def perk():
    body = [text("EDID", "PAXShieldTestPerk"), text("FULL", "PAX Shield Test"),
            text("DESC", "While blocking, hits and explosions hurt less."), sub("DATA", bytes((0, 0, 1, 0, 1)))]
    for number, ((entry, tabs), factor, blocking) in enumerate(ENTRIES):
        body += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((entry, MULTIPLY, tabs))),
                 sub("PRKC", bytes((0,))),          # the perk owner
                 sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0, 1.0 if blocking else 0.0, IS_BLOCKING,
                                         0, 0, 0, 0, -1)),
                 sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", number)),
                 sub("EPFD", struct.pack("<f", factor)), sub("PRKF", b"")]
    return record("PERK", PERK, b"".join(body))


def ability(effect_id, spell_id, edid, script, name):
    """A script effect (the Medic Pump's effect data, which runs while worn) in a hidden ability."""
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    effect = record("MGEF", effect_id, b"".join([
        text("EDID", edid + "Effect"), attached_script(script), text("FULL", name),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    source = dict(vanilla("SPEL", ABILITY))
    spell = record("SPEL", spell_id, b"".join([
        text("EDID", edid), sub("OBND", bytes(12)), text("FULL", name),
        text("DESC", ""), sub("SPIT", source["SPIT"]), u32("EFID", effect_id),
        sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return effect, spell


def build():
    disguise = ability(DISGUISE_EFFECT, DISGUISE, "PAXDisguiseTest", "PAX:SuperDisguise", "PAX Disguise Test")
    meter = ability(METER_EFFECT, METER, "PAXMeterTest", "PAX:SuperMeter", "PAX Damage Meter")
    groups = [("MGEF", [disguise[0], meter[0]]), ("SPEL", [disguise[1], meter[1]]), ("PERK", [perk()])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x810)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
