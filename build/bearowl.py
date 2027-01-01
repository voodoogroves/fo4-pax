#!/usr/bin/env python3
"""Pack Pouncer's records, for build_plugin.py: six craftable X-01 pieces, their locked mods and recipes. Standard library.

Each piece is a copy of a vanilla X-01 piece with our model (models/writebearowl.py: PAX\\Armor\\BearOwl*.nif), the matching name
("X-01" reads the word in docs/bearowl/text.md) and a default combination of vanilla mods, locked the Cherry Bomb way:
  - a Misc mod sits in the slot on the arms (our own Rusty Knuckles, `claws`) and legs (the vanilla Explosive Vent); the torso's and helmet's stay empty (`SLOT`);
  - Lining D replaces Lining A on the locked pieces (`LINING`);
  - every "ma_" keyword but X-01 and Material is stripped, so the workbench offers nothing to swap but paint (which materials.py then takes away);
  - what makes the suit special is on a worn enchantment: the torso's leap (`leap`). The helmet's fear on a kill (`fear`).
What each piece does: docs/bearowl/sheet.md. Nothing is tethered.
Recipes sit on the PAX tab and use up the matching X-01 piece, one Pack item and the summed vanilla recipes of every mod.
Ids are fixed and never reused. Retired: `0x0400093F`, `0x04000940`, `0x04000942`, `0x04000943` and `0x04000950` (the arms' hidden mods and unused leg bundles), and `0x0400094F` (the helmet's bleed).
The leap's effect is `0x04000A74`; `0x04000A75`, the helmet's old enchantment, is retired; the sputter's effect is `0x04000A76`. They are the test mod's (PAXBearOwlTest, 0x903 to 0x935) moved up by 0x1F so they clear
Cherry Bomb's block; the file's high byte is 04 (four masters; Nuka-World's Pack items read 01xxxxxx).
Lessons: Alexandria fo4-modular-armor-mods, "Fixed mods on a piece".
"""
import struct
from pathlib import Path

import esp
import settext
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, naming, record, script_effect, sub, text, u32
from cherrybomb import includes, mod_costs, vanilla


TEXT = settext.read_text("bearowl")
LOCKED = {part: TEXT[part]["description"] for part in TEXT if part != "general"}
WORD = TEXT["general"]["word"]


# The vanilla X-01 right arm and torso, and each one's model mod. Our records per piece: model mod,
# piece, recipe, naming rules; editor id, name, model, and what "X-01" reads as. IDs are never reused.
VARIANTS = ((0x00154AC4, 0x001681ED, (0x04000922, 0x04000923, 0x04000924, 0x04000929), "PAXBearOwlArm",
             TEXT["right arm"]["name"], r"PAX\Armor\BearOwlRightArm.nif", WORD, "right arm"),
            (0x00154AC8, 0x001681E9, (0x0400092B, 0x0400092C, 0x0400092D, 0x0400092E), "PAXBearOwlTorso",
             TEXT["torso"]["name"], r"PAX\Armor\BearOwlTorso.nif", WORD, "torso"),
            (0x00154AC3, 0x001681EB, (0x0400092F, 0x04000930, 0x04000931, 0x04000932), "PAXBearOwlArmLeft",
             TEXT["left arm"]["name"], r"PAX\Armor\BearOwlLeftArm.nif", WORD, "left arm"),
            (0x00154AC6, 0x001681EC, (0x04000933, 0x04000934, 0x04000935, 0x04000936), "PAXBearOwlLegLeft",
             TEXT["left leg"]["name"], r"PAX\Armor\BearOwlLeftLeg.nif", WORD, "left leg"),
            (0x00154AC7, 0x001681EE, (0x04000937, 0x04000938, 0x04000939, 0x0400093A), "PAXBearOwlLegRight",
             TEXT["right leg"]["name"], r"PAX\Armor\BearOwlRightLeg.nif", WORD, "right leg"),
            (0x00154AC5, 0x001681EA, (0x0400093B, 0x0400093C, 0x0400093D, 0x0400093E), "PAXBearOwlHelmet",
             TEXT["helmet"]["name"], r"PAX\Armor\BearOwlHelmet.nif", WORD, "helmet"))


# What each piece costs: its worn enchantment's id (or None); the vanilla mods whose recipes it asks for; the Pack item it
# uses up; the perk checks. Perks are copied from the vanilla recipes: Blacksmith02, Blacksmith03, Science03, Science04, Armorer04.
# The torso still costs what the jetpack does: its nozzles stay on the model, and the leap has to cost something.
JETPACK, KNUCKLES = 0x18357C, 0x1CCE17             # PA_X01_Torso_Misc_JetPack, PA_X01_Arm_Misc_Bleed (Rusty Knuckles)
# The arms' bleed: our copy of Rusty Knuckles. Each arm's mod adds 1 to vanilla's own count of bleeding arms, and the spell reads it, as vanilla's does
# (3 a second for one arm, 6 for two). Never put the vanilla mod on another piece of this suit: a count of 3 matches neither.
BLEED, BLEED_SECONDS = {1: 4.0, 2: 8.0}, 3               # damage a second by how many arms (owner, 2026-12-30)
BLEED_PERK, BLEED_SPELL, BLEED_EFFECT, BLEED_ENCH, BLEED_MOD = 0x04000A96, 0x04000A97, 0x04000A98, 0x04000A99, 0x04000A9A
READOUT = False                                          # for testing only: the right arm says what your enemy loses each second (PAX:BleedReadout). False for a release
READOUT_EFFECT, READOUT_ENCH = 0x04000A9B, 0x04000A9C
# The helmet's fear: our script finds the enemies near a kill and puts our copy of the Yao Guai roar's fear on each (as Pharos's flash does its stagger).
# 100: the game may read the size as the highest level it works on (a guess), so it is above any level met; the roar has 25.
FEAR_ENCH, FEAR_SCRIPT, FEAR_EFFECT, FEAR_SPELL = 0x04000A9D, 0x04000A9E, 0x04000A9F, 0x04000AA0      # PouncerFear.psc asks for the spell by number
FEAR_SIZE, FEAR_SECONDS = 100.0, 10
PACK = 0x01000000    # DLCNukaWorld.esm is our second master, so its records read 01xxxxxx
EXTRA = {"right arm": (READOUT_ENCH if READOUT else None, (KNUCKLES,), PACK | 0x2740D, (0x4B26A,)),
         "left arm": (None, (KNUCKLES,), PACK | 0x2740B, (0x4B26A,)),
         "torso": (0x04000941, (JETPACK,), PACK | 0x3B8A9, (0x16578F,)),
         "left leg": (None, (0x1D0271,), PACK | 0x27423, (0x264DB,)),
         "right leg": (None, (0x1D0271,), PACK | 0x27425, (0x264DB,)),
         "helmet": (FEAR_ENCH, (KNUCKLES,), PACK | 0x27709, (0x4B26A,))}
# The torso and the helmet ask for Science 3, like the legs, so they come at level 28 (owner, 2027-01-01): in place of the jetpack's Science 4
# (its Armorer 4 is dropped) and the knuckles' Blacksmith 2. Materials unchanged. {part: {the vanilla recipe's perk: ours}}
OTHER_PERK = {"torso": {0x16578F: 0x264DB}, "helmet": {0x4B26A: 0x264DB}}


# The vanilla mod in each piece's Misc slot (replacing the null placeholder 0x77D3A; MISC_NULL leaves it empty), and the ones
# whose effects ride on the piece's own enchantment instead.
MISC_NULL = 0x77D3A
SLOT = {"right arm": BLEED_MOD, "left arm": BLEED_MOD, "torso": MISC_NULL, "left leg": 0x1D0271, "right leg": 0x1D0271,
        "helmet": MISC_NULL}
# Lining D in place of Lining A (vanilla ids) on the locked pieces, which lose the lining slot: +60 DR and +60 ER a piece.
LINING = {0x77DA8: 0x1834EA, 0x77DA5: 0x1834DA, 0x77DA7: 0x1834DE,      # torso, arm, leg: Lining A: Lining D
          0x77DA6: 0x1834D6}                                             # helmet (Lining D reads "Mk. IV" in game)
HIDDEN = {}
# The leap: a value effect on JumpHeightMult, on every jump. Its data is the Creation Club Moon Boots' effect with that stat, as the assault
# suit's jump (there the stat read 2.5 at 2.5, in game; fo4-armor-records-from-scratch). In power armor it is not played yet.
LEAP_EFFECT, LEAP = 0x04000A74, 3.0            # LEAP: 3x, a starting guess (owner: 3x or 4x)
LEAP_DATA = bytes.fromhex("02020004000000000000000000000000000000000000ffff0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000959e2400000000000000000000000000000000000000000000000000000000000000000000000000000000000000803f000000000000000000000000000000000000000000000000010000000000000000000000")
SPUTTER_EFFECT = 0x04000A76             # looks only: the jetpack coughs a few flames at each jump (papyrus/PAX/PouncerSputter.psc)
OMODS = {f for _, f, _ in esp.records(str(GAME), {"OMOD"})}
# Cherry Bomb's lock: strip every ma_ keyword but the suit type and Material (paint); removing ma_PA_Misc alone left the slot.
KEEP_KEYWORDS = {0x18DFCA, 0x18DFCB}                      # ma_PA_X01, ma_PA_Material
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"})
                if (esp.edid(r) or "").startswith("ma_") and f not in KEEP_KEYWORDS}
FIRST_EFFECT = 0x0400094F
NEXT = [FIRST_EFFECT]         # the next free id for our effects that set the hidden mods' actor values


def locked_enchantment(own_id, edid, mods, next_id, own_effects=b""):
    """One worn enchantment holding every effect of the vanilla mods' enchantments, plus an effect that sets each
    mod's actor value (the landing, bleed and bracer checks read those). own_effects: EFID/EFIT pairs of ours to put first. Returns the records and the next free id."""
    omods = {f: dict(r) for _, f, r in esp.records(str(GAME), {"OMOD"}) if f in mods}
    enchants = {f: r for _, f, r in esp.records(str(GAME), {"ENCH"})}
    effects, extra = [], []
    template = vanilla("MGEF", 0x1D6CCB)                    # fortify unarmed damage: a plain peak value mod
    for m in mods:
        data = omods[m]["DATA"]
        for k in range(struct.unpack_from("<I", data, 4)[0]):
            vt, fn, pid, v1, v2, _ = struct.unpack_from("<6I", data, 28 + 24 * k)
            if (vt, pid) == (4, 0):                           # its enchantment: copy every effect
                for tag, d in enchants[v1]:
                    if tag in ("EFID", "EFIT", "CTDA", "CIS1", "CIS2"):
                        effects.append(sub(tag, d))
            elif (vt, pid) == (6, 10):                        # an actor value: our own effect that sets it
                body = []
                for tag, d in template:
                    if tag == "EDID":
                        body.append(text("EDID", "PAXLockedAV%X_%X" % (v1, next_id & 0xFFF)))
                    elif tag == "FULL":
                        body.append(text("FULL", "Locked mod"))
                    elif tag == "DATA":
                        words = list(struct.unpack("<%dI" % (len(d) // 4), d))
                        words[17] = v1
                        body.append(sub("DATA", struct.pack("<%dI" % len(words), *words)))
                    else:
                        body.append(sub(tag, d))
                extra.append(record("MGEF", next_id, b"".join(body)))
                effects += [u32("EFID", next_id), sub("EFIT", struct.pack("<fII", struct.unpack("<f", struct.pack("<I", v2))[0], 0, 0))]
                next_id += 1
    enit = dict(enchants[0x125C84])["ENIT"]               # a plain worn enchantment
    ench = record("ENCH", own_id, b"".join([text("EDID", edid + "Locked"), sub("OBND", bytes(12)),
                                            text("FULL", "Locked mods"), sub("ENIT", enit), own_effects] + effects))
    return [ench] + extra, next_id


def leap(own_id, edid):
    """The torso's worn enchantment and its two effects: a much higher jump, and the sputtering jetpack that goes with it."""
    effect = record("MGEF", LEAP_EFFECT, b"".join([text("EDID", edid + "LeapEffect"), text("FULL", "Leap"), sub("DATA", LEAP_DATA),
                                                    sub("SNDD", b""), text("DNAM", "Increases jump height.")]))
    enit = dict(vanilla("ENCH", 0x125C84))["ENIT"]            # a plain worn enchantment
    return [record("ENCH", own_id, b"".join([text("EDID", edid + "Leap"), sub("OBND", bytes(12)), text("FULL", "Leap"), sub("ENIT", enit),
                                             u32("EFID", LEAP_EFFECT), sub("EFIT", struct.pack("<fII", LEAP, 0, 0)),
                                             u32("EFID", SPUTTER_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))])),
            effect, script_effect(SPUTTER_EFFECT, edid + "SputterEffect", "PAX:PouncerSputter", "Leap")]


def claws():
    """The arms' mod and what hangs on it: mod, enchantment, effect, perk (unarmed hits only), spell. Each is a copy of vanilla's, pointed at the next."""
    def swapped(data, old, new):
        if data.count(struct.pack("<I", old)) != 1:
            raise SystemExit("FAIL: Rusty Knuckles is not laid out as expected")
        return data.replace(struct.pack("<I", old), struct.pack("<I", new))
    ench, effect, perk, spell = 0x248490, 0x24848F, 0x24848E, 0x24848D      # PA_CommonArm: what vanilla's X-01 arm mods share
    mod = record("OMOD", BLEED_MOD, b"".join([text("EDID", "PAXBearOwlBleedMod"), text("FULL", "Bleeding Claws"), text("DESC", ""),
                                              sub("DATA", swapped(dict(vanilla("OMOD", KNUCKLES))["DATA"], ench, BLEED_ENCH))]))
    worn = record("ENCH", BLEED_ENCH, b"".join([text("EDID", "PAXBearOwlBleedEnch"), sub("OBND", bytes(12)), text("FULL", "Bleeding Claws"),
                                                sub("ENIT", dict(vanilla("ENCH", ench))["ENIT"]), u32("EFID", BLEED_EFFECT), sub("EFIT", struct.pack("<fII", 1.0, 0, 0))]))
    gives = record("MGEF", BLEED_EFFECT, b"".join([text("EDID", "PAXBearOwlBleedEffect"), text("FULL", "Bleeding Claws"),
                                                   sub("DATA", swapped(dict(vanilla("MGEF", effect))["DATA"], perk, BLEED_PERK)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    own_words = {"EDID": b"PAXBearOwlBleedPerk\0", "FULL": b"Bleeding Claws\0", "DESC": b"\0"}
    hits = record("PERK", BLEED_PERK, b"".join(sub(t, own_words.get(t) or (swapped(d, spell, BLEED_SPELL) if t == "EPFD" else d)) for t, d in vanilla("PERK", perk)))
    source, parts = vanilla("SPEL", spell), []
    counts = [struct.unpack_from("<f", d, 4)[0] for t, d in source if t == "CTDA"]
    if counts[:2] != [1.0, 2.0]:
        raise SystemExit("FAIL: vanilla's bleed does not count one arm, then two")
    checks = [d for t, d in source if t == "CTDA"]
    damage = next(d for t, d in source if t == "EFID")
    for check, (_, size) in zip(checks, sorted(BLEED.items())):
        parts += [sub("EFID", damage), sub("EFIT", struct.pack("<fII", size, 0, BLEED_SECONDS)), sub("CTDA", check)]
    head = dict(source)
    bleed = record("SPEL", BLEED_SPELL, b"".join([text("EDID", "PAXBearOwlBleedSpell"), sub("OBND", bytes(12)), text("FULL", "Bleeding Claws"),
                                                  *([sub("ETYP", head["ETYP"])] if "ETYP" in head else []), text("DESC", ""), sub("SPIT", head["SPIT"])] + parts))
    made = [("OMOD", [mod]), ("ENCH", [worn]), ("MGEF", [gives]), ("PERK", [hits]), ("SPEL", [bleed])]
    if READOUT:
        made += [("MGEF", [script_effect(READOUT_EFFECT, "PAXBearOwlReadoutEffect", "PAX:BleedReadout", "Bleed Readout")]),
                 ("ENCH", [record("ENCH", READOUT_ENCH, b"".join([
                     text("EDID", "PAXBearOwlReadoutEnch"), sub("OBND", bytes(12)), text("FULL", "Bleed Readout"), sub("ENIT", dict(vanilla("ENCH", 0x125C84))["ENIT"]),
                     u32("EFID", READOUT_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))])]
    return made


def fear():
    """The helmet's worn enchantment with its script, and the fear that script hands out."""
    source, roar = dict(vanilla("MGEF", 0x106FBA)), 0x1073CC           # YaoGuaiRoarFearEffect, and its screen shake
    data = bytearray(source["DATA"])
    if struct.unpack_from("<I", data, 64)[0] != 7 or struct.unpack_from("<3I", data, 76) != (roar, 1, 0):
        raise SystemExit("FAIL: the Yao Guai's fear is not laid out as expected")
    struct.pack_into("<3I", data, 76, 0, 1, 1)                          # no shake; given by touch, not on oneself
    contact = dict(vanilla("SPEL", 0x24848D))["SPIT"]                    # vanilla's bleed spell: fire and forget, by touch
    return [("MGEF", [script_effect(FEAR_SCRIPT, "PAXBearOwlFearScript", "PAX:PouncerFear", "Fear"),
                      record("MGEF", FEAR_EFFECT, b"".join([text("EDID", "PAXBearOwlFearEffect"), text("FULL", "Fear"), sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))]),
            ("SPEL", [record("SPEL", FEAR_SPELL, b"".join([text("EDID", "PAXBearOwlFearSpell"), sub("OBND", bytes(12)), text("FULL", "Fear"), text("DESC", ""), sub("SPIT", contact),
                                                           u32("EFID", FEAR_EFFECT), sub("EFIT", struct.pack("<fII", FEAR_SIZE, 0, FEAR_SECONDS))]))]),
            ("ENCH", [record("ENCH", FEAR_ENCH, b"".join([text("EDID", "PAXBearOwlFearEnch"), sub("OBND", bytes(12)), text("FULL", "Fear"),
                                                          sub("ENIT", dict(vanilla("ENCH", 0x125C84))["ENIT"]), u32("EFID", FEAR_SCRIPT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))])]


def variant(piece, vanilla_mod, ids, edid, name, model, word, part):
    own_mod, own, recipe, rules_id = ids
    mod = dict(vanilla("OMOD", vanilla_mod))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    # One default combination written out as the Scrappy pieces do (no keywords, 7 bytes per mod),
    # with our model mod in place of the vanilla one.
    bundle_id, mods, pack, _ = EXTRA[part]
    included = [own_mod if m == vanilla_mod else m for m in includes(piece, vanilla_mod) if m in OMODS]      # the list starts with a keyword, not a mod
    if part in SLOT:           # the Misc slot is filled by a null mod (0x77D3A) in the default combination
        if 0x77D3A not in included:
            raise SystemExit("FAIL: the default combination has no Misc null mod to replace")
        included = [SLOT[part] if m == 0x77D3A else LINING.get(m, m) for m in included]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    for tag, data in vanilla("ARMO", piece):
        if tag == "KSIZ" and part in SLOT:
            continue                                  # rewritten with the keywords, just below
        if tag == "KWDA" and part in SLOT:            # no mod slots: the mods in them cannot be swapped or removed
            keys = [k for (k,) in struct.iter_unpack("<I", data) if k not in MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub("KWDA", struct.pack("<%dI" % len(keys), *keys))]
        elif tag == "FULL" and not named and bundle_id:
            named = True
            body += [text("FULL", name), u32("EITM", bundle_id)]
        elif tag == "DESC":     # the vanilla one is a string-table number, which reads as junk in our plugin
            body.append(text("DESC", LOCKED[part]))
        elif tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag == "INRD":
            body.append(u32("INRD", rules_id))
        elif tag not in ("OBTS", "OBTF", "FULL"):
            body.append(sub(tag, data))
    armo = record("ARMO", own, b"".join(body))
    total, perks = mod_costs(set(mods) | ({m for m in included if m in LINING.values()} if part in SLOT else set()))
    parts = [(piece, 1), (pack, 1)] + sorted(total.items())
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *p) for p in parts)),
        text("DESC", TEXT["general"]["recipe"].format(part=part)),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", perks[k][:12] + struct.pack("<I", OTHER_PERK.get(part, {}).get(k, k)) + perks[k][16:]) for k in perks if k in EXTRA[part][3]]))
    made = [omod, armo, cobj, naming(rules_id, edid + "Naming", {"X-01": word, "X-01 Mk. IV": word}, mod_words=False)]   # Lining D shows its own word, not the suit's
    extra = []
    if part in HIDDEN:
        extra, NEXT[0] = locked_enchantment(bundle_id, edid, HIDDEN[part], NEXT[0])
    elif part == "torso":
        extra = leap(bundle_id, edid)
    return made, extra


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    NEXT[0] = FIRST_EFFECT
    both = [variant(*v) for v in VARIANTS]
    made = [b[0] for b in both]
    return [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("OMOD", [m[0] for m in made]),
            ("ENCH", [x for b in both for x in b[1] if x[:4] == b"ENCH"]),
            ("MGEF", [x for b in both for x in b[1] if x[:4] == b"MGEF"])] + claws() + fear()
