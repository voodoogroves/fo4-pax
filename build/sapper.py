#!/usr/bin/env python3
"""The Sapper T-45 set's records, for build_plugin.py: six craftable pieces, their locked mods and recipes (docs/sapper/sheet.md). Standard library.

Each piece is a copy of a vanilla T-45 piece with our model (models/writesapper45.py: PAX\\Armor\\Sapper*.nif), the matching name ("T-45" reads the word in
docs/sapper/text.md) and one default combination of mods, locked the usual way (build/kaiju.py): Lining D, one Misc mod or none, and the null material,
which materials.py swaps for his own.
  - torso: the T-45's own Medic Pump;
  - helmet: the hazard sight (papyrus/PAX/SapperSight.psc), which lights up everything in the list `hazards` makes;
  - left arm: faster reload, Scrappy's effect; right arm: friends nearby take half damage from explosions (papyrus/PAX/SapperBlanket.psc casts `blanket`);
  - left leg: at low health a frag at the wearer's feet (papyrus/PAX/SapperDrop.psc); right leg: the T-45's own Calibrated Shocks;
  - every piece: Explosive Shielding, his material (materials.py).
Recipes: the T-45 piece, the vanilla recipes of its lining and mods, and what it wears.
Ids: 0x04000955 to 0x04000958 (the torso's, and the naming rules for all six), then Sapper's block, 0x040009E0 to 0x04000A1F; never reused.
Retired: 0x040009F0 (Kinetic Dynamo), 0x040009F1 to F5 (Handy, the T-51 suit's tool damage, until 2026-12-31), 0x040009F9 (the sight's test looks), 0x040009FA (Optimized
Servos), 0x040009FE and FF (a test, in git at 00e2b91); 2027-01-01: 0x040009EF (Dense in a lining), 0x04000A00 and 0x04000A01 (the Stimpak and frag in one, on the torso), 0x04000A05 (+1 Endurance).
"""
import struct

import esp
import sentry
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, RELOAD_EFFECT, naming, record, sub, text, u32
from cherrybomb import includes, mod_costs, vanilla
from juggernaut import DENSE_COST
from supert45 import LINING_A, MISC_NULL, MOD_KEYWORDS, OMODS, PIECES as T45

TEXT = settext.read_text("sapper")
NAMING = 0x04000958
LINING = {"torso": 0x182D16, "left arm": 0x182D12, "right arm": 0x182D12, "left leg": 0x182D13, "right leg": 0x182D13, "helmet": 0x182D11}      # Lining D on every piece (owner, 2027-01-01; C, and E on the legs, before)
SIGHT_EFFECT, SIGHT_ENCH, HAZARDS = 0x040009F6, 0x040009F7, 0x040009F8
BLANKET_PERK, BLANKET_EFFECT, BLANKET_SPELL = 0x040009FB, 0x040009FC, 0x040009FD      # the script asks for the spell by number
DROP_EFFECT, DROP_ENCH, COVER_EFFECT, COVER_ENCH = 0x04000A06, 0x04000A07, 0x04000A02, 0x04000A03
RELOAD_ENCH = 0x04000A04
RELOAD = 0.15                                              # as Scrappy's; proposed
SHOCKS, MEDIC_PUMP = 0x1D0270, 0x1D0329                    # the T-45's Calibrated Shocks and Medic Pump
# the blanket: Dense's perk; its effect; an effect cast on a friend, and a plain spell (build/pharos.py)
DENSE_PERK, DENSE_EFFECT, FRIEND_EFFECT, PLAIN_SPELL, BLANKET_SECONDS = 0x245B04, 0x245B01, 0x36940, 0x1FE6AE, 8
# The sight: vanilla's own list of armed mines, trap bombs and a gas tank, for hacked turrets; and everything breakable that goes off with one of these
VANILLA_HAZARDS = 0x18BC50                                 # terminalHackerTurretExplosives
BLASTS = {"ExplosionTrapGas", "ExplosionGasCanister", "OxygenTankExplosion", "VaultOxygenTankExplosion", "BarrelTankExplosion", "BarrelTankExplosion02",
          "BarrelTankExplosion02Vert", "CarExplosion"}
FRAG_GRENADE = 0x0EEBED                                    # three for the piece that drops them (owner, 2026-12-27; the left leg since 2027-01-01)
CLOTH, LEATHER, SPRINGS = 0x1223C7, 0x1FAAE, 0x1FABC      # components: the padding, its straps, the reload (proposed)

# section of text.md: editor id, our model mod, the piece, its recipe, model, Misc mod, whose recipes the mods cost, worn enchantment, extra parts
PIECES = {
    "torso": ("PAXSapperTorso", 0x04000955, 0x04000956, 0x04000957, "SapperTorso", MEDIC_PUMP, (MEDIC_PUMP,), None, ((CLOTH, 10), (LEATHER, 4))),
    "left arm": ("PAXSapperArmLeft", 0x040009E0, 0x040009E1, 0x040009E2, "SapperLeftArm", None, (), RELOAD_ENCH, ((CLOTH, 6), (LEATHER, 3), (SPRINGS, 4))),
    "right arm": ("PAXSapperArmRight", 0x040009E3, 0x040009E4, 0x040009E5, "SapperRightArm", None, (DENSE_COST,), COVER_ENCH, ((CLOTH, 6), (LEATHER, 3))),
    "left leg": ("PAXSapperLegLeft", 0x040009E6, 0x040009E7, 0x040009E8, "SapperLeftLeg", None, (), DROP_ENCH, ((FRAG_GRENADE, 3), (CLOTH, 8), (LEATHER, 3))),
    "right leg": ("PAXSapperLegRight", 0x040009E9, 0x040009EA, 0x040009EB, "SapperRightLeg", SHOCKS, (SHOCKS,), None, ((CLOTH, 8), (LEATHER, 3))),
    "helmet": ("PAXSapperHelmet", 0x040009EC, 0x040009ED, 0x040009EE, "SapperHelmet", None, (), SIGHT_ENCH, ())}


# The perks, by what each piece does (owner, 2027-01-01: Gun Nut or Demolition Expert rather than Science where it fits): level 13 on the left arm (reload), and on the right
# arm and left leg (explosions; Demolition Expert 2 is level 10); Lining D's own Armorer 2, level 13, on every piece; 17 on the sight and the vanilla leg mod; the torso 18.
SCIENCE_2, GUN_NUT_2, DEMOLITION_2, ARMORER_2 = 0x264DA, 0x4A0DB, 0x4C924, 0x4B255
PERKS = {"left arm": (GUN_NUT_2, ARMORER_2), "right arm": (DEMOLITION_2, ARMORER_2), "left leg": (DEMOLITION_2, ARMORER_2), "right leg": (SCIENCE_2, ARMORER_2), "helmet": (SCIENCE_2, ARMORER_2)}


def blanket():
    """What the right arm's script casts on friends: a copy of Dense's perk (half damage from explosions), the effect that gives it, and a spell of 8 seconds.
    Played on a settler 2026-12-31: 141 damage without it, 66 with it."""
    fields = vanilla("PERK", DENSE_PERK)
    if [d for t, d in fields if t in ("DATA", "EPFD")][1:] != [bytes((124, 3, 1)), struct.pack("<f", 0.5)]:
        raise SystemExit("FAIL: Dense's perk is not as expected")
    words = {"EDID": b"PAXSapperBlanketPerk\0", "FULL": b"Blast Blanket\0", "DESC": b"Explosions hurt less.\0"}
    perk = record("PERK", BLANKET_PERK, b"".join(sub(t, words.get(t, d)) for t, d in fields))
    data, friend = bytearray(dict(vanilla("MGEF", DENSE_EFFECT))["DATA"]), dict(vanilla("MGEF", FRIEND_EFFECT))["DATA"]
    if struct.unpack_from("<I", data, 136)[0] != DENSE_PERK or struct.unpack_from("<I", data, 80)[0] != 0 or struct.unpack_from("<I", friend, 80)[0] != 1:
        raise SystemExit("FAIL: Dense's effect is not as expected")
    data[:4], data[80:84] = friend[:4], friend[80:84]           # cast for a time, not worn
    struct.pack_into("<I", data, 136, BLANKET_PERK)
    effect = record("MGEF", BLANKET_EFFECT, b"".join([
        text("EDID", "PAXSapperBlanketEffect"), text("FULL", "Blast Blanket"), sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    spell = record("SPEL", BLANKET_SPELL, b"".join([
        text("EDID", "PAXSapperBlanket"), sub("OBND", bytes(12)), text("FULL", "Blast Blanket"), sub("SPIT", dict(vanilla("SPEL", PLAIN_SPELL))["SPIT"]),
        u32("EFID", BLANKET_EFFECT), sub("EFIT", struct.pack("<fII", 1.0, 0, BLANKET_SECONDS))]))
    return [("PERK", [perk]), ("MGEF", [effect]), ("SPEL", [spell])]


def worn():
    """The scripts of the left leg and the right arm, and the left arm's reload (Scrappy's effect at our size), each on its piece's worn enchantment."""
    drop, dropped = sentry.scripted(DROP_EFFECT, DROP_ENCH, "PAXSapperDrop", "PAX:SapperDrop", "Dead Drop")
    cover, covered = sentry.scripted(COVER_EFFECT, COVER_ENCH, "PAXSapperCover", "PAX:SapperBlanket", "Blast Blanket")
    reload = record("ENCH", RELOAD_ENCH, b"".join([
        text("EDID", "PAXSapperReloadEnch"), sub("OBND", bytes(12)), text("FULL", "Quick Hands"), sub("ENIT", dict(vanilla("ENCH", sentry.WORN_ENIT))["ENIT"]),
        u32("EFID", RELOAD_EFFECT), sub("EFIT", struct.pack("<fII", RELOAD, 0, 0))]))
    return [("MGEF", [drop, cover]), ("ENCH", [dropped, covered, reload])]


def form_list(form, edid, forms):
    return record("FLST", form, b"".join([text("EDID", edid)] + [u32("LNAM", f) for f in forms]))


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
    return [("MGEF", [effect]), ("ENCH", [worn]), ("FLST", [form_list(HAZARDS, "PAXSapperHazards", hazards())])]


def piece(vanilla_piece, vanilla_model, part):
    """One piece: its model mod, the armor and its recipe (as kaiju.piece)."""
    edid, own_mod, armor, recipe, model, misc, priced, worn_ench, extras = PIECES[part]
    words = TEXT[part]
    mod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", words["name"]), text("DESC", ""),
                                            text("MODL", "PAX\\Armor\\%s.nif" % model), sub("DATA", dict(vanilla("OMOD", vanilla_model))["DATA"])]))
    mods = [own_mod if m == vanilla_model else m for m in includes(vanilla_piece, vanilla_model) if m in OMODS]
    if mods.count(own_mod) != 1 or len(LINING_A.intersection(mods)) != 1 or mods.count(MISC_NULL) != 1:
        raise SystemExit("FAIL: %s: no model, lining or empty Misc slot to swap" % edid)
    lining = LINING[part]
    mods = [lining if m in LINING_A else misc or m if m == MISC_NULL else m for m in mods]
    combination = struct.pack("<II", len(mods), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0) + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in mods)
    body, named = [], False
    for tag, data in vanilla("ARMO", vanilla_piece):
        if tag == "EITM":
            raise SystemExit("FAIL: the vanilla piece for %s already wears an enchantment" % edid)
        if tag == "FULL" and not named:                    # later ones name the lining choices
            named = True
            body.append(text("FULL", words["name"]))
            if worn_ench:
                body.append(u32("EITM", worn_ench))
        elif tag in ("EDID", "DESC"):
            body.append(text(tag, edid if tag == "EDID" else words["description"]))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", NAMING))
        elif tag == "KWDA":                                # no mod-association keywords but T-45 and Material, which materials.py then takes away
            keys = [k for k, in struct.iter_unpack("<I", data) if k not in MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    total, perks = mod_costs({LINING[part], *priced})
    for item, n in extras:
        total[item] = total.get(item, 0) + n
    if part == "torso":
        checks = sentry.perk_checks(perks, edid)           # Armorer 2, from the lining, and Medic 2 (sentry.ADD_PERK), level 18
    else:
        any_check = next(iter(perks.values()))
        checks = [any_check[:12] + struct.pack("<I", perk) + any_check[16:] for perk in PERKS[part]]
    if len(checks) > 2:
        raise SystemExit("FAIL: %s asks for %d perks, the station lists two" % (edid, len(checks)))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in [(vanilla_piece, 1)] + sorted(total.items()))),
        text("DESC", TEXT["general"]["recipe"]), u32("CNAM", armor), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", d) for d in checks]))
    return mod, record("ARMO", armor, b"".join(body)), cobj


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(p[1], p[2], p[6]) for p in T45]
    word = TEXT["general"]["word"]
    return worn() + sight() + blanket() + [
        ("OMOD", [m[0] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
        ("INNR", [naming(NAMING, "PAXSapperTorsoNaming", {"T-45": word, "T-45d": word}, mod_words=False)])]      # Lining D reads "T-45d"
