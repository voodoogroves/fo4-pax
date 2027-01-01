"""The Pharos T-51 set's records, for build_plugin.py: six craftable pieces, their locked mods, effects and recipes (docs/pharos/sheet.md). Standard library.

Each piece is a copy of a vanilla T-51 piece with our model (models/writepharossuit.py: PAX\\Armor\\Pharos*.nif), the matching name ("T-51" reads "Pharos") and one
default combination of mods, locked the usual way (build/berserker.py): Lining E, one Misc mod, the null material, and nothing to swap at the workbench but paint.

Since 2027-01-01 (owner) the torso holds the vanilla Medic Pump and the flash is the helmet's.
The helmet's flash (papyrus/PAX/PharosFlash.psc): when the wearer falls under 30% health, the lighthouse lamp goes off (the helmet, without the torso): a white blast with no damage and no push, only to look at. The script staggers the enemies near, so settlers and companions are left alone.
The right leg's Hold Steady (the helmet's beacon until 2027-01-01): every few seconds PharosBeacon.psc gives everyone near who is not hostile a short resistance spell, so it lasts as long as they stay near.
The beacon's light: our own light, light node (ADDN) and lamp model, as each vanilla lamp color has its own, so no vanilla record changes. The lamp hangs on the
helmet (a light node only works in a headlamp model) and shines from the lantern, whose pole is part of the torso (models/writepharos.py), beside the left canister.
Recon Sensors: vanilla only asks whether the player has the effect (AliasTargetingScopeScript), so the right arm wears the vanilla enchantment as it is.
The left arm reloads faster: Scrappy's reload effect (gun_arms in build_plugin.py), the same size. The left leg holds the vanilla Calibrated Shocks.
The flash's model is ours too: models/writeflash.py, the pulse grenade's without the electricity.
Ids: Pharos's block, 0x04000A20 to 0x04000A5F; never reused. Retired: 0x04000A2E, 0x04000A37 and 0x04000A38 (the torso test's second length);
0x04000A22, 0x04000A23, 0x04000A25 and 0x04000A26 (the flashbangs), 0x04000A44 (the right arm's Sensor Array);
0x04000A20 and 0x04000A21 (the flash on the torso), 0x04000A45 and 0x04000A46 (the beacon on the helmet).
"""
import struct

import cherrybomb
import sentry
import settext
from build_plugin import CHEMLAB, PAX_CATEGORY, RELOAD_EFFECT, naming, record, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("pharos")

FLASH_EFFECT, FLASH_ENCH, FLASH_BLAST, STAGGER = 0x04000A4B, 0x04000A4C, 0x04000A24, 0x04000A27
TORSO_MARK = 0x04000A4A                                    # a keyword on the torso: the flash comes from its lamp when it is worn
FLASH_LIGHT, FLASH_SCREEN = 0x04000A28, 0x04000A29
BEACON_LIGHT, BEACON_NODE, LAMP_MOD, TORSO_MOD = 0x04000A2A, 0x04000A2B, 0x04000A2C, 0x04000A2D
NAMING, RELOAD_ENCH = 0x04000A34, 0x04000A49                # one set of naming rules for all six; the left arm's worn enchantment
BEACON_EFFECT, BEACON_ENCH, BEACON_SPELL = 0x04000A4D, 0x04000A4E, 0x04000A47
HELMET_ADDON, VANILLA_ADDON = 0x04000A48, 0x140C48
# The helmet leaves the whole head free, hair too, as Cherry Bomb's bowl does: the grille shows it. With the T-51's slots there was no head in it, and with
# only the hair hidden the wearer was bald (owner, both 2026-12-25).
HELMET_SLOTS = cherrybomb.HELMET_SLOTS
BEACON_INDEX = 3520                                        # the number in PharosLamp.nif's light node; vanilla's end at 283
HEADLAMP_LIGHT, HEADLAMP_NODE, T51_LAMP, T51_TORSO = 0x13A141, 0x176D86, 0x16B6E6, 0x1739BC
FLICKER = (0.333, 0.25, 0.5)                               # the light's: speed, strength, wobble. The game's candles use 0.333, 0.45, 0.5; ours reaches seven times as far
BEACON_RADIUS, AMBER = 1800, (255, 190, 100)               # as the wide lamp test, played 2026-12-23
RECON_ENCH = 0x185922                                      # EnchReconScopeEquipped
RELOAD = 0.15                                              # added to the reload speed: the same as Scrappy's and Sapper's (owner, 2026-12-31; was 0.25); the Quick Hands perk gives 0.35
RECON, SHOCKS, MEDIC = 0x183586, 0x17A5B2, 0x1D0328      # the T-51's own mods: what the recipes ask for, and the legs' mod
BEACON_RESIST, BEACON_SECONDS = 50.0, 8                    # damage and energy each (proposed); lasts a little longer than the script's 5 seconds between rounds
RESIST_DAMAGE, RESIST_ENERGY, PLAIN_SPELL = 0x36940, 0x22699F, 0x1FE6AE      # FortifyDamageResist, FortifyResistEnergyFood; the spell whose settings Berserker's cry copies too

# section of text.md, editor id, vanilla piece, its model mod, ours, piece, recipe, model, Lining E (+80 damage, +80 energy), Misc mod, whose recipe the mod costs, worn enchantment
PIECES = (("torso", "PAXPharosTorso", 0x140C51, T51_TORSO, TORSO_MOD, 0x04000A30, 0x04000A31, "PharosTorso", 0x179D37, MEDIC, MEDIC, None),
          ("left arm", "PAXPharosArmLeft", 0x140C4C, 0x1739BE, 0x04000A3F, 0x04000A32, 0x04000A33, "PharosLeftArm", 0x179D3D, None, None, RELOAD_ENCH),
          ("right arm", "PAXPharosArmRight", 0x140C4D, 0x1739C0, 0x04000A40, 0x04000A39, 0x04000A3A, "PharosRightArm", 0x179D3D, None, RECON, RECON_ENCH),
          ("left leg", "PAXPharosLegLeft", 0x140C4F, 0x1739BF, 0x04000A41, 0x04000A3B, 0x04000A3C, "PharosLeftLeg", 0x179D40, SHOCKS, SHOCKS, None),
          ("right leg", "PAXPharosLegRight", 0x140C50, 0x1739C1, 0x04000A42, 0x04000A3D, 0x04000A3E, "PharosRightLeg", 0x179D40, None, SHOCKS, BEACON_ENCH),
          ("helmet", "PAXPharosHelmet", 0x140C4E, 0x1739BD, 0x04000A43, 0x04000A35, 0x04000A36, "PharosHelmet", 0x179D3A, None, None, FLASH_ENCH))
# The torso and the helmet ask for Science 3, level 28, in place of the Medic Pump's Science 4 and the lining's Science 1 (owner, 2027-01-01). {part: {the vanilla recipe's perk: ours}}
OTHER_PERK = {"torso": {0x16578F: 0x264DB}, "helmet": {0x264D9: 0x264DB}}
CONDENSED_FOG = 0x0203A2D1                                   # Far Harbor's, our third master (0103A2D1 in its own file): a token on the helmet, whose beacon is the Fog Condenser (owner, 2026-12-29)
LANTERN, LIGHT_BULB, CAMERA, MAGNIFIER = 0x96A21, 0x5A0D3, 0x59A83, 0x11DA13
COPPER, LEAD, SPRINGS = 0x1fa9c, 0x1faad, 0x1fabc                             # components
# The odd parts (proposed): camera flashes, a bulb for each chest lamp, a lantern for the beacon, springs for the reload, a lens to aim by, copper pipe and lead for the anchor
EXTRAS = {"torso": ((LIGHT_BULB, 4),), "helmet": ((CAMERA, 2), (LANTERN, 1), (cherrybomb.NUCLEAR, 3), (CONDENSED_FOG, 1)), "left arm": ((SPRINGS, 5),), "right arm": ((MAGNIFIER, 1),),
          "left leg": ((COPPER, 5),), "right leg": ((LEAD, 5),)}

PULSE_BLAST, GRENADE_LIGHT, SCREEN = 0x15B07E, 0xD8F99, 0x64C26      # pulseGrenadeExplosion, ExplosionLightGrenadeWhite, ExplosionFlash
PERK_STAGGER, STAGGER_EFFECT = 0x1D33D6, 0x1A03FB
BLAST_RADIUS = 350.0                                       # 5 m, as the stagger's Reach in PharosFlash.psc
STAGGER_POWER = 4.0                                        # vanilla's staggering legendary weapon; the perks use 2
LIGHT_RADIUS, LIGHT_POWER = 1400, 12.0                     # vanilla 300 and 5
LIGHT_COLOR = (255, 246, 224)                              # warm white, a lighthouse's
SCREEN_WHITE, SCREEN_TIME, SCREEN_RADIUS = 0.35, 0.6, 1500.0      # how white the screen goes (0 to 1), for how long, and from how far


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
    """The pulse grenade's blast (it does no damage of its own) without its push, its stagger for everyone or its robot damage; with our light and white-out. It carries no enchantment: the script staggers."""
    out = []
    for tag, data in vanilla("EXPL", PULSE_BLAST):
        if tag == "EDID":
            data = b"PAXPharosFlashBlast\0"
        elif tag == "MODL":
            data = b"PAX\\Effects\\PharosFlash.nif\0"
        elif tag == "EITM":
            continue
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
    """What the beacon does for friends: its script on the right leg's worn enchantment, and the spell the script gives them."""
    for effect, value in ((RESIST_DAMAGE, 0x2E3), (RESIST_ENERGY, 0x2EB)):
        if struct.unpack_from("<I", dict(vanilla("MGEF", effect))["DATA"], 68)[0] != value:
            raise SystemExit("FAIL: a resistance effect is not as expected")
    effect, worn = sentry.scripted(BEACON_EFFECT, BEACON_ENCH, "PAXPharosBeacon", "PAX:PharosBeacon", "Hold Steady")
    spell = record("SPEL", BEACON_SPELL, b"".join([
        text("EDID", "PAXPharosShelter"), sub("OBND", bytes(12)), text("FULL", "Hold Steady"), sub("SPIT", dict(vanilla("SPEL", PLAIN_SPELL))["SPIT"])]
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
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in cherrybomb.MOD_KEYWORDS] + ([TORSO_MARK] if part == "torso" else [])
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
    other = OTHER_PERK.get(part, {})
    if not set(other) <= set(perks):
        raise SystemExit("FAIL: %s no longer asks for the perk to replace" % edid)
    checks = [d[:12] + struct.pack("<I", other.get(struct.unpack_from("<I", d, 12)[0], struct.unpack_from("<I", d, 12)[0])) + d[16:] for d in sentry.perk_checks(perks, edid)]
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
    addon = record("ARMA", HELMET_ADDON, b"".join(sub(t, {"EDID": b"PAXPharosHelmetAddon\0", "BOD2": struct.pack("<I", HELMET_SLOTS) + d[4:]}.get(t, d))
                                                  for t, d in vanilla("ARMA", VANILLA_ADDON)))
    word = TEXT["general"]["word"]
    return flash() + beacon() + shelter() + [
        ("OMOD", [m[0] for m in made]), ("ENCH", [reload_arm()]), ("ARMO", [m[1] for m in made]), ("ARMA", [addon]), ("COBJ", [m[2] for m in made]),
        ("INNR", [naming(NAMING, "PAXPharosNaming", {"T-51": word, "T-51e": word}, mod_words=False)])]      # Lining E reads "T-51e"


def flash():
    """Every record of the flash, as (tag, [records]) groups. The helmet wears FLASH_ENCH; the keyword is the torso's."""
    effect, worn = sentry.scripted(FLASH_EFFECT, FLASH_ENCH, "PAXPharosFlash", "PAX:PharosFlash", "Pharos Flash")
    return [("KYWD", [record("KYWD", TORSO_MARK, text("EDID", "PAXPharosTorsoWorn") + u32("CNAM", 0x00FFFFFF) + u32("TNAM", 0))]), ("LIGH", [flash_light()]), ("IMAD", [screen_flash()]), ("EXPL", [blast()]), ("SPEL", [stagger()]), ("MGEF", [effect]), ("ENCH", [worn])]


def reload_arm():
    """The left arm's worn enchantment: Scrappy's reload effect."""
    return record("ENCH", RELOAD_ENCH, b"".join([
        text("EDID", "PAXPharosReloadEnch"), sub("OBND", bytes(12)), text("FULL", "Pharos Valve"), sub("ENIT", dict(vanilla("ENCH", cherrybomb.WORN_ENIT))["ENIT"]),
        u32("EFID", RELOAD_EFFECT), sub("EFIT", struct.pack("<fII", RELOAD, 0, 0))]))
