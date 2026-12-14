#!/usr/bin/env python3
"""Pack Pouncer's records, for build_plugin.py: six craftable X-01 pieces, their locked mods and recipes. Standard library.

Each piece is a copy of a vanilla X-01 piece with our model (models/writebearowl.py: PAX\\Armor\\BearOwl*.nif), the matching name
("X-01" reads the word in docs/bearowl/text.md) and a default combination of vanilla mods, locked the Cherry Bomb way:
  - the real vanilla Misc mod replaces the Misc null placeholder (`SLOT`);
  - Lining D replaces Lining A on the locked pieces (`LINING`);
  - every "ma_" keyword but X-01 and Material is stripped, so the workbench offers nothing to swap but paint;
  - the mods that cannot sit in a slot (jetpack, Rusty Knuckles, Optimized Bracers...) ride on one worn enchantment (`HIDDEN`).
Recipes sit on the PAX tab and use up the matching X-01 piece, one Pack item and the summed vanilla recipes of every mod.
Ids are fixed and never reused. They are the test mod's (PAXBearOwlTest, 0x903 to 0x935) moved up by 0x1F so they clear
Cherry Bomb's block; the file's high byte is 02 (two masters; Nuka-World's Pack items read 01xxxxxx).
Lessons: Alexandria fo4-modular-armor-mods, "Fixed mods on a piece".
"""
import struct
from pathlib import Path

import esp
from build_plugin import CHEMLAB, GAME, PAX_CATEGORY, naming, record, sub, text, u32
from cherrybomb import includes, mod_costs, vanilla


def read_text():
    """docs/bearowl/text.md: {section: {key: value}}, the owner's words for every name and description."""
    out, here = {}, None
    for line in (Path(__file__).resolve().parents[1] / "docs/bearowl/text.md").read_text().splitlines():
        if line.startswith("## "):
            here = out.setdefault(line[3:].strip(), {})
        elif here is not None and ": " in line:
            key, value = line.split(": ", 1)
            here[key.strip()] = value.strip()
    return out


TEXT = read_text()
LOCKED = {part: TEXT[part]["description"] for part in TEXT if part != "general"}
WORD = TEXT["general"]["word"]


# The vanilla X-01 right arm and torso, and each one's model mod. Our records per piece: model mod,
# piece, recipe, naming rules; editor id, name, model, and what "X-01" reads as. IDs are never reused.
VARIANTS = ((0x00154AC4, 0x001681ED, (0x02000922, 0x02000923, 0x02000924, 0x02000929), "PAXBearOwlArm",
             TEXT["right arm"]["name"], r"PAX\Armor\BearOwlRightArm.nif", WORD, "right arm"),
            (0x00154AC8, 0x001681E9, (0x0200092B, 0x0200092C, 0x0200092D, 0x0200092E), "PAXBearOwlTorso",
             TEXT["torso"]["name"], r"PAX\Armor\BearOwlTorso.nif", WORD, "torso"),
            (0x00154AC3, 0x001681EB, (0x0200092F, 0x02000930, 0x02000931, 0x02000932), "PAXBearOwlArmLeft",
             TEXT["left arm"]["name"], r"PAX\Armor\BearOwlLeftArm.nif", WORD, "left arm"),
            (0x00154AC6, 0x001681EC, (0x02000933, 0x02000934, 0x02000935, 0x02000936), "PAXBearOwlLegLeft",
             TEXT["left leg"]["name"], r"PAX\Armor\BearOwlLeftLeg.nif", WORD, "left leg"),
            (0x00154AC7, 0x001681EE, (0x02000937, 0x02000938, 0x02000939, 0x0200093A), "PAXBearOwlLegRight",
             TEXT["right leg"]["name"], r"PAX\Armor\BearOwlRightLeg.nif", WORD, "right leg"),
            (0x00154AC5, 0x001681EA, (0x0200093B, 0x0200093C, 0x0200093D, 0x0200093E), "PAXBearOwlHelmet",
             TEXT["helmet"]["name"], r"PAX\Armor\BearOwlHelmet.nif", WORD, "helmet"))


# What each piece also locks in and costs. Own bundle mod (one hidden mod holding the properties of the
# vanilla Misc mods listed, so they stack on one piece); the Pack item the recipe uses up; the perk checks.
# Perks are copied from the vanilla recipes: Blacksmith03, Science03, Science04, Armorer04.
PACK = 0x01000000    # DLCNukaWorld.esm is our second master, so its records read 01xxxxxx
EXTRA = {"right arm": (0x0200093F, (0x1CCE17, 0x203747), PACK | 0x2740D, (0x264D8,)),
         "left arm": (0x02000940, (0x203747, 0x1CFE47), PACK | 0x2740B, (0x264D8,)),
         "torso": (0x02000941, (0x18357C, 0x1D0332), PACK | 0x3B8A9, (0x16578F, 0x1797EA)),
         "left leg": (0x02000942, (0x1D0271,), PACK | 0x27423, (0x264DB,)),
         "right leg": (0x02000943, (0x1D0271,), PACK | 0x27425, (0x264DB,)),
         "helmet": (None, (0x183518,), PACK | 0x27709, (0x264DB,))}


# The real vanilla mods installed by default in the Misc slot (replacing the null placeholder 0x77D3A), which the
# player may swap or remove; and the ones kept hidden on the piece's own enchantment, which cannot come off.
SLOT = {"right arm": 0x203747, "left arm": 0x203747, "torso": 0x1D0332, "left leg": 0x1D0271, "right leg": 0x1D0271,
        "helmet": 0x183518}          # the helmet: Detect Life (the Targeting HUD cloak)
# Lining D in place of Lining A (vanilla ids) on the locked pieces, which lose the lining slot: +60 DR and +60 ER a piece.
LINING = {0x77DA8: 0x1834EA, 0x77DA5: 0x1834DA, 0x77DA7: 0x1834DE,      # torso, arm, leg: Lining A: Lining D
          0x77DA6: 0x1834D6}                                             # helmet (Lining D reads "Mk. IV" in game)
HIDDEN = {"right arm": (0x1CCE17,), "left arm": (0x1CFE47,), "torso": (0x18357C,)}
# Cherry Bomb's lock: strip every ma_ keyword but the suit type and Material (paint); removing ma_PA_Misc alone left the slot.
KEEP_KEYWORDS = {0x18DFCA, 0x18DFCB}                      # ma_PA_X01, ma_PA_Material
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"})
                if (esp.edid(r) or "").startswith("ma_") and f not in KEEP_KEYWORDS}
FIRST_EFFECT = 0x0200094F
NEXT = [FIRST_EFFECT]         # the next free id for our effects that set the hidden mods' actor values


def locked_enchantment(own_id, edid, mods, next_id):
    """One worn enchantment holding every effect of the vanilla mods' enchantments, plus an effect that sets each
    mod's actor value (the landing, bleed and bracer checks read those). Returns the records and the next free id."""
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
                                            text("FULL", "Locked mods"), sub("ENIT", enit)] + effects))
    return [ench] + extra, next_id


def variant(piece, vanilla_mod, ids, edid, name, model, word, part):
    own_mod, own, recipe, rules_id = ids
    mod = dict(vanilla("OMOD", vanilla_mod))
    omod = record("OMOD", own_mod, b"".join([text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
                                             text("MODL", model), sub("DATA", mod["DATA"])]))
    # One default combination written out as the Scrappy pieces do (no keywords, 7 bytes per mod),
    # with our model mod in place of the vanilla one.
    bundle_id, mods, pack, _ = EXTRA[part]
    included = [own_mod if m == vanilla_mod else m for m in includes(piece, vanilla_mod)]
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
        elif tag == "FULL" and not named and part in HIDDEN:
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
        text("DESC", "Uses up an X-01 %s and a Pack item." % part),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", perks[k]) for k in perks if k in EXTRA[part][3]]))
    made = [omod, armo, cobj, naming(rules_id, edid + "Naming", {"X-01": word, "X-01 Mk. IV": word})]   # Lining D shows its own word, not the suit's
    extra = []
    if part in HIDDEN:
        extra, NEXT[0] = locked_enchantment(bundle_id, edid, HIDDEN[part], NEXT[0])
    return made, extra


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    NEXT[0] = FIRST_EFFECT
    both = [variant(*v) for v in VARIANTS]
    made = [b[0] for b in both]
    return [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("OMOD", [m[0] for m in made]),
            ("ENCH", [x for b in both for x in b[1] if x[:4] == b"ENCH"]),
            ("MGEF", [x for b in both for x in b[1] if x[:4] == b"MGEF"])]
