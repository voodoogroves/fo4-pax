#!/usr/bin/env python3
"""Build PAXCherryBombTest.esp, a throwaway test of the Cherry Bomb T-51 pieces. Standard library.

  python3 -I build/test/build_cherrybomb.py OUT.esp

Craftable pieces (chem lab, Utility tab; each uses up the matching T-51 piece): the torso with the sentry shoulder
launchers on the back canisters, and both arms with a fin on the outside of the forearm. Models: PAX\\Armor\\CherryBomb*.nif
(models/writecherrybomb.py); the legs carry a heel brake light. Mods and
paint come later. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp  # noqa: E402
from build_bearowl import locked_enchantment, mod_costs  # noqa: E402
from build_plugin import (CHEMLAB, GAME, RECIPE_UTILITY, group, naming, record, sub, text, u32)  # noqa: E402

# Per piece: the vanilla piece and its model mod, our four ids (model mod, piece, recipe, naming rules; our plugin
# is the first after Fallout4.esm, so ids read 01xxxxxx and are never reused), editor id, name, model, description.
PIECES = ((0x00140C51, 0x001739BC, (0x01000900, 0x01000901, 0x01000902, 0x01000903), "PAXCherryBombTorso",
           "Cherry Bomb torso", r"PAX\Armor\CherryBombTorso.nif",
           "A T-51 torso with a pair of launcher tubes standing on the back tanks."),
          (0x00140C4C, 0x001739BE, (0x01000904, 0x01000905, 0x01000906, 0x01000907), "PAXCherryBombArmLeft",
           "Cherry Bomb left arm", r"PAX\Armor\CherryBombLeftArm.nif",
           "A T-51 left arm with a fin along the outside of the forearm."),
          (0x00140C4D, 0x001739C0, (0x01000908, 0x01000909, 0x0100090A, 0x0100090B), "PAXCherryBombArmRight",
           "Cherry Bomb right arm", r"PAX\Armor\CherryBombRightArm.nif",
           "A T-51 right arm with a fin along the outside of the forearm."),
          (0x00140C4F, 0x001739BF, (0x0100090C, 0x0100090D, 0x0100090E, 0x0100090F), "PAXCherryBombLegLeft",
           "Cherry Bomb left leg", r"PAX\Armor\CherryBombLeftLeg.nif",
           "A T-51 left leg with a glowing brake light on the back of the heel."),
          (0x00140C50, 0x001739C1, (0x01000910, 0x01000911, 0x01000912, 0x01000913), "PAXCherryBombLegRight",
           "Cherry Bomb right leg", r"PAX\Armor\CherryBombRightLeg.nif",
           "A T-51 right leg with a glowing brake light on the back of the heel."),
          # The bowl helmet: the Nuka-Girl glass bowl and collar on the suit's head bone (models/writebowl.py), and an addon
          # that leaves the hair and head slots free (46 headband, 50 and 52 only), so the player's head shows inside it.
          (0x00140C4E, 0x001739BD, (0x01000914, 0x01000915, 0x01000916, 0x01000917), "PAXCherryBombHelmet",
           "Cherry Bomb helmet", r"PAX\Armor\CherryBombHelmet.nif",
           "A T-51 helmet that is a glass bowl: your head shows inside it.", 0x01000918))        # lamps=0x01000919 builds the two-lamp model mod: only one light spawned
HELMET_SLOTS = 0x00510000     # biped slots 46, 50, 52: not 30, 31 (hair), 32 (head), 47 to 49 (eyes, beard, mouth)


# The set's mechanics: each piece wears an enchantment (EITM) holding the effects of one vanilla T-51 mod, so the
# player cannot swap or remove it. Our ids: the enchantment, then MGEF ids from NEXT for the mod's actor value.
LOCKED = {"PAXCherryBombLegLeft": (0x0100091A, 0x1D024E),         # Overdrive Servos (SprintBoost)
          "PAXCherryBombLegRight": (0x0100091B, 0x1D024E),
          "PAXCherryBombArmLeft": (0x0100091C, 0x1D0240),         # Kinetic Servos (APRegen)
          "PAXCherryBombArmRight": (0x0100091D, 0x1D0240),
          "PAXCherryBombTorso": (0x0100091E, 0x1D0331),           # Kinetic Dynamo
          "PAXCherryBombHelmet": (0x0100091F, 0x17A5B8)}          # Optimized Servos
NEXT = [0x01000930]
# Round 3 of the lock: removing ma_PA_Misc alone left the slot (the Misc mods match on ma_PA_T51 and the part keyword).
# Strip every "ma_" mod-association keyword, so no workbench mod matches the piece.
# Round 3: paint stays. The paint (Material) mods need only ma_PA_T51 and ma_PA_Material; the Misc mods and the linings
# both need a part keyword (Arm, Leg, Torso, Helmet), so keeping those two and dropping the rest hides Misc and lining.
KEEP_KEYWORDS = {0x18DFC8, 0x18DFCB}                      # ma_PA_T51, ma_PA_Material
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"})
                if dict(r).get("EDID", b"").startswith(b"ma_") and f not in KEEP_KEYWORDS}
CLONED = set()
# The lining is fixed at C (owner, 2026-12-13): the real vanilla Lining_C in place of Lining_A in the default combination
# (+40 DR and +40 ER a piece, a full set +240 of each; F would be +100). The slot itself is gone with the keywords.
LINING = {0x77D9D: 0x179D35, 0x77D9C: 0x179D3E, 0x77D45: 0x179D38, 0x77D44: 0x179D3B}      # torso, leg, helmet, arm
# Round 2: the enchantment copies were not noticed in game, so the real vanilla mod goes in the Misc slot instead
# (replacing the null placeholder, as Bear-Boar-Bird does). Left swappable for now: first see that it works. The arms
# take Optimized Bracers (Kinetic Servos is a leg mod and has no arm slot); the helmet has no Misc slot and keeps its
# enchantment.
SLOT = {"PAXCherryBombLegLeft": 0x1D024E, "PAXCherryBombLegRight": 0x1D024E,        # Overdrive Servos
        "PAXCherryBombArmLeft": 0x01000920, "PAXCherryBombArmRight": 0x01000920,    # Kinetic Servos, arm copy
        "PAXCherryBombHelmet": 0x01000921,                                          # Optimized Servos, helmet copy
        "PAXCherryBombTorso": 0x1D0331}                                             # Kinetic Dynamo
# The leg mods have no arm or helmet version, but every Misc mod shares one attach point (0x17DAA7); they differ in
# the target keywords (MNAM). So a copy of the leg mod's records with another piece's target keywords fits that piece:
# our id: (vanilla mod to copy, vanilla mod whose target keywords it takes, name, description).
CLONES = {0x01000920: (0x1D0240, 0x17A5A6, "Kinetic Servos", "Increases Action Point refresh speed while moving."),
          0x01000921: (0x17A5B8, 0x16B6E6, "Optimized Servos", "Reduces Action Point cost for sprinting.")}


# What a piece costs (owner, 2026-12-13): the T-51 piece, the vanilla recipes of its mod and of Lining C, and one
# hard-to-find extra per piece: torso coolant caps, helmet nuclear material, arms connecting rods, legs hubcaps. Perks: the craft screen
# lists only two, so the mod's Science perk and Armorer 1 (Lining C asks Science 1 and Armorer 1).
COOLANT_CAP, CONNECTING_ROD, HUBCAP, NUCLEAR = 0x000E1FF0, 0x000E1FF7, 0x0007E941, 0x0001FAB3
EXTRAS = {"PAXCherryBombTorso": ((COOLANT_CAP, 2),), "PAXCherryBombHelmet": ((NUCLEAR, 3),),
          "PAXCherryBombArmLeft": ((CONNECTING_ROD, 2),), "PAXCherryBombArmRight": ((CONNECTING_ROD, 2),),
          "PAXCherryBombLegLeft": ((HUBCAP, 1),), "PAXCherryBombLegRight": ((HUBCAP, 1),)}
ARMORER_1 = 0x0004B254
LINING_OF = {0x179D35: 0, 0x179D3E: 0, 0x179D38: 0, 0x179D3B: 0}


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


HEADLAMP = 0x0016B6E6                    # PA_T51_Helmet_Headlamp: the lamp model mod in the helmet's default combination
LAMPS_MODEL = r"PAX\Armor\CherryBombHeadlamps.nif"


def piece(torso, model_mod, ids, edid, name, model, desc, addon=None, lamps=None):
    OMOD_ID, ARMO_ID, COBJ_ID, INNR_ID = ids
    EDID, NAME, MODEL, TORSO, MODEL_MOD = edid, name, model, torso, model_mod
    mod = dict(vanilla("OMOD", MODEL_MOD))
    omod = record("OMOD", OMOD_ID, b"".join([text("EDID", EDID + "Model"), text("FULL", NAME), text("DESC", ""),
                                             text("MODL", MODEL), sub("DATA", mod["DATA"])]))
    mods = [omod]
    if EDID in SLOT and SLOT[EDID] in CLONES:
        source, like, label, words = CLONES[SLOT[EDID]]
        if SLOT[EDID] not in CLONED:
            CLONED.add(SLOT[EDID])
            mods.append(record("OMOD", SLOT[EDID], b"".join(
                [text("EDID", "PAXCherryBombMod%X" % (SLOT[EDID] & 0xFFF)), text("FULL", label), text("DESC", words),
                 sub("DATA", dict(vanilla("OMOD", source))["DATA"]), sub("MNAM", dict(vanilla("OMOD", like))["MNAM"])])))
    included = [OMOD_ID if m == MODEL_MOD else m for m in includes(TORSO, MODEL_MOD)]
    if lamps:                                   # our own headlamp model mod: a copy of the vanilla one, two lamps
        old = dict(vanilla("OMOD", HEADLAMP))
        mods.append(record("OMOD", lamps, b"".join(
            [text("EDID", EDID + "Lamps"), text("FULL", "Cherry Bomb headlamps"), text("DESC", ""), text("MODL", LAMPS_MODEL)]
            + [sub(t, d) for t, d in vanilla("OMOD", HEADLAMP) if t in ("DATA", "MNAM", "LNAM")])))
        included = [lamps if m == HEADLAMP else m for m in included]
    ours = [m for m in included if m in LINING]
    if len(ours) != 1:
        raise SystemExit("FAIL: %s has no single Lining_A to replace: %s" % (EDID, [hex(i) for i in included]))
    included = [LINING.get(m, m) for m in included]
    if EDID in SLOT:
        if 0x77D3A not in included:
            raise SystemExit("FAIL: %s has no Misc null mod to replace: %s" % (EDID, [hex(i) for i in included]))
        included = [SLOT[EDID] if m == 0x77D3A else m for m in included]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    locked, extra = LOCKED[EDID], []
    for tag, data in vanilla("ARMO", TORSO):
        if tag == "EDID":
            body.append(text("EDID", EDID))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", NAME))
            if EDID not in SLOT:
                body.append(u32("EITM", locked[0]))
                extra, NEXT[0] = locked_enchantment(locked[0], EDID, (locked[1],), NEXT[0])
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
        elif tag == "KWDA" and EDID in SLOT:      # without ma_PA_Misc the workbench offers no Misc slot: the mod is locked
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in MOD_KEYWORDS]
            body.append(sub(tag, struct.pack("<%dI" % len(keys), *keys)))
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    arma = None
    if addon:                                   # our own addon (a copy of the vanilla one) with the head slots free
        arma = record("ARMA", addon, b"".join(
            text("EDID", EDID + "Addon") if t == "EDID" else sub("BOD2", struct.pack("<I", HELMET_SLOTS)) if t == "BOD2"
            else sub(t, d) for t, d in vanilla("ARMA", struct.unpack("<I", dict(vanilla("ARMO", TORSO))["MODL"])[0])))
    armo = record("ARMO", ARMO_ID, b"".join(body))
    source = CLONES[SLOT[EDID]][0] if SLOT[EDID] in CLONES else SLOT[EDID]
    lining = next(m for m in included if m in LINING_OF)
    total, perks = mod_costs({source, lining})
    for item, n in EXTRAS[EDID]:
        total[item] = total.get(item, 0) + n
    science = max((k for k in perks if k != ARMORER_1), key=lambda k: k, default=None)
    parts = [(TORSO, 1)] + sorted(total.items())
    cobj = record("COBJ", COBJ_ID, b"".join([
        text("EDID", EDID + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in parts)),
        text("DESC", "Uses up the matching T-51 piece, a servo mod, a Lining C and a car part."),
        u32("CNAM", ARMO_ID), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]
        + [sub("CTDA", perks[k]) for k in (science, ARMORER_1) if k in perks]))
    return mods, armo, cobj, naming(INNR_ID, EDID + "Naming", {"T-51": "Cherry Bomb"}), arma, extra


def build():
    made = [piece(*p) for p in PIECES]
    groups = [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
              ("OMOD", [o for m in made for o in m[0]]), ("ARMA", [m[4] for m in made if m[4]]),
              ("ENCH", [x for m in made for x in m[5] if x[:4] == b"ENCH"]),
              ("MGEF", [x for m in made for x in m[5] if x[:4] == b"MGEF"])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
