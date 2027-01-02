#!/usr/bin/env python3
"""The Cherry Bomb T-51 set's records, for build_plugin.py: six craftable pieces, their mods and recipes. Standard library.

Each piece is a copy of a vanilla T-51 piece with our model (models/writecherrybomb.py, writebowl.py: PAX\\Armor\\CherryBomb*.nif),
the matching name ("T-51" reads "Cherry Bomb") and a default combination of vanilla mods, made to be fixed:
  - the Misc mod replaces the null placeholder: legs Overdrive Servos, arms Optimized Servos
    (a copy of the leg mod's record with the arms' target keywords, `CLONES`) and helmet Rad Scrubbers;
    the torso keeps the null one, and its launchers run from its worn enchantment (`launcher`, papyrus/PAX/CherryLauncher.psc);
  - Lining C replaces Lining A (+40 DR and +40 ER a piece);
  - every "ma_" keyword except T-51 and Material is removed from the piece, so the workbench offers no Misc, lining or
    model swap and keeps paint (the paint cannot change the cherry red; materials.py then takes it away).
Recipes sit on the PAX tab and use up the matching T-51 piece, the vanilla recipes of its mod and Lining C, and one car part.
Lessons: Alexandria fo4-modular-armor-mods, "Fixed mods on a piece". Ids are fixed and never reused (the test mod's low digits, kept; the file's high byte moved from 01 to 02 when the Nuka-World master was added).
"""
import struct

import esp
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, attached_script, naming, record, script_effect, sub, text, u32

TEXT = settext.read_text("cherrybomb")

# Per piece: the vanilla piece and its model mod, our four ids (model mod, piece, recipe, naming rules; our plugin
# has four masters, Fallout4.esm, DLCNukaWorld.esm, DLCCoast.esm and DLCRobot.esm, so ids read 04xxxxxx), editor id, name, model, description, and for the helmet an addon.
PIECES = ((0x00140C51, 0x001739BC, (0x04000900, 0x04000901, 0x04000902, 0x04000903), "PAXCherryBombTorso",
           TEXT["torso"]["name"], r"PAX\Armor\CherryBombTorso.nif",
           TEXT["torso"]["description"]),
          (0x00140C4C, 0x001739BE, (0x04000904, 0x04000905, 0x04000906, 0x04000907), "PAXCherryBombArmLeft",
           TEXT["left arm"]["name"], r"PAX\Armor\CherryBombLeftArm.nif",
           TEXT["left arm"]["description"]),
          (0x00140C4D, 0x001739C0, (0x04000908, 0x04000909, 0x0400090A, 0x0400090B), "PAXCherryBombArmRight",
           TEXT["right arm"]["name"], r"PAX\Armor\CherryBombRightArm.nif",
           TEXT["right arm"]["description"]),
          (0x00140C4F, 0x001739BF, (0x0400090C, 0x0400090D, 0x0400090E, 0x0400090F), "PAXCherryBombLegLeft",
           TEXT["left leg"]["name"], r"PAX\Armor\CherryBombLeftLeg.nif",
           TEXT["left leg"]["description"]),
          (0x00140C50, 0x001739C1, (0x04000910, 0x04000911, 0x04000912, 0x04000913), "PAXCherryBombLegRight",
           TEXT["right leg"]["name"], r"PAX\Armor\CherryBombRightLeg.nif",
           TEXT["right leg"]["description"]),
          # The bowl helmet: the Nuka-Girl glass bowl and collar on the suit's head bone (models/writebowl.py), and an addon
          # that leaves the hair and head slots free (46 headband, 50 and 52 only), so the player's head shows inside it.
          (0x00140C4E, 0x001739BD, (0x04000914, 0x04000915, 0x04000916, 0x04000917), "PAXCherryBombHelmet",
           TEXT["helmet"]["name"], r"PAX\Armor\CherryBombHelmet.nif",
           TEXT["helmet"]["description"], 0x04000918))        # lamps=0x04000919 builds the two-lamp model mod: only one light spawned
HELMET_SLOTS = 0x00510000     # biped slots 46, 50, 52: not 30, 31 (hair), 32 (head), 47 to 49 (eyes, beard, mouth)



KEEP_KEYWORDS = {0x18DFC8, 0x18DFCB}                      # ma_PA_T51, ma_PA_Material: paint needs only these
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"})
                if dict(r).get("EDID", b"").startswith(b"ma_") and f not in KEEP_KEYWORDS}
MISC_NULL = 0x77D3A                                       # PA_Misc_Null: the "No Misc Mod" placeholder
# Lining C in place of Lining A (vanilla ids): torso, leg, helmet, arm.
LINING = {0x77D9D: 0x179D35, 0x77D9C: 0x179D3E, 0x77D45: 0x179D38, 0x77D44: 0x179D3B}
# The Misc mod of each piece. The leg mods have no arm or helmet version, but every Misc mod shares one attach point
# (0x17DAA7) and differs in the target keywords (MNAM): our id: (vanilla mod to copy, vanilla mod whose target keywords
# it takes, name, description).
# Ids 0x04000920 (Kinetic Servos for the arms) and 0x04000921 (Optimized Servos for the helmet) are retired (owner, 2027-01-01).
CLONES = {0x040009DD: (0x17A5B8, 0x17A5A6, "Optimized Servos", "Reduces Action Point cost for sprinting.")}
SLOT = {"PAXCherryBombLegLeft": 0x1D024E, "PAXCherryBombLegRight": 0x1D024E,        # Overdrive Servos
        "PAXCherryBombArmLeft": 0x040009DD, "PAXCherryBombArmRight": 0x040009DD,    # Optimized Servos, arm copy
        "PAXCherryBombHelmet": 0x1CFEB2,                                            # Rad Scrubbers, the T-51 helmet's own; covers Nuka Cherry too
        "PAXCherryBombTorso": MISC_NULL}                                            # the launchers are its one thing
COST = {"PAXCherryBombTorso": 0x1D0331}                   # the launchers cost the materials of the Kinetic Dynamo they replaced,
TORSO_SCIENCE = 0x000264DA                                # but ask Science 2, not its Science 4 (owner, 2027-01-01)
# The torso's launchers: a script effect on its worn enchantment. Ids 0x04000A82 and 0x04000A83 (the drink as spells) are retired.
LAUNCHER_EFFECT, LAUNCHER_ENCH = 0x04000A80, 0x04000A81
# The launchers' weapon (the sentry's launcher), its projectile (the small missile of the sentry's cluster shell, slower so that it comes down sooner)
# and the spell the player hurts each enemy caught with (CherryFlareHit.psc), so that kills give XP. Ids 0x04000A84 and 0x04000A85 (a faster missile, for a line ahead) are retired.
CREDIT, FLARE, FLARE_SHOT = 0x04000A86, 0x04000A87, 0x04000A88
CHILD_SPEED, FLARE_SPEED = 1000.0, 800.0
# The flares' blast: a copy of the sentry's cherry explosion that does no damage itself, but carries an enchantment whose script has the player do the same damage,
# only to whoever is hostile to the player, so the wearer, companions and settlers are spared (owner, 2026-12-24).
FLARE_BLAST, FLARE_HURT, FLARE_HIT = 0x04000A89, 0x04000A8A, 0x04000A8B
CHERRY_BLAST, BLAST_DAMAGE = 0x010505EA, 20.0             # DLC04SentryShoulderCherryExplosion
# Standing or walking: a shell from each tube goes straight up, bursts near the top of its climb, and its small bombs float down (owner, 2026-12-25).
SHELL, SHELL_SHOT, SHELL_BURST, FIZZ_SHOT, FLARE_LIGHT = 0x04000A8C, 0x04000A8D, 0x04000A8E, 0x04000A8F, 0x04000A90
CLUSTER_BURST, MISSILE_LIGHT = 0x010213A9, 0x21635B       # DLC04SentryShoulderClusterExplosionChild; FXMissileLightSmall
SHELL_SPEED, SHELL_FUSE = 450.0, 0.15                     # bursts about 3 m up, just over the tubes (worked out; 6 and 4 m hid the small ones); vanilla 1700 and 0.8
FIZZ_SPEED, FIZZ_GRAVITY = 350.0, 1.0                     # vanilla 1000 and 2.0
FIZZ_CONE, FIZZ_COUNT = 75.0, 8                           # wide, so they fly out where the wearer can see them; vanilla 30 and 5
GRENADE_ENCH = 0x2458BF                                   # EnchPlasmaGrenadeEnergyDmg: how vanilla puts an effect on an explosion
HOSTILE_TO_PLAYER = struct.pack("<B3xfH2x5I", 0, 1.0, 719, 0x14, 0, 0, 0, 0xFFFFFFFF)      # IsHostileToActor(PlayerRef) == 1, asked of whoever is caught
DOG_BITE, DAMAGE_CONTACT = 0x1D4AB8, 0x1A03FD             # PerkDogmeatBleedingDmg, a one-effect hostile spell, and its effect DamageHealthContact
SENTRY_LAUNCHER, CLUSTER, CLUSTER_CHILD = 0x010213A5, 0x010213A7, 0x010213A8      # DLCNukaWorld.esm, our second master, so its ids read the same here
PROJECTILE_AT = 29                                        # offset of the projectile in a weapon's FNAM
WORN_ENIT = 0x00245BDE                                    # the vanilla worn enchantment whose settings ours copies
LINING_C = set(LINING.values())

# What a piece costs (owner, 2026-12-13): the T-51 piece, the vanilla recipes of its mod and of Lining C, and one
# car part: torso coolant caps, helmet nuclear material, arms connecting rods, legs hubcaps (paid in materials since
# 2026-12-27, build_plugin.plain_materials). The torso also takes three Nuka-Cherries (owner, 2026-12-27). The craft screen
# lists only two perks: the mod's Science perk and Armorer 1 (Lining C asks Science 1 and Armorer 1).
COOLANT_CAP, CONNECTING_ROD, HUBCAP, NUCLEAR, NUKA_CHERRY = 0x000E1FF0, 0x000E1FF7, 0x0007E941, 0x0001FAB3, 0x00048360
EXTRAS = {"PAXCherryBombTorso": ((COOLANT_CAP, 2), (NUKA_CHERRY, 3)), "PAXCherryBombHelmet": ((NUCLEAR, 3),),
          "PAXCherryBombArmLeft": ((CONNECTING_ROD, 2),), "PAXCherryBombArmRight": ((CONNECTING_ROD, 2),),
          "PAXCherryBombLegLeft": ((HUBCAP, 1),), "PAXCherryBombLegRight": ((HUBCAP, 1),)}
ARMORER_1 = 0x0004B254


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def includes(torso, model_mod):
    """The default combination's mods: every number in it that names a vanilla mod, in order."""
    omods = {formid for _, formid, _ in esp.records(str(GAME), {"OMOD"})}
    data = next(d for t, d in vanilla("ARMO", torso) if t == "OBTS")
    found, at = [struct.unpack_from("<I", data, 16)[0]], 20
    while at + 4 <= len(data):
        n = struct.unpack_from("<I", data, at)[0]
        if n in omods:
            found.append(n)
            at += 4
        else:
            at += 1
    if model_mod not in found:
        raise SystemExit("FAIL: the model mod is not in the default combination: %s" % [hex(i) for i in found])
    return found


def mod_costs(mods):
    """Summed components and the perk checks (raw CTDA by perk) of the vanilla recipes for these mods."""
    total, perks = {}, {}
    for _, formid, fields in esp.records(str(GAME), {"COBJ"}):
        for tag, data in fields:
            if tag == "CNAM" and len(data) == 4 and struct.unpack("<I", data)[0] in mods:
                for tag2, d2 in fields:
                    if tag2 == "FVPA":
                        for item, n in struct.iter_unpack("<II", d2):
                            total[item] = total.get(item, 0) + n
                    elif tag2 == "CTDA":
                        perks[struct.unpack_from("<I", d2, 12)[0]] = d2
    return total, perks


def piece(torso, model_mod, ids, edid, name, model, desc, addon=None, words=TEXT["general"]):
    OMOD_ID, ARMO_ID, COBJ_ID, INNR_ID = ids
    mod = dict(vanilla("OMOD", model_mod))
    mods = [record("OMOD", OMOD_ID, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                              text("MODL", model), sub("DATA", mod["DATA"])]))]
    misc = SLOT[edid]
    if misc in CLONES:                          # our own copy of a leg mod for this piece (one record shared by both arms)
        source, like, label, about = CLONES[misc]
        if misc not in CLONED:
            CLONED.add(misc)
            mods.append(record("OMOD", misc, b"".join(
                [text("EDID", "PAXCherryBombMod%X" % (misc & 0xFFF)), text("FULL", label), text("DESC", about),
                 sub("DATA", dict(vanilla("OMOD", source))["DATA"]), sub("MNAM", dict(vanilla("OMOD", like))["MNAM"])])))
    else:
        source = COST.get(edid, misc)
    included = [OMOD_ID if m == model_mod else m for m in includes(torso, model_mod)]
    if len([m for m in included if m in LINING]) != 1 or MISC_NULL not in included:
        raise SystemExit("FAIL: %s needs one Lining_A and the Misc null in its default combination: %s"
                         % (edid, [hex(i) for i in included]))
    included = [misc if m == MISC_NULL else LINING.get(m, m) for m in included]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", torso):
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
        elif addon and tag == "MODL":
            body.append(u32("MODL", addon))
        elif addon and tag == "BOD2":
            body.append(sub("BOD2", struct.pack("<I", HELMET_SLOTS)))
        elif tag == "KWDA":                     # no mod-association keywords but T-51 and Material: nothing to swap but paint (which materials.py then takes away)
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]      # the count has to match the shortened list
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    if edid == "PAXCherryBombTorso":
        body.append(u32("EITM", LAUNCHER_ENCH))
    arma = None
    if addon:                                   # our own addon (a copy of the vanilla one) with the head slots free
        arma = record("ARMA", addon, b"".join(
            text("EDID", edid + "Addon") if t == "EDID" else sub("BOD2", struct.pack("<I", HELMET_SLOTS)) if t == "BOD2"
            else sub(t, d) for t, d in vanilla("ARMA", struct.unpack("<I", dict(vanilla("ARMO", torso))["MODL"])[0])))
    armo = record("ARMO", ARMO_ID, b"".join(body))
    lining = next(m for m in included if m in LINING_C)
    total, perks = mod_costs({source, lining})
    for item, n in EXTRAS[edid]:
        total[item] = total.get(item, 0) + n
    science = max((k for k in perks if k != ARMORER_1), default=None)
    if edid == "PAXCherryBombTorso":            # the same check, for another perk
        perks[TORSO_SCIENCE] = perks[science][:12] + struct.pack("<I", TORSO_SCIENCE) + perks[science][16:]
        science = TORSO_SCIENCE
    parts = [(torso, 1)] + sorted(total.items())
    cobj = record("COBJ", COBJ_ID, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in parts)),
        text("DESC", words["recipe"]),
        u32("CNAM", ARMO_ID), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", perks[k]) for k in (science, ARMORER_1) if k in perks]))
    return mods, armo, cobj, naming(INNR_ID, edid + "Naming", {"T-51": words["word"], "T-51c": words["word"]}, mod_words=False), arma


def nuka_record(kind, form):
    return next(f for _, i, f in esp.records(str(GAME.parent / "DLCNukaWorld.esm"), {kind}) if i == form)


def missile(shot_id, edid, source, model, was, gravity, speed, blast, fuse=None):
    """A copy of one of the sentry's cluster projectiles: our white model and light, gravity, speed and explosion, and the time to its burst.
    was: the vanilla (gravity, speed, explosion), to be sure of the places."""
    shot = []
    for tag, data in nuka_record("PROJ", source):
        if tag in ("DEST", "DSTD", "DSTF"):     # the shell can be shot down, with a vanilla blast that would hurt anyone: ours cannot
            continue
        if tag == "EDID":
            data = edid.encode() + b"Shot\0"
        elif tag == "MODL":
            data = b"PAX\\Effects\\" + model + b"\0"
        elif tag == "DNAM":                     # flags and type, gravity, speed, range, light, muzzle light, proximity, timer, explosion
            if struct.unpack_from("<2f", data, 4) + struct.unpack_from("<I", data, 32) != was:
                raise SystemExit("FAIL: %s: the projectile's settings are not where expected" % edid)
            data = bytearray(data)
            struct.pack_into("<2f", data, 4, gravity, speed)
            struct.pack_into("<I", data, 16, FLARE_LIGHT)
            struct.pack_into("<I", data, 32, blast)
            if fuse:
                struct.pack_into("<f", data, 28, fuse)
            data = bytes(data)
        shot.append(sub(tag, data))
    return record("PROJ", shot_id, b"".join(shot))


def shooter(weapon_id, shot_id, edid):
    """A weapon for the launcher script: the sentry's launcher, firing our projectile."""
    weapon = []
    for tag, data in nuka_record("WEAP", SENTRY_LAUNCHER):
        if tag == "EDID":
            data = edid.encode() + b"\0"
        elif tag == "DESC":                     # the master's texts are string table numbers
            data = b"\0"
        elif tag == "FNAM":
            if struct.unpack_from("<I", data, PROJECTILE_AT)[0] != CLUSTER:
                raise SystemExit("FAIL: the sentry launcher's projectile is not where expected")
            data = data[:PROJECTILE_AT] + struct.pack("<I", shot_id) + data[PROJECTILE_AT + 4:]
        weapon.append(sub(tag, data))
    return record("WEAP", weapon_id, b"".join(weapon))


def shots():
    """The flares for a sprint; the shell that goes straight up and bursts into five slower, floating ones; and their white light."""
    small, big = (2.0, CHILD_SPEED, CHERRY_BLAST), (2.5, 1700.0, CLUSTER_BURST)
    burst = []
    for tag, data in nuka_record("EXPL", CLUSTER_BURST):
        if tag == "EDID":
            data = b"PAXCherryShellBurst\0"
        elif tag == "DATA":                     # what it throws, and at the end the cone in degrees and the number
            if struct.unpack_from("<I", data, 20)[0] != CLUSTER_CHILD or struct.unpack_from("<fI", data, 76) != (30.0, 5):
                raise SystemExit("FAIL: the shell's burst is not laid out as expected")
            data = data[:20] + struct.pack("<I", FIZZ_SHOT) + data[24:76] + struct.pack("<fI", FIZZ_CONE, FIZZ_COUNT)
        burst.append(sub(tag, data))
    light = []
    for tag, data in vanilla("LIGH", MISSILE_LIGHT):
        if tag == "EDID":
            data = b"PAXCherryFlareLight\0"
        elif tag == "DATA":                     # time, radius, colour
            if data[8:11] != bytes((250, 193, 75)):
                raise SystemExit("FAIL: the missile light's colour is not where expected")
            data = data[:8] + bytes((255, 248, 240)) + data[11:]
        light.append(sub(tag, data))
    return [("LIGH", [record("LIGH", FLARE_LIGHT, b"".join(light))]), ("EXPL", [record("EXPL", SHELL_BURST, b"".join(burst))]),
            ("WEAP", [shooter(FLARE, FLARE_SHOT, "PAXCherryFlare"), shooter(SHELL, SHELL_SHOT, "PAXCherryShell")]),
            ("PROJ", [missile(FLARE_SHOT, "PAXCherryFlare", CLUSTER_CHILD, b"CherryFlare.nif", small, 2.0, FLARE_SPEED, FLARE_BLAST),
                      missile(SHELL_SHOT, "PAXCherryShell", CLUSTER, b"CherryShell.nif", big, 2.5, SHELL_SPEED, SHELL_BURST, SHELL_FUSE),
                      missile(FIZZ_SHOT, "PAXCherryFizz", CLUSTER_CHILD, b"CherryFlare.nif", small, FIZZ_GRAVITY, FIZZ_SPEED, FLARE_BLAST)])]


def friendly_blast():
    """The flares' explosion, the enchantment it carries, and that enchantment's script effect."""
    data = bytearray(dict(vanilla("MGEF", DAMAGE_CONTACT))["DATA"])                 # on contact, at once: as the damage effect, but running a script
    if struct.unpack_from("<2I", data, 64) != (0, 0x2D4) or struct.unpack_from("<2I", data, 80) != (1, 1):
        raise SystemExit("FAIL: the damage effect is not laid out as expected")
    struct.pack_into("<I", data, 0, 0xE00)                                          # no duration, magnitude or area; not hostile in itself
    struct.pack_into("<2I", data, 64, 1, 0xFFFFFFFF)                                # the script archetype, no actor value
    hit = record("MGEF", FLARE_HIT, b"".join([
        text("EDID", "PAXCherryFlareHitEffect"), attached_script("PAX:CherryFlareHit"), text("FULL", "Nuka Cherry Launchers"),
        sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    hurt = record("ENCH", FLARE_HURT, b"".join([
        text("EDID", "PAXCherryFlareHurt"), sub("OBND", bytes(12)), sub("ENIT", dict(vanilla("ENCH", GRENADE_ENCH))["ENIT"]),
        u32("EFID", FLARE_HIT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0)), sub("CTDA", HOSTILE_TO_PLAYER)]))
    body = []
    for tag, data in next(f for _, i, f in esp.records(str(GAME.parent / "DLCNukaWorld.esm"), {"EXPL"}) if i == CHERRY_BLAST):
        if tag == "EDID":
            data = b"PAXCherryFlareBlast\0"
        elif tag == "MNAM":                     # the enchantment goes before it, as in vanilla's grenades
            body.append(u32("EITM", FLARE_HURT))
        elif tag == "DATA":
            if struct.unpack_from("<f", data, 28)[0] != BLAST_DAMAGE:
                raise SystemExit("FAIL: the cherry explosion's damage is not where expected")
            data = data[:28] + struct.pack("<f", 0.0) + data[32:]
        body.append(sub(tag, data))
    return record("EXPL", FLARE_BLAST, b"".join(body)), hurt, hit


def launcher():
    """The launchers' groups: the script effect, the torso's worn enchantment that carries it, the weapon with its projectile, and the credit spell."""
    effect = script_effect(LAUNCHER_EFFECT, "PAXCherryLauncherEffect", "PAX:CherryLauncher", "Nuka Cherry Launchers")
    ench = record("ENCH", LAUNCHER_ENCH, b"".join([
        text("EDID", "PAXCherryLauncherEnch"), sub("OBND", bytes(12)), text("FULL", "Nuka Cherry Launchers"),
        sub("ENIT", dict(vanilla("ENCH", WORN_ENIT))["ENIT"]), u32("EFID", LAUNCHER_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    bite = vanilla("SPEL", DOG_BITE)
    if [struct.unpack("<I", d)[0] for t, d in bite if t == "EFID"] != [DAMAGE_CONTACT]:
        raise SystemExit("FAIL: the damage spell is not as expected")
    words = {"EDID": b"PAXCherryCredit\0", "FULL": b"Nuka Cherry Launchers\0", "DESC": b"\0", "EFIT": struct.pack("<fII", BLAST_DAMAGE, 0, 0)}
    credit = record("SPEL", CREDIT, b"".join(sub(t, words.get(t, d)) for t, d in bite))
    blast, hurt, hit = friendly_blast()
    return [("MGEF", [effect, hit]), ("ENCH", [ench, hurt]), ("EXPL", [blast]), ("SPEL", [credit])]


CLONED = set()


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    CLONED.clear()
    made = [piece(*p) for p in PIECES]
    return launcher() + shots() + [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("OMOD", [o for m in made for o in m[0]]), ("ARMA", [m[4] for m in made if m[4]])]
