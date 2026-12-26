#!/usr/bin/env python3
"""The Sapper T-51 set's records, for build_plugin.py: six craftable pieces, their locked mods and recipes (docs/sapper/sheet.md). Standard library.

Each piece is a copy of a vanilla T-51 piece with our model (models/writesappersuit.py: PAX\\Armor\\Sapper*.nif), the matching name ("T-51" reads the word in
docs/sapper/text.md) and one default combination of mods, locked the usual way (build/juggernaut.py): Lining C, one Misc mod or none, the null material, and
nothing to swap at the workbench but paint, which cannot change the look (the model names the Railroad paint itself).
  - torso: Handy, one hidden perk with two entries (`handy`): more damage with the tools in `TOOLS`, and faster, so longer, throws. Its script
    (papyrus/PAX/SapperHandy.psc) only adds the Creation Club grenade pack's tools to `MORE_TOOLS` when that pack is there, so the pack is not required;
  - helmet: the hazard sight (papyrus/PAX/SapperSight.psc), which lights up everything in the list `hazards` makes;
  - left arm: Dense, in our copy of its Lining C; right arm: Optimized Servos, our copy of the T-51 leg mod with an arm's target keywords (as Cherry Bomb's helmet);
  - left leg: the vanilla T-51 Calibrated Shocks; right leg: the stagger reduction build/berserker.py makes.
Recipes: the T-51 piece, the vanilla recipes of its lining and mods, and the tools it wears.
Ids: 0x02000955 to 0x02000958 (the torso's, and the naming rules for all six), then Sapper's block, 0x020009E0 to 0x02000A1F; never reused.
0x020009F0 (the left leg's Kinetic Dynamo until 2026-12-26) is retired.
"""
import struct

import berserker
import cherrybomb
import esp
import sentry
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, naming, record, script_effect, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("sapper")
NAMING, DENSE_LINING, SERVOS_ARM = 0x02000958, 0x020009EF, 0x020009FA
HANDY_PERK, HANDY_EFFECT, HANDY_SCRIPT, HANDY_ENCH, MORE_TOOLS = 0x020009F1, 0x020009F2, 0x020009F3, 0x020009F4, 0x020009F5
SIGHT_EFFECT, SIGHT_ENCH, HAZARDS, SIGHT_LOOK = 0x020009F6, 0x020009F7, 0x020009F8, 0x020009F9
LINING_ARM, LINING_LEG, LINING_TORSO, LINING_HELMET = 0x179D3B, 0x179D3E, 0x179D35, 0x179D38      # Lining C
KINETIC, SERVOS, SHOCKS = 0x1D0331, 0x17A5B8, 0x17A5B2      # T-51 mods: Kinetic Dynamo (only for the torso's price), Optimized Servos, Calibrated Shocks
ARM_LIKE = 0x17A5A6                                        # a T-51 arm mod, for its target keywords
DENSE, DENSE_COST, STAGGER_COST = 0x245B14, 0x245B10, 0x245AE7      # as in build/juggernaut.py
# Handy. The numbers are starting points (docs/sapper/notes.md).
TOOL_DAMAGE, THROW_SPEED = 1.25, 1.4
ATTACK_DAMAGE, GRENADE_SPEED = 35, 103                     # perk entry points
GET_IS_ID, IS_IN_LIST = 72, 372                            # condition functions. Nuka-World's Scav magazine perk names its weapons with the first; the second is unproven
TOOLS = {0x0D83BF: "PipeWrench", 0x185D25: "TireIron", 0x0FC9C3: "LeadPipe", 0x0E7AB9: "Sledgehammer", 0x144A6C: "AnchorHammer", 0x0FE268: "RailwayRifle"}
# The sight: vanilla's own list of armed mines, trap bombs and a gas tank, for hacked turrets; and everything breakable that goes off with one of these
VANILLA_HAZARDS = 0x18BC50                                 # terminalHackerTurretExplosives
BLASTS = {"ExplosionTrapGas", "ExplosionGasCanister", "OxygenTankExplosion", "VaultOxygenTankExplosion", "BarrelTankExplosion", "BarrelTankExplosion02",
          "BarrelTankExplosion02Vert", "CarExplosion"}
HAMMER, SCREWDRIVER, WRENCH_1, WRENCH_2, BLOWTORCH = 0x4D1F3, 0x4D1F4, 0x4D1F5, 0x4D1F6, 0x11DA0F
TONGS, EXTINGUISHER = 0x1A0B15, 0x1F8F9                     # the tongs are its wire cutters
EXTRAS = {"torso": ((cherrybomb.CONNECTING_ROD, 3), (EXTINGUISHER, 1)), "left arm": ((WRENCH_2, 1), (SCREWDRIVER, 1), (TONGS, 1)), "right arm": ((BLOWTORCH, 1),),
          "left leg": ((HAMMER, 1),), "right leg": ((WRENCH_1, 1),), "helmet": ()}

# section of text.md, editor id, vanilla piece, its model mod, ours, piece, recipe, model, its vanilla Lining C, the lining it wears, Misc mod, whose recipes the mods cost, worn enchantment
PIECES = (("torso", "PAXSapperTorso", 0x140C51, 0x1739BC, 0x02000955, 0x02000956, 0x02000957, "SapperTorso", LINING_TORSO, None, None, (KINETIC,), HANDY_ENCH),
          ("left arm", "PAXSapperArmLeft", 0x140C4C, 0x1739BE, 0x020009E0, 0x020009E1, 0x020009E2, "SapperLeftArm", LINING_ARM, DENSE_LINING, None, (DENSE_COST,), None),
          ("right arm", "PAXSapperArmRight", 0x140C4D, 0x1739C0, 0x020009E3, 0x020009E4, 0x020009E5, "SapperRightArm", LINING_ARM, None, SERVOS_ARM, (SERVOS,), None),
          ("left leg", "PAXSapperLegLeft", 0x140C4F, 0x1739BF, 0x020009E6, 0x020009E7, 0x020009E8, "SapperLeftLeg", LINING_LEG, None, SHOCKS, (SHOCKS,), None),
          ("right leg", "PAXSapperLegRight", 0x140C50, 0x1739C1, 0x020009E9, 0x020009EA, 0x020009EB, "SapperRightLeg", LINING_LEG, None, None, (STAGGER_COST,), berserker.STAGGER_ENCH),
          ("helmet", "PAXSapperHelmet", 0x140C4E, 0x1739BD, 0x020009EC, 0x020009ED, 0x020009EE, "SapperHelmet", LINING_HELMET, None, None, (), SIGHT_ENCH))
LAMP_MOD = 0x16B6E6                                        # the game's own T-51 headlamp, as on Cherry Bomb


def dense_lining():
    """Lining C for an arm with Dense's two effect entries added at the end (as juggernaut.dense_lining)."""
    borrowed = dict(vanilla("OMOD", DENSE))["DATA"][-48:]
    if [struct.unpack_from("<I", borrowed, at)[0] for at in (12, 36)] != [0x245B03, 0x245B02]:
        raise SystemExit("FAIL: the vanilla Dense mod is not as expected")
    data = bytearray(dict(vanilla("OMOD", LINING_ARM))["DATA"] + borrowed)
    struct.pack_into("<I", data, 4, struct.unpack_from("<I", data, 4)[0] + 2)
    words = {"EDID": b"PAXSapperLiningDense\0", "FULL": b"Lining C, Dense\0", "DESC": b"Lining C armor with Dense plating: explosions hurt less.\0", "DATA": bytes(data)}
    return record("OMOD", DENSE_LINING, b"".join(sub(t, words.get(t, d)) for t, d in vanilla("OMOD", LINING_ARM)))


def form_list(form, edid, forms):
    return record("FLST", form, b"".join([text("EDID", edid)] + [u32("LNAM", f) for f in forms]))


def handy():
    """The torso's perk, the effect that applies it, the script effect, and the worn enchantment that holds both; the list the script adds to."""
    names = {i: dict(f).get("EDID", b"").rstrip(b"\0").decode() for _, i, f in esp.records(str(GAME), {"WEAP"}) if i in TOOLS}
    if names != TOOLS:
        raise SystemExit("FAIL: the tools are not the weapons expected: %s" % names)
    check = lambda function, form: struct.pack("<B3xfH2xIIIIi", 1, 1.0, function, form, 0, 0, 0, -1)      # 1: OR with the next
    entry = lambda point, tabs, number, conditions, value: b"".join(
        [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((point, 3, tabs)))] + ([sub("PRKC", b"\x01")] + [sub("CTDA", c) for c in conditions] if conditions else [])
        + [sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", number)), sub("EPFD", struct.pack("<f", value)), sub("PRKF", b"")])
    perk = record("PERK", HANDY_PERK, b"".join([
        text("EDID", "PAXSapperHandyPerk"), text("FULL", "Handy"), text("DESC", "Tools hit harder and throws go farther."), sub("DATA", bytes((0, 0, 1, 0, 1))),
        entry(ATTACK_DAMAGE, 3, 0, [check(GET_IS_ID, w) for w in TOOLS] + [check(IS_IN_LIST, MORE_TOOLS)], TOOL_DAMAGE),
        entry(GRENADE_SPEED, 1, 1, [], THROW_SPEED)]))
    data, old = dict(vanilla("MGEF", berserker.PNEUMATIC_EFFECT))["DATA"], struct.pack("<I", berserker.PNEUMATIC_PERK)
    if data.count(old) != 1:
        raise SystemExit("FAIL: the Pneumatic effect is not as expected")
    effect = record("MGEF", HANDY_EFFECT, b"".join([
        text("EDID", "PAXSapperHandyEffect"), text("FULL", "Handy"), sub("DATA", data.replace(old, struct.pack("<I", HANDY_PERK))), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    worn = record("ENCH", HANDY_ENCH, b"".join([
        text("EDID", "PAXSapperHandyEnch"), sub("OBND", bytes(12)), text("FULL", "Handy"), sub("ENIT", dict(vanilla("ENCH", sentry.WORN_ENIT))["ENIT"]),
        u32("EFID", HANDY_EFFECT), sub("EFIT", struct.pack("<fII", 1.0, 0, 0)), u32("EFID", HANDY_SCRIPT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return [("PERK", [perk]), ("MGEF", [effect, script_effect(HANDY_SCRIPT, "PAXSapperHandyScript", "PAX:SapperHandy", "Handy")]), ("ENCH", [worn]),
            ("FLST", [form_list(MORE_TOOLS, "PAXSapperMoreTools", ())])]


def hazards():
    """What the sight lights up, read from the game: vanilla's own list, and everything placed in the world that breaks with one of BLASTS."""
    found = [struct.unpack("<I", d)[0] for t, d in vanilla("FLST", VANILLA_HAZARDS) if t == "LNAM"]
    if 0xE56C3 not in found:                               # FragMineProjectile
        raise SystemExit("FAIL: the game's list of explosives is not as expected")
    blasts = {i for _, i, f in esp.records(str(GAME), {"EXPL"}) if dict(f).get("EDID", b"").rstrip(b"\0").decode() in BLASTS}
    if len(blasts) != len(BLASTS):
        raise SystemExit("FAIL: found %d of the %d explosions" % (len(blasts), len(BLASTS)))
    nuka = str(GAME.parent / "DLCNukaWorld.esm")           # our second master, so its ids read the same here
    for path in (str(GAME), nuka):
        for _, i, fields in esp.records(path, {"ACTI", "MSTT", "MISC"}):
            if i not in found and any(t == "DSTD" and struct.unpack_from("<I", d, 8)[0] in blasts for t, d in fields):
                found.append(i)
    if not 60 < len(found) < 120:
        raise SystemExit("FAIL: the sight's list has %d things, about 90 expected" % len(found))
    return found


def sight():
    effect, worn = sentry.scripted(SIGHT_EFFECT, SIGHT_ENCH, "PAXSapperSight", "PAX:SapperSight", "Hazard Sight")
    look = record("GLOB", SIGHT_LOOK, b"".join([text("EDID", "PAXSapperSightLook"), sub("FNAM", b"f"), sub("FLTV", struct.pack("<f", 0.0))]))
    return [("MGEF", [effect]), ("ENCH", [worn]), ("FLST", [form_list(HAZARDS, "PAXSapperHazards", hazards())]), ("GLOB", [look])]


def piece(part, edid, source, vanilla_model, model_mod, armor, recipe, model, lining, worn_lining, misc, priced, worn):
    """One piece: its model mod, the armor and its recipe (as juggernaut.piece)."""
    words = TEXT[part]
    mod = record("OMOD", model_mod, b"".join([text("EDID", edid + "Model"), text("FULL", words["name"]), text("DESC", ""),
                                              text("MODL", "PAX\\Armor\\%s.nif" % model), sub("DATA", dict(vanilla("OMOD", vanilla_model))["DATA"])]))
    included = [model_mod, worn_lining or lining, misc or sentry.MISC_NULL, sentry.MATERIAL_NULL] + ([LAMP_MOD] if part == "helmet" else [])
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", source):
        if tag == "EITM":
            raise SystemExit("FAIL: the vanilla piece for %s already wears an enchantment" % edid)
        if tag == "FULL" and not named:                    # later ones name the lining choices
            named = True
            body.append(text("FULL", words["name"]))
        elif tag in ("EDID", "DESC"):
            body.append(text(tag, edid if tag == "EDID" else words["description"]))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", NAMING))
        elif tag == "KWDA":                                # no mod-association keywords but T-51 and Material: nothing to swap but paint
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in cherrybomb.MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    if worn:
        body.append(u32("EITM", worn))
    total, perks = mod_costs({lining, *priced})
    for item, n in EXTRAS[part]:
        total[item] = total.get(item, 0) + n
    checks = sentry.perk_checks(perks, edid)
    if len(checks) > 2:
        raise SystemExit("FAIL: %s asks for %d perks, the station lists two" % (edid, len(checks)))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in [(source, 1)] + sorted(total.items()))),
        text("DESC", TEXT["general"]["recipe"]), u32("CNAM", armor), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", d) for d in checks]))
    return mod, record("ARMO", armor, b"".join(body)), cobj


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    servos = record("OMOD", SERVOS_ARM, b"".join([
        text("EDID", "PAXSapperArmServos"), text("FULL", "Optimized Servos"), text("DESC", "Reduces Action Point cost for sprinting."),
        sub("DATA", dict(vanilla("OMOD", SERVOS))["DATA"]), sub("MNAM", dict(vanilla("OMOD", ARM_LIKE))["MNAM"])]))
    word = TEXT["general"]["word"]
    return handy() + sight() + [("OMOD", [m[0] for m in made] + [servos, dense_lining()]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
                                ("INNR", [naming(NAMING, "PAXSapperTorsoNaming", {"T-51": word, "T-51c": word}, mod_words=False)])]      # Lining C reads "T-51c"
