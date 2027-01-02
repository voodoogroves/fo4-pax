#!/usr/bin/env python3
"""Bulwark's records (the T-60 dressed in sentry bot armor; folders and ids say Sentry), for build_plugin.py: six craftable pieces, their
locked mods and recipes. Standard library. What each piece does: docs/sentry/sheet.md.

Each piece is a copy of a vanilla T-60 piece with our model (models/writesentry.py: PAX\\Armor\\Sentry*.nif), the matching name
("T-60" reads "Bulwark") and a default combination of vanilla mods, locked the Cherry Bomb way (build/cherrybomb.py `piece`):
  - the Misc slot holds a power armor mod where the piece has one (torso the T-60's own Medic Pump; right arm Optimized Bracers), else the null one (`SLOT`);
  - our own effects sit on the worn enchantment (`WORN`): helmet block taunt, left arm Guardian, left leg Potential Energy (`potential`, no script), right leg the stagger reduction build/berserker.py makes;
  - Lining F replaces the lining (`LINING_F`, our copies in `LINING_OWN`); the material is
    the plain null one;
  - every "ma_" keyword but T-60 and Material is stripped, so the workbench offers nothing to swap but paint (which materials.py then takes away).
Nothing is tethered to the torso (dropped by the owner, 2026-12-24).
Recipes sit on the PAX tab and use up the matching T-60 piece, the vanilla recipes of its Misc mod and Lining F, and `EXTRAS`; the perks are `PERK` and Armorer 4.
Ids `0x04000990` to `0x040009B2` `0x04000A6B` to `0x04000A71`, `0x04000AA1` and `0x04000AA2`, never reused. Retired: `0x040009B1` (the resistance spell), `0x04000A60` to
`0x04000A62` (the tether's marker keyword and two enchantments), `0x04000A6D` to `0x04000A6F` (the shield's perk, effect and enchantment).
`0x04000A6B` and `0x04000A6C`, Kinetic Dynamo and Medic Pump on a leg (`CLONES`), are on no new piece since 2026-12-31 but stay in the plugin: legs already crafted hold them.
"""
import struct
from pathlib import Path

import cherrybomb
import esp
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, naming, record, script_effect, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("sentry")
SECTION = {"PAXSentryTorso": "torso", "PAXSentryArmLeft": "left arm", "PAXSentryArmRight": "right arm",
           "PAXSentryLegLeft": "left leg", "PAXSentryLegRight": "right leg", "PAXSentryHelm": "helmet"}
T60, MATERIAL = 0x18DFC9, 0x18DFCB                       # ma_PA_T60, ma_PA_Material: the keywords a piece keeps (paint needs only these)
MOD_KEYWORDS = cherrybomb.MOD_KEYWORDS | {T60}            # cherrybomb's set keeps the T-51 keyword out of it, not the T-60's
MATERIAL_NULL = 0x77D3B                                   # PA_Material_Null
# Per piece: the vanilla piece, its model mod, our four ids (model mod, piece, recipe, naming rules), editor id, name, model, description.
PIECES = ((0x00140C42, 0x00055F8B, (0x04000990, 0x04000991, 0x04000992, 0x04000993), "PAXSentryTorso",
           "Sentry T60 torso", r"PAX\Armor\SentryTorso.nif",
           "A T-60 torso with a sentry bot's breastplate bolted over the chest."),
          (0x00140C3D, 0x00055F91, (0x04000994, 0x04000995, 0x04000996, 0x04000997), "PAXSentryArmLeft",
           "Sentry T60 left arm", r"PAX\Armor\SentryLeftArm.nif",
           "A T-60 left arm in sentry bot forearm armor, with a manhole cover for a shield."),
          (0x00140C45, 0x00055F93, (0x04000998, 0x04000999, 0x0400099A, 0x0400099B), "PAXSentryArmRight",
           "Sentry T60 right arm", r"PAX\Armor\SentryRightArm.nif",
           "A T-60 right arm in sentry bot forearm armor."),
          (0x00140C49, 0x00055F92, (0x0400099C, 0x0400099D, 0x0400099E, 0x0400099F), "PAXSentryLegLeft",
           "Sentry T60 left leg", r"PAX\Armor\SentryLeftLeg.nif",
           "A T-60 left leg with a sentry bot's leg armor over the shin."),
          (0x00140C3F, 0x00055F94, (0x040009A0, 0x040009A1, 0x040009A2, 0x040009A3), "PAXSentryLegRight",
           "Sentry T60 right leg", r"PAX\Armor\SentryRightLeg.nif",
           "A T-60 right leg with a sentry bot's leg armor over the shin."),
          (0x00140C4A, 0x0003DAFD, (0x040009AE, 0x040009A6, 0x040009A7, 0x040009A8), "PAXSentryHelm",
           "Sentry T60 helmet", r"PAX\Armor\SentryHelmet.nif", "A T-60 helmet with a sentry bot's helmet plates over the top and back."))
# Lining F in place of the lining (vanilla T-60 ids): arm, leg, torso, helmet.
LINING_F = {"PAXSentryArmLeft": 0x18209D, "PAXSentryArmRight": 0x18209D, "PAXSentryLegLeft": 0x18209E, "PAXSentryLegRight": 0x18209E,
            "PAXSentryTorso": 0x1820A1, "PAXSentryHelm": 0x18209C}
# Our own copies of Lining F, all plain. They used to carry Dense, Braced, Pneumatic and Padded; the ids stay because pieces already crafted hold them.
LINING_OWN = {"PAXSentryTorso": 0x040009AA, "PAXSentryArmLeft": 0x040009AB, "PAXSentryLegLeft": 0x040009AC,
              "PAXSentryLegRight": 0x040009AD, "PAXSentryHelm": 0x040009A9}
# Braced on a shield arm, as vanilla has it: Big Brother's only, since Bulwark's holds Guardian (owner, 2026-12-31). From 2026-12-24: both effect entries of the regular-armor mod, its enchantment (25) and its own
# ArmorBlockPercent (15), so ours matches theirs. In game the stat reads 15 (2026-12-24). The keyword between them only names the item; left out.
BRACED = 0x1833A0                                                 # mod_armor_Universal_Lining_LimbArm_BetterBlocking
BRACED_COST = 0x194093                                            # its light metal armor version, the one with a recipe
STAGGER_COST, KINETIC_COST = 0x245AE7, 0x1D0257             # Pneumatic's light metal version, the one with a recipe; PA_T60_Leg_Misc_APRegen, Kinetic Servos: what Potential Energy costs
STAGGER_ENCH = 0x04000A65                                         # the stagger reduction that adds to the training's: build/berserker.py makes it (own_pneumatic)
HEADLAMP_VANILLA = 0x19B652                                       # PA_T60_Helmet_Headlamp_Bright: the bright lamp (owner, 2026-12-19); plain is 0x1507B4
HEADLAMP = 0x040009B2        # our copy of that mod with the T-60 bright lamp's own model (vanilla points the T-60 mod at the T-45 lamp, which lit 90 degrees off in third person)
HEADLAMP_MODEL = "Actors\\PowerArmor\\CharacterAssets\\Mods\\PA_T60_HeadLampBright.nif"
MISC_NULL = 0x77D3A                                       # PA_Misc_Null
# The T-60 torso's mods on a leg, kept only for legs already crafted: our id: (vanilla mod to copy, vanilla mod whose target keywords it takes, editor id). Cherry Bomb's pattern.
KINETIC_LEG, MEDIC_LEG = 0x04000A6B, 0x04000A6C
CLONES = {KINETIC_LEG: (0x70517, 0x1D026F, "PAXSentryLegKinetic"),       # PA_T60_Torso_Misc_Kinetic, PA_T60_Leg_Misc_Carry
          MEDIC_LEG: (0x18103F, 0x1D026F, "PAXSentryLegMedicPump")}      # PA_T60_Torso_Misc_MedicPump
CLONE_WORDS = {KINETIC_LEG: {"FULL": "Kinetic Dynamo", "DESC": "Taking damage recharges Action Points."},
               MEDIC_LEG: {"FULL": "Medic Pump", "DESC": "Detects hits during combat and automatically uses a Stimpak when Health is low."}}
MEDIC_TORSO = 0x18103F                                    # PA_T60_Torso_Misc_MedicPump
SLOT = {"PAXSentryTorso": MEDIC_TORSO, "PAXSentryArmLeft": MISC_NULL, "PAXSentryHelm": MISC_NULL,
        "PAXSentryLegLeft": MISC_NULL, "PAXSentryLegRight": MISC_NULL,
        "PAXSentryArmRight": 0x1CFE4A}                    # PA_T60_Arm_Misc_Optimized: Optimized Bracers (cheaper power attacks)
# Recipe (owner, 2026-12-19 and 2026-12-24): the T-60 piece, the vanilla recipes of its Misc mod, Lining F and (legs, `PRICED`) Kinetic Servos or Pneumatic, extra steel on the shield arm, and one
# Blood Pack on the helmet for the taunt.
STEEL, BLOOD_PACK = 0x0001FABD, 0x00052409        # c_Steel, Bloodpack
PRICED = {"PAXSentryLegLeft": KINETIC_COST, "PAXSentryLegRight": STAGGER_COST}
EXTRAS = {"PAXSentryArmLeft": ((STEEL, 10),), "PAXSentryHelm": ((BLOOD_PACK, 1),)}
# Extra plating is HP only (owner 2026-12-18): +50% of base + Lining F health, nothing on DR or ER. Torso 440+300, limbs 110+75.
EXTRA_HP = {"PAXSentryTorso": 370, "PAXSentryArmLeft": 93, "PAXSentryArmRight": 93, "PAXSentryLegLeft": 93, "PAXSentryLegRight": 93, "PAXSentryHelm": 93}
# The helmet's block taunt (papyrus/PAX/SentryTaunt.psc): every block pulls the hostiles already fighting within 14 m (980 units) onto the wearer.
# The left arm's Guardian (papyrus/PAX/SentryGuardian.psc): every block in combat heals everyone not hostile within 14 m by 10% of their full health.
# Both scripts run from our copies of the Medic Pump effect in the piece's worn enchantment.
TAUNT_EFFECT, TAUNT_ENCH = 0x040009AF, 0x040009B0
GUARDIAN_EFFECT, GUARDIAN_ENCH = 0x04000A70, 0x04000A71
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716              # PA_MedicPumpEffect, EnchPA_MedicPump: a constant effect that can carry a script
WORN_ENIT = 0x00245BDE                                         # the vanilla worn enchantment whose settings ours copy
# The left leg's Potential Energy (owner, 2027-01-01): 1 AP a second while you stand still. Our copy of the effect with which the vanilla power armor Stealth Boy takes AP,
# turned round to give it, under that spell's own "not moving" condition. It adds AP directly, so it does not wait for ordinary recovery. Planned for Aegis's and Mercury's legs too.
POTENTIAL_EFFECT, POTENTIAL_ENCH, AP_A_SECOND = 0x04000AA1, 0x04000AA2, 1.0
AP_DRAIN, DETRIMENTAL, ACTION_POINTS, IS_MOVING = 0x0003E060, 0x4, 0x2D5, 25      # DisDamageActionPoints
WORN = {"PAXSentryHelm": TAUNT_ENCH, "PAXSentryArmLeft": GUARDIAN_ENCH, "PAXSentryLegLeft": POTENTIAL_ENCH, "PAXSentryLegRight": STAGGER_ENCH}
# The perks (owner, 2027-01-01): what each piece is about, in place of Science and the helmet's Intimidation. Armorer 4 is Lining F's own and keeps every piece at level 39.
MEDIC_2, MEDIC_3, BLACKSMITH_3, TOUGHNESS_3, ARMORER_4 = 0x6FA1C, 0x6FA1D, 0x264D8, 0x4A0AF, 0x1797EA
PERK = {"PAXSentryTorso": MEDIC_3, "PAXSentryArmLeft": MEDIC_2, "PAXSentryArmRight": BLACKSMITH_3,
        "PAXSentryLegLeft": TOUGHNESS_3, "PAXSentryLegRight": TOUGHNESS_3, "PAXSentryHelm": TOUGHNESS_3}


def worn_enchantment(formid, edid, name, effect):
    return record("ENCH", formid, b"".join([
        text("EDID", edid), sub("OBND", bytes(12)), text("FULL", name), sub("ENIT", dict(vanilla("ENCH", WORN_ENIT))["ENIT"]),
        u32("EFID", effect), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))


def scripted(effect_id, ench_id, edid, script, name):
    """A script that runs while a piece is worn: its effect and the piece's worn enchantment."""
    return script_effect(effect_id, edid + "Effect", script, name), worn_enchantment(ench_id, edid + "Ench", name, effect_id)


def with_braced(data):
    """A lining's mod data with Braced's two effect entries added at the end."""
    entries = dict(vanilla("OMOD", BRACED))["DATA"][-72:]
    ench, value = entries[:24], entries[48:]
    if struct.unpack_from("<I", ench, 12)[0] != 0x183310 or struct.unpack_from("<If", value, 12) != (0x18330E, 15.0):
        raise SystemExit("FAIL: the vanilla Braced mod is not as expected")
    data = bytearray(data + ench + value)
    struct.pack_into("<I", data, 4, struct.unpack_from("<I", data, 4)[0] + 2)      # how many entries it holds
    return bytes(data)


def potential():
    """Potential Energy: its effect and the left leg's worn enchantment."""
    data = bytearray(dict(vanilla("MGEF", AP_DRAIN))["DATA"])
    flags = struct.unpack_from("<I", data, 0)[0]
    if not flags & DETRIMENTAL or struct.unpack_from("<I", data, 64)[0] != 0 or struct.unpack_from("<I", data, 68)[0] != ACTION_POINTS:
        raise SystemExit("FAIL: the vanilla AP drain is not as expected")
    struct.pack_into("<I", data, 0, flags & ~DETRIMENTAL)
    name = "Potential Energy"
    effect = record("MGEF", POTENTIAL_EFFECT, b"".join([text("EDID", "PAXPotentialEnergyEffect"), text("FULL", name), sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    still = struct.pack("<B3xfH2xIIIIi", 0, 0.0, IS_MOVING, 0, 0, 0, 0, -1)
    return effect, record("ENCH", POTENTIAL_ENCH, b"".join([
        text("EDID", "PAXPotentialEnergyEnch"), sub("OBND", bytes(12)), text("FULL", name), sub("ENIT", dict(vanilla("ENCH", WORN_ENIT))["ENIT"]),
        u32("EFID", POTENTIAL_EFFECT), sub("EFIT", struct.pack("<fII", AP_A_SECOND, 0, 0)), sub("CTDA", still)]))


def moved_mod(misc):
    """One of `CLONES`: a torso mod's copy that fits a leg."""
    source, like, edid = CLONES[misc]
    target = dict(vanilla("OMOD", like))["MNAM"]
    return record("OMOD", misc, b"".join(
        text("EDID", edid) if t == "EDID" else text(t, CLONE_WORDS[misc][t]) if t in CLONE_WORDS[misc]
        else sub("MNAM", target) if t == "MNAM" else sub(t, d) for t, d in vanilla("OMOD", source) if t != "LNAM"))      # LNAM: the torso mod's loose item


def keyword(edid):
    return next(f for _, f, r in esp.records(str(GAME), {"KYWD"}) if dict(r).get("EDID", b"").rstrip(b"\0").decode() == edid)


NO_SCIENCE = {"PAXKaijuArmLeft", "PAXKaijuArmRight", "PAXSapperTorso"}     # the station lists two perks at most (owner, 2026-12-19): these drop their lining's Science


ADD_PERK = {"PAXSapperTorso": MEDIC_2}                     # a perk asked for besides the mods' own: Sapper's torso, instead of the Medic Pump's Science! 4 (owner, 2026-12-31)


def perk_checks(perks, edid):
    """One check per perk family, at the highest rank any of the piece's mods asks for (a perk's ranks are separate forms, ids rising with rank)."""
    names = {k: dict(f).get("EDID", b"").rstrip(b"\0").decode() for _, k, f in esp.records(str(GAME), {"PERK"}) if k in perks}
    best = {}
    for k, name in names.items():
        family = name.rstrip("0123456789")
        if family not in best or k > best[family]:
            best[family] = k
    if edid in NO_SCIENCE:
        best.pop("Science", None)
    checks = {k: perks[k] for k in best.values()}
    template = next(iter(checks.values()))
    if edid in ADD_PERK:
        checks[ADD_PERK[edid]] = template[:12] + struct.pack("<I", ADD_PERK[edid]) + template[16:]
    return [checks[k] for k in sorted(checks)]


def piece(vanilla_piece, model_mod, ids, edid, name, model, desc):
    words = TEXT[SECTION[edid]]
    name, desc = words["name"], words["description"]
    OMOD_ID, ARMO_ID, COBJ_ID, INNR_ID = ids
    mods = []
    if OMOD_ID is None:
        OMOD_ID = model_mod
    else:
        mods.append(record("OMOD", OMOD_ID, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                                      text("MODL", model), sub("DATA", dict(vanilla("OMOD", model_mod))["DATA"])])))
    if edid == "PAXSentryHelm":
        fields = []
        for t, d in vanilla("OMOD", HEADLAMP_VANILLA):
            if t == "MODT":
                continue                                  # the T-45 model's texture list
            fields.append(text("EDID", "PAXSentryHeadlampBright") if t == "EDID" else text("MODL", HEADLAMP_MODEL) if t == "MODL" else sub(t, d))
        mods.append(record("OMOD", HEADLAMP, b"".join(fields)))
    lining = LINING_F[edid]
    if edid in LINING_OWN:                            # same fields, same order: our id and words
        lining = LINING_OWN[edid]
        mods.append(record("OMOD", lining, b"".join(
            text("EDID", "PAXSentryLining%X" % (lining & 0xFFF)) if t == "EDID" else text("FULL", words["lining name"]) if t == "FULL"
            else text("DESC", words["lining description"]) if t == "DESC"
            else sub(t, d) for t, d in vanilla("OMOD", LINING_F[edid]))))
    misc = SLOT[edid]
    included = [OMOD_ID, lining, misc, MATERIAL_NULL] + ([HEADLAMP] if edid == "PAXSentryHelm" else [])   # the lamp is its own mod: without it the light works and nothing shows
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
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]      # the count has to match the shortened list
        elif tag == "DATA":                               # value, weight, health: the plating adds health
            value, weight, health = struct.unpack("<ifI", data[:12])
            body.append(sub(tag, struct.pack("<ifI", value, weight, health + EXTRA_HP[edid]) + data[12:]))
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    if edid in WORN:
        body.append(u32("EITM", WORN[edid]))
    armo = record("ARMO", ARMO_ID, b"".join(body))
    total, perks = mod_costs({misc, LINING_F[edid]} | ({PRICED[edid]} if edid in PRICED else set()))
    for item, n in EXTRAS.get(edid, ()):
        total[item] = total.get(item, 0) + n
    if ARMORER_4 not in perks:
        raise SystemExit("FAIL: %s's lining no longer asks for Armorer 4" % edid)
    check = perks[ARMORER_4]
    parts = [(vanilla_piece, 1)] + sorted(total.items())
    cobj = record("COBJ", COBJ_ID, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in parts)),
        text("DESC", TEXT["general"]["recipe"]),
        u32("CNAM", ARMO_ID), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", d) for d in (check[:12] + struct.pack("<I", PERK[edid]) + check[16:], check)]))
    return mods, armo, cobj, naming(INNR_ID, edid + "Naming", {"T-60": TEXT["general"]["word"], "T-60f": TEXT["general"]["word"]}, mod_words=False)   # Lining F reads "T-60f"


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    taunt, taunt_ench = scripted(TAUNT_EFFECT, TAUNT_ENCH, "PAXSentryTaunt", "PAX:SentryTaunt", "Bulwark")
    guardian, guardian_ench = scripted(GUARDIAN_EFFECT, GUARDIAN_ENCH, "PAXSentryGuardian", "PAX:SentryGuardian", "Guardian")
    energy, energy_ench = potential()
    return [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("MGEF", [taunt, guardian, energy]),
            ("ENCH", [taunt_ench, guardian_ench, energy_ench]), ("COBJ", [m[2] for m in made]), ("OMOD", [o for m in made for o in m[0]] + [moved_mod(m) for m in CLONES])]
