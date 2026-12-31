#!/usr/bin/env python3
"""The Black Goat (the Dark Whisperer until 2026-12-30; files and ids keep the old name) (Bone / Horror / Glowing), six X-01 pieces: records for build_plugin.build() to merge, as build/bearowl.py.

Each armor is a copy of the vanilla X-01 piece; its default combination swaps the vanilla model mod for our own mod (vanilla OMOD data,
our model path) and Lining A for Lining C; the mod keywords are stripped (no mod slots). Recipes (PAX tab) use up the matching X-01 piece.
Names and descriptions come from docs/whisperer/text.md. Ids 0x03000959-0x0300098F and
0x03000A77-0x03000A7A (the worn enchantments of the 2026-12-24 layout), 0x030009D8-0x030009DC (the madness, 2026-12-30; docs/whisperer/sheet.md)
and 0x03000F00-0x03000F0B (the arms' punches, the script effects) and 0x03000F0C (a test readout). Standard library; game-derived output: keep it out of git."""
import struct
from pathlib import Path

import esp
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, attached_script, naming, record, sub, text, u32
from cherrybomb import MISC_NULL, includes, mod_costs, vanilla

# (vanilla armor, its model mod, own mod id, own armor id, own recipe id, edid, name, model)
TEXT = settext.read_text("whisperer")
PIECES = ((0x00154AC8, 0x001681E9, 0x03000959, 0x0300095A, 0x0300095B, "PAXWhispTorso", TEXT["torso"]["name"], r"PAX\Whisperer\Torso.nif"),
          (0x00154AC3, 0x001681EB, 0x0300095C, 0x0300095D, 0x0300095E, "PAXWhispLArm", TEXT["left arm"]["name"], r"PAX\Whisperer\LeftArm.nif"),
          (0x00154AC4, 0x001681ED, 0x0300095F, 0x03000960, 0x03000961, "PAXWhispRArm", TEXT["right arm"]["name"], r"PAX\Whisperer\RightArm.nif"),
          (0x00154AC5, 0x001681EA, 0x03000962, 0x03000963, 0x03000964, "PAXWhispHelmet", TEXT["helmet"]["name"], r"PAX\Whisperer\Helmet.nif"),
          (0x00154AC6, 0x001681EC, 0x03000965, 0x03000966, 0x03000967, "PAXWhispLLeg", TEXT["left leg"]["name"], r"PAX\Whisperer\LeftLeg.nif"),
          (0x00154AC7, 0x001681EE, 0x03000968, 0x03000969, 0x0300096A, "PAXWhispRLeg", TEXT["right leg"]["name"], r"PAX\Whisperer\RightLeg.nif"))


# The lock (as Pack Pouncer, build/bearowl.py): Lining C in place of Lining A (was B until 2026-12-17), and every "ma_" keyword but X-01 and Material
# stripped, so the workbench offers no mod swap; the paint cannot change the look (the models name our own dark materials).
LINING_C = {0x77DA8: 0x1834E9, 0x77DA5: 0x1834D9, 0x77DA7: 0x1834DD, 0x77DA6: 0x1834D5}      # torso, arm, leg, helmet: Lining A -> Lining C (name kept; was B until 2026-12-17)
KEEP_KEYWORDS = {0x18DFCA, 0x18DFCB}                                                          # ma_PA_X01, ma_PA_Material
HEADLAMP_PURPLE = {0x16B6E5: 0x1EC0EE}                                                         # helmet: the default headlamp -> PA_X01_Helmet_Headlamp_Purple (the eye lights, fixed purple, 2026-12-17)
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"}) if (esp.edid(r) or "").startswith("ma_") and f not in KEEP_KEYWORDS}


# Recipes (owner, 2026-12-17; docs/whisperer/notes.md, "Crafting recipes"): the vanilla X-01 piece, Lining C, Rusty Knuckles on the arms and Optimized Servos on the legs (2026-12-30, in place of the stealth mods),
# and the Frenzy and Intimidate grenade ingredients split across the pieces. Nuka-World is the second master, so its fever blossom reads 01xxxxxx.
# (dirty water was dropped from the right arm 2026-12-17: owner, it only exists in survival mode)
FEVER, SPRINGS, ANTIFREEZE, DIRTY_WATER, ADHESIVE_, ALUMINUM_ = 0x0101CD24, 0x0001FABC, 0x00060E73, 0x000366BF, 0x0001FAA5, 0x0001FA91
KNUCKLES_MOD, SERVOS_MOD = 0x1CCE17, 0x1D024C                          # PA_X01_Arm_Misc_Bleed (only its price), PA_X01_Leg_Misc_OptimizedServos (fitted to both legs)
SHARE = {0x00154AC8: ("torso", {ADHESIVE_: 2, ALUMINUM_: 1, FEVER: 1}), 0x00154AC5: ("helmet", {ADHESIVE_: 1, SPRINGS: 1, FEVER: 2}),
         0x00154AC3: ("arm", {ADHESIVE_: 1, ALUMINUM_: 1, FEVER: 1, ANTIFREEZE: 1}), 0x00154AC4: ("arm", {ADHESIVE_: 1, ALUMINUM_: 1, FEVER: 1}),
         0x00154AC6: ("leg", {ADHESIVE_: 1, SPRINGS: 1, FEVER: 1}), 0x00154AC7: ("leg", {ALUMINUM_: 1, FEVER: 1})}
LINING_OF = {"torso": 0x1834E9, "arm": 0x1834D9, "leg": 0x1834DD, "helmet": 0x1834D5}


def recipe_parts(armor):
    """(components, perk checks) for one piece: the X-01 piece used up, then every mod's vanilla cost and the grenade share."""
    kind, share = SHARE[armor]
    total, perks = mod_costs({LINING_OF[kind]} | {"arm": {KNUCKLES_MOD}, "leg": {SERVOS_MOD}}.get(kind, set()))
    for item, n in share.items():
        total[item] = total.get(item, 0) + n
    want = {0x264D9, 0x1797EA if kind != "helmet" else 0x4B255}                    # Science 1; Armorer 4 (helmet: Armorer 2, from Muffled)
    return [(armor, 1)] + sorted(total.items()), [perks[k] for k in perks if k in want]


WORDS = TEXT["general"]["word"]
NAMING = 0x0300098F                      # the naming rules: "X-01" and Lining C's "X-01 Mk. III" both read as the set's name
DESCS = {0x00154AC8: TEXT["torso"]["description"], 0x00154AC5: TEXT["helmet"]["description"], 0x00154AC3: TEXT["left arm"]["description"],
         0x00154AC4: TEXT["right arm"]["description"], 0x00154AC6: TEXT["left leg"]["description"], 0x00154AC7: TEXT["right leg"]["description"]}


def piece(armor, vmod, own_mod, own, recipe, edid, name, model):
    mod = dict(vanilla("OMOD", vmod))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    included = [own_mod if m == vmod else m for m in includes(armor, vmod)]
    if not any(m in LINING_C for m in included):
        raise SystemExit("FAIL: the default combination has no Lining A to replace")
    included = [HEADLAMP_PURPLE.get(LINING_C.get(m, m), LINING_C.get(m, m)) for m in included]
    if own in (LLEG, RLEG):
        if included.count(MISC_NULL) != 1:
            raise SystemExit("FAIL: the leg has no empty mod slot to fill")
        included = [SERVOS_MOD if m == MISC_NULL else m for m in included]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", armor):
        if tag == "DESC":
            body.append(text("DESC", DESCS[armor]))
        elif tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "INRD":
            body.append(u32("INRD", NAMING))
        elif tag == "EITM":
            pass
        elif tag == "KSIZ":
            pass                                         # rewritten with the keywords, just below
        elif tag == "KWDA":
            keys = [k for (k,) in struct.iter_unpack("<I", data) if k not in MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub("KWDA", struct.pack("<%dI" % len(keys), *keys))]
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    if own in WORN:
        body.append(u32("EITM", WORN[own]))  # an armor has one worn enchantment: all its effects are in it
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in recipe_parts(armor)[0])),
        text("DESC", TEXT["general"]["recipe"]),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)] + [sub("CTDA", c) for c in recipe_parts(armor)[1]]))
    return omod, record("ARMO", own, b"".join(body)), cobj


NEAR_BLACK = (10, 10, 12)
AURAS = {"A": 0x0300096B, "B": 0x0300096E, "C": 0x03000971, "D": 0x03000974, "F": 0x03000978, "G": 0x0300097B, "H": 0x0300097E}      # first id of each (shader, effect, enchantment)
LIVE = ("G", "H")      # G: the vanilla radiation shader in purple, motes and cloud (the one the torso's script plays); H: motes only. The smoke, fire and ability tests are kept below, unused


DEATH_SHADER = 0x0300098E


def death_shader():
    """The roar's cloud on a kill's corpse: the radiation shader in the aura's purple (our particle file AuraParticlesK.nif, models/writeaura.py variant K)."""
    body = []
    for tag, data in vanilla("EFSH", 0x0022579E):
        if tag == "EDID":
            data = b"PAXWhispDeathShader\0"
        elif tag == "MODL":
            data = b"PAX\\Whisperer\\AuraParticlesK.nif\0"
        elif tag == "DNAM":
            d = bytearray(data)
            d[52:55] = bytes((0xAA, 0x55, 0xFF))
            for off in (12, 112, 116):
                top = max(d[off:off + 3])
                d[off:off + 3] = bytes(round(top * c) for c in (0.667, 0.333, 1.0))
            data = bytes(d)
        body.append(sub(tag, data))
    return record("EFSH", DEATH_SHADER, b"".join(body))


def aura(letter):
    """A near-black wisp: a copy of the legendary poison shader recoloured and pointed at the particle file for this variant
    (models/writeaura.py), a copy of the legendary radioactive effect that plays it, and a constant-effect armor enchantment.
    The DNAM colour offsets (12 fill, 52 edge, 112/116/120 keys) were found by comparing vanilla shaders."""
    first = AURAS[letter]
    shader = first
    efsh = []
    if letter in ("G", "H"):
        # the radiation shader in purple (#aa55ff): the edge colour set, the colour keys tinted at their own brightness, our particle file
        efsh = []
        for t, data in vanilla("EFSH", 0x0022579E):
            if t == "EDID":
                data = ("PAXWhispAuraShader" + letter + "\0").encode()
            elif t == "MODL":
                data = ("PAX\\Whisperer\\AuraParticles" + letter + ".nif\0").encode()
            elif t == "DNAM":
                d = bytearray(data)
                d[52:55] = bytes((0xAA, 0x55, 0xFF))
                for off in (12, 112, 116):
                    top = max(d[off:off + 3])
                    d[off:off + 3] = bytes(round(top * c) for c in (0.667, 0.333, 1.0))
                data = bytes(d)
            efsh.append(sub(t, data))
    for tag, data in vanilla("EFSH", 0x000303B0 if letter == "F" else 0x0022579D) if letter not in ("G", "H") else ():      # F: the vanilla fire shader FireFXS01
        if tag == "EDID":
            data = ("PAXWhispAuraShader" + letter + "\0").encode()
        elif tag == "MODL":
            data = ("PAX\\Whisperer\\AuraParticles" + letter + ".nif\0").encode()
        elif tag == "NAM8":
            data = b"PAX\\Whisperer\\AuraGrad.dds\0"       # the colour ramp: vanilla is yellow-green
        elif tag == "DNAM":
            d = bytearray(data)
            for off in (12, 52, 108, 112, 116):   # fill, edge, then the three colour keys (108 is green in the poison shader)
                d[off:off + 3] = bytes(NEAR_BLACK)
            for off in (28, 68, 80, 84):       # fill and edge alpha ratios: no membrane (the glow skin over the armor), particles only
                struct.pack_into("<f", d, off, 0.0)
            data = bytes(d)
        efsh.append(sub(tag, data))
    mgef = []
    for tag, data in vanilla("MGEF", 0x001FE6AF):
        if tag == "EDID":
            data = ("PAXWhispAuraEffect" + letter + "\0").encode()
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<II", d, 32, shader, shader)
            struct.pack_into("<I", d, 136, 0)          # the perk the legendary effect applies (radiation to those near)       # hit shader and enchant shader slots: the first is timed, the second persists
            data = bytes(d)
        mgef.append(sub(tag, data))
    enit = dict(vanilla("ENCH", 0x00245BDE))["ENIT"]
    ench = b"".join([text("EDID", "PAXWhispAuraEnch" + letter), sub("OBND", bytes(12)), text("FULL", "Shadow " + letter),
                     sub("ENIT", enit), u32("EFID", first + 1), sub("EFIT", struct.pack("<fII", 1.0, 0, 900))])
    return (record("EFSH", first, b"".join(efsh)) if efsh else b""), record("MGEF", first + 1, b"".join(mgef)), record("ENCH", first + 2, ench)


SPELL_A = 0x03000977
BREATH_EFFECT = 0x03000F08       # retired 2026-12-30: 0x03000981 (the pulse) and 0x03000983 (the +10 to pacify)
TORSO, LARM, RARM, HELMET, LLEG, RLEG = 0x0300095A, 0x0300095D, 0x03000960, 0x03000963, 0x03000966, 0x03000969
# The worn enchantment of each piece; the legs have none, their vanilla mod does it all. Retired with older layouts, never reuse: 0x03000982, 0x03000A78 (left arm),
# 0x03000984, 0x03000A79 (right arm), 0x03000988, 0x03000A7A, 0x030009D9 (helmet), 0x03000989, 0x03000A77, 0x030009D8 (torso), 0x0300098A, 0x0300098B (legs), and the stealth effects
# 0x0300098C and 0x0300098D (stealth is gone from every piece: owner, 2026-12-30). New ids, so an old piece in a save cannot run a new effect under an old number.
WORN = {TORSO: 0x03000F0A, HELMET: 0x03000F0B, RARM: 0x03000F03, LARM: 0x03000F07}
PUNCH_PERK, PUNCH_SPELL, TEETH_EFFECT, TUSK_EFFECT = 0x03000F00, 0x03000F01, 0x03000F02, 0x03000F06      # retired: 0x03000F04 and 0x03000F05, the tusk's own perk and spell
# What a punch does, with either fist (owner, 2026-12-30: bleed on one arm, poison on the other, more on the mad; the numbers are proposed)
BLEED_SECOND, BLEED_SECONDS, MAD_BLEED = 4.0, 3, 4.0            # damage a second, and this much more on the mad; every punch adds another, as Pack Pouncer's
POISON_SECOND, POISON_SECONDS = 5.0, 5                          # a new punch restarts it; Kaiju's is 10
KNUCKLES_SPELL, POISON = 0x24848D, 0x000856FA                   # vanilla's X-01 bleed, whose damage effect stacks, and the poison legendary's effect
HAS_MAGIC_EFFECT = 214
READOUT, READOUT_EFFECT = False, 0x03000F0C                      # for testing only: the right arm says what your enemy loses each second (PAX:BleedReadout). False for a release
MADNESS_EFFECT = 0x03000F09                  # retired with the fear roar, 2026-12-30: 0x03000985 (its explosion), 0x03000986 (its enchantment) and 0x03000987 (its effect)
KILL_EXPL, SELF_EXPL, MADNESS = 0x030009DA, 0x030009DB, 0x030009DC
MAD_RADIUS = 300.0      # game units, about 4 m: "a small area" (owner, 2026-12-30). The vanilla frenzy grenades' is 200
MAD_LEVEL, MAD_SECONDS = 999.0, 30      # Frenzy's magnitude is the highest level it works on: the grenades' 50 is a cap, the Enraging legendary's 999 is none
YAO_EXPL, FRENZY_EXPL, FRENZY_ENCH, FRENZY_EFFECT = 0x001073CC, 0x00216214, 0x000E98E1, 0x000E98E2      # the effect skips you, companions, children, robots, synths and turrets
NUKA_WORLD, DISCIPLES_EXPL = GAME.with_name("DLCNukaWorld.esm"), 0x0102618D
HOSTILE_TO = 719        # condition: is the target hostile to this actor (as vanilla's Pain Train and Disarm effects use it)
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716      # PA_MedicPumpEffect, EnchPA_MedicPump: a constant effect that can carry a script


def worn(piece_id, edid, name, effects):
    """A piece's worn enchantment: constant, no charge, holding these EFID/EFIT pairs."""
    return record("ENCH", WORN[piece_id], b"".join([
        text("EDID", edid), sub("OBND", bytes(12)), text("FULL", name), sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), effects]))


EP_ENCH = 0x00084279                             # vanilla: EnchPA_EmergencyProtocols (speed +25 and half damage under 20% health)
EP_CUT = 0x0008427B                              # PA_EmergencyProtocolsEffect: gives the perk that halves damage; the perk (0x0008427A) holds the 20% check itself


def vanilla_effects(ench_id):
    """The (EFID, EFIT, [CTDA, ...]) groups of a vanilla enchantment, bytes as they are: we reuse its effects with their conditions."""
    groups = []
    for tag, d in vanilla("ENCH", ench_id):
        if tag == "EFID":
            groups.append([d, None, []])
        elif tag == "EFIT":
            groups[-1][1] = d
        elif tag == "CTDA":
            groups[-1][2].append(d)
    return groups


def getaway():
    """Half damage under 20% health, as vanilla's Emergency Protocols has it, without its +25 speed (owner, 2026-12-24). The slowed time is in PAX:GoatBreath:
    vanilla's legendary effect, copied here before, did nothing in play (owner, 2026-12-30)."""
    kept = [g for g in vanilla_effects(EP_ENCH) if struct.unpack("<I", g[0])[0] == EP_CUT]
    if len(kept) != 1:
        raise SystemExit("FAIL: the getaway should be one vanilla effect, found %d" % len(kept))
    return b"".join(sub("EFID", i) + sub("EFIT", t) + b"".join(sub("CTDA", c) for c in cs) for i, t, cs in kept)


def script_effect(fid, edid, script, name):
    """A copy of the Medic Pump effect that runs our script while the piece is worn: (the effect's record, its EFID/EFIT pair)."""
    effect = record("MGEF", fid, b"".join([
        text("EDID", edid), attached_script(script), text("FULL", name),
        sub("DATA", dict(vanilla("MGEF", MEDIC_EFFECT))["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    return effect, u32("EFID", fid) + sub("EFIT", dict(vanilla("ENCH", MEDIC_ENCH))["EFIT"])


def layout():
    """(script effects, worn enchantments) of the six pieces. Madness from two places (owner, 2026-12-30): a kill sets it off round the one who fell (helmet),
    and dropping under 20% health sets it off round the wearer (torso, whose script also plays the aura), beside the getaway. The arms are in punches(); the legs carry a vanilla mod."""
    pulse, pulse_on = script_effect(BREATH_EFFECT, "PAXWhispBreathEffect", "PAX:GoatBreath", "Black Goat's Last Breath")
    kill, kill_on = script_effect(MADNESS_EFFECT, "PAXWhispMadnessEffect", "PAX:GoatMadness", "Black Goat's Madness")
    return [pulse, kill], [
        worn(TORSO, "PAXWhispTorsoEnch", "Black Goat's Last Breath", pulse_on + getaway()),
        worn(HELMET, "PAXWhispHelmetEnch", "Black Goat's Madness", kill_on)]


def punches():
    """The arms: each worn enchantment gives the same hidden perk, and the perk puts one spell on whoever an unarmed hit lands on; the spell's effects ask which arm
    is worn. One spell for both, as vanilla's PA_CommonArm: with a perk and a spell for each arm only the poison landed (readout, 2026-12-30). The arm of teeth
    bleeds, twice as much on someone our own madness (or any HalluciGen gas) has hold of; the tusk arm poisons."""
    import kaiju
    damage = next(struct.unpack("<I", d)[0] for t, d in vanilla("SPEL", KNUCKLES_SPELL) if t == "EFID")
    teeth, tusk, punch = "PAXWhispTeeth", "PAXWhispTusk", "PAXWhispPunch"

    def has(effect, caster):      # run on 1: the one who punches, as in vanilla's bleed; 0: the one who is hit
        return ("CTDA", struct.pack("<B3xfH2xIIIIi", 0x00, 1.0, HAS_MAGIC_EFFECT, effect, 0, int(caster), 0, -1))

    fields = esp.subs(kaiju.hit_spell(PUNCH_SPELL, punch, "Black Goat's Punch", ())[24:])
    for effect, size, seconds, checks in ((damage, BLEED_SECOND, BLEED_SECONDS, [has(TEETH_EFFECT, True)]),
                                          (damage, MAD_BLEED, BLEED_SECONDS, [has(TEETH_EFFECT, True), has(FRENZY_EFFECT, False)]),
                                          (POISON, POISON_SECOND, POISON_SECONDS, [has(TUSK_EFFECT, True)])):
        fields += [("EFID", struct.pack("<I", effect)), ("EFIT", struct.pack("<fII", size, 0, seconds))] + checks
    made = (kaiju.perk_worn(PUNCH_PERK, TEETH_EFFECT, WORN[RARM], teeth, "Arm of Teeth") + kaiju.perk_worn(PUNCH_PERK, TUSK_EFFECT, WORN[LARM], tusk, "Poisoned Tusk")
            + [("SPEL", [record("SPEL", PUNCH_SPELL, b"".join(sub(t, d) for t, d in fields))]),
               ("PERK", [kaiju.punch_perk(PUNCH_PERK, punch, "Black Goat's Punch", PUNCH_SPELL)])])
    if READOUT:
        effect, on = script_effect(READOUT_EFFECT, "PAXWhispReadoutEffect", "PAX:BleedReadout", "Bleed Readout")
        n = next(k for k, (tag, rs) in enumerate(made) if tag == "ENCH")      # the teeth's own enchantment comes first
        made[n] = ("ENCH", [record("ENCH", WORN[RARM], made[n][1][0][24:] + on)])
        made.append(("MGEF", [effect]))
    return made


def madness():
    """Two explosions without damage and the enchantment both carry: vanilla's Frenzy effect for MAD_SECONDS, at any level, only on those hostile to you.
    The kill's looks like the Yao Guai roar (an empty model and a shake; the script adds the dark cloud); the wearer's own is the Disciples' frenzy grenade's."""
    yao, out = dict(vanilla("EXPL", YAO_EXPL)), []
    disciples = [r for _, f, r in esp.records(str(NUKA_WORLD), {"EXPL"}) if f == DISCIPLES_EXPL]
    if len(disciples) != 1:
        raise SystemExit("FAIL: the Disciples' frenzy explosion is not in " + str(NUKA_WORLD))
    for fid, edid, source, look in ((KILL_EXPL, "PAXWhispKillMadness", vanilla("EXPL", FRENZY_EXPL), yao), (SELF_EXPL, "PAXWhispSelfMadness", disciples[0], {})):
        body = []
        for tag, data in source:
            if tag == "EDID":
                data = edid.encode() + b"\0"
            elif tag in ("MODL", "MODT", "MNAM"):
                data = look.get(tag, data)
            elif tag == "EITM":
                data = struct.pack("<I", MADNESS)
            elif tag == "DATA":
                d = bytearray(data)
                struct.pack_into("<f", d, 40, MAD_RADIUS)
                data = bytes(d)
            body.append(sub(tag, data))
        out.append(record("EXPL", fid, b"".join(body)))
    mad = record("ENCH", MADNESS, b"".join([
        text("EDID", "PAXWhispMadness"), sub("OBND", bytes(12)), text("FULL", "Black Goat's Madness"),
        sub("ENIT", dict(vanilla("ENCH", FRENZY_ENCH))["ENIT"]), u32("EFID", FRENZY_EFFECT),
        sub("EFIT", struct.pack("<fII", MAD_LEVEL, 0, MAD_SECONDS)),
        sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0x00, 1.0, HOSTILE_TO, 0x14, 0, 0, 0, -1))]))
    return out, mad


def ability():
    """The A shader as an ability, to test whether the effect lasts: a copy of the legendary radioactive spell with only
    the shader effect (duration 900 as vanilla). Add it from the console: player.addspell <id>."""
    spit = dict(vanilla("SPEL", 0x001FE6AE))["SPIT"]
    return record("SPEL", SPELL_A, b"".join([text("EDID", "PAXWhispAuraAbility"), sub("OBND", bytes(12)), text("FULL", "Shadow ability"),
                                             sub("SPIT", spit), u32("EFID", AURAS["A"] + 1),
                                             sub("EFIT", struct.pack("<fII", 1.0, 0, 900))]))


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    auras = [aura(letter) for letter in LIVE]
    script_effects, worn_enchantments = layout()
    mad_blasts, mad = madness()
    return [("OMOD", [m[0] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("EFSH", [a[0] for a in auras] + [death_shader()]),
            ("MGEF", [a[1] for a in auras] + script_effects),
            ("ENCH", [a[2] for a in auras] + [mad] + worn_enchantments),
            ("EXPL", mad_blasts), ("INNR", [naming(NAMING, "PAXWhispNaming", {"X-01": WORDS, "X-01 Mk. III": WORDS}, mod_words=False)])] + punches()
