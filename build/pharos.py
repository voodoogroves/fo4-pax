"""Pharos's records (docs/pharos/sheet.md). Prototype: only the flash, the sensors and the beacon's light, put into PAX by build/test/flash.sh; a normal build does not load this. Standard library.

The flash: a block or a gun bash (papyrus/PAX/PharosFlash.psc, on Defend) sends a shell from each launcher tube. Each bursts about 5 m ahead, 30 degrees to its own
side, in a white flash with no damage and no push. As with Cherry Bomb's flares, the blast carries an enchantment that only reaches those hostile to the player;
its script (PharosFlashHit.psc) has the player stagger each one, so settlers and companions are left alone.
Recon Sensors: vanilla only asks whether the player has the effect (AliasTargetingScopeScript), so the arm wears the vanilla enchantment as it is.
The beacon's light: our own light, light node (ADDN) and lamp model, as each vanilla lamp color has its own, so no vanilla record changes. The lamp hangs on the
helmet (a light node only works in a headlamp model) and shines from the lantern, whose pole is part of the torso (models/writepharos.py), between the launchers.
The flash's model is ours too: models/writeflash.py, the pulse grenade's without the electricity.
Ids: Pharos's block, 0x02000A20 to 0x02000A5F; never reused.
"""
import struct

import cherrybomb
from build_plugin import attached_script, record, script_effect, sub, text, u32
from cherrybomb import vanilla

FLASH_EFFECT, FLASH_ENCH, FLASH_GUN, FLASH_SHOT = 0x02000A20, 0x02000A21, 0x02000A22, 0x02000A23
FLASH_BLAST, BLAST_ENCH, HIT_EFFECT, STAGGER = 0x02000A24, 0x02000A25, 0x02000A26, 0x02000A27
FLASH_LIGHT, FLASH_SCREEN = 0x02000A28, 0x02000A29
BEACON_LIGHT, BEACON_NODE, LAMP_MOD, TORSO_MOD = 0x02000A2A, 0x02000A2B, 0x02000A2C, 0x02000A2D
TORSO_SHORT = 0x02000A2E                                   # the same torso with shorter launch tubes, to compare
BEACON_INDEX = 3520                                        # the number in PharosLamp.nif's light node; vanilla's end at 283
HEADLAMP_LIGHT, HEADLAMP_NODE, T51_LAMP, T51_TORSO = 0x13A141, 0x176D86, 0x16B6E6, 0x1739BC
BEACON_RADIUS, AMBER = 1800, (255, 190, 100)               # as the wide lamp test, played 2026-12-23
RECON_ENCH = 0x185922                                      # EnchReconScopeEquipped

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
        if tag == "EDID":
            data = b"PAXPharosBeaconLight\0"
        elif tag == "DATA":                                # radius, color, flags: a spotlight (0x4000) becomes a light all round (0x8000)
            flags = struct.unpack_from("<I", data, 12)[0]
            if struct.unpack_from("<I", data, 4)[0] != 1024 or not flags & 0x4000:
                raise SystemExit("FAIL: the headlamp's light is not laid out as expected")
            data = data[:4] + struct.pack("<I", BEACON_RADIUS) + bytes(AMBER) + data[11:12] + struct.pack("<I", flags & ~0x4000 | 0x8000) + data[16:]
        light.append(sub(tag, data))
    for tag, data in vanilla("ADDN", HEADLAMP_NODE):
        if tag in ("MODL", "MODT"):                        # the glow disc: it moved out of the lantern with the head (played 2026-12-25); the lantern has its own
            continue
        data = {"EDID": b"PAXPharosBeaconNode\0", "DATA": struct.pack("<I", BEACON_INDEX), "LNAM": struct.pack("<I", BEACON_LIGHT)}.get(tag, data)
        node.append(sub(tag, data))
    mods = []
    for own, source, edid, name, model in ((LAMP_MOD, T51_LAMP, "PAXPharosLamp", "Pharos Beacon", b"PharosLamp.nif"),
                                           (TORSO_MOD, T51_TORSO, "PAXPharosTorsoModel", "Pharos Torso", b"PharosTorso.nif"),
                                           (TORSO_SHORT, T51_TORSO, "PAXPharosTorsoShortModel", "Pharos Torso, Short", b"PharosTorsoShort.nif")):
        words = {"EDID": edid.encode() + b"\0", "FULL": name.encode() + b"\0", "DESC": b"\0", "MODL": b"PAX\\Armor\\" + model + b"\0"}
        mods.append(record("OMOD", own, b"".join(sub(t, words.get(t, d)) for t, d in vanilla("OMOD", source) if t != "MODT")))      # MODT lists the old model's textures
    return [("LIGH", [record("LIGH", BEACON_LIGHT, b"".join(light))]), ("ADDN", [record("ADDN", BEACON_NODE, b"".join(node))]), ("OMOD", mods)]


def flash():
    """Every record of the flash, as (tag, [records]) groups. The torso wears FLASH_ENCH."""
    effect, blast_ench = hit()
    worn = record("ENCH", FLASH_ENCH, b"".join([
        text("EDID", "PAXPharosFlashEnch"), sub("OBND", bytes(12)), text("FULL", "Pharos Flash"),
        sub("ENIT", dict(vanilla("ENCH", cherrybomb.WORN_ENIT))["ENIT"]), u32("EFID", FLASH_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    shell = cherrybomb.missile(FLASH_SHOT, "PAXPharosFlash", cherrybomb.CLUSTER, b"CherryFlare.nif", (2.5, 1700.0, cherrybomb.CLUSTER_BURST),
                               0.0, SHOT_SPEED, FLASH_BLAST, SHOT_FUSE)
    return [("LIGH", [flash_light()]), ("IMAD", [screen_flash()]), ("EXPL", [blast()]), ("SPEL", [stagger()]),
            ("MGEF", [script_effect(FLASH_EFFECT, "PAXPharosFlashEffect", "PAX:PharosFlash", "Pharos Flash"), effect]), ("ENCH", [worn, blast_ench]),
            ("WEAP", [cherrybomb.shooter(FLASH_GUN, FLASH_SHOT, "PAXPharosFlash")]), ("PROJ", [shell])]
