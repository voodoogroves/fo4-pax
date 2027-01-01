#!/usr/bin/env python3
"""The Black Goat (the Dark Whisperer until 2026-12-30; files and ids keep the old name) (Bone / Horror / Glowing), six X-01 pieces: records for build_plugin.build() to merge, as build/bearowl.py.

Each armor is a copy of the vanilla X-01 piece; its default combination swaps the vanilla model mod for our own mod (vanilla OMOD data,
our model path), Lining A for Lining D and the empty mod slot for the piece's own mod (`FITTED`); the mod keywords are stripped (no mod slots). Recipes (PAX tab) use up the matching X-01 piece.
Names and descriptions come from docs/whisperer/text.md. Ids 0x04000959-0x0400098F and
0x04000A77-0x04000A7A (the worn enchantments of the 2026-12-24 layout), 0x040009D8-0x040009DC (the madness, 2026-12-30; docs/whisperer/sheet.md)
0x04000F09, 0x04000F0B and 0x04000F10-0x04000F13 (the script effects and worn enchantments) and 0x04000F0F (the arm mod made to fit a leg). Standard library; game-derived output: keep it out of git."""
import struct
from pathlib import Path

import esp
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, attached_script, naming, record, sub, text, u32
from cherrybomb import MISC_NULL, includes, mod_costs, vanilla

# (vanilla armor, its model mod, own mod id, own armor id, own recipe id, edid, name, model)
TEXT = settext.read_text("whisperer")
PIECES = ((0x00154AC8, 0x001681E9, 0x04000959, 0x0400095A, 0x0400095B, "PAXWhispTorso", TEXT["torso"]["name"], r"PAX\Whisperer\Torso.nif"),
          (0x00154AC3, 0x001681EB, 0x0400095C, 0x0400095D, 0x0400095E, "PAXWhispLArm", TEXT["left arm"]["name"], r"PAX\Whisperer\LeftArm.nif"),
          (0x00154AC4, 0x001681ED, 0x0400095F, 0x04000960, 0x04000961, "PAXWhispRArm", TEXT["right arm"]["name"], r"PAX\Whisperer\RightArm.nif"),
          (0x00154AC5, 0x001681EA, 0x04000962, 0x04000963, 0x04000964, "PAXWhispHelmet", TEXT["helmet"]["name"], r"PAX\Whisperer\Helmet.nif"),
          (0x00154AC6, 0x001681EC, 0x04000965, 0x04000966, 0x04000967, "PAXWhispLLeg", TEXT["left leg"]["name"], r"PAX\Whisperer\LeftLeg.nif"),
          (0x00154AC7, 0x001681EE, 0x04000968, 0x04000969, 0x0400096A, "PAXWhispRLeg", TEXT["right leg"]["name"], r"PAX\Whisperer\RightLeg.nif"))


# The lock (as Pack Pouncer, build/bearowl.py): Lining D in place of Lining A (owner, 2026-12-30: he stays in the fight; C before), and every "ma_" keyword but X-01 and Material
# stripped, so the workbench offers no mod swap; the paint cannot change the look (the models name our own dark materials).
LINING_D = {0x77DA8: 0x1834EA, 0x77DA5: 0x1834DA, 0x77DA7: 0x1834DE, 0x77DA6: 0x1834D6}      # torso, arm, leg, helmet: Lining A -> Lining D (reads "Mk. IV" in game)
KEEP_KEYWORDS = {0x18DFCA, 0x18DFCB}                                                          # ma_PA_X01, ma_PA_Material
HEADLAMP_PURPLE = {0x16B6E5: 0x1EC0EE}                                                         # helmet: the default headlamp -> PA_X01_Helmet_Headlamp_Purple (the eye lights, fixed purple, 2026-12-17)
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"}) if (esp.edid(r) or "").startswith("ma_") and f not in KEEP_KEYWORDS}


# Recipes (owner, 2026-12-17; docs/whisperer/notes.md, "Crafting recipes"): the vanilla X-01 piece, Lining D, the price of the mod each piece carries (`PRICE`, 2026-12-30),
# and the Frenzy and Intimidate grenade ingredients split across the pieces. Nuka-World is the second master, so its fever blossom reads 01xxxxxx.
# (dirty water was dropped from the right arm 2026-12-17: owner, it only exists in survival mode)
FEVER, SPRINGS, ANTIFREEZE, DIRTY_WATER, ADHESIVE_, ALUMINUM_ = 0x0101CD24, 0x0001FABC, 0x00060E73, 0x000366BF, 0x0001FAA5, 0x0001FA91
# The dedicated puncher, as Cherry Bomb is the sprinter (owner, 2026-12-30): every limb is a punching mod. All vanilla mods, Rusty Knuckles
# too (owner: stacking on four limbs is more than enough, no double bleed on the mad), each in the piece's empty mod slot. The bracers have no leg version, so the legs get copies with a leg mod's target keywords, as Cherry Bomb's CLONES.
KNUCKLES_MOD, HYDRAULIC_MOD, EMERGENCY_MOD = 0x1CCE17, 0x203747, 0x1D032B      # PA_X01_Arm_Misc_Bleed, _Unarmed; PA_X01_Torso_Misc_Emergency
X01_LEG_MOD = 0x1D024C                                                  # PA_X01_Leg_Misc_OptimizedServos: whose target keywords the copies take
# Since 2027-01-01 (owner): Hydraulic Bracers on both arms, the bleed on the left leg, madness when cornered on the right leg, which has no mod.
# Retired then, never reuse: 0x04000F0D and 0x04000F0E, Hydraulic and Optimized Bracers made to fit a leg.
BLEED_LEG = 0x04000F0F
CLONES = {BLEED_LEG: (KNUCKLES_MOD, "PAXWhispLegBleed", "Rusty Knuckles", "Unarmed attacks cause bleeding.")}
PRICE = {0x00154AC8: EMERGENCY_MOD, 0x00154AC4: HYDRAULIC_MOD, 0x00154AC3: HYDRAULIC_MOD, 0x00154AC6: KNUCKLES_MOD}      # by vanilla piece: the mod whose price it asks
# The one perk each piece asks for (owner, 2027-01-01), so that the suit comes at level 28 and 29: Blacksmith 3 on the punching limbs, Science 3 on the rest.
BLACKSMITH_3, SCIENCE_3 = 0x000264D8, 0x000264DB
PERK = {0x00154AC8: SCIENCE_3, 0x00154AC5: SCIENCE_3, 0x00154AC3: BLACKSMITH_3, 0x00154AC4: BLACKSMITH_3, 0x00154AC6: BLACKSMITH_3, 0x00154AC7: SCIENCE_3}
SHARE = {0x00154AC8: ("torso", {ADHESIVE_: 2, ALUMINUM_: 1, FEVER: 1}), 0x00154AC5: ("helmet", {ADHESIVE_: 1, SPRINGS: 1, FEVER: 2}),
         0x00154AC3: ("arm", {ADHESIVE_: 1, ALUMINUM_: 1, FEVER: 1, ANTIFREEZE: 1}), 0x00154AC4: ("arm", {ADHESIVE_: 1, ALUMINUM_: 1, FEVER: 1}),
         0x00154AC6: ("leg", {ADHESIVE_: 1, SPRINGS: 1, FEVER: 1}), 0x00154AC7: ("leg", {ALUMINUM_: 1, FEVER: 2})}      # madness, as on the helmet: two blossoms
LINING_OF = {"torso": 0x1834EA, "arm": 0x1834DA, "leg": 0x1834DE, "helmet": 0x1834D6}


def recipe_parts(armor):
    """(components, the perk check) for one piece: the X-01 piece used up, then every mod's vanilla cost and the grenade share."""
    kind, share = SHARE[armor]
    total, perks = mod_costs({LINING_OF[kind]} | ({PRICE[armor]} if armor in PRICE else set()))
    for item, n in share.items():
        total[item] = total.get(item, 0) + n
    check = next(iter(perks.values()))             # any vanilla "has this perk" check, with ours in it
    return [(armor, 1)] + sorted(total.items()), [check[:12] + struct.pack("<I", PERK[armor]) + check[16:]]


WORDS = TEXT["general"]["word"]
NAMING = 0x0400098F                      # the naming rules: "X-01" and Lining D's "X-01 Mk. IV" both read as the set's name
DESCS = {0x00154AC8: TEXT["torso"]["description"], 0x00154AC5: TEXT["helmet"]["description"], 0x00154AC3: TEXT["left arm"]["description"],
         0x00154AC4: TEXT["right arm"]["description"], 0x00154AC6: TEXT["left leg"]["description"], 0x00154AC7: TEXT["right leg"]["description"]}


def leg_mods():
    """The arm mod as a leg mod: vanilla's data, a leg's target keywords."""
    fits = dict(vanilla("OMOD", X01_LEG_MOD))["MNAM"]
    return [record("OMOD", fid, b"".join([text("EDID", edid), text("FULL", name), text("DESC", about), sub("DATA", dict(vanilla("OMOD", source))["DATA"]), sub("MNAM", fits)]))
            for fid, (source, edid, name, about) in CLONES.items()]


def piece(armor, vmod, own_mod, own, recipe, edid, name, model):
    mod = dict(vanilla("OMOD", vmod))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    included = [own_mod if m == vmod else m for m in includes(armor, vmod)]
    if not any(m in LINING_D for m in included):
        raise SystemExit("FAIL: the default combination has no Lining A to replace")
    included = [HEADLAMP_PURPLE.get(LINING_D.get(m, m), LINING_D.get(m, m)) for m in included]
    if own in FITTED:
        if included.count(MISC_NULL) != 1:
            raise SystemExit("FAIL: %s has no empty mod slot to fill" % edid)
        included = [FITTED[own] if m == MISC_NULL else m for m in included]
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
AURAS = {"A": 0x0400096B, "B": 0x0400096E, "C": 0x04000971, "D": 0x04000974, "F": 0x04000978, "G": 0x0400097B, "H": 0x0400097E}      # first id of each (shader, effect, enchantment)
LIVE = ("G", "H")      # G: the vanilla radiation shader in purple, motes and cloud (the one the torso's script plays); H: motes only. The smoke, fire and ability tests are kept below, unused


DEATH_SHADER = 0x0400098E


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


SPELL_A = 0x04000977
AURA_EFFECT, BREATH_EFFECT = 0x04000F10, 0x04000F11       # retired 2027-01-01: 0x04000F08 (both in one, on the torso); 2026-12-30: 0x04000981 (the pulse) and 0x04000983 (the +10 to pacify)
TORSO, LARM, RARM, HELMET, LLEG, RLEG = 0x0400095A, 0x0400095D, 0x04000960, 0x04000963, 0x04000966, 0x04000969
# The mod in each piece's empty slot; the helmet and the right leg keep their empty one, their effect is in the worn enchantment
FITTED = {TORSO: EMERGENCY_MOD, RARM: HYDRAULIC_MOD, LARM: HYDRAULIC_MOD, LLEG: BLEED_LEG}
# The worn enchantment of each piece that needs one of ours. Retired with older layouts, never reuse: 0x04000982, 0x04000A78 (left arm),
# 0x04000984, 0x04000A79 (right arm), 0x04000988, 0x04000A7A, 0x040009D9 (helmet), 0x04000989, 0x04000A77, 0x040009D8 (torso), 0x0400098A, 0x0400098B (legs), and the stealth effects
# 0x0400098C and 0x0400098D (stealth is gone from every piece: owner, 2026-12-30). New ids, so an old piece in a save cannot run a new effect under an old number.
WORN = {TORSO: 0x04000F12, HELMET: 0x04000F0B, RLEG: 0x04000F13}      # retired 2027-01-01: 0x04000F0A (the torso's, with the madness)
# Retired 2026-12-30: 0x04000F00 to 0x04000F07 and 0x04000F0C, our own punches (bleed, poison, a test readout). How they worked: docs/whisperer/notes.md, "Our own punch effects"
MADNESS_EFFECT = 0x04000F09                  # retired with the fear roar, 2026-12-30: 0x04000985 (its explosion), 0x04000986 (its enchantment) and 0x04000987 (its effect)
KILL_EXPL, SELF_EXPL, MADNESS = 0x040009DA, 0x040009DB, 0x040009DC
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


def script_effect(fid, edid, script, name):
    """A copy of the Medic Pump effect that runs our script while the piece is worn: (the effect's record, its EFID/EFIT pair)."""
    effect = record("MGEF", fid, b"".join([
        text("EDID", edid), attached_script(script), text("FULL", name),
        sub("DATA", dict(vanilla("MGEF", MEDIC_EFFECT))["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    return effect, u32("EFID", fid) + sub("EFIT", dict(vanilla("ENCH", MEDIC_ENCH))["EFIT"])


def layout():
    """(script effects, worn enchantments) of the six pieces. Madness from two places (owner, 2026-12-30): a kill sets it off round the one who fell (helmet),
    and dropping under 20% health sets it off round the wearer (right leg; owner, 2027-01-01, the torso before). The torso's own script plays the aura, beside vanilla's Emergency Protocols in its mod slot. The other limbs carry vanilla mods (FITTED)."""
    pulse, pulse_on = script_effect(BREATH_EFFECT, "PAXWhispBreathEffect", "PAX:GoatBreath", "Black Goat's Last Breath")
    glow, glow_on = script_effect(AURA_EFFECT, "PAXWhispAuraEffect", "PAX:GoatAura", "Black Goat's Aura")
    kill, kill_on = script_effect(MADNESS_EFFECT, "PAXWhispMadnessEffect", "PAX:GoatMadness", "Black Goat's Madness")
    return [glow, pulse, kill], [
        worn(TORSO, "PAXWhispTorsoEnch", "Black Goat's Aura", glow_on),
        worn(RLEG, "PAXWhispLegRightEnch", "Black Goat's Last Breath", pulse_on),
        worn(HELMET, "PAXWhispHelmetEnch", "Black Goat's Madness", kill_on)]


def madness():
    """Two explosions without damage and the enchantment both carry: vanilla's Frenzy effect for MAD_SECONDS, at any level, only on those hostile to you.
    Both burst in the green cloud of the Disciples' frenzy grenade (owner, 2026-12-30). The kill's shakes the screen as the Yao Guai roar does, without the grenade's tint, since it comes
    with every kill; its script adds the dark cloud on the body."""
    yao, out = dict(vanilla("EXPL", YAO_EXPL)), []
    disciples = [r for _, f, r in esp.records(str(NUKA_WORLD), {"EXPL"}) if f == DISCIPLES_EXPL]
    if len(disciples) != 1:
        raise SystemExit("FAIL: the Disciples' frenzy explosion is not in " + str(NUKA_WORLD))
    green = {t: d for t, d in disciples[0] if t in ("MODL", "MODT")}
    for fid, edid, source, look in ((KILL_EXPL, "PAXWhispKillMadness", vanilla("EXPL", FRENZY_EXPL), {**green, "MNAM": yao["MNAM"]}), (SELF_EXPL, "PAXWhispSelfMadness", disciples[0], {})):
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
                struct.pack_into("<2f", d, 36, MAD_RADIUS, MAD_RADIUS)      # the blast's reach, then how far its screen effect is felt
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
    return [("OMOD", [m[0] for m in made] + leg_mods()), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("EFSH", [a[0] for a in auras] + [death_shader()]),
            ("MGEF", [a[1] for a in auras] + script_effects),
            ("ENCH", [a[2] for a in auras] + [mad] + worn_enchantments),
            ("EXPL", mad_blasts), ("INNR", [naming(NAMING, "PAXWhispNaming", {"X-01": WORDS, "X-01 Mk. IV": WORDS}, mod_words=False)])]
