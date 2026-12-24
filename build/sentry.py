#!/usr/bin/env python3
"""The Sentry T-60 set's records, for build_plugin.py: five craftable pieces (torso, both arms, both legs; the helmet stays the
vanilla T-60's), their locked mods and recipes. Standard library.

Each piece is a copy of a vanilla T-60 piece with our model (models/writesentry.py: PAX\\Armor\\Sentry*.nif), the matching name
("T-60" reads "Sentry") and a default combination of vanilla mods, locked the Cherry Bomb way (build/cherrybomb.py `piece`):
  - the Misc slot holds a real power-armor mod where it has one (torso Medic Pump, right arm Optimized Bracers, helmet VATS Matrix
    Overlay), else the null one (`SLOT`);
  - Lining F replaces the lining (`LINING_F`): the strongest, owner 2026-12-18: start here, raise a little later a piece; the material is the plain null one;
  - every "ma_" keyword but T-60 and Material is stripped, so the workbench offers nothing to swap but paint.
Recipes sit on the PAX tab and use up the matching T-60 piece, the vanilla recipes of its Misc mod and Lining F, the light metal armor mod its lining borrows,
and (left arm) steel and a Blood Pack (`EXTRAS`).
Ids `0x02000990` to `0x020009B2` and the tether's `0x02000A60` to `0x02000A62` and `0x02000A6B`, never reused (`0x020009B1`, the dropped resistance spell, is retired).
"""
import struct
from pathlib import Path

import cherrybomb
import esp
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, attached_script, condition, naming, record, sub, text, u32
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
# Our own lining per piece where it carries a regular-armor mod's effect (those mods attach to the wrong slot): our lining id,
# the mod it borrows from, how many of its last property entries to copy (enchantment, keyword, and for Braced a property), the name.
# The defense concept (owner 2026-12-18): Dense torso, Braced left arm, Pneumatic left leg, Padded helmet; Asbestos on the right leg (owner, 2026-12-24:
# a second Pneumatic adds nothing, it is a one-rank perk).
LINING_PLUS = {"PAXSentryTorso": (0x020009AA, 0x245B14, 2, "Lining F, Dense"),
               "PAXSentryArmLeft": (0x020009AB, 0x1833A0, 3, "Lining F, Braced"),
               "PAXSentryLegLeft": (0x020009AC, 0x245AEB, 2, "Lining F, Pneumatic"),
               "PAXSentryLegRight": (0x020009AD, 0x245ACF, 2, "Lining F, Asbestos"),
               "PAXSentryHelm": (0x020009A9, 0x245AB0, 2, "Lining F, Padded")}
# The tether (docs/production-spec.md): off the torso, a borrowed effect cannot stay in the lining, because a mod's entries take no condition.
# The lining keeps only the borrowed mod's name keyword, and the effect sits on the piece's worn enchantment, on only while the torso is worn.
# Per piece: our enchantment's id (None: it joins the taunt's), the vanilla effect, its strength. Dense stays in the torso's lining: the root.
# Braced gave 25 from its enchantment and 15 from a direct actor value entry on the same value (ArmorBlockPercent): 40 together.
TETHERED = {"PAXSentryArmLeft": (None, 0x0018330F, 40.0),             # Braced: ArmorBlockModEffect
            "PAXSentryLegLeft": (0x02000A61, 0x00245AFF, 1.0),        # Pneumatic: ArmorLessStaggerEffect
            "PAXSentryLegRight": (0x02000A6B, 0x000559A4, 15.0),      # Asbestos: vanilla writes +15 energy resistance on the mod; AbFortifyResistEnergy here
            "PAXSentryHelm": (0x02000A62, 0x00245AC9, 1.0)}           # Padded: ArmorExplosion1Effect
TETHER_NAMES = {0x02000A61: ("PAXSentryLegEnch", "Pneumatic"), 0x02000A6B: ("PAXSentryLegRightEnch", "Asbestos"), 0x02000A62: ("PAXSentryHelmEnch", "Padded")}
WORN_HAS_KEYWORD = 682
HEADLAMP_VANILLA = 0x19B652                                       # PA_T60_Helmet_Headlamp_Bright: the bright lamp (owner, 2026-12-19); plain is 0x1507B4
HEADLAMP = 0x020009B2        # our copy of that mod with the T-60 bright lamp's own model (vanilla points the T-60 mod at the T-45 lamp, which lit 90 degrees off in third person)
HEADLAMP_MODEL = "Actors\\PowerArmor\\CharacterAssets\\Mods\\PA_T60_HeadLampBright.nif"
MISC_NULL = 0x77D3A                                       # PA_Misc_Null
SLOT = {"PAXSentryTorso": 0x18103F,                       # PA_T60_Torso_Misc_MedicPump
        "PAXSentryArmLeft": MISC_NULL, "PAXSentryLegLeft": MISC_NULL, "PAXSentryLegRight": MISC_NULL,
        "PAXSentryArmRight": 0x1CFE4A,                    # PA_T60_Arm_Misc_Optimized: Optimized Bracers (cheaper power attacks)
        "PAXSentryHelm": 0x20374C}                        # PA_T60_Helmet_Misc_VATSChance, VATS Matrix Overlay
# Recipe (owner, 2026-12-19): the T-60 piece, the vanilla recipes of its Misc mod and Lining F, the vanilla light-metal-armor recipe of the mod
# the lining borrows (`METAL_LINING`: Dense, Braced, Pneumatic, Padded), extra steel on the shield arm, and one Blood Pack on that arm for the pull.
METAL_LINING = {"PAXSentryTorso": 0x245B10, "PAXSentryArmLeft": 0x194093, "PAXSentryLegLeft": 0x245AE7, "PAXSentryLegRight": 0x245AD1,
                "PAXSentryHelm": 0x245AAC}       # Metal_Lining_Torso_Explosion2, _LimbArm_BetterBlocking, _Torso_LessStagger, _Torso_Explosion1
STEEL, BLOOD_PACK = 0x0001FABD, 0x00052409        # c_Steel, Bloodpack
EXTRAS = {"PAXSentryArmLeft": ((STEEL, 10), (BLOOD_PACK, 1))}
# Extra plating is HP only (owner 2026-12-18): +50% of base + Lining F health, nothing on DR or ER. Torso 440+300, limbs 110+75.
EXTRA_HP = {"PAXSentryTorso": 370, "PAXSentryArmLeft": 93, "PAXSentryArmRight": 93, "PAXSentryLegLeft": 93, "PAXSentryLegRight": 93, "PAXSentryHelm": 93}
MADE = set()
# The left arm's block taunt (owner, 2026-12-19): blocking in the suit pulls every hostile already fighting within 14 m (980 units) onto the
# wearer. Script papyrus/PAX/SentryTaunt.psc runs from our copy of the Medic Pump effect in a worn enchantment on the left arm. It gives no
# resistance (owner, 2026-12-23): the spell that did, 0x020009B1, is gone and its id retired.
TAUNT_EFFECT, TAUNT_ENCH = 0x020009AF, 0x020009B0
TORSO_MARKER = 0x02000A60        # PAXSentryTorsoWorn, on the torso only: the tether. The taunt script looks for it at each block
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716              # PA_MedicPumpEffect, EnchPA_MedicPump: a constant effect that can carry a script


def taunt():
    """The arm's records: the script effect and its worn enchantment."""
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    ench = dict(vanilla("ENCH", MEDIC_ENCH))
    effect = record("MGEF", TAUNT_EFFECT, b"".join([
        text("EDID", "PAXSentryTauntEffect"), attached_script("PAX:SentryTaunt"), text("FULL", "Bulwark"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    worn = record("ENCH", TAUNT_ENCH, b"".join([
        text("EDID", "PAXSentryTauntEnch"), sub("OBND", bytes(12)), text("FULL", "Bulwark"),
        sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), u32("EFID", TAUNT_EFFECT), sub("EFIT", ench["EFIT"]),
        tethered("PAXSentryArmLeft")]))
    return effect, worn


def tethered(edid):
    """A piece's borrowed effect, on only while the Bulwark torso is worn: the fields of one effect in a worn enchantment."""
    _, effect, strength = TETHERED[edid]
    return u32("EFID", effect) + sub("EFIT", struct.pack("<fII", strength, 0, 0)) + condition(WORN_HAS_KEYWORD, TORSO_MARKER)


def tether_enchantments():
    """The worn enchantments of the legs and the helmet."""
    pieces = {ids[0]: edid for edid, ids in TETHERED.items() if ids[0]}
    return [record("ENCH", i, b"".join([
        text("EDID", TETHER_NAMES[i][0]), sub("OBND", bytes(12)), text("FULL", TETHER_NAMES[i][1]),
        sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), tethered(edid)])) for i, edid in sorted(pieces.items())]


def torso_marker():
    """The keyword that says the Bulwark torso is worn: laid out as vanilla's plain keywords."""
    return record("KYWD", TORSO_MARKER, text("EDID", "PAXSentryTorsoWorn") + u32("CNAM", 0x00FFFFFF) + u32("TNAM", 0))


def keyword(edid):
    return next(f for _, f, r in esp.records(str(GAME), {"KYWD"}) if dict(r).get("EDID", b"").rstrip(b"\0").decode() == edid)


INTIMIDATION_1 = 0x001D02B5
PERK_SWAP = {"PAXSentryArmLeft": INTIMIDATION_1}      # a perk the piece asks for beyond its mods' own (owner, 2026-12-19): the shield arm wants Intimidation 1


NO_SCIENCE = {"PAXSentryArmLeft", "PAXSentryArmRight", "PAXBerserkerArmRight", "PAXBerserkerArmLeft", "PAXBerserkerHelm"}     # the station lists two perks at most (owner, 2026-12-19): the arms drop Lining F's Science 1


ADD_PERK = {"PAXBerserkerHelm": INTIMIDATION_1}      # a perk asked for besides the mods' own (owner, 2026-12-20): the Berserker helmet wants Armorer and Intimidation 1


def perk_checks(perks, edid):
    """One check per perk family, at the highest rank any of the piece's mods asks for (a perk's ranks are separate forms, ids rising with rank),
    and the shield arm's Intimidation 1 in place of the Armorer 1 its borrowed mod asked for."""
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
    if edid in PERK_SWAP:
        checks.pop(next((k for k in checks if names[k] == "Armorer01"), None), None)
        checks[PERK_SWAP[edid]] = template[:12] + struct.pack("<I", PERK_SWAP[edid]) + template[16:]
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
    if edid in LINING_PLUS:                           # ours: the vanilla Lining F with the borrowed mod's effect entries added
        lining, source, k, _ = LINING_PLUS[edid]
        if lining not in MADE:
            MADE.add(lining)
            data = bytearray(dict(vanilla("OMOD", LINING_F[edid]))["DATA"])
            borrowed = dict(vanilla("OMOD", source))["DATA"][-24 * k:]
            if edid in TETHERED:                         # only the name keyword (property 3); the effect is on the worn enchantment
                borrowed = b"".join(borrowed[i:i + 24] for i in range(0, len(borrowed), 24) if struct.unpack_from("<H", borrowed, i + 8)[0] == 3)
                k = len(borrowed) // 24
                if k != 1:
                    raise SystemExit("FAIL: %s: expected one name keyword in the borrowed mod, found %d" % (edid, k))
            data += borrowed
            struct.pack_into("<I", data, 4, struct.unpack_from("<I", data, 4)[0] + k)
            fields = []
            for t, d in vanilla("OMOD", LINING_F[edid]):   # same fields, same order: our id, name and data
                fields.append(text("EDID", "PAXSentryLining%X" % (lining & 0xFFF)) if t == "EDID" else text("FULL", words["lining name"]) if t == "FULL" else text("DESC", words["lining description"]) if t == "DESC" and "lining description" in words
                              else sub("DATA", bytes(data)) if t == "DATA" else sub(t, d))
            mods.append(record("OMOD", lining, b"".join(fields)))
    misc = SLOT[edid]
    cost = misc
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
            if edid == "PAXSentryTorso":
                keys.append(TORSO_MARKER)
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]      # the count has to match the shortened list
        elif tag == "DATA":                               # value, weight, health: the plating adds health
            value, weight, health = struct.unpack("<ifI", data[:12])
            body.append(sub(tag, struct.pack("<ifI", value, weight, health + EXTRA_HP[edid]) + data[12:]))
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    if edid in TETHERED:                                  # the left arm: the block taunt (papyrus/PAX/SentryTaunt.psc) and Braced
        body.append(u32("EITM", TETHERED[edid][0] or TAUNT_ENCH))
    armo = record("ARMO", ARMO_ID, b"".join(body))
    total, perks = mod_costs({cost, LINING_F[edid]} | ({METAL_LINING[edid]} if edid in METAL_LINING else set()))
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
    MADE.clear()
    made = [piece(*p) for p in PIECES]
    t_effect, t_ench = taunt()
    return [("KYWD", [torso_marker()]), ("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]),
            ("MGEF", [t_effect]), ("ENCH", [t_ench] + tether_enchantments()), ("COBJ", [m[2] for m in made]),
            ("OMOD", [o for m in made for o in m[0]])]
