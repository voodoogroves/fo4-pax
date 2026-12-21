#!/usr/bin/env python3
"""The Berserker T-60 set's records, for build_plugin.py: six craftable pieces (torso, both arms, both legs, helmet), their locked mods and
recipes. Standard library.

Each piece is a copy of a vanilla T-60 piece with our model (models/writeberserker.py: PAX\\Armor\\Berserker*.nif), the matching name
("T-60" reads "Berserker") and a default combination of vanilla mods, locked the Cherry Bomb way (as build/sentry.py):
  - Lining F replaces the lining (the strongest, a starting point as in Bulwark); the Misc slot and the material are the null ones, so the
    taunt on a melee kill and the in-combat health effect (docs/berserker/notes.md) have a free slot to land in later (nothing built yet);
  - every "ma_" keyword but T-60 and Material is stripped, so the workbench offers nothing to swap but paint;
  - the helmet carries Bulwark's bright-headlamp mod copy (`sentry.HEADLAMP`), which build/sentry.py makes: this set needs the Sentry records.
Recipes sit on the PAX tab and use up the matching T-60 piece, Lining F's vanilla recipe, the installed mods' recipes and the robot workbench price of the sentry plates it wears (`PLATES`).
Names and descriptions: docs/berserker/text.md. Ids `0x020009B3` to `0x020009CA` (four a piece, in the order of PIECES), never reused;
`0x020009CB` to `0x020009D0` are held for the taunt and the health effect.
"""
import struct

import esp
import sentry
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, attached_script, naming, record, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = sentry.read_text("berserker")
SECTION = {"PAXBerserkerTorso": "torso", "PAXBerserkerArmLeft": "left arm", "PAXBerserkerArmRight": "right arm",
           "PAXBerserkerLegLeft": "left leg", "PAXBerserkerLegRight": "right leg", "PAXBerserkerHelm": "helmet"}
# Per piece: the vanilla piece, its model mod, our four ids (model mod, piece, recipe, naming rules), editor id, model. Vanilla ids as in build/sentry.py.
PIECES = ((0x00140C42, 0x00055F8B, (0x020009B3, 0x020009B4, 0x020009B5, 0x020009B6), "PAXBerserkerTorso", r"PAX\Armor\BerserkerTorso.nif"),
          (0x00140C3D, 0x00055F91, (0x020009B7, 0x020009B8, 0x020009B9, 0x020009BA), "PAXBerserkerArmLeft", r"PAX\Armor\BerserkerLeftArm.nif"),
          (0x00140C45, 0x00055F93, (0x020009BB, 0x020009BC, 0x020009BD, 0x020009BE), "PAXBerserkerArmRight", r"PAX\Armor\BerserkerRightArm.nif"),
          (0x00140C49, 0x00055F92, (0x020009BF, 0x020009C0, 0x020009C1, 0x020009C2), "PAXBerserkerLegLeft", r"PAX\Armor\BerserkerLeftLeg.nif"),
          (0x00140C3F, 0x00055F94, (0x020009C3, 0x020009C4, 0x020009C5, 0x020009C6), "PAXBerserkerLegRight", r"PAX\Armor\BerserkerRightLeg.nif"),
          (0x00140C4A, 0x0003DAFD, (0x020009C7, 0x020009C8, 0x020009C9, 0x020009CA), "PAXBerserkerHelm", r"PAX\Armor\BerserkerHelmet.nif"))
LINING_F = {"PAXBerserkerArmLeft": 0x18209D, "PAXBerserkerArmRight": 0x18209D, "PAXBerserkerLegLeft": 0x18209E, "PAXBerserkerLegRight": 0x18209E,
            "PAXBerserkerTorso": 0x1820A1, "PAXBerserkerHelm": 0x18209C}
PSYCHO = 0x0003377D                                      # Psycho, ALCH: one goes into the helmet (owner, 2026-12-20: the odd one)
EXTRAS = {"PAXBerserkerHelm": ((PSYCHO, 1),)}
# The sentry plating's price (owner, 2026-12-20): the Automatron robot workbench recipes of the Wasteland armor mods whose plates the piece wears
# (components only; their perk checks are not asked, the station lists two). Arms: shoulder cap plus the leg plate cut into the forearm drum.
PLATES = {"PAXBerserkerTorso": (0x0100EA79,),                      # Sentry front torso satchel armor 10
          "PAXBerserkerArmLeft": (0x0100EB44, 0x0100EB5B),         # arm 03 left, leg 09 left
          "PAXBerserkerArmRight": (0x0100EB4C, 0x0100EB5C, 0x0100EB5B),   # arm 04 right, leg 02 right, leg 09 (the borrowed drum parts)
          "PAXBerserkerLegLeft": (0x0100EB5E,), "PAXBerserkerLegRight": (0x0100EB59,),   # the Butcher's own plates, 05 and 06
          "PAXBerserkerHelm": (0x0100EB53, 0x001A60CE)}            # head 07; the red tactical lamp's own recipe
# Default mods (owner, 2026-12-20). Misc: both arms wear the vanilla T-60 Optimized Servos. The torso's Welded Rebar exists only for the
# Raider suit and the Blood Cleanser only for the T-60 torso, so those are our own copies with the target keywords of the piece they go on
# (the Cherry Bomb way, build/cherrybomb.py). The paint is the null Material (the stock look; titanium was tried and read too close to the Sentry).
OPTIMIZED, TITANIUM = 0x1CFE4A, 0x1E2152
REBAR_ID, LAMP_ID = 0x020009D1, 0x020009D3
HIDE_MELEE, FORTIFY_MELEE = 0.10, 0x0004696E    # +10% melee damage in the same spell (owner, 2026-12-20: keep it rolling); vanilla FortifyMeleeDamage, as the Grognak costume's 0.25 is +25%
HIDE_DR, HIDE_SECONDS = 100.0, 10      # the melee-kill damage resistance boost (owner, 2026-12-20: short, high-ish, no energy resistance); first guess, tune in game
ROAR_EFFECT, ROAR_ENCH, HIDE = 0x020009CB, 0x020009CC, 0x020009CD       # the helmet's melee-kill yell: (papyrus/PAX/BerserkerRoar.psc) and its worn enchantment
# our id: (vanilla mod to copy, vanilla mod whose target keywords it takes, name, description)
CLONES = {REBAR_ID: (0x18419B, 0x70517, "Welded Rebar", "Damages melee attackers, as the Raider torso's mod does."),
          }
MISC = {"PAXBerserkerArmLeft": OPTIMIZED, "PAXBerserkerArmRight": OPTIMIZED, "PAXBerserkerTorso": REBAR_ID}
MISC_SOURCE = {k: v[0] for k, v in CLONES.items()}      # whose recipe the cost comes from
# The red tactical lamp: the vanilla mod points at the T-45 lamp model, which lit 90 degrees off, so ours carries the T-60 red lamp's.
LAMP_VANILLA, LAMP_MODEL = 0x1A60CE, "Actors\\PowerArmor\\CharacterAssets\\Mods\\PA_T60_HeadLampRed.nif"
# Our own leg linings, Lining F with a regular armor mod's effect entries added (as build/sentry.py LINING_PLUS):
# our id, the mod it borrows from, how many of its last property entries to copy, name, description; METAL_LINING is the recipe's extra mod.
LINING_PLUS = {"PAXBerserkerLegLeft": (0x020009D4, 0x245B14, 2, "Lining F, Dense", "Lining F armor with Dense plating: reduces explosive damage."),
               "PAXBerserkerLegRight": (0x020009D5, 0x245AB0, 2, "Lining F, Padded", "Lining F armor, Padded: reduces explosive damage.")}
METAL_LINING = {"PAXBerserkerLegLeft": 0x245B10, "PAXBerserkerLegRight": 0x245AAC}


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
    if edid in LINING_PLUS:
        plus, source, k, lname, ldesc = LINING_PLUS[edid]
        data = bytearray(dict(vanilla("OMOD", lining))["DATA"])
        data += dict(vanilla("OMOD", source))["DATA"][-24 * k:]
        struct.pack_into("<I", data, 4, struct.unpack_from("<I", data, 4)[0] + k)
        fields = [text("EDID", "PAXBerserkerLining%X" % (plus & 0xFFF)) if t == "EDID" else text("FULL", lname) if t == "FULL"
                  else text("DESC", ldesc) if t == "DESC" else sub("DATA", bytes(data)) if t == "DATA" else sub(t, d)
                  for t, d in vanilla("OMOD", lining)]
        extra.append(record("OMOD", plus, b"".join(fields)))
        lining = plus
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
        elif tag == "KWDA":                               # no mod-association keywords but T-60 and Material: nothing to swap but paint
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in sentry.MOD_KEYWORDS]
            body.append(sub(tag, struct.pack("<%dI" % len(keys), *keys)))
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    if edid == "PAXBerserkerHelm":
        body.append(u32("EITM", ROAR_ENCH))
    armo = record("ARMO", ARMO_ID, b"".join(body))
    total, perks = mod_costs({sentry.MISC_NULL, LINING_F[edid], MISC_SOURCE.get(misc, misc)} | ({METAL_LINING[edid]} if edid in METAL_LINING else set()))
    for item, n in plate_cost(set(PLATES[edid])).items():
        total[item] = total.get(item, 0) + n
    for item, n in EXTRAS.get(edid, ()):
        total[item] = total.get(item, 0) + n
    checks = sentry.perk_checks(perks, edid)
    if len(checks) > 2:
        raise SystemExit("FAIL: %s asks for %d perks, the station lists two" % (edid, len(checks)))
    parts = [(vanilla_piece, 1)] + sorted(total.items())
    cobj = record("COBJ", COBJ_ID, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in parts)),
        text("DESC", "Uses up the matching T-60 piece, a Lining F, its mods and the sentry plating."),
        u32("CNAM", ARMO_ID), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", d) for d in checks]))
    word = TEXT["general"]["word"]
    return [mod] + extra, armo, cobj, naming(INNR_ID, edid + "Naming", {"T-60": word, "T-60f": word})   # Lining F reads "T-60f"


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
        u32("EFID", sentry.FORTIFY_DR), sub("EFIT", struct.pack("<fII", HIDE_DR, 0, HIDE_SECONDS)),
        u32("EFID", FORTIFY_MELEE), sub("EFIT", struct.pack("<fII", HIDE_MELEE, 0, HIDE_SECONDS))]))
    return effect, worn, spell


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    clones = [record("OMOD", k, b"".join([text("EDID", "PAXBerserkerMod%X" % (k & 0xFFF)), text("FULL", label), text("DESC", words),
                                           sub("DATA", dict(vanilla("OMOD", source))["DATA"]), sub("MNAM", dict(vanilla("OMOD", like))["MNAM"])]))
              for k, (source, like, label, words) in CLONES.items()]
    effect, worn, spell = roar()
    return [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("MGEF", [effect]), ("ENCH", [worn]), ("SPEL", [spell]), ("COBJ", [m[2] for m in made]), ("OMOD", [o for m in made for o in m[0]] + clones)]
