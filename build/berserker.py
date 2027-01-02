#!/usr/bin/env python3
"""The Berserker T-60 set's records, for build_plugin.py: six craftable pieces (torso, both arms, both legs, helmet), their locked mods and
recipes. Standard library.

Each piece is a copy of a vanilla T-60 piece with our model (models/writeberserker.py: PAX\\Armor\\Berserker*.nif), the matching name
("T-60" reads "Berserker") and a default combination of vanilla mods, locked the Cherry Bomb way (as build/sentry.py):
  - Lining F replaces the lining (the strongest, a starting point as in Bulwark); the Misc slot and the material are the null ones where the piece has no Misc mod;
  - our own effects sit on the worn enchantment (`WORN`): the helmet's war cry script, the left leg's Bloodlust (papyrus/PAX/BerserkerLust.psc, Action Points
    back on a melee kill) and the right leg's Spikes, Welded Rebar's effect at its vanilla size (owner, 2027-01-01; Optimized Servos on both before);
  - every "ma_" keyword but T-60 and Material is stripped, so the workbench offers nothing to swap but paint (which materials.py then takes away);
Nothing is tethered to the torso (dropped by the owner, 2026-12-24). What each piece does: docs/berserker/sheet.md.
Recipes sit on the PAX tab and use up the matching T-60 piece, Lining F's vanilla recipe, the installed mods' recipes and the robot workbench price of the sentry plates it wears (`PLATES`).
Names and descriptions: docs/berserker/text.md. Ids `0x040009B3` to `0x040009CA` (four a piece, in the order of PIECES), never reused;
`0x040009CB` to `0x040009CD` are the war cry, `0x040009CE` and `0x040009CF` Bloodlust, `0x040009D0` Spikes, `0x040009D1` to `0x040009D5` the mods and linings, `0x04000A65` the stagger reduction's worn enchantment,
`0x04000A66` and `0x04000A67` the melee boost's perk and effect, `0x04000A68` the torso's lining, `0x04000A69` and `0x04000A6A` its
perk and effect (our Pneumatic; on Bulwark's, Aegis's and Kaiju's right legs, not his own since 2026-12-31). Retired: `0x04000A63` and `0x04000A64` (the tether's marker keyword and the left leg's enchantment).
"""
import struct

import esp
import sentry
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, attached_script, naming, record, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("berserker")
SECTION = {"PAXBerserkerTorso": "torso", "PAXBerserkerArmLeft": "left arm", "PAXBerserkerArmRight": "right arm",
           "PAXBerserkerLegLeft": "left leg", "PAXBerserkerLegRight": "right leg", "PAXBerserkerHelm": "helmet"}
# Per piece: the vanilla piece, its model mod, our four ids (model mod, piece, recipe, naming rules), editor id, model. Vanilla ids as in build/sentry.py.
PIECES = ((0x00140C42, 0x00055F8B, (0x040009B3, 0x040009B4, 0x040009B5, 0x040009B6), "PAXBerserkerTorso", r"PAX\Armor\BerserkerTorso.nif"),
          (0x00140C3D, 0x00055F91, (0x040009B7, 0x040009B8, 0x040009B9, 0x040009BA), "PAXBerserkerArmLeft", r"PAX\Armor\BerserkerLeftArm.nif"),
          (0x00140C45, 0x00055F93, (0x040009BB, 0x040009BC, 0x040009BD, 0x040009BE), "PAXBerserkerArmRight", r"PAX\Armor\BerserkerRightArm.nif"),
          (0x00140C49, 0x00055F92, (0x040009BF, 0x040009C0, 0x040009C1, 0x040009C2), "PAXBerserkerLegLeft", r"PAX\Armor\BerserkerLeftLeg.nif"),
          (0x00140C3F, 0x00055F94, (0x040009C3, 0x040009C4, 0x040009C5, 0x040009C6), "PAXBerserkerLegRight", r"PAX\Armor\BerserkerRightLeg.nif"),
          (0x00140C4A, 0x0003DAFD, (0x040009C7, 0x040009C8, 0x040009C9, 0x040009CA), "PAXBerserkerHelm", r"PAX\Armor\BerserkerHelmet.nif"))
LINING_F = {"PAXBerserkerArmLeft": 0x18209D, "PAXBerserkerArmRight": 0x18209D, "PAXBerserkerLegLeft": 0x18209E, "PAXBerserkerLegRight": 0x18209E,
            "PAXBerserkerTorso": 0x1820A1, "PAXBerserkerHelm": 0x18209C}
FURY = 0x000628CA                                        # Fury, ALCH: one goes into the torso (owner, 2026-12-27)
PSYCHO = 0x0003377D                                      # Psycho, ALCH: one goes into the helmet (owner, 2026-12-20: the odd one)
EXTRAS = {"PAXBerserkerHelm": ((PSYCHO, 1),), "PAXBerserkerTorso": ((FURY, 1),)}
# The sentry plating's price (owner, 2026-12-20): the Automatron robot workbench recipes of the Wasteland armor mods whose plates the piece wears
# (components only; their perk checks are not asked, the station lists two). Arms: shoulder cap plus the leg plate cut into the forearm drum.
PLATES = {"PAXBerserkerTorso": (0x0100EA79,),                      # Sentry front torso satchel armor 10
          "PAXBerserkerArmLeft": (0x0100EB44, 0x0100EB5B),         # arm 03 left, leg 09 left
          "PAXBerserkerArmRight": (0x0100EB4C, 0x0100EB5C, 0x0100EB5B),   # arm 04 right, leg 02 right, leg 09 (the borrowed drum parts)
          "PAXBerserkerLegLeft": (0x0100EB5E,), "PAXBerserkerLegRight": (0x0100EB59,),   # the Butcher's own plates, 05 and 06
          "PAXBerserkerHelm": (0x0100EB53, 0x001A60CE)}            # head 07; the red tactical lamp's own recipe
# Default mods (owner, 2026-12-20). Misc: both arms wear the vanilla T-60 Optimized Bracers, the legs none since 2027-01-01. The torso wears the
# vanilla T-60 Reactive Plates (owner, 2026-12-28). Before that it had Welded Rebar, our own copy of the Raider torso's mod; no piece uses the
# copy now, but the record stays because torsos already crafted hold it. The paint is the null Material (the stock look; titanium was tried and read too close to the Sentry).
OPTIMIZED, TITANIUM, REACTIVE = 0x1CFE4A, 0x1E2152, 0x18102E      # REACTIVE: PA_T60_Torso_Misc_Reactive
REBAR_ID, LAMP_ID = 0x040009D1, 0x040009D3
# The melee kill's reward, +10% melee damage (owner, 2026-12-20: keep it rolling): a timed effect that applies a hidden perk, as the Fury chem's.
# Vanilla FortifyMeleeDamage (0x4696E, actor value 0x2DE) at 0.10 showed nothing in the Pip-Boy (played 2026-12-23).
HIDE_MELEE, MELEE_PERK, MELEE_EFFECT = 1.10, 0x04000A66, 0x04000A67
FURY_EFFECT, FURY_PERK = 0x00246C03, 0x000628CB          # FortifyMeleeDamageFury and the perk it applies
ATTACK_DAMAGE, HAS_KEYWORD = 35, 560                      # perk entry point and condition function, as in build_plugin.py
MELEE_KEYWORDS = (0x0004A0A4, 0x0004A0A5, 0x0005240E)     # WeaponTypeMelee1H, Melee2H, Unarmed (Fury leaves fists out)
HIDE_SECONDS = 10                      # how long it lasts. No resistance (owner, 2026-12-23)
ROAR_EFFECT, ROAR_ENCH, HIDE = 0x040009CB, 0x040009CC, 0x040009CD       # the helmet's melee-kill yell: (papyrus/PAX/BerserkerRoar.psc) and its worn enchantment
# our id: (vanilla mod to copy, vanilla mod whose target keywords it takes, name, description)
CLONES = {REBAR_ID: (0x18419B, 0x70517, "Welded Rebar", "Damages melee attackers, as the Raider torso's mod does."),
          }
MISC = {"PAXBerserkerArmLeft": OPTIMIZED, "PAXBerserkerArmRight": OPTIMIZED, "PAXBerserkerTorso": REACTIVE}
PRICED = {"PAXBerserkerLegRight": 0x18419B}                # the Raider torso's Welded Rebar: what Spikes cost
MISC_SOURCE = {k: v[0] for k, v in CLONES.items()}      # whose recipe the cost comes from
# The red tactical lamp: the vanilla mod points at the T-45 lamp model, which lit 90 degrees off, so ours carries the T-60 red lamp's.
LAMP_VANILLA, LAMP_MODEL = 0x1A60CE, "Actors\\PowerArmor\\CharacterAssets\\Mods\\PA_T60_HeadLampRed.nif"
# Our own copies of Lining F. All plain; they used to carry Dense, Pneumatic and its name keyword, and the ids stay because pieces
# already crafted hold them. Words: docs/berserker/text.md.
LINING_OWN = {"PAXBerserkerTorso": 0x04000A68, "PAXBerserkerLegLeft": 0x040009D4, "PAXBerserkerLegRight": 0x040009D5}
# The stagger reduction, for whoever's right leg wears it. Vanilla's Pneumatic is a one-rank perk, so two things that give it count once. It applies our own copy
# of the perk, so that it adds to the training's (owner, 2026-12-24). To prove in game.
PNEUMATIC_PERK, PNEUMATIC_EFFECT, STAGGER_PERK, STAGGER_EFFECT, STAGGER_ENCH = 0x00245AFE, 0x00245AFF, 0x04000A69, 0x04000A6A, 0x04000A65
LUST_EFFECT, LUST_ENCH, SPIKES_ENCH = 0x040009CE, 0x040009CF, 0x040009D0
REBAR_EFFECT, SPIKES = 0x0008427F, 10.0                   # PA_WeldedRebarEffect, the share of melee damage sent back; the same value as Reactive Plates raise (50), so the two add up
WORN = {"PAXBerserkerHelm": ROAR_ENCH, "PAXBerserkerLegLeft": LUST_ENCH, "PAXBerserkerLegRight": SPIKES_ENCH}
# The perks (owner, 2027-01-01): a melee fighter's, all Strength, in place of Science and the helmet's Intimidation. Armorer 4 is Lining F's own and keeps every piece at level 39.
BLACKSMITH_3, BIG_LEAGUES_3, ARMORER_4 = 0x000264D8, 0x000E36FD, 0x001797EA


def plate_cost(mods):
    """Summed components of the workbench recipes (in the base game or the Automatron plugin) that make these mods."""
    total = {}
    for name in ("Fallout4.esm", "DLCRobot.esm"):
        for _, _, fields in esp.records(str(GAME.parent / name), {"COBJ"}):
            d = dict(fields)
            if len(d.get("CNAM", b"")) == 4 and struct.unpack("<I", d["CNAM"])[0] in mods and "FVPA" in d:
                for item, n in struct.iter_unpack("<II", d["FVPA"]):
                    total[item] = total.get(item, 0) + n
    return total


def piece(vanilla_piece, model_mod, ids, edid, model):
    words = TEXT[SECTION[edid]]
    name, desc = words["name"], words["description"]
    OMOD_ID, ARMO_ID, COBJ_ID, INNR_ID = ids
    mod = record("OMOD", OMOD_ID, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                            text("MODL", model), sub("DATA", dict(vanilla("OMOD", model_mod))["DATA"])]))
    lining = LINING_F[edid]
    misc = MISC.get(edid, sentry.MISC_NULL)
    extra = []
    if edid in LINING_OWN:
        own = LINING_OWN[edid]
        fields = [text("EDID", "PAXBerserkerLining%X" % (own & 0xFFF)) if t == "EDID" else text("FULL", words["lining name"]) if t == "FULL"
                  else text("DESC", words["lining description"]) if t == "DESC" else sub(t, d)
                  for t, d in vanilla("OMOD", lining)]
        extra.append(record("OMOD", own, b"".join(fields)))
        lining = own
    if edid == "PAXBerserkerHelm":
        fields = [text("EDID", "PAXBerserkerRedLamp") if t == "EDID" else text("MODL", LAMP_MODEL) if t == "MODL" else sub(t, d)
                  for t, d in vanilla("OMOD", LAMP_VANILLA) if t != "MODT"]      # MODT is the T-45 model's texture list
        extra.append(record("OMOD", LAMP_ID, b"".join(fields)))
    included = [OMOD_ID, lining, misc, sentry.MATERIAL_NULL] + ([LAMP_ID] if edid == "PAXBerserkerHelm" else [])
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", vanilla_piece):
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "DESC":
            body.append(text("DESC", desc))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", INNR_ID))
        elif tag == "KWDA":                               # no mod-association keywords but T-60 and Material: nothing to swap but paint (which materials.py then takes away)
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in sentry.MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]      # the count has to match the shortened list
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    if edid in WORN:
        body.append(u32("EITM", WORN[edid]))
    armo = record("ARMO", ARMO_ID, b"".join(body))
    total, perks = mod_costs({sentry.MISC_NULL, LINING_F[edid], MISC_SOURCE.get(misc, misc), PRICED.get(edid, misc)})
    for item, n in plate_cost(set(PLATES[edid])).items():
        total[item] = total.get(item, 0) + n
    for item, n in EXTRAS.get(edid, ()):
        total[item] = total.get(item, 0) + n
    if ARMORER_4 not in perks:
        raise SystemExit("FAIL: %s's lining no longer asks for Armorer 4" % edid)
    check = perks[ARMORER_4]
    checks = [check[:12] + struct.pack("<I", BIG_LEAGUES_3 if edid == "PAXBerserkerHelm" else BLACKSMITH_3) + check[16:], check]
    parts = [(vanilla_piece, 1)] + sorted(total.items())
    cobj = record("COBJ", COBJ_ID, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in parts)),
        text("DESC", TEXT["general"]["recipe"]),
        u32("CNAM", ARMO_ID), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", d) for d in checks]))
    word = TEXT["general"]["word"]
    return [mod] + extra, armo, cobj, naming(INNR_ID, edid + "Naming", {"T-60": word, "T-60f": word}, mod_words=False)   # Lining F reads "T-60f"


def own_pneumatic():
    """Our copy of vanilla's Pneumatic perk, the effect that applies it, and the worn enchantment a right leg carries."""
    fields = [text("EDID", "PAXBerserkerStaggerPerk") if t == "EDID" else text(t, "Pneumatic") if t in ("FULL", "DESC") else sub(t, d)
              for t, d in vanilla("PERK", PNEUMATIC_PERK)]
    data, old = dict(vanilla("MGEF", PNEUMATIC_EFFECT))["DATA"], struct.pack("<I", PNEUMATIC_PERK)
    if data.count(old) != 1:
        raise SystemExit("FAIL: the Pneumatic effect is not as expected")
    return record("PERK", STAGGER_PERK, b"".join(fields)), record("MGEF", STAGGER_EFFECT, b"".join([
        text("EDID", "PAXBerserkerStaggerEffect"), text("FULL", "Pneumatic"), sub("DATA", data.replace(old, struct.pack("<I", STAGGER_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))])), record("ENCH", STAGGER_ENCH, b"".join([
        text("EDID", "PAXBerserkerLegRightEnch"), sub("OBND", bytes(12)), text("FULL", "Pneumatic"),
        sub("ENIT", dict(vanilla("ENCH", sentry.WORN_ENIT))["ENIT"]), u32("EFID", STAGGER_EFFECT), sub("EFIT", struct.pack("<fII", 1.0, 0, 0))]))


def roar():
    """The helmet's script effect (a copy of the Medic Pump effect, as the Bulwark's) and its worn enchantment."""
    medic = dict(vanilla("MGEF", sentry.MEDIC_EFFECT))
    ench = dict(vanilla("ENCH", sentry.MEDIC_ENCH))
    effect = record("MGEF", ROAR_EFFECT, b"".join([
        text("EDID", "PAXBerserkerRoarEffect"), attached_script("PAX:BerserkerRoar"), text("FULL", "War Cry"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    worn = record("ENCH", ROAR_ENCH, b"".join([
        text("EDID", "PAXBerserkerRoarEnch"), sub("OBND", bytes(12)), text("FULL", "War Cry"),
        sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), u32("EFID", ROAR_EFFECT), sub("EFIT", ench["EFIT"])]))
    spell = record("SPEL", HIDE, b"".join([
        text("EDID", "PAXBerserkerHide"), sub("OBND", bytes(12)), text("FULL", "War Cry"),
        sub("SPIT", dict(vanilla("SPEL", 0x001FE6AE))["SPIT"]),
        u32("EFID", MELEE_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, HIDE_SECONDS))]))
    return effect, worn, spell


def legs():
    """The left leg's Bloodlust (its script's effect and worn enchantment) and the right leg's Spikes (a worn enchantment)."""
    lust, lust_worn = sentry.scripted(LUST_EFFECT, LUST_ENCH, "PAXBerserkerLust", "PAX:BerserkerLust", "Bloodlust")
    spikes = record("ENCH", SPIKES_ENCH, b"".join([
        text("EDID", "PAXBerserkerSpikesEnch"), sub("OBND", bytes(12)), text("FULL", "Spikes"), sub("ENIT", dict(vanilla("ENCH", sentry.WORN_ENIT))["ENIT"]),
        u32("EFID", REBAR_EFFECT), sub("EFIT", struct.pack("<fII", SPIKES, 0, 0))]))
    return lust, lust_worn, spikes


def melee_boost():
    """The hidden perk (melee and unarmed damage up) and the timed effect that applies it."""
    either = [struct.pack("<B3xfH2xIIIIi", 1, 1.0, HAS_KEYWORD, k, 0, 0, 0, -1) for k in MELEE_KEYWORDS]      # 1: OR with the next
    perk = record("PERK", MELEE_PERK, b"".join([
        text("EDID", "PAXBerserkerMeleePerk"), text("FULL", "War Cry"), text("DESC", "Melee attacks hit harder."),
        sub("DATA", bytes((0, 0, 1, 0, 1))), sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((ATTACK_DAMAGE, 3, 3))),
        sub("PRKC", bytes((1,)))] + [sub("CTDA", c) for c in either]
        + [sub("EPFT", b"\x01"), sub("EPFB", bytes(2)), sub("EPFD", struct.pack("<f", HIDE_MELEE)), sub("PRKF", b"")]))
    data, old = dict(vanilla("MGEF", FURY_EFFECT))["DATA"], struct.pack("<I", FURY_PERK)
    if data.count(old) != 1:
        raise SystemExit("FAIL: the Fury effect is not as expected")
    effect = record("MGEF", MELEE_EFFECT, b"".join([
        text("EDID", "PAXBerserkerMeleeEffect"), text("FULL", "War Cry"), sub("DATA", data.replace(old, struct.pack("<I", MELEE_PERK))),
        sub("SNDD", b""), text("DNAM", "Melee damage +10%")]))
    return perk, effect


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    clones = [record("OMOD", k, b"".join([text("EDID", "PAXBerserkerMod%X" % (k & 0xFFF)), text("FULL", label), text("DESC", words),
                                           sub("DATA", dict(vanilla("OMOD", source))["DATA"]), sub("MNAM", dict(vanilla("OMOD", like))["MNAM"])]))
              for k, (source, like, label, words) in CLONES.items()]
    effect, worn, spell = roar()
    perk, boost = melee_boost()
    lust, lust_worn, spikes = legs()
    stagger_perk, stagger, stagger_worn = own_pneumatic()
    return [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("PERK", [perk, stagger_perk]), ("MGEF", [effect, boost, stagger, lust]), ("ENCH", [worn, stagger_worn, lust_worn, spikes]), ("SPEL", [spell]), ("COBJ", [m[2] for m in made]), ("OMOD", [o for m in made for o in m[0]] + clones)]
