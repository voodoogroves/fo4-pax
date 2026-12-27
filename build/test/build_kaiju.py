#!/usr/bin/env python3
"""Build PAXKaijuTest.esp: Kaiju's look and effects, to wear and judge. Standard library.

  python3 -I build/test/build_kaiju.py OUT.esp

Six copies of the vanilla T-45 pieces with our models (models/writekaiju.py), Lining F, a mod in the Misc slot (`MISC`) and an effect of his own (`WORN`, docs/kaiju/abilities.md).
The left arm marks with the game's own recon effect; the helmet's shoulder guns fire at whoever is marked (papyrus/PAX/KaijuGuns.psc). The slots are locked, paint too (docs/production-spec.md).
Each costs one steel on a "KAIJU TEST" tab at the Chemistry Station. Its own plugin with only Fallout4.esm as master, so it leaves PAX.esp alone;
the trapper and robot parts need Far Harbor and Automatron for their textures. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import materials  # noqa: E402
import settext  # noqa: E402
from build_plugin import CHEMLAB, UNARMED, HAS_KEYWORD, condition, group, naming, record, script_effect, sub, text, u32  # noqa: E402
from cherrybomb import includes, vanilla  # noqa: E402
from supert45 import LINING_A, MISC_NULL, MOD_KEYWORDS, OMODS, PIECES as T45  # noqa: E402

LOCKED = MOD_KEYWORDS | {0x18DFCB}                         # every ma_ keyword but T-45's: ma_PA_Material goes too, so no paint is offered
TAB, NAMING, FIRST = 0x01000800, 0x01000801, 0x01000810
STEEL = 0x000731A4                                         # c_Steel
POISONED = 0x0006F123                                      # PoisonDamageFXS, what the game shows on anyone poisoned
HAZE, HAZE_WORN = 0x01000841, 0x01000842
MODELS = {"left arm": "LeftArm", "right arm": "RightArm", "left leg": "LeftLeg", "right leg": "RightLeg", "torso": "Torso", "helmet": "Helmet"}

LINING_F = {"torso": 0x182D22, "left arm": 0x182D1E, "right arm": 0x182D1E, "left leg": 0x182D1F, "right leg": 0x182D1F, "helmet": 0x182D1D}
DENSE, DENSE_LINING, REBAR, MEDIC = 0x245B14, 0x01000850, 0x01000851, 0x01000852
HYDRAULIC, VENT, TARGETING_HUD = 0x182D79, 0x1D026C, 0x1CFEA7                  # the T-45's own mods
MISC = {"torso": REBAR, "left arm": HYDRAULIC, "right arm": HYDRAULIC, "left leg": VENT, "right leg": MEDIC, "helmet": TARGETING_HUD}
# our id: (vanilla mod to copy, vanilla T-45 mod whose target keywords it takes, name, description)
CLONES = {REBAR: (0x18419B, 0x1D0329, "Welded Rebar", "Damages melee attackers."),
          MEDIC: (0x1D0329, VENT, "Medic Pump", "Detects hits during combat and automatically uses a Stimpak when Health is low.")}
# The aura is the Tesla Coils' chain with poison for energy: enchantment 249D6B, cloak effect 249D6C, spell 249D6A, damage effect BA45E.
# Its size (10) and its conditions (hostile, in combat) are vanilla's.
AURA_CLOAK, AURA_SPELL, AURA_HIT, AURA_DAMAGE = 0x01000853, 0x01000854, 0x01000855, 5.0
ENERGY_TYPE, POISON_TYPE = 0x60A81, 0x60A84
SHOCK_LOOK = 0x2494E4                                      # what the coils show on whoever they hit
VENOM_SPELL, VENOM_PERK, VENOM_EFFECT, VENOM_WORN = 0x01000856, 0x01000857, 0x01000858, 0x01000859
MARK_SPELL, MARK_PERK, MARK_EFFECT, MARK_WORN, MARK_HIT = 0x0100085A, 0x0100085B, 0x0100085C, 0x0100085D, 0x0100085E
STAGGER_PERK, STAGGER_EFFECT, STAGGER_WORN = 0x0100085F, 0x01000860, 0x01000861
POISON, BLEED = 0x856FA, 0x2387E2                          # the effects of the poison legendary and the bleeding weapon mods
VENOM = ((POISON, 10.0, 5), (BLEED, 3.0, 5))               # a second, seconds. 10 and 3: owner, 2026-12-27; how long is proposed
IGNORED_ARMOR = 0.90                                       # what is left of the target's armor
RECON = 0xA07F5                                            # ReconScopeEffect: puts the target in ReconTargets for its script's 4000 s
GUNS_EFFECT, GUNS_WORN, GUN = 0x01000862, 0x01000863, 0x01000864      # the script asks for GUN by number
TURRET_GUN, GUN_DAMAGE = 0xBB6C0, 10                       # TurretTripodMachineGunMkI: 10 a shot, as a pipe gun's 13 with the rapid automatic receiver (-25%)
KNUCKLES, PNEUMATIC, ADD_PERK = 0x14615A, 0x245AFE, 0x245AFF
WORN = {"torso": HAZE_WORN, "left arm": MARK_WORN, "right arm": VENOM_WORN, "right leg": STAGGER_WORN, "helmet": GUNS_WORN}
MATERIAL, MILITARY = 0x01000865, 0x1979A0                 # his material: PA_T45_Material_Military's effect without its look (owner, 2026-12-27)
materials.SUITS["kaiju"] = ("PAXKaijuTest", MATERIAL, MILITARY)      # for materials.material only
TEXT = settext.read_text("kaiju")                          # docs/kaiju/text.md, the owner's words


def swapped(data, at, old, new):
    """A record's data with one number replaced, or a stop when the old one is not there."""
    if struct.unpack_from("<I", data, at)[0] != old:
        raise SystemExit("FAIL: expected %X at %d" % (old, at))
    return data[:at] + struct.pack("<I", new) + data[at + 4:]


def copy(kind, source, form, edid, name, change):
    """A vanilla record under our id; change(tag, data) returns the new data."""
    words = {"EDID": edid.encode() + b"\0", "FULL": name.encode() + b"\0", "DESC": b"\0"}      # the master's texts are string table numbers
    return record(kind, form, b"".join(sub(t, words[t] if t in words else change(t, d)) for t, d in vanilla(kind, source)))


def aura():
    cloak = copy("MGEF", 0x249D6C, AURA_CLOAK, "PAXKaijuTestAuraCloak", "Poison Aura", lambda t, d: swapped(d, 8, 0x249D6A, AURA_SPELL) if t == "DATA" else d)
    spell = copy("SPEL", 0x249D6A, AURA_SPELL, "PAXKaijuTestAuraSpell", "Poison Aura", lambda t, d: swapped(d, 0, 0xBA45E, AURA_HIT) if t == "EFID"
                 else struct.pack("<f", AURA_DAMAGE) + d[4:] if t == "EFIT" else d)
    hit = copy("MGEF", 0xBA45E, AURA_HIT, "PAXKaijuTestAuraHit", "Poison Aura", lambda t, d: swapped(swapped(d, 8, ENERGY_TYPE, POISON_TYPE), 32, SHOCK_LOOK, POISONED)
               if t == "DATA" else d)
    return [("MGEF", [cloak, hit]), ("SPEL", [spell])]


def perk_worn(perk, effect, worn, edid, name):
    """The effect that gives a perk and the enchantment that carries it."""
    data = dict(vanilla("MGEF", ADD_PERK))["DATA"]
    if data.count(struct.pack("<I", PNEUMATIC)) != 1:
        raise SystemExit("FAIL: the add-perk effect is not as expected")
    data = data.replace(struct.pack("<I", PNEUMATIC), struct.pack("<I", perk))
    return [("MGEF", [record("MGEF", effect, b"".join([text("EDID", edid + "Effect"), text("FULL", name), sub("DATA", data), sub("SNDD", b""), sub("DNAM", bytes(4))]))]),
            ("ENCH", [record("ENCH", worn, b"".join([text("EDID", edid + "Ench"), sub("OBND", bytes(12)), text("FULL", name),
                                                     sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), u32("EFID", effect), sub("EFIT", struct.pack("<fII", 1.0, 0, 0))]))])]


def hit_spell(form, edid, name, effects):
    """What a punch puts on whoever it hits, with the header of Rusty Knuckles' spell."""
    head = dict(vanilla("SPEL", KNUCKLES))
    return record("SPEL", form, b"".join([text("EDID", edid + "Spell"), sub("OBND", bytes(12)), text("FULL", name), sub("ETYP", head["ETYP"]), text("DESC", ""), sub("SPIT", head["SPIT"])]
                                         + [u32("EFID", e) + sub("EFIT", struct.pack("<fII", size, 0, seconds)) for e, size, seconds in effects]))


def punch_perk(form, edid, name, spell, armor=None):
    """A hidden perk for unarmed attacks, either hand: cast the spell on the target, and leave this much of its armor."""
    entries = [(bytes((51, 10, 3)), b"\x05", u32("EPFD", spell))]
    if armor:
        entries.append((bytes((37, 3, 3)), b"\x01", sub("EPFD", struct.pack("<f", armor))))
    body = [text("EDID", edid + "Perk"), text("FULL", name), text("DESC", ""), sub("DATA", bytes((0, 0, 1, 0, 1)))]
    for n, (entry, kind, value) in enumerate(entries):
        body += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", entry), sub("PRKC", b"\x01"), condition(HAS_KEYWORD, UNARMED),
                 sub("EPFT", kind), sub("EPFB", struct.pack("<H", n)), value, sub("PRKF", b"")]
    return record("PERK", form, b"".join(body))


def mark_effect():
    """The game's own marking effect, delivered by a touch instead of an aimed cast; its script and its hostile-only condition stay."""
    def change(tag, data):
        return swapped(data, 84, 3, 1) if tag == "DATA" else data
    return copy("MGEF", RECON, MARK_HIT, "PAXKaijuTestMarkHit", "Marked", change)


def limbs():
    venom, mark, stagger = "PAXKaijuTestVenom", "PAXKaijuTestMark", "PAXKaijuTestStagger"
    return (perk_worn(VENOM_PERK, VENOM_EFFECT, VENOM_WORN, venom, "Venom") + perk_worn(MARK_PERK, MARK_EFFECT, MARK_WORN, mark, "Marking Punch")
            + perk_worn(STAGGER_PERK, STAGGER_EFFECT, STAGGER_WORN, stagger, "Pneumatic")
            + [("SPEL", [hit_spell(VENOM_SPELL, venom, "Venom", VENOM), hit_spell(MARK_SPELL, mark, "Marked", ((MARK_HIT, 1.0, 4320),))]),
               ("MGEF", [mark_effect()]),
               ("PERK", [punch_perk(VENOM_PERK, venom, "Venom", VENOM_SPELL), punch_perk(MARK_PERK, mark, "Marking Punch", MARK_SPELL, IGNORED_ARMOR),
                         copy("PERK", PNEUMATIC, STAGGER_PERK, stagger + "Perk", "Pneumatic", lambda t, d: d)])])


def guns():
    """The shoulder guns: their script on the helmet's worn enchantment, and what it fires, the machine gun turret's gun."""
    damage = struct.unpack_from("<H", dict(vanilla("WEAP", TURRET_GUN))["DNAM"], 67)[0]
    if damage != GUN_DAMAGE:
        raise SystemExit("FAIL: the turret's gun does %d damage" % damage)
    worn = record("ENCH", GUNS_WORN, b"".join([text("EDID", "PAXKaijuTestGunsEnch"), sub("OBND", bytes(12)), text("FULL", "Shoulder Guns"),
                                               sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), u32("EFID", GUNS_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return [("MGEF", [script_effect(GUNS_EFFECT, "PAXKaijuTestGunsEffect", "PAX:KaijuGuns", "Shoulder Guns")]), ("ENCH", [worn]),
            ("WEAP", [copy("WEAP", TURRET_GUN, GUN, "PAXKaijuTestGun", "Kaiju Shoulder Gun", lambda t, d: d)])]


def mods():
    """Dense in our copy of the leg's Lining F, as Aegis has it, and the two mods moved to a T-45 slot of their own."""
    borrowed = dict(vanilla("OMOD", DENSE))["DATA"][-48:]
    if [struct.unpack_from("<I", borrowed, at)[0] for at in (12, 36)] != [0x245B03, 0x245B02]:
        raise SystemExit("FAIL: the vanilla Dense mod is not as expected")

    def dense(tag, data):
        return data[:4] + struct.pack("<I", struct.unpack_from("<I", data, 4)[0] + 2) + data[8:] + borrowed if tag == "DATA" else data
    return [copy("OMOD", LINING_F["left leg"], DENSE_LINING, "PAXKaijuTestLiningDense", "Lining F, Dense", dense)] + [
        record("OMOD", form, b"".join([text("EDID", "PAXKaijuTestMod%X" % (form & 0xFFF)), text("FULL", name), text("DESC", words),
                                       sub("DATA", dict(vanilla("OMOD", source))["DATA"]), sub("MNAM", dict(vanilla("OMOD", like))["MNAM"])]))
        for form, (source, like, name, words) in CLONES.items()]


def haze():
    """The game's own poisoned look, worn all the time: an effect that shows the shader (docs/whisperer/notes.md, "Aura effects"),
    and the torso's enchantment, which carries it and the aura."""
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
            u32("EFID", HAZE), sub("EFIT", struct.pack("<fII", 1.0, 0, 900)),
            u32("EFID", AURA_CLOAK), sub("EFIT", dict(vanilla("ENCH", 0x249D6B))["EFIT"])]
    return record("MGEF", HAZE, b"".join(effect)), record("ENCH", HAZE_WORN, b"".join(worn))


def piece(at, vanilla_piece, model_mod, part):
    stem = MODELS[part]
    own_mod, own, recipe = at, at + 1, at + 2
    name, about = TEXT[part]["name"], TEXT[part]["description"]
    if part == "torso":
        about += " " + materials.words("kaiju")[1]
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", "PAXKaijuTest%sModel" % stem), text("FULL", name), text("DESC", ""), text("MODL", "PAX\\Armor\\Kaiju%s.nif" % stem),
        sub("DATA", dict(vanilla("OMOD", model_mod))["DATA"])]))
    mods = [own_mod if m == model_mod else m for m in includes(vanilla_piece, model_mod) if m in OMODS]
    if mods.count(materials.NULL) != 1 or struct.pack("<I", materials.PAINT_SLOT) not in dict(vanilla("OMOD", model_mod))["DATA"]:
        raise SystemExit("FAIL: %s: no null material to swap, or no paint slot for it" % part)
    if mods.count(own_mod) != 1 or len(LINING_A.intersection(mods)) != 1 or mods.count(MISC_NULL) != 1:
        raise SystemExit("FAIL: %s: no model, lining or empty Misc slot to swap" % part)
    lining = DENSE_LINING if part == "left leg" else LINING_F[part]
    mods = [lining if m in LINING_A else MISC[part] if m == MISC_NULL else MATERIAL if m == materials.NULL else m for m in mods]
    combination = (struct.pack("<II", len(mods), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0) + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in mods))
    body, named = [], False
    for tag, data in vanilla("ARMO", vanilla_piece):
        if tag == "EDID":
            body.append(text("EDID", "PAXKaijuTest" + stem))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
            if part in WORN:
                body.append(u32("EITM", WORN[part]))
        elif tag == "DESC":
            body.append(text("DESC", about))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", NAMING))
        elif tag == "KWDA":
            keys = [k for k, in struct.iter_unpack("<I", data) if k not in LOCKED]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", "PAXKaijuTest%sRecipe" % stem), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", about),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", TAB), u32("INTV", 1)]))
    return omod, record("ARMO", own, b"".join(body)), cobj


def build():
    omods, armors, recipes = zip(*(piece(FIRST + 4 * n, p[1], p[2], p[6]) for n, p in enumerate(T45)))
    effect, worn = haze()
    tab = record("KYWD", TAB, b"".join([text("EDID", "PAXKaijuTestTab"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "KAIJU TEST")]))
    merged = {}
    for tag, records in [("KYWD", [tab]), ("ARMO", armors), ("COBJ", recipes), ("OMOD", list(omods) + mods() + [materials.material("kaiju")]), ("MGEF", [effect]), ("ENCH", [worn]),
                         ("INNR", [naming(NAMING, "PAXKaijuTestNaming", {"T-45": "Kaiju", "T-45f": "Kaiju"}, mod_words=False)])] + aura() + limbs() + guns():      # Lining F reads "T-45f"
        merged.setdefault(tag, []).extend(records)
    groups = list(merged.items())
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, count, 0x870)), text("CNAM", "voodoogroves"), text("MAST", "Fallout4.esm"),
                                         sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
