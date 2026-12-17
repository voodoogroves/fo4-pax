#!/usr/bin/env python3
"""Build PAXWhispererTest.esp, a throwaway look test of the Dark Whisperer: six X-01 pieces (torso, both arms, helmet, both legs)
wearing models/writewhisperer.py's output, each a one-steel recipe on the chemistry station's Utility tab. Standard library.

  python3 -I build/test/build_whisperer.py OUT.esp

Each armor is a copy of the vanilla X-01 piece; its default combination swaps the vanilla model mod for our own mod
(vanilla OMOD data, our model path) and Lining A for Lining B; the mod keywords are stripped (no mod slots). Paint is fixed by the models. Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_plugin import CHEMLAB, RECIPE_UTILITY, STEEL, group, record, sub, text, u32  # noqa: E402
from cherrybomb import includes, vanilla  # noqa: E402
import esp  # noqa: E402
from build_plugin import GAME, attached_script  # noqa: E402

# (vanilla armor, its model mod, own mod id, own armor id, own recipe id, edid, name, model)
PIECES = ((0x00154AC8, 0x001681E9, 0x01000810, 0x01000811, 0x01000812, "PAXWhispTorso", "Whisperer X-01 Torso (test)", r"PAX\Whisperer\Torso.nif"),
          (0x00154AC3, 0x001681EB, 0x01000813, 0x01000814, 0x01000815, "PAXWhispLArm", "Whisperer X-01 Left Arm (test)", r"PAX\Whisperer\LeftArm.nif"),
          (0x00154AC4, 0x001681ED, 0x01000816, 0x01000817, 0x01000818, "PAXWhispRArm", "Whisperer X-01 Right Arm (test)", r"PAX\Whisperer\RightArm.nif"),
          (0x00154AC5, 0x001681EA, 0x01000819, 0x0100081A, 0x0100081B, "PAXWhispHelmet", "Whisperer X-01 Helmet (test)", r"PAX\Whisperer\Helmet.nif"),
          (0x00154AC6, 0x001681EC, 0x0100081C, 0x0100081D, 0x0100081E, "PAXWhispLLeg", "Whisperer X-01 Left Leg (test)", r"PAX\Whisperer\LeftLeg.nif"),
          (0x00154AC7, 0x001681EE, 0x0100081F, 0x01000820, 0x01000821, "PAXWhispRLeg", "Whisperer X-01 Right Leg (test)", r"PAX\Whisperer\RightLeg.nif"))


# The lock (as Pack Pouncer, build/bearowl.py): Lining B ("Mk. II") in place of Lining A, and every "ma_" keyword but X-01 and Material
# stripped, so the workbench offers no mod swap; the paint cannot change the look (the models name our own dark materials).
LINING_B = {0x77DA8: 0x1834D4, 0x77DA5: 0x1834D0, 0x77DA7: 0x1834D1, 0x77DA6: 0x1834CF}      # torso, arm, leg, helmet: Lining A -> Lining B
KEEP_KEYWORDS = {0x18DFCA, 0x18DFCB}                                                          # ma_PA_X01, ma_PA_Material
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"}) if (esp.edid(r) or "").startswith("ma_") and f not in KEEP_KEYWORDS}


def piece(armor, vmod, own_mod, own, recipe, edid, name, model):
    mod = dict(vanilla("OMOD", vmod))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    included = [own_mod if m == vmod else m for m in includes(armor, vmod)]
    if not any(m in LINING_B for m in included):
        raise SystemExit("FAIL: the default combination has no Lining A to replace")
    included = [LINING_B.get(m, m) for m in included]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", armor):
        if tag == "DESC":
            body.append(text("DESC", "Look test."))
        elif tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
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
    if own == HELMET:
        body.append(u32("EITM", ROAR_ENCH))              # the helmet's fear roar on a kill (papyrus/PAX/WhispererRoar.psc)
    elif own == RARM:
        body.append(u32("EITM", REACH_ENCH))             # the right arm's reach script (papyrus/PAX/WhispererReach.psc)
    elif own in SHARED_ENCH:
        body.append(u32("EITM", SHARED_ENCH[own]))       # the torso and the legs: the shared quiet set (Sleek on the legs)
    elif SCRIPT_AURA and own != LARM:
        pass                                             # the left arm's script plays the aura (papyrus/PAX/WhispererPulse.psc)
    elif own == LARM:
        body.append(u32("EITM", PULSE_ENCH))             # the aura and the block pulse in one enchantment (an armor has one EITM)
    elif own in WEARS:
        body.append(u32("EITM", AURAS[WEARS[own]] + 2))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
    return omod, record("ARMO", own, b"".join(body)), cobj


NEAR_BLACK = (10, 10, 12)
AURAS = {"A": 0x01000822, "B": 0x01000825, "C": 0x01000828, "D": 0x0100082B, "F": 0x0100082F, "G": 0x01000832, "H": 0x01000835}      # first id of each (shader, effect, enchantment)
WEARS = {piece[3]: ("G" if piece[3] == 0x01000811 else "H") for piece in PIECES}      # the vanilla green radiation shader on the torso (G: motes and cloud), a motes-only copy on the other pieces (H) (the smoke, fire and ability tests are kept below, unused: LIVE)
LIVE = ("G", "H")


DEATH_SHADER = 0x01000845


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


SPELL_A = 0x0100082E
SCRIPT_AURA = True      # False: the old constant aura on every piece (an enchantment effect; it ends after its 900 s)
LARM, PULSE_EFFECT, PULSE_ENCH = 0x01000814, 0x01000838, 0x01000839
RARM, REACH_EFFECT, REACH_ENCH = 0x01000817, 0x0100083A, 0x0100083B
HELMET = 0x0100081A
TORSO, LLEG, RLEG = 0x01000811, 0x0100081D, 0x01000820
SHARED_ENCH = {TORSO: 0x01000840, LLEG: 0x01000841, RLEG: 0x01000842}      # the torso's and the legs' own enchantments (the other three pieces carry the shared effects in their script enchantments)
# The shared quiet set (owner, 2026-12-17): every piece Shadowed and Muffled, both legs Sleek, all vanilla effects at the vanilla leather magnitudes (15, 10, 5; owner's call, they stack on every piece).
# Probe in game, one piece at a time: player.getav 00183312 (Shadowed), player.getav 00183316 (Muffled); Sleek is a speed bonus: player.getav speedmult while sneaking.
# Shadowed and Muffled are stats the engine reads (ArmorShadowHide, ArmorQuietMod). Copying vanilla's effects onto a worn enchantment read 0 in game (2026-12-17), while one vanilla
# piece of each reads 5. So, as Pack Pouncer's locked mods (build/bearowl.py), each is our own plain peak value effect on the stat, at the 5 seen in game.
# Sleek is vanilla's own speed effect, and works as it is (crouched speedmult 100 -> 110 with two legs).
SHADOW_AV, QUIET_AV = 0x00183312, 0x00183316
SHADOW_EFFECT, QUIET_EFFECT = 0x01000843, 0x01000844
FORTIFY_UNARMED = 0x001D6CCB                                           # a plain peak value mod, the template
SHADOWED, MUFFLED, SLEEK = (SHADOW_EFFECT, 5.0), (QUIET_EFFECT, 5.0), (0x00084278, 5.0)      # (effect, magnitude); Sleek: AbFortifyActorSpeedMult (+percent)
SNEAKING = 286
ROAR_EXPL, ROAR_FEAR, ROAR_EFFECT, ROAR_ENCH = 0x0100083C, 0x0100083D, 0x0100083E, 0x0100083F
ROAR_RADIUS = 600.0     # game units (the Frenzy grenade's is 200, the Yao Guai roar's spell area is 40, about 850 units if feet); tune in game
ROAR_MAGNITUDE, ROAR_SECONDS = 25.0, 10      # as the Yao Guai roar (EFIT 25, duration 10)
YAO_EFFECT, YAO_EXPL, FRENZY_EXPL, FRENZY_ENCH = 0x00106FBA, 0x001073CC, 0x00216214, 0x000E98E1
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716      # PA_MedicPumpEffect, EnchPA_MedicPump: a constant effect that can carry a script


def stat_effects():
    """Our two peak value effects: one sets ArmorShadowHide, the other ArmorQuietMod."""
    out = []
    for fid, av, edid in ((SHADOW_EFFECT, SHADOW_AV, "PAXWhispShadowed"), (QUIET_EFFECT, QUIET_AV, "PAXWhispMuffled")):
        body = []
        for tag, d in vanilla("MGEF", FORTIFY_UNARMED):
            if tag == "EDID":
                body.append(text("EDID", edid))
            elif tag == "FULL":
                body.append(text("FULL", edid[8:]))
            elif tag == "DATA":
                words = list(struct.unpack("<%dI" % (len(d) // 4), d))
                words[17] = av
                body.append(sub("DATA", struct.pack("<%dI" % len(words), *words)))
            else:
                body.append(sub(tag, d))
        out.append(record("MGEF", fid, b"".join(body)))
    return out


def shared(sleek=False):
    """EFID/EFIT pairs of the shared quiet set, to append to a piece's enchantment: Shadowed and Muffled always, and Sleek (a speed bonus, only while sneaking) on a leg."""
    out = b"".join(u32("EFID", f) + sub("EFIT", struct.pack("<fII", m, 0, 0)) for f, m in (SHADOWED, MUFFLED))
    if sleek:
        out += (u32("EFID", SLEEK[0]) + sub("EFIT", struct.pack("<fII", SLEEK[1], 0, 0))
                + sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0x00, 1.0, SNEAKING, 0, 0, 0, 0, -1)))
    return out


def shared_ench(piece_id, sleek):
    """The torso's or a leg's own enchantment: only the shared quiet set."""
    return record("ENCH", SHARED_ENCH[piece_id], b"".join([
        text("EDID", "PAXWhispQuiet%X" % piece_id), sub("OBND", bytes(12)), text("FULL", "Whisperer's Hush"),
        sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), shared(sleek)]))


EP_ENCH, SLOW_ENCH = 0x00084279, 0x001F2D3E      # vanilla: EnchPA_EmergencyProtocols (speed +25 and half damage under 20% health), and the legendary "time slows under 20% health"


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


def torso_ench():
    """The torso's enchantment: the shared quiet set, then Emergency Protocols' two effects and the legendary slow time effect, as vanilla has them (passive, under 20% health)."""
    extra = b"".join(u32("EFID", struct.unpack("<I", i)[0]) + sub("EFIT", t) + b"".join(sub("CTDA", c) for c in cs)
                     for e in (EP_ENCH, SLOW_ENCH) for i, t, cs in vanilla_effects(e))
    return record("ENCH", SHARED_ENCH[TORSO], b"".join([
        text("EDID", "PAXWhispQuiet%X" % TORSO), sub("OBND", bytes(12)), text("FULL", "Whisperer's Last Breath"),
        sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), shared(False), extra]))


def pulse():
    """The left arm's block pulse: a copy of the Medic Pump effect running PAX:WhispererPulse, and the arm's enchantment holding it beside the aura."""
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    ench = dict(vanilla("ENCH", MEDIC_ENCH))
    effect = record("MGEF", PULSE_EFFECT, b"".join([
        text("EDID", "PAXWhispPulseEffect"), attached_script("PAX:WhispererPulse"), text("FULL", "Incite Pulse"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    aura_ench = dict(vanilla("ENCH", 0x00245BDE))
    worn = record("ENCH", PULSE_ENCH, b"".join([
        text("EDID", "PAXWhispPulseEnch"), sub("OBND", bytes(12)), text("FULL", "Shadow Pulse"),
        sub("ENIT", aura_ench["ENIT"]),
        b"" if SCRIPT_AURA else u32("EFID", AURAS["H"] + 1) + sub("EFIT", struct.pack("<fII", 1.0, 0, 900)),
        u32("EFID", PULSE_EFFECT), sub("EFIT", ench["EFIT"]), shared()]))
    return effect, worn


def reach():
    """The right arm's reach: the same kind of record pair as the pulse (a copy of the Medic Pump effect running PAX:WhispererReach, a constant enchantment holding it)."""
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    ench = dict(vanilla("ENCH", MEDIC_ENCH))
    effect = record("MGEF", REACH_EFFECT, b"".join([
        text("EDID", "PAXWhispReachEffect"), attached_script("PAX:WhispererReach"), text("FULL", "Whisperer's Reach"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    worn = record("ENCH", REACH_ENCH, b"".join([
        text("EDID", "PAXWhispReachEnch"), sub("OBND", bytes(12)), text("FULL", "Whisperer's Reach"),
        sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), u32("EFID", REACH_EFFECT), sub("EFIT", ench["EFIT"]), shared()]))
    return effect, worn


def roar():
    """The helmet's fear roar. Records: our explosion (a copy of the base game's frenzy grenade explosion, with the Yao Guai roar's empty model
    and shake, our radius, and our enchantment), the enchantment (the Yao Guai roar's Demoralize effect, vanilla's, as it is), and the helmet's
    worn effect (a copy of the Medic Pump effect running PAX:WhispererRoar) in its own enchantment."""
    yao = dict(vanilla("EXPL", YAO_EXPL))
    body = []
    for tag, data in vanilla("EXPL", FRENZY_EXPL):
        if tag == "EDID":
            data = b"PAXWhispRoarExplosion\0"
        elif tag in ("MODL", "MODT", "MNAM"):
            data = yao[tag]
        elif tag == "EITM":
            data = struct.pack("<I", ROAR_FEAR)
        elif tag == "DATA":
            d = bytearray(data)
            struct.pack_into("<f", d, 40, ROAR_RADIUS)
            data = bytes(d)
        body.append(sub(tag, data))
    expl = record("EXPL", ROAR_EXPL, b"".join(body))
    fear = record("ENCH", ROAR_FEAR, b"".join([
        text("EDID", "PAXWhispRoarFear"), sub("OBND", bytes(12)), text("FULL", "Whisperer's Roar"),
        sub("ENIT", dict(vanilla("ENCH", FRENZY_ENCH))["ENIT"]), u32("EFID", YAO_EFFECT),
        sub("EFIT", struct.pack("<fII", ROAR_MAGNITUDE, 0, ROAR_SECONDS))]))
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    ench = dict(vanilla("ENCH", MEDIC_ENCH))
    effect = record("MGEF", ROAR_EFFECT, b"".join([
        text("EDID", "PAXWhispRoarEffect"), attached_script("PAX:WhispererRoar"), text("FULL", "Whisperer's Roar"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    worn = record("ENCH", ROAR_ENCH, b"".join([
        text("EDID", "PAXWhispRoarEnch"), sub("OBND", bytes(12)), text("FULL", "Whisperer's Roar"),
        sub("ENIT", dict(vanilla("ENCH", 0x00245BDE))["ENIT"]), u32("EFID", ROAR_EFFECT), sub("EFIT", ench["EFIT"]), shared()]))
    return expl, fear, effect, worn


def ability():
    """The A shader as an ability, to test whether the effect lasts: a copy of the legendary radioactive spell with only
    the shader effect (duration 900 as vanilla). Add it from the console: player.addspell <id>."""
    spit = dict(vanilla("SPEL", 0x001FE6AE))["SPIT"]
    return record("SPEL", SPELL_A, b"".join([text("EDID", "PAXWhispAuraAbility"), sub("OBND", bytes(12)), text("FULL", "Shadow ability"),
                                             sub("SPIT", spit), u32("EFID", AURAS["A"] + 1),
                                             sub("EFIT", struct.pack("<fII", 1.0, 0, 900))]))


def build():
    made = [piece(*p) for p in PIECES]
    auras = [aura(letter) for letter in LIVE]
    pulse_effect, pulse_ench = pulse()
    reach_effect, reach_ench = reach()
    roar_expl, roar_fear, roar_effect, roar_ench = roar()
    groups = [("OMOD", [m[0] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
              ("EFSH", [a[0] for a in auras] + [death_shader()]), ("MGEF", [a[1] for a in auras] + [pulse_effect, reach_effect, roar_effect] + stat_effects()),
              ("ENCH", [a[2] for a in auras] + [pulse_ench, reach_ench, roar_fear, roar_ench] + [torso_ench(), shared_ench(LLEG, True), shared_ench(RLEG, True)]), ("EXPL", [roar_expl])]
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, 34, 0x838)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    Path(sys.argv[1]).write_bytes(build())
    print("wrote", sys.argv[1])
