#!/usr/bin/env python3
"""Bulwark's records (the T-60 dressed in sentry bot armor; folders and ids say Sentry), for build_plugin.py: six craftable pieces, their
locked mods and recipes. Standard library. What each piece does: docs/sentry/sheet.md.

Each piece is a copy of a vanilla T-60 piece with our model (models/writesentry.py: PAX\\Armor\\Sentry*.nif), the matching name
("T-60" reads "Bulwark") and a default combination of vanilla mods, locked the Cherry Bomb way (build/cherrybomb.py `piece`):
  - the Misc slot holds a power armor mod where the piece has one (right arm Optimized Bracers; left leg Kinetic Dynamo and right leg Medic Pump,
    our copies of the T-60 torso mods made to fit a leg, `CLONES`), else the null one (`SLOT`);
  - our own effects sit on the worn enchantment (`WORN`): helmet block taunt, torso Guardian, left arm shield;
  - Lining F replaces the lining (`LINING_F`, our plain copies in `LINING_OWN`); the material is the plain null one;
  - every "ma_" keyword but T-60 and Material is stripped, so the workbench offers nothing to swap but paint.
Nothing is tethered to the torso (dropped by the owner, 2026-12-24).
Recipes sit on the PAX tab and use up the matching T-60 piece, the vanilla recipes of its Misc mod and Lining F, and `EXTRAS`.
Ids `0x02000990` to `0x020009B2` and `0x02000A6B` to `0x02000A71`, never reused. Retired: `0x020009B1` (the resistance spell), `0x02000A60` to
`0x02000A62` (the tether's marker keyword and two enchantments).
"""
import struct
from pathlib import Path

import cherrybomb
import esp
import settext
from build_plugin import (ADD_PERK_EFFECT, CHEMLAB, GAME, INCOMING, IS_BLOCKING, PAX_CATEGORY, VANILLA_PERK, condition, naming, record, script_effect,
                          sub, text, u32)
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("sentry")
SECTION = {"PAXSentryTorso": "torso", "PAXSentryArmLeft": "left arm", "PAXSentryArmRight": "right arm",
           "PAXSentryLegLeft": "left leg", "PAXSentryLegRight": "right leg", "PAXSentryHelm": "helmet"}
T60, MATERIAL = 0x18DFC9, 0x18DFCB                       # ma_PA_T60, ma_PA_Material: the keywords a piece keeps (paint needs only these)
MOD_KEYWORDS = cherrybomb.MOD_KEYWORDS | {T60}            # cherrybomb's set keeps the T-51 keyword out of it, not the T-60's
MATERIAL_NULL = 0x77D3B                                   # PA_Material_Null
# Per piece: the vanilla piece, its model mod, our four ids (model mod, piece, recipe, naming rules), editor id, name, model, description.
PIECES = ((0x00140C42, 0x00055F8B, (0x02000990, 0x02000991, 0x02000992, 0x02000993), "PAXSentryTorso",
           "Sentry T60 torso", r"PAX\Armor\SentryTorso.nif",
           "A T-60 torso with a sentry bot's breastplate bolted over the chest."),
          (0x00140C3D, 0x00055F91, (0x02000994, 0x02000995, 0x02000996, 0x02000997), "PAXSentryArmLeft",
           "Sentry T60 left arm", r"PAX\Armor\SentryLeftArm.nif",
           "A T-60 left arm in sentry bot forearm armor, with a manhole cover for a shield."),
          (0x00140C45, 0x00055F93, (0x02000998, 0x02000999, 0x0200099A, 0x0200099B), "PAXSentryArmRight",
           "Sentry T60 right arm", r"PAX\Armor\SentryRightArm.nif",
           "A T-60 right arm in sentry bot forearm armor."),
          (0x00140C49, 0x00055F92, (0x0200099C, 0x0200099D, 0x0200099E, 0x0200099F), "PAXSentryLegLeft",
           "Sentry T60 left leg", r"PAX\Armor\SentryLeftLeg.nif",
           "A T-60 left leg with a sentry bot's leg armor over the shin."),
          (0x00140C3F, 0x00055F94, (0x020009A0, 0x020009A1, 0x020009A2, 0x020009A3), "PAXSentryLegRight",
           "Sentry T60 right leg", r"PAX\Armor\SentryRightLeg.nif",
           "A T-60 right leg with a sentry bot's leg armor over the shin."),
          (0x00140C4A, 0x0003DAFD, (0x020009AE, 0x020009A6, 0x020009A7, 0x020009A8), "PAXSentryHelm",
           "Sentry T60 helmet", r"PAX\Armor\SentryHelmet.nif", "A T-60 helmet with a sentry bot's helmet plates over the top and back."))
# Lining F in place of the lining (vanilla T-60 ids): arm, leg, torso, helmet.
LINING_F = {"PAXSentryArmLeft": 0x18209D, "PAXSentryArmRight": 0x18209D, "PAXSentryLegLeft": 0x18209E, "PAXSentryLegRight": 0x18209E,
            "PAXSentryTorso": 0x1820A1, "PAXSentryHelm": 0x18209C}
# Our own copies of Lining F, plain. They used to carry Dense, Braced, Pneumatic and Padded; the ids stay because pieces already crafted hold them.
LINING_OWN = {"PAXSentryTorso": 0x020009AA, "PAXSentryArmLeft": 0x020009AB, "PAXSentryLegLeft": 0x020009AC,
              "PAXSentryLegRight": 0x020009AD, "PAXSentryHelm": 0x020009A9}
WORN_HAS_KEYWORD = 682                                            # the Berserker's tether still uses this
HEADLAMP_VANILLA = 0x19B652                                       # PA_T60_Helmet_Headlamp_Bright: the bright lamp (owner, 2026-12-19); plain is 0x1507B4
HEADLAMP = 0x020009B2        # our copy of that mod with the T-60 bright lamp's own model (vanilla points the T-60 mod at the T-45 lamp, which lit 90 degrees off in third person)
HEADLAMP_MODEL = "Actors\\PowerArmor\\CharacterAssets\\Mods\\PA_T60_HeadLampBright.nif"
MISC_NULL = 0x77D3A                                       # PA_Misc_Null
# The T-60 torso's mods on a leg: our id: (vanilla mod to copy, vanilla mod whose target keywords it takes, editor id). Cherry Bomb's pattern.
KINETIC_LEG, MEDIC_LEG = 0x02000A6B, 0x02000A6C
CLONES = {KINETIC_LEG: (0x70517, 0x1D026F, "PAXSentryLegKinetic"),       # PA_T60_Torso_Misc_Kinetic, PA_T60_Leg_Misc_Carry
          MEDIC_LEG: (0x18103F, 0x1D026F, "PAXSentryLegMedicPump")}      # PA_T60_Torso_Misc_MedicPump
CLONE_WORDS = {KINETIC_LEG: {"FULL": "Kinetic Dynamo", "DESC": "Taking damage recharges Action Points."},
               MEDIC_LEG: {"FULL": "Medic Pump", "DESC": "Detects hits during combat and automatically uses a Stimpak when Health is low."}}
SLOT = {"PAXSentryTorso": MISC_NULL, "PAXSentryArmLeft": MISC_NULL, "PAXSentryHelm": MISC_NULL,
        "PAXSentryLegLeft": KINETIC_LEG, "PAXSentryLegRight": MEDIC_LEG,
        "PAXSentryArmRight": 0x1CFE4A}                    # PA_T60_Arm_Misc_Optimized: Optimized Bracers (cheaper power attacks)
# Recipe (owner, 2026-12-19 and 2026-12-24): the T-60 piece, the vanilla recipes of its Misc mod and Lining F, extra steel on the shield arm, and one
# Blood Pack on the helmet for the taunt.
STEEL, BLOOD_PACK = 0x0001FABD, 0x00052409        # c_Steel, Bloodpack
EXTRAS = {"PAXSentryArmLeft": ((STEEL, 10),), "PAXSentryHelm": ((BLOOD_PACK, 1),)}
# Extra plating is HP only (owner 2026-12-18): +50% of base + Lining F health, nothing on DR or ER. Torso 440+300, limbs 110+75.
EXTRA_HP = {"PAXSentryTorso": 370, "PAXSentryArmLeft": 93, "PAXSentryArmRight": 93, "PAXSentryLegLeft": 93, "PAXSentryLegRight": 93, "PAXSentryHelm": 93}
# The helmet's block taunt (papyrus/PAX/SentryTaunt.psc): every block pulls the hostiles already fighting within 14 m (980 units) onto the wearer.
# The torso's Guardian (papyrus/PAX/SentryGuardian.psc): every block in combat heals everyone not hostile within 14 m by 5% of their full health.
# Both scripts run from our copies of the Medic Pump effect in the piece's worn enchantment.
TAUNT_EFFECT, TAUNT_ENCH = 0x020009AF, 0x020009B0
GUARDIAN_EFFECT, GUARDIAN_ENCH = 0x02000A70, 0x02000A71
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716              # PA_MedicPumpEffect, EnchPA_MedicPump: a constant effect that can carry a script
WORN_ENIT = 0x00245BDE                                         # the vanilla worn enchantment whose settings ours copy
# The shield (owner, 2026-12-24): all damage x0.85 while blocking. The Super T-45's shield arm is to use the same perk. The perk's layout is the Super
# T-45 shield's (build_plugin.py `super_arm_effects`), without its explosion entry.
SHIELD_PERK, SHIELD_EFFECT, SHIELD_ENCH, SHIELD_FACTOR = 0x02000A6D, 0x02000A6E, 0x02000A6F, 0.85
WORN = {"PAXSentryHelm": TAUNT_ENCH, "PAXSentryTorso": GUARDIAN_ENCH, "PAXSentryArmLeft": SHIELD_ENCH}


def worn_enchantment(formid, edid, name, effect):
    return record("ENCH", formid, b"".join([
        text("EDID", edid), sub("OBND", bytes(12)), text("FULL", name), sub("ENIT", dict(vanilla("ENCH", WORN_ENIT))["ENIT"]),
        u32("EFID", effect), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))


def scripted(effect_id, ench_id, edid, script, name):
    """A script that runs while a piece is worn: its effect and the piece's worn enchantment."""
    return script_effect(effect_id, edid + "Effect", script, name), worn_enchantment(ench_id, edid + "Ench", name, effect_id)


def shield():
    """The shield's perk, the effect that adds it and the left arm's worn enchantment."""
    entry, tabs = INCOMING
    perk = record("PERK", SHIELD_PERK, b"".join([
        text("EDID", "PAXShieldPerk"), text("FULL", "Shield"), text("DESC", "While blocking, hits hurt less."), sub("DATA", bytes((0, 0, 1, 0, 1))),
        sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((entry, 3, tabs))), sub("PRKC", bytes((0,))), condition(IS_BLOCKING, 0),
        sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", 0)), sub("EPFD", struct.pack("<f", SHIELD_FACTOR)), sub("PRKF", b"")]))
    data = dict(vanilla("MGEF", ADD_PERK_EFFECT))["DATA"]
    if data.count(VANILLA_PERK) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    effect = record("MGEF", SHIELD_EFFECT, b"".join([
        text("EDID", "PAXShieldAddPerk"), text("FULL", "Shield"), sub("DATA", data.replace(VANILLA_PERK, struct.pack("<I", SHIELD_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))]))
    return perk, effect, worn_enchantment(SHIELD_ENCH, "PAXSentryShieldEnch", "Shield", SHIELD_EFFECT)


def keyword(edid):
    return next(f for _, f, r in esp.records(str(GAME), {"KYWD"}) if dict(r).get("EDID", b"").rstrip(b"\0").decode() == edid)


INTIMIDATION_1 = 0x001D02B5


NO_SCIENCE = {"PAXSentryArmLeft", "PAXSentryArmRight", "PAXSentryHelm", "PAXBerserkerArmRight", "PAXBerserkerArmLeft", "PAXBerserkerHelm"}     # the station lists two perks at most (owner, 2026-12-19): the arms drop Lining F's Science 1


ADD_PERK = {"PAXBerserkerHelm": INTIMIDATION_1, "PAXSentryHelm": INTIMIDATION_1}      # a perk asked for besides the mods' own: the two taunting helmets want Intimidation 1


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
            else text("DESC", words["lining description"]) if t == "DESC" else sub(t, d) for t, d in vanilla("OMOD", LINING_F[edid]))))
    misc = SLOT[edid]
    cost = misc
    if misc in CLONES:
        cost, like, clone_edid = CLONES[misc]             # the recipe asks what the vanilla torso mod costs
        target = dict(vanilla("OMOD", like))["MNAM"]
        mods.append(record("OMOD", misc, b"".join(
            text("EDID", clone_edid) if t == "EDID" else text(t, CLONE_WORDS[misc][t]) if t in CLONE_WORDS[misc]
            else sub("MNAM", target) if t == "MNAM" else sub(t, d) for t, d in vanilla("OMOD", cost) if t != "LNAM")))      # LNAM: the torso mod's loose item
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
        elif tag == "KWDA":                               # no mod-association keywords but T-60 and Material: nothing to swap but paint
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
    total, perks = mod_costs({cost, LINING_F[edid]})
    for item, n in EXTRAS.get(edid, ()):
        total[item] = total.get(item, 0) + n
    parts = [(vanilla_piece, 1)] + sorted(total.items())
    cobj = record("COBJ", COBJ_ID, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in parts)),
        text("DESC", TEXT["general"]["recipe"]),
        u32("CNAM", ARMO_ID), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", d) for d in perk_checks(perks, edid)]))
    return mods, armo, cobj, naming(INNR_ID, edid + "Naming", {"T-60": TEXT["general"]["word"], "T-60f": TEXT["general"]["word"]}, mod_words=False)   # Lining F reads "T-60f"


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    taunt, taunt_ench = scripted(TAUNT_EFFECT, TAUNT_ENCH, "PAXSentryTaunt", "PAX:SentryTaunt", "Bulwark")
    guardian, guardian_ench = scripted(GUARDIAN_EFFECT, GUARDIAN_ENCH, "PAXSentryGuardian", "PAX:SentryGuardian", "Guardian")
    perk, add_perk, shield_ench = shield()
    return [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("PERK", [perk]), ("MGEF", [taunt, guardian, add_perk]),
            ("ENCH", [taunt_ench, guardian_ench, shield_ench]), ("COBJ", [m[2] for m in made]), ("OMOD", [o for m in made for o in m[0]])]
