"""The Juggernaut T-51 set's records (working title), for build_plugin.py: six craftable pieces, their locked mods and recipes (docs/juggernaut/sheet.md). Standard library.

Each piece is a copy of a vanilla T-51 piece with our model (models/writejuggernaut.py: PAX\\Armor\\Juggernaut*.nif), the matching name ("T-51" reads the word in
docs/juggernaut/text.md) and one default combination of mods, locked the usual way (build/berserker.py): Lining F, one Misc mod or none, the null material, and
nothing to swap at the workbench but paint. Every piece has twice the health of its T-51F version (`EXTRA_HP`).
Built so far, the ordinary mods only: the right arm's Reactive Plates (our copy of the T-51 torso's mod with an arm's target keywords), the left leg's Dense (in our copy
of its Lining F, as Berserker's once had) and the right leg's stagger reduction (the worn enchantment build/berserker.py makes: a right leg too, so never worn twice).
The left arm's ram plate: a melee hit caught on a block (not a gun bash) lets off a sonic burst that staggers the enemies in front
(papyrus/PAX/RamPlate.psc, on its worn enchantment; `ram`).
The torso's countermeasures: under 35% health smoke, a stagger all round, half damage for a while and a Stimpak (papyrus/PAX/Countermeasures.psc; `counter`).
The helmet's return fire: three pairs of small missiles at the feet of the farthest shooter in front, a stagger and very little damage each (papyrus/PAX/ReturnFire.psc; `return_fire`).
Ids: Juggernaut's block, 0x02000B00 to 0x02000B5F; never reused.
"""
import struct

import berserker
import cherrybomb
import sentry
import settext
from build_plugin import CHEMLAB, PAX_CATEGORY, attached_script, fields_of, naming, record, sub, text, u32
from cherrybomb import mod_costs, vanilla

TEXT = settext.read_text("juggernaut")
NAMING, DENSE_LINING, REACTIVE_ARM = 0x02000B00, 0x02000B13, 0x02000B14
RAM_EFFECT, RAM_ENCH, RAM_STAGGER, RAM_BURST = 0x02000B18, 0x02000B19, 0x02000B1A, 0x02000B1B
COUNTER_EFFECT, COUNTER_ENCH, COUNTER_PERK, COUNTER_SMOKE = 0x02000B1C, 0x02000B1D, 0x02000B1E, 0x02000B1F
PLUME = 0x36182                                            # FXSmokeStackSteamSmall
EMERGENCY, DAMAGE_TAKEN = 0x8427A, 0.5                     # PA_EmergencyProtocols, the perk that halves damage; what ours leaves of it. 0.4 was too much, 0.75 too little against gunners (owner, 2026-12-26)
RETURN_EFFECT, RETURN_ENCH = 0x02000B20, 0x02000B21       # B22 and B23 were the one straight launcher and its missile
RETURN_BLASTS, RETURN_SMOKE = (0x02000B24, 0x02000B29), 0x02000B28
RETURN_GUN, RETURN_SHOT = 0x02000B30, 0x02000B50           # the first of 22 each: two looks, eleven speeds
RETURN_HURT, RETURN_HIT, RETURN_SPELL = 0x02000B25, 0x02000B26, 0x02000B27
HAND_MISSILE, SMALL_BLAST = 0x216361, 0x216359             # SentryHandProjectileMissle, a small rocket that flies straight, and its ExplosionMissileShellSmallSentry
RETURN_SPEEDS = [700.0 * 1.15 ** n for n in range(11)]     # Slowest, Faster and Bands in ReturnFire.psc have to match
RETURN_GRAVITY, RETURN_REACH = 2.0, 300.0                  # as the sentry's cluster shells; pull in ReturnFire.psc goes with it
RETURN_LOOKS = (b"Effects\\fxemptyexplosion01.nif\0", b"PAX\\Effects\\JuggernautRam.nif\0")      # smoke alone, or the ram's sonic burst and smoke: the owner picks
GAS_SHELL, GAS_SOUND = b"Weapons\\Grenade\\GASGrenadeProjectile.nif\0", (0x2FFE1, 0x2FFE2)       # a canister with a white trail; the frenzy grenade's sounds
RETURN_DAMAGE = 5.0                                        # a missile (proposed): "very little"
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
          ("helmet", "PAXJuggernautHelmet", 0x140C4E, 0x1739BD, 0x02000B06, 0x02000B0C, 0x02000B12, "JuggernautHelmet", 0x17D6F9, None, None, (), RETURN_ENCH, 80 + 75))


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


def plume(form, edid):
    """A plume of the countermeasures' smoke."""
    words = {"EDID": edid.encode() + b"\0", "MODL": b"PAX\\Effects\\JuggernautSmoke.nif\0"}      # models/writesmoke.py: lighter
    return record("MSTT", form, b"".join(sub(t, words.get(t, d)) for t, d in vanilla("MSTT", PLUME) if t != "MODT"))      # MODT lists the old model's textures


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
    return [("MGEF", [effect]), ("ENCH", [worn]), ("PERK", [record("PERK", COUNTER_PERK, b"".join(perk))]), ("MSTT", [plume(COUNTER_SMOKE, "PAXJuggernautCounterSmoke")])]


def return_shot(edid, speed, blast):
    """The return fire's shell: the sentry's small missile as a smoke canister that falls."""
    shot = []
    for tag, data in vanilla("PROJ", HAND_MISSILE):
        if tag in ("DEST", "DSTD", "DSTF", "MODT"):        # it cannot be shot down: the vanilla blast for that would hurt anyone
            continue
        if tag == "EDID":
            data = edid.encode() + b"Shot\0"
        elif tag == "MODL":
            data = GAS_SHELL
        elif tag == "DNAM":                                # gravity 4, speed 8, range 12, light 16, blast 32, sound 36
            if struct.unpack_from("<3f", data, 4) != (0.0, 2500.0, 15000.0) or struct.unpack_from("<2I", data, 32) != (SMALL_BLAST, 0x1D565):
                raise SystemExit("FAIL: the small missile is not laid out as expected")
            data = data[:4] + struct.pack("<2f", RETURN_GRAVITY, speed) + data[12:16] + bytes(4) + data[20:32] + struct.pack("<2I", blast, 0) + data[40:]      # no glow, no rocket noise
        shot.append(sub(tag, data))
    return b"".join(shot)


def return_blast(look):
    """What a shell does where it lands: a look, smoke that ReturnFire.psc clears, and the enchantment that passes on enemies. No fire, light, debris or damage."""
    blast = []
    for tag, data in vanilla("EXPL", SMALL_BLAST):
        if tag == "MODT":
            continue
        if tag == "EDID":
            data = b"PAXJuggernautReturnBlast%d\0" % (look + 1)
        elif tag == "MODL":
            data = RETURN_LOOKS[look]
        elif tag == "MNAM":                                # the enchantment goes before it, as in vanilla's grenades
            blast.append(u32("EITM", RETURN_HURT))
        elif tag == "DATA":                                # light 0, sounds 4 and 8, debris 12, left behind 16, force 24, damage 28, inner 32, outer 36, stagger 60
            if [round(x, 1) for x in struct.unpack_from("<4f", data, 24)] != [200.0, 30.0, 33.0, 200.0] or struct.unpack_from("<I", data, 4)[0] != 0x2FDB3:
                raise SystemExit("FAIL: the small blast is not laid out as expected")
            data = (struct.pack("<5I", 0, *GAS_SOUND, 0, RETURN_SMOKE) + data[20:24] + bytes(8) + data[32:36] + struct.pack("<f", RETURN_REACH)
                    + data[40:60] + bytes(4) + data[64:])
        blast.append(sub(tag, data))
    if not any(b[:4] == b"EITM" for b in blast):
        raise SystemExit("FAIL: the small blast has no place for the enchantment")
    return b"".join(blast)


def return_fire():
    """The return fire: its script on the helmet's worn enchantment, the launchers and shells it fires, and what the blast does: only what ReturnFireHit has the player do."""
    guns, shots, blasts = [], [], []
    for look, blast_id in enumerate(RETURN_BLASTS):
        blasts.append(record("EXPL", blast_id, return_blast(look)))
        for n, speed in enumerate(RETURN_SPEEDS):
            at, name = look * len(RETURN_SPEEDS) + n, "PAXJuggernautReturn%d%02d" % (look + 1, n + 1)
            shots.append(record("PROJ", RETURN_SHOT + at, return_shot(name, speed, blast_id)))
            gun = []
            for tag, data in fields_of(cherrybomb.shooter(RETURN_GUN + at, RETURN_SHOT + at, name)):
                if tag == "DNAM":                          # its own damage, 67: a direct hit would count too, whoever it is
                    data = data[:67] + bytes(2) + data[69:]
                gun.append(sub(tag, data))
            guns.append(record("WEAP", RETURN_GUN + at, b"".join(gun)))
    data = bytearray(dict(vanilla("MGEF", cherrybomb.DAMAGE_CONTACT))["DATA"])      # as pharos.hit
    if struct.unpack_from("<2I", data, 64) != (0, 0x2D4) or struct.unpack_from("<2I", data, 80) != (1, 1):
        raise SystemExit("FAIL: the damage effect is not laid out as expected")
    struct.pack_into("<I", data, 0, 0xE00)
    struct.pack_into("<2I", data, 64, 1, 0xFFFFFFFF)
    hit = record("MGEF", RETURN_HIT, b"".join([
        text("EDID", "PAXJuggernautReturnHitEffect"), attached_script("PAX:ReturnFireHit"), text("FULL", "Return Fire"),
        sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    hurt = record("ENCH", RETURN_HURT, b"".join([
        text("EDID", "PAXJuggernautReturnHit"), sub("OBND", bytes(12)), sub("ENIT", dict(vanilla("ENCH", cherrybomb.GRENADE_ENCH))["ENIT"]),
        u32("EFID", RETURN_HIT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0)), sub("CTDA", cherrybomb.HOSTILE_TO_PLAYER)]))
    words = {"EDID": b"PAXJuggernautReturnSpell\0", "FULL": b"Return Fire\0", "DESC": b"\0", "EFIT": struct.pack("<fII", STAGGER_POWER, 0, 0)}
    spell = b"".join(sub(t, words.get(t, d)) for t, d in vanilla("SPEL", PERK_STAGGER)) + u32("EFID", cherrybomb.DAMAGE_CONTACT) + sub("EFIT", struct.pack("<fII", RETURN_DAMAGE, 0, 0))
    effect, worn = sentry.scripted(RETURN_EFFECT, RETURN_ENCH, "PAXJuggernautReturn", "PAX:ReturnFire", "Return Fire")
    return [("MGEF", [effect, hit]), ("ENCH", [worn, hurt]), ("SPEL", [record("SPEL", RETURN_SPELL, spell)]), ("EXPL", blasts),
            ("WEAP", guns), ("PROJ", shots), ("MSTT", [plume(RETURN_SMOKE, "PAXJuggernautReturnSmoke")])]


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
    return ram() + counter() + return_fire() + [("OMOD", [m[0] for m in made] + [reactive, dense_lining()]), ("ARMO", [m[1] for m in made]), ("COBJ", [m[2] for m in made]),
            ("INNR", [naming(NAMING, "PAXJuggernautNaming", {"T-51": word, "T-51f": word}, mod_words=False)])]      # Lining F reads "T-51f"
