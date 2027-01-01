"""Force Entry: in power armor, bash a lock open, up to your Basher rank. What goes in the training's perk; imported by training.py, script PAX:ForceEntry.

Six prompts beside the normal one (perk entry point Activate, as vanilla's Cannibal has), one for each kind of lock, at full price and at half with Basher 4.
Exactly one fits at a time. A prompt shows only on a lock the Basher rank covers and the Locksmith rank does not, so it never adds to Locksmith
(owner, 2026-12-27). A Novice lock needs no perk to pick, so it has none. Locks above 100 (barred, chained, terminal, key) never show one.
Vanilla perks have one prompt each; that several work in one perk is not proven. It edits no vanilla record.
"""
import re
import struct
from pathlib import Path

from build_plugin import condition, sub, text
from cherrybomb import vanilla

SCRIPT = "Fragments:Perks:PAXForceEntry"
HAS_PERK, WORN_HAS_KEYWORD, GET_LOCKED, GET_LOCK_LEVEL, POWER_ARMOR = 448, 682, 5, 65, 0x0004D8A1
EQUAL, GREATER, LESS_EQUAL = 0x00, 0x40, 0xA0
ACTIVATE, ADD_CHOICE = 0x0E, 9
BASHER_4 = (0x00065DFC, "Basher04")
# above this level, up to this one; the Basher and the Locksmith rank; AP, and AP with Basher 4
LOCKS = ((25, 50, (0x00065DF9, "Basher01"), (0x000523FF, "Locksmith01"), 40, 20),
         (50, 75, (0x00065DFA, "Basher02"), (0x00052400, "Locksmith02"), 55, 28),
         (75, 100, (0x00065DFB, "Basher03"), (0x00052401, "Locksmith03"), 70, 35))
PRICES = [ap for *_, full, half in LOCKS for ap in (full, half)]      # by prompt


def asked(function, form, value, op=EQUAL):
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", op, value, function, form, 0, 0, 0, -1))


def check():
    for form, edid in [BASHER_4] + [p for _, _, b, l, _, _ in LOCKS for p in (b, l)]:
        if dict(vanilla("PERK", form))["EDID"].rstrip(b"\0").decode() != edid:
            raise SystemExit("FAIL: %06X is not %s" % (form, edid))
    source = (Path(__file__).resolve().parents[1] / "papyrus/Fragments/Perks/PAXForceEntry.psc").read_text()
    if [(int(n), int(ap)) for n, ap in re.findall(r"Function Fragment_Entry_(\d\d)\(.*?Force\(akTargetRef, (\d+)\)", source, re.S)] != list(enumerate(PRICES)):
        raise SystemExit("FAIL: PAXForceEntry.psc does not match the prices in build/forceentry.py")


def script():
    """VMAD of a perk: one fragment script, a function for each prompt."""
    def name(value):
        return struct.pack("<H", len(value)) + value.encode("ascii")
    return sub("VMAD", struct.pack("<hhH", 6, 2, 0) + b"\x03" + name(SCRIPT) + struct.pack("<BH", 0, 0) + struct.pack("<H", len(PRICES))
               + b"".join(struct.pack("<HhB", n, 0, 1) + name(SCRIPT) + name("Fragment_Entry_%02d" % n) for n in range(len(PRICES))))


def entries():
    check()
    out, n = [], 0
    for above, upto, (basher, _), (locksmith, _), full, half in LOCKS:
        for best, ap in ((0.0, full), (1.0, half)):
            out += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((ACTIVATE, ADD_CHOICE, 2))),
                    sub("PRKC", b"\0"), condition(WORN_HAS_KEYWORD, POWER_ARMOR), asked(HAS_PERK, basher, 1.0), asked(HAS_PERK, BASHER_4[0], best), asked(HAS_PERK, locksmith, 0.0),
                    sub("PRKC", b"\1"), asked(GET_LOCKED, 0, 1.0), asked(GET_LOCK_LEVEL, 0, float(above), GREATER), asked(GET_LOCK_LEVEL, 0, float(upto), LESS_EQUAL),
                    sub("EPFT", b"\x04"), sub("EPFB", struct.pack("<H", n)), text("EPF2", "Force (%d AP)" % ap), sub("EPF3", bytes(2)), sub("PRKF", b"")]
            n += 1
    return b"".join(out)
