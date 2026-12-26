"""The Juggernaut T-51 set's records (working title), for build_plugin.py: six craftable pieces, their locked mods and recipes (docs/juggernaut/sheet.md). Standard library.

Each piece is a copy of a vanilla T-51 piece with our model (models/writejuggernaut.py: PAX\\Armor\\Juggernaut*.nif), the matching name ("T-51" reads the word in
docs/juggernaut/text.md) and one default combination of mods, locked the usual way (build/berserker.py): Lining F, one Misc mod or none, the null material, and
nothing to swap at the workbench but paint. Every piece has twice the health of its T-51F version (`EXTRA_HP`).
Built so far, the ordinary mods only: the right arm's Reactive Plates (our copy of the T-51 torso's mod with an arm's target keywords), the left leg's Dense (in our copy
of its Lining F, as Berserker's once had) and the right leg's stagger reduction (the worn enchantment build/berserker.py makes: a right leg too, so never worn twice).
Not built: the torso's countermeasures, the helmet's return fire, the left arm's ram plate.
Ids: Juggernaut's block, 0x02000B00 to 0x02000B5F; never reused.
"""
import struct

import berserker
import cherrybomb
import sentry
import settext
from build_plugin import CHEMLAB, PAX_CATEGORY, naming, record, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("juggernaut")
NAMING, DENSE_LINING, REACTIVE_ARM = 0x02000B00, 0x02000B13, 0x02000B14
REACTIVE, ARM_LIKE = 0x1D031E, 0x17A5A6                    # PA_T51_Torso_Misc_Reactive; an arm mod, for its target keywords
DENSE, DENSE_COST = 0x245B14, 0x245B10                     # the regular armor mod for a torso; its light metal version, the one with a recipe
STAGGER_COST = 0x245AE7                                    # the same for Pneumatic
LEG_LINING = 0x17D6FB
# The headlamp: the T-51's red tactical lamp with our own light, light node (ADDN) and model, as Pharos's beacon, so no vanilla record changes
LAMP_LIGHT, LAMP_NODE, LAMP_MOD, LAMP_INDEX = 0x02000B15, 0x02000B16, 0x02000B17, 3521      # the index is the one in JuggernautLamp.nif; Pharos has 3520
RED_LIGHT, RED_NODE, RED_LAMP = 0x19CC42, 0x1A30A4, 0x19DB68
LAMP_POWER, LAMP_REACH = 5.0, 1536                         # vanilla's red has 2 and 1024, its bright white one 4 and 1024
STEEL = sentry.STEEL
EXTRAS = {part: ((STEEL, 20 if part == "torso" else 10),) for part in settext.PARTS}      # the plating (proposed)

# section of text.md, editor id, vanilla piece, its model mod, ours, piece, recipe, model, its vanilla Lining F, the lining it wears, Misc mod, whose recipes the mods cost,
# worn enchantment, added health: what the T-51 piece and its Lining F have together
PIECES = (("torso", "PAXJuggernautTorso", 0x140C51, 0x1739BC, 0x02000B01, 0x02000B07, 0x02000B0D, "JuggernautTorso", 0x17D6FE, None, None, (), None, 320 + 300),
          ("left arm", "PAXJuggernautArmLeft", 0x140C4C, 0x1739BE, 0x02000B02, 0x02000B08, 0x02000B0E, "JuggernautLeftArm", 0x17D6FA, None, None, (), None, 80 + 75),
          ("right arm", "PAXJuggernautArmRight", 0x140C4D, 0x1739C0, 0x02000B03, 0x02000B09, 0x02000B0F, "JuggernautRightArm", 0x17D6FA, None, REACTIVE_ARM, (REACTIVE,), None, 80 + 75),
          ("left leg", "PAXJuggernautLegLeft", 0x140C4F, 0x1739BF, 0x02000B04, 0x02000B0A, 0x02000B10, "JuggernautLeftLeg", LEG_LINING, DENSE_LINING, None, (DENSE_COST,), None, 80 + 75),
          ("right leg", "PAXJuggernautLegRight", 0x140C50, 0x1739C1, 0x02000B05, 0x02000B0B, 0x02000B11, "JuggernautRightLeg", LEG_LINING, None, None, (STAGGER_COST,), berserker.STAGGER_ENCH, 80 + 75),
          ("helmet", "PAXJuggernautHelmet", 0x140C4E, 0x1739BD, 0x02000B06, 0x02000B0C, 0x02000B12, "JuggernautHelmet", 0x17D6F9, None, None, (), None, 80 + 75))


def lining_health(lining):
    """The health a lining adds (its entry for property 11)."""
    data = dict(vanilla("OMOD", lining))["DATA"]
    entries = [data[len(data) - 24 * (n + 1):][:24] for n in range(struct.unpack_from("<I", data, 4)[0])]
    return next(struct.unpack_from("<I", e, 12)[0] for e in entries if struct.unpack_from("<I", e, 8)[0] == 11)


def dense_lining():
    """Lining F for a leg with Dense's two effect entries added at the end."""
    borrowed = dict(vanilla("OMOD", DENSE))["DATA"][-48:]
    if [struct.unpack_from("<I", borrowed, at)[0] for at in (12, 36)] != [0x245B03, 0x245B02]:
        raise SystemExit("FAIL: the vanilla Dense mod is not as expected")
    data = bytearray(dict(vanilla("OMOD", LEG_LINING))["DATA"] + borrowed)
    struct.pack_into("<I", data, 4, struct.unpack_from("<I", data, 4)[0] + 2)
    words = {"EDID": b"PAXJuggernautLiningDense\0", "FULL": b"Lining F, Dense\0", "DESC": b"Lining F armor with Dense plating: explosions hurt less.\0", "DATA": bytes(data)}
    return record("OMOD", DENSE_LINING, b"".join(sub(t, words.get(t, d)) for t, d in vanilla("OMOD", LEG_LINING)))


def piece(part, edid, source, vanilla_model, model_mod, armor, recipe, model, lining, worn_lining, misc, priced, worn, more_health):
    """One piece: its model mod, the armor and its recipe."""
    words = TEXT[part]
    mod = record("OMOD", model_mod, b"".join([text("EDID", edid + "Model"), text("FULL", words["name"]), text("DESC", ""),
                                              text("MODL", "PAX\\Armor\\%s.nif" % model), sub("DATA", dict(vanilla("OMOD", vanilla_model))["DATA"])]))
    included = [model_mod, worn_lining or lining, misc or sentry.MISC_NULL, sentry.MATERIAL_NULL] + ([LAMP_MOD] if part == "helmet" else [])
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
        elif tag == "KWDA":                                # no mod-association keywords but T-51 and Material: nothing to swap but paint
            keys = [k for k in struct.unpack("<%dI" % (len(data) // 4), data) if k not in cherrybomb.MOD_KEYWORDS]
            body += [u32("KSIZ", len(keys)), sub(tag, struct.pack("<%dI" % len(keys), *keys))]
        elif tag == "DATA":                                # value, weight, health
            value, weight, health = struct.unpack("<ifI", data[:12])
            if health + lining_health(lining) != more_health:
                raise SystemExit("FAIL: %s: the T-51F piece has %d health, not %d" % (edid, health + lining_health(lining), more_health))
            body.append(sub(tag, struct.pack("<ifI", value, weight, health + more_health) + data[12:]))
        elif tag not in ("OBTS", "OBTF", "FULL", "KSIZ"):
            body.append(sub(tag, data))
    if worn:
        body.append(u32("EITM", worn))
    total, perks = mod_costs({lining, *priced})
    for item, n in EXTRAS[part]:
        total[item] = total.get(item, 0) + n
    checks = sentry.perk_checks(perks, edid)
    if len(checks) > 2:
        raise SystemExit("FAIL: %s asks for %d perks, the station lists two" % (edid, len(checks)))
    cobj = record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", b"".join(struct.pack("<2I", *x) for x in [(source, 1)] + sorted(total.items()))),
        text("DESC", TEXT["general"]["recipe"]), u32("CNAM", armor), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]
        + [sub("CTDA", d) for d in checks]))
    return mod, record("ARMO", armor, b"".join(body)), cobj


def lamp():
    """The headlamp's light, light node and mod, as (tag, [records]) groups."""
    light = []
    for tag, data in vanilla("LIGH", RED_LIGHT):
        if tag == "DATA":                                  # radius at 4, color at 8
            if struct.unpack_from("<I", data, 4)[0] != 1024 or tuple(data[8:11]) != (239, 104, 65):
                raise SystemExit("FAIL: the red headlamp's light is not laid out as expected")
            data = data[:4] + struct.pack("<I", LAMP_REACH) + data[8:]
        light.append(sub(tag, {"EDID": b"PAXJuggernautLampLight\0", "FNAM": struct.pack("<f", LAMP_POWER)}.get(tag, data)))
    node = {"EDID": b"PAXJuggernautLampNode\0", "DATA": struct.pack("<I", LAMP_INDEX), "LNAM": struct.pack("<I", LAMP_LIGHT)}
    words = {"EDID": b"PAXJuggernautLamp\0", "MODL": b"PAX\\Armor\\JuggernautLamp.nif\0"}
    return [("LIGH", [record("LIGH", LAMP_LIGHT, b"".join(light))]),
            ("ADDN", [record("ADDN", LAMP_NODE, b"".join(sub(t, node.get(t, d)) for t, d in vanilla("ADDN", RED_NODE)))]),
            ("OMOD", [record("OMOD", LAMP_MOD, b"".join(sub(t, words.get(t, d)) for t, d in vanilla("OMOD", RED_LAMP) if t not in ("MODT", "LNAM")))])]      # LNAM: the vanilla mod's loose item


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    reactive = record("OMOD", REACTIVE_ARM, b"".join([
        text("EDID", "PAXJuggernautArmReactive"), text("FULL", "Reactive Plates"), text("DESC", "Reflects 50% of melee damage back on attacker."),
        sub("DATA", dict(vanilla("OMOD", REACTIVE))["DATA"]), sub("MNAM", dict(vanilla("OMOD", ARM_LIKE))["MNAM"])]))
    word = TEXT["general"]["word"]
    return lamp() + [("OMOD", [m[0] for m in made] + [reactive, dense_lining()]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("INNR", [naming(NAMING, "PAXJuggernautNaming", {"T-51": word, "T-51f": word}, mod_words=False)])]      # Lining F reads "T-51f"
