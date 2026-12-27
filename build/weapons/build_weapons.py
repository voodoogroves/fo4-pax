#!/usr/bin/env python3
"""Build PAX-Weapons.esp, a light plugin of its own: held weapons for power armor wearers. Standard library.
Prototype: recipes are one steel at the chemistry station.

  python3 -I build/weapons/build_weapons.py OUT.esp

How the fists work (WaFists, read; in game 2026-12-26): a gauntlet copy with animation type 1 equips in power armor,
and its unarmed keywords keep the punches and the left-arm block.
The arm blades count as one-handed melee (owner, 2026-12-27): Big Leagues, not Iron Fist, and no power armor fist mods
(Tesla Bracers, Rusty Knuckles look for WeaponTypeUnarmed). AnimsUnarmed stays, for the punches.
That alone made them invisible in game: an animation entry needs every keyword on its list, and the third-person punches
list WeaponTypeUnarmed too. So two additive races (as Automatron's DLC01PowerArmorRaceAdditiveSubGraphData) repeat those
entries with ARM_BLADE, a keyword of our own, in its place. Same files, so the shipped animation data still fits.
Ids, never renumbered once played: 0x800 to 0x803 weapons, 0x810 to 0x813 their recipes, 0x820 the keyword,
0x821 and 0x822 the races, 0x830 the mods' target keyword, 0x831 and 0x832 the mods, 0x833 and 0x834 their loose items,
0x835 and 0x836 their recipes.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import CHEMLAB, GAME, RECIPE_UTILITY, STEEL, group, record, sub, text, u32  # noqa: E402

OWN = 0x01000000                                # one master: Fallout4.esm
GAUNTLET, MACHETE, SLEDGE, SHISHKEBAB = "DeathclawGauntlet", "Machete", "Sledgehammer", "Shishkebab"
CAN_UNARMED_BLOCK, GAUNTLET_MODS, NULL_MODS = 0x00230326, 0x00187A07, 0x001C9E79
UNARMED, MELEE_1H = 0x0005240E, 0x0004A0A4      # WeaponTypeUnarmed, WeaponTypeMelee1H
DAMAGE_AT, DAMAGE = 67, {0x800: 40}             # DNAM: base damage; 40 is a plain Super Sledge
TYPE_AT = 54                                    # DNAM: 0 hand to hand (refused in the suit), 1 one-handed sword
SOUNDS_AT = (73, 89)                            # DNAM: the attack sound and the idle loop
BURNS = {0x801}                                 # 0x801, the Shishkebab, was retired 2026-12-27; never reuse the id
                                                # it took the vanilla Shishkebab's extra damage (13, energy), sounds and hit effects
ARM_BLADE = OWN | 0x820
RACES = [(0x821, "PAXW_PowerArmorAdditiveSubGraphData", "PowerArmorRace"),
         (0x822, "PAXW_HumanAdditiveSubGraphData", "HumanRaceSubGraphData")]
ANIMATIONS = ("SAKD", "STKD", "SGNM", "SAPT", "SRAF")   # one entry: actor and weapon keywords, behavior, folders, flags
TARGET, UPGRADE_SLOT = OWN | 0x830, 0x0005524C  # our blades' keyword (mods look for it); ap_melee_MeleeMod
# id, name, description, vanilla mod whose properties it copies, {property: new number}. The loose item is id + 2, the recipe
# id + 4. Properties: 28 damage (a share of the base), 77 the energy damage (its amount is the second number).
MODS = [
    (0x831, "Electrified", "Deals energy damage and shocks the target.", "mod_melee_Baton_Shock", {77: 20.0}),
    (0x832, "Serrated", "Improved damage. Targets bleed.", "mod_melee_Switchblade_Serrated", {28: 0.25}),
]
LOOSE = "miscmod_mod_melee_Baton_Shock"
LIGHT = 0x200
NO_HASHES = struct.pack("<I", 4) + bytes(16)

# id, editor id, name, vanilla base, model (None: the vanilla one), keywords added
WEAPONS = [
    (0x800, "PAXW_AssaultronArmBlades", "Assaultron Arm Blades", GAUNTLET, "PAXWeapons\\AssaultronArmBlade.nif", ()),
    (0x802, "PAXW_TestMachete", "Block Test Machete", MACHETE, None, (CAN_UNARMED_BLOCK,)),
    (0x803, "PAXW_TestSledge", "Block Test Sledgehammer", SLEDGE, None, (CAN_UNARMED_BLOCK,)),
]


def template(fields):
    """The base's first template combination (its default parts), with a plain name."""
    first = next(v for k, v in fields if k == "OBTS")
    return [u32("OBTE", 1), sub("OBTF", b""), text("FULL", "Default"), sub("OBTS", first), sub("STOP", b"")]


def weapon(own, edid, name, fields, model, extra, fire=None):
    """fire: the fields of a weapon whose added damage, burning sounds and hit effects this one takes."""
    body, keys, in_template = [], [], False
    for tag, value in fields:
        if tag == "KWDA":
            keys = list(struct.unpack("<%dI" % (len(value) // 4), value))
    if model:                                   # no gauntlet mods on our models; the vanilla "No Upgrade" stays
        keys = [MELEE_1H if k == UNARMED else k for k in keys if k != GAUNTLET_MODS] + [ARM_BLADE, TARGET]
    keys += [k for k in extra if k not in keys]
    for tag, value in fields:
        if tag in ("OBTE", "OBTF", "OBTS", "STOP") or (in_template and tag == "FULL"):
            if tag == "OBTE":
                body += template(fields)
            in_template = tag != "STOP"
        elif tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL":
            body.append(text("FULL", name))
        elif tag == "DESC":
            body.append(text("DESC", ""))
        elif tag == "KSIZ":
            body.append(u32("KSIZ", len(keys)))
        elif tag == "KWDA":
            body.append(sub("KWDA", struct.pack("<%dI" % len(keys), *keys)))
        elif model and tag in ("MODL", "MOD4"):
            body.append(text(tag, model))
        elif model and tag in ("MODT", "MO4T"):
            body.append(sub(tag, NO_HASHES))
        elif model and tag == "APPR":           # the upgrade slot, without the legendary one
            body.append(u32("APPR", UPGRADE_SLOT))
        elif fire and tag == "INAM":
            body.append(sub("INAM", fire["INAM"]))
        elif model and tag == "DNAM":
            value = bytearray(value)
            value[TYPE_AT] = 1
            struct.pack_into("<H", value, DAMAGE_AT, DAMAGE[own])
            for at in SOUNDS_AT if fire else ():
                value[at:at + 4] = fire["DNAM"][at:at + 4]
            body.append(sub("DNAM", bytes(value)))
        else:
            body.append(sub(tag, value))
    if fire:                                    # last in the record, as in the vanilla weapon
        body.append(sub("DAMA", fire["DAMA"]))
    return record("WEAP", OWN | own, b"".join(body))


def upgrade(own, name, desc, fields, numbers, loose):
    """A workbench mod with a vanilla mod's properties, its loose item (without one it is not listed) and its recipe."""
    edid = "PAXW_mod_ArmBlades_" + name
    data = bytearray(dict(fields)["DATA"])
    count, left = struct.unpack_from("<I", data, 4)[0], dict(numbers)
    for at in range(len(data) - 24 * count, len(data), 24):
        prop = struct.unpack_from("<H", data, at + 8)[0]
        if prop in left:
            struct.pack_into("<f", data, at + (16 if prop == 77 else 12), left.pop(prop))
    if left:
        raise SystemExit("%s: properties %s not in the vanilla mod" % (name, sorted(left)))
    mod = record("OMOD", OWN | own, b"".join([
        text("EDID", edid), text("FULL", name), text("DESC", desc), sub("DATA", bytes(data)), u32("MNAM", TARGET),
        u32("LNAM", OWN | own + 2)]))
    names = {"EDID": "miscmod_" + edid, "FULL": "Arm Blades: " + name}
    item = record("MISC", OWN | own + 2, b"".join(text(t, names[t]) if t in names else sub(t, v) for t, v in loose))
    made = record("COBJ", OWN | own + 4, b"".join([
        text("EDID", "co_" + edid), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
        u32("CNAM", OWN | own), sub("INTV", struct.pack("<2H", 1, 0))]))
    return mod, item, made


def animations(own, edid, target, fields, keys):
    """A race that only adds to the target race: its punch entries for a weapon with these keywords, ours for UNARMED."""
    added, entry = [], []
    for tag, value in fields:
        if tag in ANIMATIONS:
            entry.append((tag, value))
        if tag == "SRAF":
            needs = {struct.unpack("<I", v)[0] for t, v in entry if t == "STKD"}
            if UNARMED in needs and needs <= keys:
                added += [sub(t, struct.pack("<I", ARM_BLADE) if t == "STKD" and v == struct.pack("<I", UNARMED) else v)
                          for t, v in entry]
            entry = []
    body, placed = [], False
    for tag, value in fields:
        if tag in ANIMATIONS or tag == "SADD":
            if not placed:
                body += [u32("SADD", target)] + added
            placed = True
        elif tag == "EDID":
            body.append(text("EDID", edid))
        elif tag in ("FULL", "DESC", "FMRN"):   # string table numbers; this plugin has none
            body.append(text(tag, ""))
        else:
            body.append(sub(tag, value))
    print("%s: %d animation entries" % (edid, sum(a[:4] == b"SRAF" for a in added)))
    return record("RACE", OWN | own, b"".join(body))


def recipe(own, edid, makes):
    return record("COBJ", OWN | own, b"".join([
        text("EDID", edid), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
        u32("CNAM", OWN | makes), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), sub("INTV", struct.pack("<2H", 1, 0))]))


def build():
    base = {}
    for tag, formid, fields in esp.records(str(GAME), {"WEAP"}):
        if esp.edid(fields) in (GAUNTLET, MACHETE, SLEDGE, SHISHKEBAB):
            base[esp.edid(fields)] = fields
    if len(base) != 4:
        raise SystemExit("vanilla records missing, found only %s" % sorted(base))
    fire = dict(base[SHISHKEBAB])
    guns = [weapon(own, edid, name, base[kind], model, extra, fire if own in BURNS else None) for own, edid, name, kind, model, extra in WEAPONS]
    made = [recipe(own + 0x10, "co_" + edid, own) for own, edid, *_ in WEAPONS]
    races, words, slots, parts = {}, None, None, {}
    wanted = {LOOSE, *(source for *_, source, _ in MODS)}
    for tag, formid, fields in esp.records(str(GAME), {"RACE", "KYWD", "OMOD", "MISC"}):
        if tag in ("OMOD", "MISC"):
            if esp.edid(fields) in wanted:
                parts[esp.edid(fields)] = fields
            continue
        if tag == "RACE" and esp.edid(fields) in [race for *_, race in RACES]:
            races[esp.edid(fields)] = formid, fields
        elif esp.edid(fields) == "AnimsUnarmed":
            words = fields
        elif esp.edid(fields) == "ma_Baton":
            slots = fields
    keys = set(struct.unpack("<%dI" % (len(dict(base[GAUNTLET])["KWDA"]) // 4), dict(base[GAUNTLET])["KWDA"]))
    keywords = [record("KYWD", own, b"".join(text(t, edid) if t == "EDID" else sub(t, v) for t, v in source))
                for own, edid, source in ((ARM_BLADE, "PAXW_AnimsArmBlade", words), (TARGET, "PAXW_ma_ArmBlades", slots))]
    mods, items, fitted = zip(*(upgrade(own, name, desc, parts[source], numbers, parts[LOOSE])
                                for own, name, desc, source, numbers in MODS))
    made += fitted
    added = [animations(own, edid, *races[race], keys) for own, edid, race in RACES]
    groups = [("KYWD", keywords), ("RACE", added), ("MISC", items), ("WEAP", guns), ("COBJ", made), ("OMOD", mods)]
    count = sum(len(records) + 1 for _, records in groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x837)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), LIGHT)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    Path(sys.argv[1]).write_bytes(build())
    for tag, formid, fields in esp.records(sys.argv[1]):
        d = dict(fields)
        print(tag, "%08X" % formid, esp.edid(fields), "type %d" % d["DNAM"][TYPE_AT] if tag == "WEAP" else "")
