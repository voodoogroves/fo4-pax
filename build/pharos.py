"""The Pharos T-51 set's records, for build_plugin.py: six craftable pieces, their locked mods, effects and recipes (docs/pharos/sheet.md). Standard library.

Each piece is a copy of a vanilla T-51 piece with our model (models/writepharossuit.py: PAX\\Armor\\Pharos*.nif), the matching name ("T-51" reads "Pharos") and one
default combination of mods, locked the usual way (build/berserker.py): Lining E, one Misc mod, the null material, and nothing to swap at the workbench but paint.

The torso's flash: a block or a gun bash (papyrus/PAX/PharosFlash.psc, on Defend) sends a shell from each launcher tube. Each bursts about 5 m ahead, 30 degrees to its own
side, in a white flash with no damage and no push. As with Cherry Bomb's flares, the blast carries an enchantment that only reaches those hostile to the player;
its script (PharosFlashHit.psc) has the player stagger each one, so settlers and companions are left alone. The same worn enchantment holds the Medic Pump's effect.
The helmet's beacon: every few seconds PharosBeacon.psc gives everyone near who is not hostile a short resistance spell, so it lasts as long as they stay near.
The beacon's light: our own light, light node (ADDN) and lamp model, as each vanilla lamp color has its own, so no vanilla record changes. The lamp hangs on the
helmet (a light node only works in a headlamp model) and shines from the lantern, whose pole is part of the torso (models/writepharos.py), between the launchers.
Recon Sensors: vanilla only asks whether the player has the effect (AliasTargetingScopeScript), so the left arm wears the vanilla enchantment as it is.
Sensor Array is a plain Perception mod for helmets: the right arm has our copy with an arm's target keywords. Both legs hold the vanilla Calibrated Shocks.
The flash's model is ours too: models/writeflash.py, the pulse grenade's without the electricity.
Ids: Pharos's block, 0x03000A20 to 0x03000A5F; never reused. Retired: 0x03000A2E, 0x03000A37 and 0x03000A38 (the torso test's second length).
"""
import struct

import cherrybomb
import sentry
import settext
from build_plugin import CHEMLAB, PAX_CATEGORY, attached_script, naming, record, script_effect, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("pharos")

FLASH_EFFECT, FLASH_ENCH, FLASH_GUN, FLASH_SHOT = 0x03000A20, 0x03000A21, 0x03000A22, 0x03000A23
FLASH_BLAST, BLAST_ENCH, HIT_EFFECT, STAGGER = 0x03000A24, 0x03000A25, 0x03000A26, 0x03000A27
FLASH_LIGHT, FLASH_SCREEN = 0x03000A28, 0x03000A29
BEACON_LIGHT, BEACON_NODE, LAMP_MOD, TORSO_MOD = 0x03000A2A, 0x03000A2B, 0x03000A2C, 0x03000A2D
NAMING, SENSOR_ARM = 0x03000A34, 0x03000A44                 # one set of naming rules for all six; Sensor Array for an arm
BEACON_EFFECT, BEACON_ENCH, BEACON_SPELL = 0x03000A45, 0x03000A46, 0x03000A47
HELMET_ADDON, VANILLA_ADDON = 0x03000A48, 0x140C48
# The helmet leaves the whole head free, hair too, as Cherry Bomb's bowl does: the grille shows it. With the T-51's slots there was no head in it, and with
# only the hair hidden the wearer was bald (owner, both 2026-12-25).
HELMET_SLOTS = cherrybomb.HELMET_SLOTS
BEACON_INDEX = 3520                                        # the number in PharosLamp.nif's light node; vanilla's end at 283
HEADLAMP_LIGHT, HEADLAMP_NODE, T51_LAMP, T51_TORSO = 0x13A141, 0x176D86, 0x16B6E6, 0x1739BC
FLICKER = (0.333, 0.25, 0.5)                               # the light's: speed, strength, wobble. The game's candles use 0.333, 0.45, 0.5; ours reaches seven times as far
BEACON_RADIUS, AMBER = 1800, (255, 190, 100)               # as the wide lamp test, played 2026-12-23
RECON_ENCH, MEDIC_ENCH = 0x185922, 0x7C716                 # EnchReconScopeEquipped, EnchPA_MedicPump
RECON, SENSOR, SHOCKS, MEDIC = 0x183586, 0x1CFEAE, 0x17A5B2, 0x1D0328      # the T-51's own mods: what the recipes ask for, and the legs' mod
ARM_LIKE = 0x17A5A6                                        # an arm mod, for its target keywords
BEACON_RESIST, BEACON_SECONDS = 50.0, 8                    # damage and energy each (proposed); lasts a little longer than the script's 5 seconds between rounds
RESIST_DAMAGE, RESIST_ENERGY, PLAIN_SPELL = 0x36940, 0x22699F, 0x1FE6AE      # FortifyDamageResist, FortifyResistEnergyFood; the spell whose settings Berserker's cry copies too

# section of text.md, editor id, vanilla piece, its model mod, ours, piece, recipe, model, Lining E (+80 damage, +80 energy), Misc mod, whose recipe the mod costs, worn enchantment
PIECES = (("torso", "PAXPharosTorso", 0x140C51, T51_TORSO, TORSO_MOD, 0x03000A30, 0x03000A31, "PharosTorso", 0x179D37, None, MEDIC, FLASH_ENCH),
          ("left arm", "PAXPharosArmLeft", 0x140C4C, 0x1739BE, 0x03000A3F, 0x03000A32, 0x03000A33, "PharosLeftArm", 0x179D3D, None, RECON, RECON_ENCH),
          ("right arm", "PAXPharosArmRight", 0x140C4D, 0x1739C0, 0x03000A40, 0x03000A39, 0x03000A3A, "PharosRightArm", 0x179D3D, SENSOR_ARM, SENSOR, None),
          ("left leg", "PAXPharosLegLeft", 0x140C4F, 0x1739BF, 0x03000A41, 0x03000A3B, 0x03000A3C, "PharosLeftLeg", 0x179D40, SHOCKS, SHOCKS, None),
          ("right leg", "PAXPharosLegRight", 0x140C50, 0x1739C1, 0x03000A42, 0x03000A3D, 0x03000A3E, "PharosRightLeg", 0x179D40, SHOCKS, SHOCKS, None),
          ("helmet", "PAXPharosHelmet", 0x140C4E, 0x1739BD, 0x03000A43, 0x03000A35, 0x03000A36, "PharosHelmet", 0x179D3A, None, None, BEACON_ENCH))
ORANGE_MENTATS = 0x518C5                                     # +5 Perception: his special ingredient (owner, 2026-12-28), on the arm that raises Perception
CONDENSED_FOG = 0x0203A2D1                                   # Far Harbor's, our third master (0103A2D1 in its own file): a token on the helmet, whose beacon is the Fog Condenser (owner, 2026-12-29)
LANTERN, LIGHT_BULB, CAMERA, MAGNIFIER, MICROSCOPE = 0x96A21, 0x5A0D3, 0x59A83, 0x11DA13, 0x59AEB
COPPER, LEAD = 0x1fa9c, 0x1faad                             # components
# The odd parts (proposed): a camera flash for each tube, a lantern for the beacon, lenses for the arms, copper pipe and lead for the anchor
EXTRAS = {"torso": ((CAMERA, 2), (LIGHT_BULB, 3)), "helmet": ((LANTERN, 1), (cherrybomb.NUCLEAR, 3), (CONDENSED_FOG, 1)), "left arm": ((MAGNIFIER, 1),), "right arm": ((ORANGE_MENTATS, 1), (MICROSCOPE, 1)),
          "left leg": ((COPPER, 5),), "right leg": ((LEAD, 5),)}

PULSE_BLAST, GRENADE_LIGHT, SCREEN = 0x15B07E, 0xD8F99, 0x64C26      # pulseGrenadeExplosion, ExplosionLightGrenadeWhite, ExplosionFlash
PERK_STAGGER, STAGGER_EFFECT = 0x1D33D6, 0x1A03FB
SHOT_SPEED, SHOT_FUSE = 1400.0, 0.26                       # bursts 364 units out: PharosFlash.psc aims for that distance
BLAST_RADIUS = 500.0                                       # 7 m, a frag grenade's; Cherry Bomb's is 125
STAGGER_POWER = 4.0                                        # vanilla's staggering legendary weapon; the perks use 2
LIGHT_RADIUS, LIGHT_POWER = 1400, 12.0                     # vanilla 300 and 5
LIGHT_COLOR = (255, 246, 224)                              # warm white, a lighthouse's
SCREEN_WHITE, SCREEN_TIME, SCREEN_RADIUS = 0.5, 0.6, 1500.0      # how white the screen goes (0 to 1), for how long, and from how far


def flash_light():
    out = []
    for tag, data in vanilla("LIGH", GRENADE_LIGHT):
        if tag == "EDID":
            data = b"PAXPharosFlashLight\0"
        elif tag == "DATA":                                # time, radius, color
            if struct.unpack_from("<I", data, 4)[0] != 300 or data[8:11] != b"\xff\xff\xff":
                raise SystemExit("FAIL: the grenade light is not laid out as expected")
            data = data[:4] + struct.pack("<I", LIGHT_RADIUS) + bytes(LIGHT_COLOR) + data[11:]
        elif tag == "FNAM":
            data = struct.pack("<f", LIGHT_POWER)
        out.append(sub(tag, data))
    return record("LIGH", FLASH_LIGHT, b"".join(out))


def screen_flash():
    """Vanilla's explosion flash, but white instead of orange: the fade colour starts part white and clears; the tint is switched off."""
    white = (0.0, 1.0, 1.0, 1.0, SCREEN_WHITE, 1.0, 1.0, 1.0, 1.0, 0.0)      # time, red, green, blue, strength; twice
    clear = (0.0, 1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0, 0.0)
    out = []
    for tag, data in vanilla("IMAD", SCREEN):
        if tag == "EDID":
            data = b"PAXPharosFlashScreen\0"
        elif tag == "DNAM":
            data = data[:4] + struct.pack("<f", SCREEN_TIME) + data[8:]
        elif tag in ("NAM3", "TNAM"):
            if len(data) != 40:
                raise SystemExit("FAIL: the screen flash is not laid out as expected")
            data = struct.pack("<10f", *(white if tag == "NAM3" else clear))
        out.append(sub(tag, data))
    return record("IMAD", FLASH_SCREEN, b"".join(out))


def blast():
    """The pulse grenade's blast (it does no damage of its own) without its push, its stagger for everyone or its robot damage; with our light, white-out and enchantment."""
    out = []
    for tag, data in vanilla("EXPL", PULSE_BLAST):
        if tag == "EDID":
            data = b"PAXPharosFlashBlast\0"
        elif tag == "MODL":
            data = b"PAX\\Effects\\PharosFlash.nif\0"
        elif tag == "EITM":
            data = struct.pack("<I", BLAST_ENCH)
        elif tag == "MNAM":
            data = struct.pack("<I", FLASH_SCREEN)
        elif tag == "DATA":                                # light 0, force 24, damage 28, inner 32, outer 36, screen 40, stagger 60
            if struct.unpack_from("<I", data)[0] != GRENADE_LIGHT or struct.unpack_from("<5f", data, 24) != (2000.0, 0.0, 150.0, 500.0, 1000.0) \
                    or struct.unpack_from("<I", data, 60)[0] != 1:
                raise SystemExit("FAIL: the pulse grenade's blast is not laid out as expected")
            data = bytearray(data)
            struct.pack_into("<I", data, 0, FLASH_LIGHT)
            struct.pack_into("<5f", data, 24, 0.0, 0.0, BLAST_RADIUS, BLAST_RADIUS, SCREEN_RADIUS)
            struct.pack_into("<I", data, 60, 0)
            data = bytes(data)
        out.append(sub(tag, data))
    return record("EXPL", FLASH_BLAST, b"".join(out))


def hit():
    """What the blast does to each enemy caught: run PharosFlashHit. As cherrybomb.friendly_blast."""
    data = bytearray(dict(vanilla("MGEF", cherrybomb.DAMAGE_CONTACT))["DATA"])
    if struct.unpack_from("<2I", data, 64) != (0, 0x2D4) or struct.unpack_from("<2I", data, 80) != (1, 1):
        raise SystemExit("FAIL: the damage effect is not laid out as expected")
    struct.pack_into("<I", data, 0, 0xE00)                 # no duration, magnitude or area; not hostile in itself
    struct.pack_into("<2I", data, 64, 1, 0xFFFFFFFF)       # the script archetype, no actor value
    effect = record("MGEF", HIT_EFFECT, b"".join([
        text("EDID", "PAXPharosFlashHitEffect"), attached_script("PAX:PharosFlashHit"), text("FULL", "Pharos Flash"),
        sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = record("ENCH", BLAST_ENCH, b"".join([
        text("EDID", "PAXPharosFlashHit"), sub("OBND", bytes(12)), sub("ENIT", dict(vanilla("ENCH", cherrybomb.GRENADE_ENCH))["ENIT"]),
        u32("EFID", HIT_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0)), sub("CTDA", cherrybomb.HOSTILE_TO_PLAYER)]))
    return effect, ench


def stagger():
    source = vanilla("SPEL", PERK_STAGGER)
    if [struct.unpack("<I", d)[0] for t, d in source if t == "EFID"] != [STAGGER_EFFECT]:
        raise SystemExit("FAIL: the stagger spell is not as expected")
    words = {"EDID": b"PAXPharosStagger\0", "FULL": b"Pharos Flash\0", "DESC": b"\0", "EFIT": struct.pack("<fII", STAGGER_POWER, 0, 0)}
    return record("SPEL", STAGGER, b"".join(sub(t, words.get(t, d)) for t, d in source))


def beacon():
    """The beacon's light, its light node, and the lamp and torso model mods, as (tag, [records]) groups."""
    light, node = [], []
    for tag, data in vanilla("LIGH", HEADLAMP_LIGHT):
        if tag == "NAM0":                                  # the flashlight's mask (gobo): made for a spotlight, it cut the all-round light in half (played 2026-12-25)
            continue
        if tag == "EDID":
            data = b"PAXPharosBeaconLight\0"
        elif tag == "DATA":                                # radius, color, flags: a spotlight (0x4000) becomes a light all round (0x8000)
            flags = struct.unpack_from("<I", data, 12)[0]
            if struct.unpack_from("<I", data, 4)[0] != 1024 or not flags & 0x4000:
                raise SystemExit("FAIL: the headlamp's light is not laid out as expected")
            data = data[:4] + struct.pack("<I", BEACON_RADIUS) + bytes(AMBER) + data[11:12] + struct.pack("<I", flags & ~0x4000 | 0x8000 | 0x8) + data[16:20] + struct.pack("<f", 90.0) + data[24:28] + struct.pack("<3f", *FLICKER) + data[40:]      # 90: the field of view nearly every all-round light has
        light.append(sub(tag, data))
    for tag, data in vanilla("ADDN", HEADLAMP_NODE):
        if tag in ("MODL", "MODT"):                        # the glow disc: it moved out of the lantern with the head (played 2026-12-25); the lantern has its own
            continue
        data = {"EDID": b"PAXPharosBeaconNode\0", "DATA": struct.pack("<I", BEACON_INDEX), "LNAM": struct.pack("<I", BEACON_LIGHT)}.get(tag, data)
        node.append(sub(tag, data))
    words = {"EDID": b"PAXPharosLamp\0", "FULL": b"Pharos Beacon\0", "DESC": b"\0", "MODL": b"PAX\\Armor\\PharosLamp.nif\0"}
    lamp = record("OMOD", LAMP_MOD, b"".join(sub(t, words.get(t, d)) for t, d in vanilla("OMOD", T51_LAMP) if t != "MODT"))      # MODT lists the old model's textures
    return [("LIGH", [record("LIGH", BEACON_LIGHT, b"".join(light))]), ("ADDN", [record("ADDN", BEACON_NODE, b"".join(node))]), ("OMOD", [lamp])]


def shelter():
    """What the beacon does for friends: its script on the helmet's worn enchantment, and the spell the script gives them."""
    for effect, value in ((RESIST_DAMAGE, 0x2E3), (RESIST_ENERGY, 0x2EB)):
        if struct.unpack_from("<I", dict(vanilla("MGEF", effect))["DATA"], 68)[0] != value:
            raise SystemExit("FAIL: a resistance effect is not as expected")
    effect, worn = sentry.scripted(BEACON_EFFECT, BEACON_ENCH, "PAXPharosBeacon", "PAX:PharosBeacon", "Pharos Beacon")
    spell = record("SPEL", BEACON_SPELL, b"".join([
        text("EDID", "PAXPharosShelter"), sub("OBND", bytes(12)), text("FULL", "Pharos Beacon"), sub("SPIT", dict(vanilla("SPEL", PLAIN_SPELL))["SPIT"])]
        + [d for e in (RESIST_DAMAGE, RESIST_ENERGY) for d in (u32("EFID", e), sub("EFIT", struct.pack("<fII", BEACON_RESIST, 0, BEACON_SECONDS)))]))
    return [("MGEF", [effect]), ("ENCH", [worn]), ("SPEL", [spell])]


def piece(part, edid, source, vanilla_model, model_mod, armor, recipe, model, lining, misc, priced, worn):
    """One piece: its model mod, the armor and its recipe."""
    words = TEXT[part]
    mod = record("OMOD", model_mod, b"".join([text("EDID", edid + "Model"), text("FULL", words["name"]), text("DESC", ""),
                                              text("MODL", "PAX\\Armor\\%s.nif" % model), sub("DATA", dict(vanilla("OMOD", vanilla_model))["DATA"])]))
    included = [model_mod, lining, misc or sentry.MISC_NULL, sentry.MATERIAL_NULL] + ([LAMP_MOD] if part == "helmet" else [])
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
        elif tag == "KWDA":                                # no mod-association keywords but T-51 and Material: nothing to swap but paint (which materials.py then takes away)
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in cherrybomb.MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]
        elif part == "helmet" and tag == "BOD2":
            body.append(sub(tag, struct.pack("<I", HELMET_SLOTS) + data[4:]))
        elif part == "helmet" and tag == "MODL":           # the addon the game wears it by; no other piece shares ours
            if data != struct.pack("<I", VANILLA_ADDON):
                raise SystemExit("FAIL: the T-51 helmet's addon is not as expected")
            body.append(u32(tag, HELMET_ADDON))
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    if worn:
        body.append(u32("EITM", worn))
    total, perks = mod_costs({lining} | ({priced} if priced else set()))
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
    sensor = record("OMOD", SENSOR_ARM, b"".join([text("EDID", "PAXPharosArmSensor"), text("FULL", "Sensor Array"), text("DESC", "Increases Perception."),
                                                  sub("DATA", dict(vanilla("OMOD", SENSOR))["DATA"]), sub("MNAM", dict(vanilla("OMOD", ARM_LIKE))["MNAM"])]))
    addon = record("ARMA", HELMET_ADDON, b"".join(sub(t, {"EDID": b"PAXPharosHelmetAddon\0", "BOD2": struct.pack("<I", HELMET_SLOTS) + d[4:]}.get(t, d))
                                                  for t, d in vanilla("ARMA", VANILLA_ADDON)))
    word = TEXT["general"]["word"]
    return flash() + beacon() + shelter() + [
        ("OMOD", [m[0] for m in made] + [sensor]), ("ARMO", [m[1] for m in made]), ("ARMA", [addon]), ("COBJ", [m[2] for m in made]),
        ("INNR", [naming(NAMING, "PAXPharosNaming", {"T-51": word, "T-51e": word}, mod_words=False)])]      # Lining E reads "T-51e"


def flash():
    """Every record of the flash, as (tag, [records]) groups. The torso wears FLASH_ENCH."""
    effect, blast_ench = hit()
    worn = record("ENCH", FLASH_ENCH, b"".join([
        text("EDID", "PAXPharosFlashEnch"), sub("OBND", bytes(12)), text("FULL", "Pharos Flash"),
        sub("ENIT", dict(vanilla("ENCH", cherrybomb.WORN_ENIT))["ENIT"]), u32("EFID", FLASH_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]
        + [sub(t, d) for t, d in vanilla("ENCH", MEDIC_ENCH) if t in ("EFID", "EFIT", "CTDA")]))      # a piece has one worn enchantment, so the Medic Pump shares it
    shell = cherrybomb.missile(FLASH_SHOT, "PAXPharosFlash", cherrybomb.CLUSTER, b"CherryFlare.nif", (2.5, 1700.0, cherrybomb.CLUSTER_BURST),
                               0.0, SHOT_SPEED, FLASH_BLAST, SHOT_FUSE)
    return [("LIGH", [flash_light()]), ("IMAD", [screen_flash()]), ("EXPL", [blast()]), ("SPEL", [stagger()]),
            ("MGEF", [script_effect(FLASH_EFFECT, "PAXPharosFlashEffect", "PAX:PharosFlash", "Pharos Flash"), effect]), ("ENCH", [worn, blast_ench]),
            ("WEAP", [cherrybomb.shooter(FLASH_GUN, FLASH_SHOT, "PAXPharosFlash")]), ("PROJ", [shell])]
