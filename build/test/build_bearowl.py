#!/usr/bin/env python3
"""Build PAXBearOwlTest.esp, a throwaway test of the Bear-Boar-Bird right arm's fur and feathers. Standard library.

  python3 -I build/test/build_bearowl.py OUT.esp

Six craftable pieces (chem lab, Utility tab; each uses up the matching X-01 piece): both arms, the torso,
both legs and the helmet. Their models are PAX\\Armor\\BearOwl*.nif
(models/writebearowl.py). The first three test builds (full fur, light fur, plain) are gone; light stayed.
Game-derived output: keep it out of git.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
from build_plugin import (CHEMLAB, GAME, RECIPE_UTILITY, group, naming, record, sub, text, u32)  # noqa: E402

def read_text():
    """docs/bearowl/text.md: {section: {key: value}}, the owner's words for every name and description."""
    out, here = {}, None
    for line in (Path(__file__).resolve().parents[2] / "docs/bearowl/text.md").read_text().splitlines():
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
VARIANTS = ((0x00154AC4, 0x001681ED, (0x02000903, 0x02000904, 0x02000905, 0x0200090A), "PAXBearOwlArm",
             TEXT["right arm"]["name"], r"PAX\Armor\BearOwlRightArm.nif", WORD, "right arm"),
            (0x00154AC8, 0x001681E9, (0x0200090C, 0x0200090D, 0x0200090E, 0x0200090F), "PAXBearOwlTorso",
             TEXT["torso"]["name"], r"PAX\Armor\BearOwlTorso.nif", WORD, "torso"),
            (0x00154AC3, 0x001681EB, (0x02000910, 0x02000911, 0x02000912, 0x02000913), "PAXBearOwlArmLeft",
             TEXT["left arm"]["name"], r"PAX\Armor\BearOwlLeftArm.nif", WORD, "left arm"),
            (0x00154AC6, 0x001681EC, (0x02000914, 0x02000915, 0x02000916, 0x02000917), "PAXBearOwlLegLeft",
             TEXT["left leg"]["name"], r"PAX\Armor\BearOwlLeftLeg.nif", WORD, "left leg"),
            (0x00154AC7, 0x001681EE, (0x02000918, 0x02000919, 0x0200091A, 0x0200091B), "PAXBearOwlLegRight",
             TEXT["right leg"]["name"], r"PAX\Armor\BearOwlRightLeg.nif", WORD, "right leg"),
            (0x00154AC5, 0x001681EA, (0x0200091C, 0x0200091D, 0x0200091E, 0x0200091F), "PAXBearOwlHelmet",
             TEXT["helmet"]["name"], r"PAX\Armor\BearOwlHelmet.nif", WORD, "helmet"))


# What each piece also locks in and costs. Own bundle mod (one hidden mod holding the properties of the
# vanilla Misc mods listed, so they stack on one piece); the Pack item the recipe uses up; the perk checks.
# Perks are copied from the vanilla recipes: Blacksmith03, Science03, Science04, Armorer04.
PACK = 0x01000000    # DLCNukaWorld.esm is our second master, so its records read 01xxxxxx
EXTRA = {"right arm": (0x02000920, (0x1CCE17, 0x203747), PACK | 0x2740D, (0x264D8,)),
         "left arm": (0x02000921, (0x203747, 0x1CFE47), PACK | 0x2740B, (0x264D8,)),
         "torso": (0x02000922, (0x18357C, 0x1D0332), PACK | 0x3B8A9, (0x16578F, 0x1797EA)),
         "left leg": (0x02000923, (0x1D0271,), PACK | 0x27423, (0x264DB,)),
         "right leg": (0x02000924, (0x1D0271,), PACK | 0x27425, (0x264DB,)),
         "helmet": (None, (), PACK | 0x27709, ())}


def vanilla(kind, wanted):
    return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)


def includes(armo, model_mod):
    """The default combination's mods: every number in it that names a vanilla mod, in order."""
    omods = {formid for _, formid, _ in esp.records(str(GAME), {"OMOD"})}
    data = next(d for t, d in vanilla("ARMO", armo) if t == "OBTS")
    # The first entry is not always a mod (the arm's is some other record), and sits at byte 16.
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


# Pieces that lose the Misc slot (nothing to swap out): all that lock in mods. The locked mods' effects ride
# on the piece's own enchantment, as the Scrappy pieces' do: pre-installing the Misc mods did nothing in game.
STRIPPED = {"right arm", "left arm", "torso", "left leg", "right leg"}
NEXT = [0x02000930]         # the next free id for our effects that set the mods' actor values


# The slot shows what is locked in: our own keyword stands in for ma_PA_Misc on the piece, and one display mod
# (a name and a text, no properties: the effects ride on the enchantment) targets only that keyword, so no
# vanilla Misc mod is offered and nothing else can go in.
SLOT_KEYWORD = 0x02000940
SLOT_MODS = {"right arm": 0x02000941, "left arm": 0x02000942, "torso": 0x02000943,
             "left leg": 0x02000944, "right leg": 0x02000945}


def slot_keyword():
    fields = vanilla("KYWD", next(f for _, f, r in esp.records(str(GAME), {"KYWD"}) if esp.edid(r) == "ma_PA_Misc"))
    return record("KYWD", SLOT_KEYWORD, b"".join(text("EDID", "PAXLockedMiscSlot") if t == "EDID" else sub(t, d)
                                                  for t, d in fields))


def slot_mod(part, edid, first_mod):
    """The display mod: attach point of the vanilla Misc mods, no properties, matched only by our keyword."""
    data = dict(vanilla("OMOD", first_mod))["DATA"]
    head = struct.pack("<II", 0, 0) + data[8:28]
    return record("OMOD", SLOT_MODS[part], b"".join([
        text("EDID", edid + "Slot"), text("FULL", TEXT[part]["mod name"]), text("DESC", TEXT[part]["mod description"]),
        sub("DATA", head), sub("MNAM", struct.pack("<I", SLOT_KEYWORD))]))


def mod_costs(mods):
    """Summed components and the perk checks (raw CTDA by perk) of the vanilla recipes for these mods."""
    total, perks = {}, {}
    for _, formid, fields in esp.records(str(GAME), {"COBJ"}):
        for tag, data in fields:
            if tag == "CNAM" and len(data) == 4 and struct.unpack("<I", data)[0] in mods:
                for tag2, d2 in fields:
                    if tag2 == "FVPA":
                        for item, n in struct.iter_unpack("<II", d2):
                            total[item] = total.get(item, 0) + n
                    elif tag2 == "CTDA":
                        perks[struct.unpack_from("<I", d2, 12)[0]] = d2
    return total, perks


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
    if part in SLOT_MODS:      # the Misc slot is already filled by a null mod (0x77D3A): ours goes in its place
        if 0x77D3A not in included:
            raise SystemExit("FAIL: the default combination has no Misc null mod to replace")
        included = [SLOT_MODS[part] if m == 0x77D3A else m for m in included]
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, named = [], False
    misc = next(f for _, f, r in esp.records(str(GAME), {"KYWD"}) if esp.edid(r) == "ma_PA_Misc")
    for tag, data in vanilla("ARMO", piece):
        if tag == "KSIZ" and bundle_id and part in STRIPPED:
            continue                                  # rewritten with the keywords
        if tag == "KWDA" and bundle_id and part in STRIPPED:     # no Misc slot: nothing to swap out or take off
            keys = [SLOT_KEYWORD if k == misc else k for (k,) in struct.iter_unpack("<I", data)]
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
    total, perks = mod_costs(mods)
    parts = [(piece, 1), (pack, 1)] + sorted(total.items())
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *p) for p in parts)),
        text("DESC", "Uses up an X-01 %s and a Pack item." % part),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]
        + [sub("CTDA", perks[k]) for k in perks if k in EXTRA[part][3]]))
    made = [omod, armo, cobj, naming(rules_id, edid + "Naming", {"X-01": word})]
    extra = [slot_mod(part, edid, mods[0])] if part in SLOT_MODS else []
    if bundle_id:
        more, NEXT[0] = locked_enchantment(bundle_id, edid, mods, NEXT[0])
        extra += more
    return made, extra


def build():
    both = [variant(*v) for v in VARIANTS]
    made = [b[0] for b in both]
    groups = [("INNR", [m[3] for m in made]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
              ("KYWD", [slot_keyword()]),
              ("OMOD", [m[0] for m in made] + [x for b in both for x in b[1] if x[:4] == b"OMOD"]),
              ("ENCH", [x for b in both for x in b[1] if x[:4] == b"ENCH"]),
              ("MGEF", [x for b in both for x in b[1] if x[:4] == b"MGEF"])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8)),
        text("MAST", "DLCNukaWorld.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
