"""The Juggernaut T-51 set's records (working title), for build_plugin.py: six craftable pieces, their locked mods and recipes (docs/juggernaut/sheet.md). Standard library.

Each piece is a copy of a vanilla T-51 piece with our model (models/writejuggernaut.py: PAX\\Armor\\Juggernaut*.nif), the matching name ("T-51" reads the word in
docs/juggernaut/text.md) and one default combination of mods, locked the usual way (build/berserker.py): Lining F, one Misc mod or none, the null material, and
nothing to swap at the workbench but paint. Every piece has twice the health of its T-51F version (`EXTRA_HP`).
Built so far, the ordinary mods only: the right arm's Reactive Plates (our copy of the T-51 torso's mod with an arm's target keywords), the left leg's Dense (in our copy
of its Lining F, as Berserker's once had) and the right leg's stagger reduction (the worn enchantment build/berserker.py makes: a right leg too, so never worn twice).
The left arm's ram plate: a melee hit caught on a block (not a gun bash) lets off a sonic burst that staggers the enemies in front
(papyrus/PAX/RamPlate.psc, on its worn enchantment; `ram`).
The torso's countermeasures: under 35% health smoke, a stagger all round, 25% less damage for a while and a Stimpak (papyrus/PAX/Countermeasures.psc; `counter`).
Not built: the helmet's return fire.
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
RAM_EFFECT, RAM_ENCH, RAM_STAGGER, RAM_BURST = 0x02000B18, 0x02000B19, 0x02000B1A, 0x02000B1B
COUNTER_EFFECT, COUNTER_ENCH, COUNTER_PERK, COUNTER_SMOKE = 0x02000B1C, 0x02000B1D, 0x02000B1E, 0x02000B1F
PLUME = 0x36182                                            # FXSmokeStackSteamSmall
EMERGENCY, DAMAGE_TAKEN = 0x8427A, 0.75                    # PA_EmergencyProtocols, the perk that halves damage; what ours leaves of it. 0.4 was too much on top of this much armor (owner, 2026-12-26)
SONIC, SONIC_SOUND = 0xEA8F9, 0x101672                     # MirelurkKingSonicExplosion and its sound
PERK_STAGGER, STAGGER_EFFECT, STAGGER_POWER = 0x1D33D6, 0x1A03FB, 4.0      # as Pharos's flash
REACTIVE, ARM_LIKE = 0x1D031E, 0x17A5A6                    # PA_T51_Torso_Misc_Reactive; an arm mod, for its target keywords
DENSE, DENSE_COST = 0x245B14, 0x245B10                     # the regular armor mod for a torso; its light metal version, the one with a recipe
STAGGER_COST = 0x245AE7                                    # the same for Pneumatic
LEG_LINING = 0x17D6FB
LAMP_MOD = 0x16B6E6                                        # the game's own T-51 headlamp, untouched, as on Cherry Bomb. Ids 0x02000B15 to 0x02000B17 (our red copy, never seen lit) are retired
STEEL = sentry.STEEL
EXTRAS = {part: ((STEEL, 20 if part == "torso" else 10),) for part in settext.PARTS}      # the plating (proposed)

# section of text.md, editor id, vanilla piece, its model mod, ours, piece, recipe, model, its vanilla Lining F, the lining it wears, Misc mod, whose recipes the mods cost,
# worn enchantment, added health: what the T-51 piece and its Lining F have together
PIECES = (("torso", "PAXJuggernautTorso", 0x140C51, 0x1739BC, 0x02000B01, 0x02000B07, 0x02000B0D, "JuggernautTorso", 0x17D6FE, None, None, (), COUNTER_ENCH, 320 + 300),
          ("left arm", "PAXJuggernautArmLeft", 0x140C4C, 0x1739BE, 0x02000B02, 0x02000B08, 0x02000B0E, "JuggernautLeftArm", 0x17D6FA, None, None, (), RAM_ENCH, 80 + 75),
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


def ram():
    """The ram plate: its script on the arm's worn enchantment, the stagger, and the burst: the mirelurk king's sonic blast as a look only, no push, sound or screen effect."""
    source = vanilla("SPEL", PERK_STAGGER)
    if [struct.unpack("<I", d)[0] for t, d in source if t == "EFID"] != [STAGGER_EFFECT]:
        raise SystemExit("FAIL: the stagger spell is not as expected")
    words = {"EDID": b"PAXJuggernautRamStagger\0", "FULL": b"Ram Plate\0", "DESC": b"\0", "EFIT": struct.pack("<fII", STAGGER_POWER, 0, 0)}
    burst = []
    for tag, data in vanilla("EXPL", SONIC):
        if tag == "MODT":                                  # lists the old model's textures
            continue
        if tag == "MNAM":                                  # its screen effect: on every block it would be too much
            continue
        if tag == "EDID":
            data = b"PAXJuggernautRamBurst\0"
        elif tag == "MODL":
            data = b"PAX\\Effects\\JuggernautRam.nif\0"      # models/writeburst.py: smaller
        elif tag == "DATA":                                # sound 4 (the script plays one), force 24, damage 28
            if struct.unpack_from("<6I", data) != (0, SONIC_SOUND, 0, 0, 0, 0) or struct.unpack_from("<5f", data, 24) != (8.0, 0.0, 0.0, 64.0, 1024.0):
                raise SystemExit("FAIL: the sonic blast is not laid out as expected")
            data = bytes(28) + data[28:]
        burst.append(sub(tag, data))
    effect, worn = sentry.scripted(RAM_EFFECT, RAM_ENCH, "PAXJuggernautRam", "PAX:RamPlate", "Ram Plate")
    return [("MGEF", [effect]), ("ENCH", [worn]), ("SPEL", [record("SPEL", RAM_STAGGER, b"".join(sub(t, words.get(t, d)) for t, d in source))]),
            ("EXPL", [record("EXPL", RAM_BURST, b"".join(burst))])]


def counter():
    """The countermeasures: their script on the torso's worn enchantment, and the perk it gives for a while: Emergency Protocols' without its health condition."""
    perk = []
    for tag, data in vanilla("PERK", EMERGENCY):
        if tag in ("PRKC", "CTDA"):
            continue
        if tag == "EPFD" and data != struct.pack("<f", 0.5):
            raise SystemExit("FAIL: Emergency Protocols is not as expected")
        words = {"EDID": b"PAXJuggernautCounterPerk\0", "FULL": b"Countermeasures\0", "DESC": b"\0", "EPFD": struct.pack("<f", DAMAGE_TAKEN)}
        perk.append(sub(tag, words.get(tag, data)))
    effect, worn = sentry.scripted(COUNTER_EFFECT, COUNTER_ENCH, "PAXJuggernautCounter", "PAX:Countermeasures", "Countermeasures")
    words = {"EDID": b"PAXJuggernautCounterSmoke\0", "MODL": b"PAX\\Effects\\JuggernautSmoke.nif\0"}      # models/writesmoke.py: lighter
    smoke = b"".join(sub(t, words.get(t, d)) for t, d in vanilla("MSTT", PLUME) if t != "MODT")      # MODT lists the old model's textures
    return [("MGEF", [effect]), ("ENCH", [worn]), ("PERK", [record("PERK", COUNTER_PERK, b"".join(perk))]), ("MSTT", [record("MSTT", COUNTER_SMOKE, smoke)])]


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


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    made = [piece(*p) for p in PIECES]
    reactive = record("OMOD", REACTIVE_ARM, b"".join([
        text("EDID", "PAXJuggernautArmReactive"), text("FULL", "Reactive Plates"), text("DESC", "Reflects 50% of melee damage back on attacker."),
        sub("DATA", dict(vanilla("OMOD", REACTIVE))["DATA"]), sub("MNAM", dict(vanilla("OMOD", ARM_LIKE))["MNAM"])]))
    word = TEXT["general"]["word"]
    return ram() + counter() + [("OMOD", [m[0] for m in made] + [reactive, dense_lining()]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("INNR", [naming(NAMING, "PAXJuggernautNaming", {"T-51": word, "T-51f": word}, mod_words=False)])]      # Lining F reads "T-51f"
