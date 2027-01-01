"""The Kaiju T-45 set's records, for build_plugin.py: six craftable pieces, their locked mods and recipes (docs/kaiju/sheet.md). Standard library.

Each piece is a copy of a vanilla T-45 piece with our model (models/writekaiju.py: PAX\\Armor\\Kaiju*.nif) and one default combination of mods, locked the usual way
(build/berserker.py): Lining F, a mod in the Misc slot (`MISC`), the null material, which materials.py swaps for his own, and an effect of his own on the worn enchantment (`WORN`).
What each does and why: docs/kaiju/abilities.md. The left arm marks with the game's own recon effect; the helmet's shoulder guns fire at whoever is marked
(papyrus/PAX/KaijuGuns.psc, which asks PAX.esp for `GUN` by number). The right leg wears Berserker's stagger reduction, as Aegis does: a right leg too, so never worn twice.
The trapper and robot parts need Far Harbor and Automatron for their textures.
Ids: Kaiju's block, 0x04000B80 to 0x04000BFF (0x04000BC0 to 0x04000BC5 are his repair recipes, in build_plugin.py); never reused.
"""
import struct

import berserker
import sentry
import settext
from build_plugin import CHEMLAB, PAX_CATEGORY, UNARMED, HAS_KEYWORD, condition, naming, only_for_testing, record, script_effect, sub, text, u32
from cherrybomb import includes, mod_costs, vanilla
from juggernaut import DENSE_COST, STAGGER_COST
from supert45 import LINING_A, MISC_NULL, MOD_KEYWORDS, OMODS, PIECES as T45

TEXT = settext.read_text("kaiju")                          # docs/kaiju/text.md, the owner's words
NAMING, FIRST = 0x04000B80, 0x04000B81                    # six pieces, three ids each: model mod, piece, recipe
STEEL = sentry.STEEL
POISONED = 0x0006F123                                      # PoisonDamageFXS, what the game shows on anyone poisoned
HAZE, HAZE_WORN = 0x04000B93, 0x04000B94
MODELS = {"left arm": "LeftArm", "right arm": "RightArm", "left leg": "LeftLeg", "right leg": "RightLeg", "torso": "Torso", "helmet": "Helmet"}
EDIDS = {"left arm": "PAXKaijuArmLeft", "right arm": "PAXKaijuArmRight", "left leg": "PAXKaijuLegLeft", "right leg": "PAXKaijuLegRight", "torso": "PAXKaijuTorso",
         "helmet": "PAXKaijuHelmet"}

LINING_F = {"torso": 0x182D22, "left arm": 0x182D1E, "right arm": 0x182D1E, "left leg": 0x182D1F, "right leg": 0x182D1F, "helmet": 0x182D1D}
DENSE, DENSE_LINING, REBAR, MEDIC = 0x245B14, 0x04000B95, 0x04000B96, 0x04000B97
HYDRAULIC, VENT, TARGETING_HUD = 0x182D79, 0x1D026C, 0x1CFEA7                  # the T-45's own mods
MISC = {"torso": REBAR, "left arm": HYDRAULIC, "right arm": HYDRAULIC, "left leg": VENT, "right leg": MEDIC, "helmet": TARGETING_HUD}
# our id: (vanilla mod to copy, vanilla T-45 mod whose target keywords it takes, name, description)
CLONES = {REBAR: (0x18419B, 0x1D0329, "Welded Rebar", "Damages melee attackers."),
          MEDIC: (0x1D0329, VENT, "Medic Pump", "Detects hits during combat and automatically uses a Stimpak when Health is low.")}
PRICED = {"torso": (0x18419B,), "left arm": (HYDRAULIC,), "right arm": (HYDRAULIC,), "left leg": (VENT, DENSE_COST), "right leg": (0x1D0329, STAGGER_COST),
          "helmet": (TARGETING_HUD,)}                      # whose vanilla recipes the mods cost
# The aura is the Tesla Coils' chain with poison for energy: enchantment 249D6B, cloak effect 249D6C, spell 249D6A, damage effect BA45E.
# Its size (10) and its conditions (hostile, in combat) are vanilla's.
AURA_CLOAK, AURA_SPELL, AURA_HIT, AURA_DAMAGE = 0x04000B98, 0x04000B99, 0x04000B9A, 5.0
ENERGY_TYPE, POISON_TYPE = 0x60A81, 0x60A84
SHOCK_LOOK = 0x2494E4                                      # what the coils show on whoever they hit
VENOM_SPELL, VENOM_PERK, VENOM_EFFECT, VENOM_WORN = 0x04000B9B, 0x04000B9C, 0x04000B9D, 0x04000B9E
MARK_SPELL, MARK_PERK, MARK_EFFECT, MARK_WORN, MARK_HIT = 0x04000B9F, 0x04000BA0, 0x04000BA1, 0x04000BA2, 0x04000BA3
POISON, BLEED = 0x856FA, 0x2387E2                          # the effects of the poison legendary and the bleeding weapon mods
VENOM = ((POISON, 10.0, 5), (BLEED, 3.0, 5))               # a second, seconds. 10 and 3: owner, 2026-12-27; how long is proposed
IGNORED_ARMOR = 0.90                                       # what is left of the target's armor
RECON = 0xA07F5                                            # ReconScopeEffect: puts the target in ReconTargets for its script's 4000 s
GUNS_EFFECT, GUNS_WORN, GUN = 0x04000BA4, 0x04000BA5, 0x04000BA6      # the script asks for GUN by number
TURRET_GUN, GUN_DAMAGE = 0xBB6C0, 10                       # TurretTripodMachineGunMkI: 10 a shot, as a pipe gun's 13 with the rapid automatic receiver (-25%)
KNUCKLES, PNEUMATIC, ADD_PERK = 0x14615A, 0x245AFE, 0x245AFF
WORN = {"torso": HAZE_WORN, "left arm": MARK_WORN, "right arm": VENOM_WORN, "right leg": berserker.STAGGER_ENCH, "helmet": GUNS_WORN}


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
    cloak = copy("MGEF", 0x249D6C, AURA_CLOAK, "PAXKaijuAuraCloak", "Poison Aura", lambda t, d: swapped(d, 8, 0x249D6A, AURA_SPELL) if t == "DATA" else d)
    spell = copy("SPEL", 0x249D6A, AURA_SPELL, "PAXKaijuAuraSpell", "Poison Aura", lambda t, d: swapped(d, 0, 0xBA45E, AURA_HIT) if t == "EFID"
                 else struct.pack("<f", AURA_DAMAGE) + d[4:] if t == "EFIT" else d)
    hit = copy("MGEF", 0xBA45E, AURA_HIT, "PAXKaijuAuraHit", "Poison Aura", lambda t, d: swapped(swapped(d, 8, ENERGY_TYPE, POISON_TYPE), 32, SHOCK_LOOK, POISONED)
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
    return copy("MGEF", RECON, MARK_HIT, "PAXKaijuMarkHit", "Marked", change)


def limbs():
    venom, mark = "PAXKaijuVenom", "PAXKaijuMark"
    return (perk_worn(VENOM_PERK, VENOM_EFFECT, VENOM_WORN, venom, "Venom") + perk_worn(MARK_PERK, MARK_EFFECT, MARK_WORN, mark, "Marking Punch")
            + [("SPEL", [hit_spell(VENOM_SPELL, venom, "Venom", VENOM), hit_spell(MARK_SPELL, mark, "Marked", ((MARK_HIT, 1.0, 4320),))]),
               ("MGEF", [mark_effect()]),
               ("PERK", [punch_perk(VENOM_PERK, venom, "Venom", VENOM_SPELL), punch_perk(MARK_PERK, mark, "Marking Punch", MARK_SPELL, IGNORED_ARMOR)])])


def guns():
    """The shoulder guns: their script on the helmet's worn enchantment, and what it fires, the machine gun turret's gun."""
    damage = struct.unpack_from("<H", dict(vanilla("WEAP", TURRET_GUN))["DNAM"], 67)[0]
    if damage != GUN_DAMAGE:
        raise SystemExit("FAIL: the turret's gun does %d damage" % damage)
    worn = record("ENCH", GUNS_WORN, b"".join([text("EDID", "PAXKaijuGunsEnch"), sub("OBND", bytes(12)), text("FULL", "Shoulder Guns"),
                                               sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), u32("EFID", GUNS_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return [("MGEF", [script_effect(GUNS_EFFECT, "PAXKaijuGunsEffect", "PAX:KaijuGuns", "Shoulder Guns")]), ("ENCH", [worn]),
            ("WEAP", [copy("WEAP", TURRET_GUN, GUN, "PAXKaijuGun", "Kaiju Shoulder Gun", lambda t, d: d)])]


def mods():
    """Dense in our copy of the leg's Lining F, as Aegis has it, and the two mods moved to a T-45 slot of their own."""
    borrowed = dict(vanilla("OMOD", DENSE))["DATA"][-48:]
    if [struct.unpack_from("<I", borrowed, at)[0] for at in (12, 36)] != [0x245B03, 0x245B02]:
        raise SystemExit("FAIL: the vanilla Dense mod is not as expected")

    def dense(tag, data):
        return data[:4] + struct.pack("<I", struct.unpack_from("<I", data, 4)[0] + 2) + data[8:] + borrowed if tag == "DATA" else data
    return [copy("OMOD", LINING_F["left leg"], DENSE_LINING, "PAXKaijuLiningDense", "Lining F, Dense", dense)] + [
        record("OMOD", form, b"".join([text("EDID", "PAXKaijuMod%X" % (form & 0xFFF)), text("FULL", name), text("DESC", words),
                                       sub("DATA", dict(vanilla("OMOD", source))["DATA"]), sub("MNAM", dict(vanilla("OMOD", like))["MNAM"])]))
        for form, (source, like, name, words) in CLONES.items()]


def haze():
    """The game's own poisoned look, worn all the time: an effect that shows the shader (docs/whisperer/notes.md, "Aura effects"),
    and the torso's enchantment, which carries it and the aura."""
    effect = []
    for tag, data in vanilla("MGEF", 0x001FE6AF):
        if tag == "EDID":
            data = b"PAXKaijuPoisonedEffect\0"
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<II", d, 32, POISONED, POISONED)
            struct.pack_into("<I", d, 136, 0)              # the legendary effect's perk, radiation to those nearby: off
            data = bytes(d)
        effect.append(sub(tag, data))
    worn = [text("EDID", "PAXKaijuPoisonedEnch"), sub("OBND", bytes(12)), text("FULL", "Poisonous"), sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]),
            u32("EFID", HAZE), sub("EFIT", struct.pack("<fII", 1.0, 0, 900)),
            u32("EFID", AURA_CLOAK), sub("EFIT", dict(vanilla("ENCH", 0x249D6B))["EFIT"])]
    return record("MGEF", HAZE, b"".join(effect)), record("ENCH", HAZE_WORN, b"".join(worn))


def piece(at, vanilla_piece, model_mod, part):
    own_mod, own, recipe, edid, words = at, at + 1, at + 2, EDIDS[part], TEXT[part]
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", edid + "Model"), text("FULL", words["name"]), text("DESC", ""), text("MODL", "PAX\\Armor\\Kaiju%s.nif" % MODELS[part]),
        sub("DATA", dict(vanilla("OMOD", model_mod))["DATA"])]))
    mods = [own_mod if m == model_mod else m for m in includes(vanilla_piece, model_mod) if m in OMODS]
    if mods.count(own_mod) != 1 or len(LINING_A.intersection(mods)) != 1 or mods.count(MISC_NULL) != 1:
        raise SystemExit("FAIL: %s: no model, lining or empty Misc slot to swap" % edid)
    lining = DENSE_LINING if part == "left leg" else LINING_F[part]
    mods = [lining if m in LINING_A else MISC[part] if m == MISC_NULL else m for m in mods]
    combination = (struct.pack("<II", len(mods), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0) + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in mods))
    body, named = [], False
    for tag, data in vanilla("ARMO", vanilla_piece):
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:                  # later ones name the lining choices
            named = True
            body.append(text("FULL", words["name"]))
            if part in WORN:
                body.append(u32("EITM", WORN[part]))
        elif tag == "DESC":
            body.append(text("DESC", words["description"]))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", NAMING))
        elif tag == "KWDA":                                # no mod-association keywords but T-45 and Material, which materials.py then takes away
            keys = [k for k, in struct.iter_unpack("<I", data) if k not in MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    total, perks = mod_costs({LINING_F[part], *PRICED[part]})
    total[STEEL] = total.get(STEEL, 0) + (20 if part == "torso" else 10)      # the scrap
    checks = sentry.perk_checks(perks, edid)
    if len(checks) > 2:
        raise SystemExit("FAIL: %s asks for %d perks, the station lists two" % (edid, len(checks)))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in [(vanilla_piece, 1)] + sorted(total.items()))),
        text("DESC", TEXT["general"]["recipe"]), u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1), only_for_testing()] + [sub("CTDA", d) for d in checks]))
    return omod, record("ARMO", own, b"".join(body)), cobj


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    omods, armors, recipes = (list(x) for x in zip(*(piece(FIRST + 3 * n, p[1], p[2], p[6]) for n, p in enumerate(T45))))
    effect, worn = haze()
    word = TEXT["general"]["word"]
    return [("ARMO", armors), ("COBJ", recipes), ("OMOD", omods + mods()), ("MGEF", [effect]), ("ENCH", [worn]),
            ("INNR", [naming(NAMING, "PAXKaijuNaming", {"T-45": word, "T-45f": word}, mod_words=False)])] + aura() + limbs() + guns()      # Lining F reads "T-45f"
