#!/usr/bin/env python3
"""The Super T-45's records (the T-45 dressed in super mutant armor), for build_plugin.py: six craftable pieces, their locked mods, the
mutant disguise and the recipes. Standard library. What each piece does: docs/super/sheet.md.

Each piece is a copy of a vanilla T-45 piece with our model (models/writesuper.py: PAX\\Armor\\SuperT45*.nif) and a default combination of
vanilla mods, locked the Cherry Bomb way (build/cherrybomb.py `piece`):
  - the torso's Misc slot holds Motion-Assist Servos (+2 Strength), a T-45 torso mod in its own slot; the others hold the null one (`SLOT`);
  - Lining C replaces Lining A (`LINING_C`); the left arm's is our copy that also carries vanilla's Braced (`with_braced` in sentry.py);
  - the worn enchantment holds +1 Strength on the right arm and both legs (`STRONG`) and, on every piece, the effect that counts it;
  - every "ma_" keyword but T-45 and Material is stripped, so the workbench offers nothing to swap but paint (which materials.py then takes away).
The disguise needs all six pieces: PAX:SuperPiece counts each worn piece in a global, and the helmet's PAX:SuperHelmet adds the disguise
ability (PAX:SuperDisguise) at six and takes it away below. The scripts find these records by number.
Recipes sit on the PAX tab and use up the T-45 piece, a super mutant item, and the vanilla recipes of the piece's lining and mods.
Ids `0x020008D0` to `0x020008EE`, `0x02000A72` and `0x02000A73`, never reused. Retired: `0x020008D3` and `0x020008D4` (the shield perk and its effect).
"""
import struct

import cherrybomb
import esp
import settext
from build_plugin import CHEMLAB, GAME, MEDIC_ABILITY, PAX_CATEGORY, naming, record, script_effect, sub, text, u32
from cherrybomb import includes, mod_costs, vanilla
from sentry import BRACED_COST, perk_checks, with_braced

TEXT = settext.read_text("super")
T45, T51 = 0x18DFC5, 0x18DFC8                            # ma_PA_T45, ma_PA_T51
MOD_KEYWORDS = (cherrybomb.MOD_KEYWORDS | {T51}) - {T45}  # what a piece loses: every ma_ keyword but T-45 and Material (paint needs those)
MISC_NULL = 0x77D3A                                       # PA_Misc_Null
MOTION_ASSIST = 0x20374F                                  # PA_T45_Torso_Misc_Str: Motion-Assist Servos, +2 Strength
LINING_A = {0x77D43, 0x77D42, 0x77D3F, 0x77D3E}           # what the vanilla pieces come with
NAMING = 0x020008D6
OMODS = {f for _, f, _ in esp.records(str(GAME), {"OMOD"})}

# The super mutant items the recipes use up (all base game).
GAUNTLET, BLADED_HELMET, CAGE_HELMET, CHAINS = 0x00248FD3, 0x00248FDD, 0x00248FDF, 0x00248FE4
HEAVY_ARMOR, SM_HELMET, YAO_GUAI_HIDE = 0x00248FDB, 0x00248FDC, 0x0022B62A

# Per piece: our four ids (model mod, piece, recipe, enchantment), the T-45 piece, its model mod, our model, editor id, the items used up, part.
PIECES = (((0x020008D0, 0x020008D1, 0x020008D2, 0x020008D5), 0x00154ABD, 0x0018DFC3,
           r"PAX\Armor\SuperT45LeftArm.nif", "PAXSuperArmLeft", (GAUNTLET,), "left arm"),
          ((0x020008D7, 0x020008D8, 0x020008D9, 0x020008DA), 0x00154ABE, 0x00182D02,
           r"PAX\Armor\SuperT45RightArm.nif", "PAXSuperArmRight", (BLADED_HELMET,), "right arm"),
          ((0x020008DB, 0x020008DC, 0x020008DD, 0x020008DE), 0x00154AC0, 0x00182D01,
           r"PAX\Armor\SuperT45LeftLeg.nif", "PAXSuperLegLeft", (CAGE_HELMET,), "left leg"),
          ((0x020008DF, 0x020008E0, 0x020008E1, 0x020008E2), 0x00154AC1, 0x00182D03,
           r"PAX\Armor\SuperT45RightLeg.nif", "PAXSuperLegRight", (CHAINS,), "right leg"),
          ((0x020008E3, 0x020008E4, 0x020008E5, 0x020008E6), 0x00154AC2, 0x00182D04,
           r"PAX\Armor\SuperT45Torso.nif", "PAXSuperTorso", (HEAVY_ARMOR,), "torso"),
          ((0x020008E7, 0x020008E8, 0x020008E9, 0x020008EA), 0x00154ABF, 0x00182CFF,
           r"PAX\Armor\SuperT45Helmet.nif", "PAXSuperHelmet", (SM_HELMET, YAO_GUAI_HIDE), "helmet"))
LINING_C = {"torso": 0x182D10, "left arm": 0x182D0C, "right arm": 0x182D0C, "left leg": 0x182D0D, "right leg": 0x182D0D, "helmet": 0x182D0B}
SLOT = {"torso": MOTION_ASSIST}
STRONG = {"right arm", "left leg", "right leg"}           # +1 Strength each
BRACED_LINING = 0x02000A73                                # the left arm's Lining C with Braced

DISGUISE_EFFECT, DISGUISE, PIECE_EFFECT, COUNT = 0x020008EB, 0x020008EC, 0x020008ED, 0x020008EE
HELMET_EFFECT = 0x02000A72                                # the helmet's own effect: hands out the disguise
STRENGTH_ENCH, FORTIFY_STRENGTH = 0x00238383, 0x0004D885  # EnchPA_Strength and its effect, AbFortifyStrength


def enchantment(formid, edid, name, part):
    """The piece's constant enchantment: the set count, plus +1 Strength on a strong limb and the disguise on the helmet."""
    strength = dict(vanilla("ENCH", STRENGTH_ENCH))
    if struct.unpack("<I", strength["EFID"])[0] != FORTIFY_STRENGTH:
        raise SystemExit("FAIL: the vanilla Strength enchantment is not as expected")
    effects = [(PIECE_EFFECT, 0.0)]
    if part in STRONG:
        effects.insert(0, (FORTIFY_STRENGTH, 1.0))
    if part == "helmet":
        effects.append((HELMET_EFFECT, 0.0))
    return record("ENCH", formid, b"".join(
        [text("EDID", edid), sub("OBND", bytes(12)), text("FULL", name), sub("ENIT", strength["ENIT"])]
        + [u32("EFID", effect) + sub("EFIT", struct.pack("<fII", size, 0, 0)) for effect, size in effects]))


def braced_lining():
    """Lining C for the left arm with vanilla's Braced added: same fields, our id and words."""
    words = TEXT["left arm"]
    return record("OMOD", BRACED_LINING, b"".join(
        text("EDID", "PAXSuperLiningBraced") if t == "EDID" else text("FULL", words["lining name"]) if t == "FULL"
        else text("DESC", words["lining description"]) if t == "DESC" else sub(t, with_braced(d)) if t == "DATA" else sub(t, d)
        for t, d in vanilla("OMOD", LINING_C["left arm"])))


def piece(ids, vanilla_piece, model_mod, model, edid, items, part):
    own_mod, own, own_recipe, ench = ids
    words = TEXT[part]
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", edid + "Model"), text("FULL", words["name"]), text("DESC", ""),
        text("MODL", model), sub("DATA", dict(vanilla("OMOD", model_mod))["DATA"])]))
    lining = BRACED_LINING if part == "left arm" else LINING_C[part]
    included = [m for m in includes(vanilla_piece, model_mod) if m in OMODS]        # the list starts with a keyword (if_tmp_PA_Lining_A), not a mod
    if len(LINING_A.intersection(included)) != 1 or MISC_NULL not in included:
        raise SystemExit("FAIL: %s needs one Lining A and the Misc null in its default combination: %s" % (edid, [hex(i) for i in included]))
    included = [own_mod if m == model_mod else lining if m in LINING_A else SLOT.get(part, m) if m == MISC_NULL else m for m in included]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", vanilla_piece):
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body += [text("FULL", words["name"]), u32("EITM", ench)]
        elif tag == "DESC":
            body.append(text("DESC", words["description"]))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", NAMING))
        elif tag == "KWDA":
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]      # the count has to match the shortened list
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    armo = record("ARMO", own, b"".join(body))
    costed = {LINING_C[part]} | ({SLOT[part]} if part in SLOT else set()) | ({BRACED_COST} if part == "left arm" else set())
    total, perks = mod_costs(costed)
    checks = perk_checks(perks, edid)
    if len(checks) > 2:
        raise SystemExit("FAIL: %s asks for %d perks; the station shows two" % (edid, len(checks)))
    parts = [(vanilla_piece, 1)] + [(i, 1) for i in items] + sorted(total.items())
    recipe = record("COBJ", own_recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in parts)),
        text("DESC", TEXT["general"]["recipe"].format(part=part, item=words["made from"], kind=part.split()[-1])),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)] + [sub("CTDA", d) for d in checks]))
    return omod, armo, recipe, enchantment(ench, edid + "Ench", "Super T-45 " + part.split()[-1].capitalize(), part)


def disguise():
    """The disguise ability and the global the worn pieces are counted in."""
    ability = dict(vanilla("SPEL", MEDIC_ABILITY))
    spell = record("SPEL", DISGUISE, b"".join([
        text("EDID", "PAXSuperDisguise"), sub("OBND", bytes(12)), text("FULL", "Super Mutant Disguise"),
        text("DESC", ""), sub("SPIT", ability["SPIT"]), u32("EFID", DISGUISE_EFFECT),
        sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return spell, record("GLOB", COUNT, b"".join([text("EDID", "PAXSuperCount"), sub("FNAM", b"f"), sub("FLTV", struct.pack("<f", 0.0))]))


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    omods, armors, recipes, enchantments = (list(x) for x in zip(*(piece(*p) for p in PIECES)))
    spell, count = disguise()
    word = TEXT["general"]["word"] + " T-45"
    return [("MGEF", [script_effect(DISGUISE_EFFECT, "PAXSuperDisguiseEffect", "PAX:SuperDisguise", "Super Mutant Disguise"),
                      script_effect(PIECE_EFFECT, "PAXSuperPieceEffect", "PAX:SuperPiece", "Super T45 Piece"),
                      script_effect(HELMET_EFFECT, "PAXSuperHelmetEffect", "PAX:SuperHelmet", "Super Mutant Disguise")]),
            ("GLOB", [count]), ("ENCH", enchantments), ("SPEL", [spell]), ("ARMO", armors), ("COBJ", recipes),
            ("OMOD", omods + [braced_lining()]),
            ("INNR", [naming(NAMING, "PAXSuperNaming", {"T-45": word, "T-45c": word}, mod_words=False)])]      # Lining C reads "T-45c"
