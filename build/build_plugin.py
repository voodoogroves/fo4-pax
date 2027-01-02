#!/usr/bin/env python3
"""Build PAX.esp, the plugin: the six Scrappy Raider pieces, Big Brother (build/supert45.py), the Cherry Bomb T-51 (build/cherrybomb.py) and
Pack Pouncer (build/bearowl.py). Standard library.

  python3 -I build/build_plugin.py OUT.esp

A light plugin with four masters, Fallout4.esm, DLCNukaWorld.esm, DLCCoast.esm and, since 2026-12-31, DLCRobot.esm (so its own ids read 04xxxxxx, Nuka-World's 01xxxxxx, Far Harbor's 02xxxxxx and Automatron's 03xxxxxx; until 2026-12-29
there were two and its own read 02xxxxxx, as older notes and logs still say). It copies the vanilla records it changes from
the game at build time, so the output is game-derived: keep it out of git.

Pieces (health / armor / energy, with the Welded Plate they are crafted with): torso 500/220/100,
helmet 250/120/50, each arm and leg 250/70/25. Every recipe uses up the matching Raider piece, from
the inventory or the workshop. What each piece does is in docs/scrappy/sheet.md (`SLOT`, `HIDDEN`); the torso runs the script PAX:TorsoVolley,
which fires a weak one-pellet weapon from several points. All recipes sit at the Chemistry Station
in their own "PAX" tab (a new category keyword), not under Utility.

Record IDs are fixed and never reused, because saved games hold them.
"""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp  # noqa: E402
import settext  # noqa: E402

GAME = Path.home() / ".local/share/Steam/steamapps/common/Fallout 4/Data/Fallout4.esm"
FORM_VERSION = 131
GAUNTLET, STEEL = 0x00248FD3, 0x0001FABD            # SupermutantArmor0_Arms_Playable, c_Steel
CHEMLAB, RECIPE_UTILITY = 0x00102158, 0x0006980C    # workbench keyword, and the vanilla Utility tab (the test plugins use it)
PAX_CATEGORY = 0x040008EF                           # our recipe category keyword: the "PAX" tab (never reuse the ID)
ENERGY = 0x00060A81                                 # damage type


def sub(tag, data):
    return tag.encode() + struct.pack("<H", len(data)) + data


def text(tag, value):
    return sub(tag, value.encode("ascii") + b"\0")


def u32(tag, value):
    return sub(tag, struct.pack("<I", value))


def record(tag, formid, body, flags=0):
    return tag.encode() + struct.pack("<IIIIHH", len(body), flags, formid, 0, FORM_VERSION, 0) + body


def group(tag, records):
    body = b"".join(records)
    return b"GRUP" + struct.pack("<I4sIII", len(body) + 24, tag.encode(), 0, 0, 0) + body


def category_keyword():
    """The "PAX" tab at the Chemistry Station: a recipe-category keyword laid out as vanilla RecipeUtility."""
    return record("KYWD", PAX_CATEGORY, b"".join([
        text("EDID", "PAXRecipeCategory"), u32("CNAM", 0x00FFFFFF), u32("TNAM", 9), text("FULL", "PAX")]))


def condition(function, parameter):
    """True (== 1) for the object the condition runs on."""
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0, 1.0, function, parameter, 0, 0, 0, -1))


# Aegis and Kaiju are found, one of each, never crafted (owner, 2026-12-27). Their recipes stay for testing, hidden while this global is 0, which is how
# it ships. To see them: "set PAXShowSingleSets to 1" in the console. A recipe hidden by a global was proven in the discovery test.
SINGLE_SETS, GET_GLOBAL_VALUE = 0x040009D6, 74


def single_sets_global():
    return record("GLOB", SINGLE_SETS, b"".join([text("EDID", "PAXShowSingleSets"), sub("FNAM", b"f"), sub("FLTV", struct.pack("<f", 0.0))]))


def only_for_testing():
    """The condition that hides a recipe from players."""
    return condition(GET_GLOBAL_VALUE, SINGLE_SETS)
UNARMED, MACHETE = 0x0005240E, 0x00033FE0           # WeaponTypeUnarmed, Machete
ATTACK_DAMAGE, BASH_DAMAGE = 35, 26                 # perk entry points, as Iron Fist and Basher
HAS_PERK, HAS_KEYWORD = 448, 560                    # condition functions
RAIDER_LEFT_LEG, RAIDER_LEG_MOD = 0x00140C55, 0x00137B7E   # ARMO, OMOD PA_Raider_LLeg
LEG_LINING, LEG_PAINT = 0x0018418B, 0x00077D3A      # Welded Plate, and the vanilla leg's null mod
LEG_STEEL = 3                                       # test amount, beside the welding aluminum
TEDDY_BEAR = 0x00059B14                             # MISC TeddyBear, the junk this leg wears
# Our model: build it with scripts/nif/writeleg.py and put it at this path under Meshes in the mod.
SPIKE_LEG_MODEL = r"PAX\Armor\ScrappyLeftLeg.nif"
OWN_LEG_MOD, OWN_LEG, OWN_LEG_RECIPE = 0x04000860, 0x04000861, 0x04000862
LEG_HEALTH, LEG_ARMOR, LEG_ENERGY = 200, 50, 25    # as crafted, before the lining
LEG_NAME = "Scrappy Raider Left Leg"
PA_NAMING, OWN_NAMING = 0x00188160, 0x04000863     # INNR dn_PowerArmor and our copy of it
INTERFACE = GAME.with_name("Fallout4 - Interface.ba2")


def english_strings(archive=INTERFACE, table="fallout4"):
    """The base game's English string table, {id: text}, read from the interface archive; or a DLC's, from its main archive."""
    with open(archive, "rb") as f:
        magic, _, kind, count, names_at = struct.unpack("<4sI4sIQ", f.read(24))
        if magic != b"BTDX" or kind != b"GNRL":
            raise SystemExit("FAIL: unexpected interface archive")
        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(count)]
        f.seek(names_at)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("latin1").lower().replace("/", "\\") for _ in range(count)]      # Automatron's archive has forward slashes
        entry = entries[names.index("strings\\%s_en.strings" % table)]
        offset, packed, size = entry[4], entry[5], entry[6]
        f.seek(offset)
        data = zlib.decompress(f.read(packed)) if packed else f.read(size)
    total = struct.unpack_from("<I", data)[0]
    start = 8 + 8 * total
    out = {}
    for i in range(total):
        key, at = struct.unpack_from("<II", data, 8 + 8 * i)
        out[key] = data[start + at:data.index(b"\0", start + at)]
    return out


def without_mod_words(fields):
    """The naming rules without the word a Misc mod puts in front ("Medical", "Bracers"): its rule set stays, with no names in it,
    as vanilla's own unused sets are. One name is WNAM, KSIZ, KWDA, XNAM, YNAM; VNAM before them is how many there are."""
    misc = {f for _, f, r in esp.records(str(GAME), {"KYWD"}) if esp.edid(r).startswith("dn_HasMisc_")}
    sets = [[]]
    for tag, data in fields:                             # split at each VNAM
        if tag == "VNAM":
            sets.append([])
        sets[-1].append((tag, data))
    out, emptied = list(sets[0]), 0
    for part in sets[1:]:
        keys = {k for t, d in part if t == "KWDA" for k in struct.unpack("<%dI" % (len(d) // 4), d)}
        if keys and keys <= misc:
            tail = [f for f in part if f[0] not in ("VNAM", "WNAM", "KSIZ", "KWDA", "XNAM", "YNAM")]
            part, emptied = [("VNAM", bytes(4))] + tail, emptied + 1
        out += part
    if emptied != 1:
        raise SystemExit("FAIL: expected one rule set of Misc mod words, found %d" % emptied)
    return out


def naming(formid=OWN_NAMING, edid="PAXScrapNaming", swaps=None, mod_words=True):
    """Our copy of the power armor naming rules, with the Raider words changed. mod_words=False: no word from the Misc mod in front."""
    words, swaps = english_strings(), swaps or NAME_SWAPS
    fields = next(fields for _, formid, fields in esp.records(str(GAME), {"INNR"}) if formid == PA_NAMING)
    if not mod_words:
        fields = without_mod_words(fields)
    body, swapped = [], set()
    for tag, data in fields:
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "WNAM":
            word = words.get(struct.unpack("<I", data)[0], b"")
            old = word.decode("cp1252")
            if old in swaps:
                swapped.add(old)
                word = swaps[old].encode("cp1252")
            body.append(sub("WNAM", word + b"\0"))
        else:
            body.append(sub(tag, data))
    if swapped != set(swaps):
        raise SystemExit("FAIL: the naming rules do not hold the Raider words")
    return record("INNR", formid, b"".join(body))
RIGHT_LEG_MODEL = r"PAX\Armor\ScrappyRightLeg.nif"
PLASTIC = 0x0001FAB7                                # component, for the flamingo
COOKING_POT, HUBCAP = 0x00059ABA, 0x0007E941        # the right leg's junk (it wears a frying pan)
# health, armor, energy as crafted; welded-lining mod; vanilla welding recipe; extra steel
LIMB = (LEG_HEALTH, LEG_ARMOR, LEG_ENERGY, LEG_LINING, "co_PA_Raider_Leg_Lining_B", LEG_STEEL)
TORSO = (400, 200, 100, 0x0018418E, "co_PA_Raider_Torso_Lining_B", 8)   # 500 / 220 / 100 welded
ARM = (LEG_HEALTH, LEG_ARMOR, LEG_ENERGY, 0x0018418A, "co_PA_Raider_Arm_Lining_B", LEG_STEEL)
# Every piece: Raider II protection, about two and a half times its health. The helmet welds to
# 250 / 120 / 50.
HELM = (200, 100, 50, 0x00184189, "co_PA_Raider_Helmet_Lining_B", 6)
HEADLAMP = 0x001CFE4B                       # OMOD PA_Raider_Helmet_Headlamp, in the vanilla helmet
BLADED_NAMING = 0x0400086D                  # its names read "Scrappy Raider Bladed"
SHOTGUN_SHELL = 0x0001F673                  # AMMO, the belts on the left arm
ALARM_CLOCK, BASEBALL_GLOVE = 0x00059B27, 0x00059A77   # MISC, worn behind the bladed arm's shoulder
DOG_BOWL = 0x00059A7E                       # MISC, behind the brick arm's shoulder, with a lunchbox (which breaks down into nothing: 2 steel)
DOUBLE_BARREL = 0x00092217                  # WEAP DoubleBarrelShotgun, for the torso's guns
BRICK_NAMING = 0x04000893
# The locked mods (the Cherry Bomb and Pack Pouncer way, owner 2026-12-14): the real vanilla Raider Misc mod stands in the
# Misc slot where there is one (it replaces the null placeholder LEG_PAINT), a mod that cannot sit in a slot rides on one
# worn enchantment (BUNDLE, built in build()), and every ma_ keyword but the suit's is stripped, so the workbench offers
# nothing to swap. Keyed by the piece's name.
RAIDER_SUIT = 0x00078593                            # ma_PA_Raider, the only mod keyword the pieces keep
SHOCKS = 0x001D0272                                 # Calibrated Shocks, the vanilla Raider Misc mod
BIOCOMM = 0x001957FB                                # BioCommMesh, ordinary raider armor's torso mod: chems last 50% longer
SLOT = {"Scrappy Raider Left Leg": SHOCKS, "Scrappy Raider Right Leg": SHOCKS}
# The helmet: BioCommMesh, which power armor cannot get (owner, 2026-12-27; it was Rusty Knuckles, the bleed, which Pack Pouncer has).
# The torso is its two shotguns and nothing else (owner, 2026-12-30); 0x04000A7E, Optimized Bracers' effect, is retired.
HIDDEN = {"Scrappy Raider Helmet": (BIOCOMM,), "Scrappy Raider Torso": ()}
BUNDLE = {"Scrappy Raider Helmet": 0x04000A7B, "Scrappy Raider Torso": 0x04000A7F, "Scrappy Raider Brick Left Arm": 0x04000A91, "Scrappy Raider Bladed Right Arm": 0x04000A93}
# The perks Scrappy's pieces ask for, so that he comes at level 13 to 17 (owner, 2027-01-01; none before): guns for the torso and arms, and the helmet's
# BioCommMesh has its vanilla Science 2, without the Armorer 4 (level 39).
GUN_NUT_2, ARMORER_1, ARMORER_2, SCIENCE_2 = 0x0004A0DB, 0x0004B254, 0x0004B255, 0x000264DA
PERKS = {"Scrappy Raider Torso": (GUN_NUT_2, ARMORER_1), "Scrappy Raider Brick Left Arm": (GUN_NUT_2, ARMORER_1), "Scrappy Raider Bladed Right Arm": (GUN_NUT_2, ARMORER_1),
         "Scrappy Raider Left Leg": (ARMORER_2,), "Scrappy Raider Right Leg": (ARMORER_2,), "Scrappy Raider Helmet": (SCIENCE_2,)}
BUNDLE_EFFECT = {"Scrappy Raider Helmet": 0x040009D7}   # the effect that sets the mod's actor value
# The gun arms (owner, 2026-12-30). Left: reload speed, the way Quick Hands gives it. Right: hip-fire spread, the way Steady Aim does, shotguns included.
RELOAD_EFFECT, HIP_EFFECT, HIP_PERK = 0x04000A92, 0x04000A94, 0x04000A95
RELOAD, HIP_SPREAD = 0.15, 0.85                     # added to the reload speed; what the spread is multiplied by
QUICK_HANDS_EFFECT, CONE_OF_FIRE, IN_IRON_SIGHTS = 0x00127560, 134, 773      # AbFortifyReloadSpeedMult; perk entry point; condition function
# Retired with the old layout, never reuse: 0x04000951 to 0x04000954 (the bladed arm's and the helmet's bundles), 0x04000894 to 0x04000896 (the brick arm's armor ignore),
# 0x040008C1 (the torso's enchantment with the guns alone), 0x04000A7C (a left leg bundle, installed for an hour) and 0x04000A7D (the helmet's bleed).
SCRAPPY = settext.read_text("scrappy")               # names and descriptions: docs/scrappy/text.md
NAME_SWAPS, BLADED_SWAPS, BRICK_SWAPS = ({"Raider Power": w, "Raider Power II": w} for w in
                                         (SCRAPPY["general"][k] for k in ("word", "word bladed", "word brick")))
SCRAPPY_PART = {"Scrappy Raider Left Leg": "left leg", "Scrappy Raider Right Leg": "right leg", "Scrappy Raider Torso": "torso",
                "Scrappy Raider Bladed Right Arm": "right arm", "Scrappy Raider Brick Left Arm": "left arm", "Scrappy Raider Helmet": "helmet"}
MOD_KEYWORDS = {f for _, f, r in esp.records(str(GAME), {"KYWD"}) if (esp.edid(r) or "").startswith("ma_")}
LEGS = [  # records (model mod, piece, recipe), vanilla piece and its mod, our model, editor ids, name, junk (see plain_materials)
    ((OWN_LEG_MOD, OWN_LEG, OWN_LEG_RECIPE), RAIDER_LEFT_LEG, RAIDER_LEG_MOD, SPIKE_LEG_MODEL,
     ("PAXScrapLegModel", "PAXScrapLegLeft", "PAXScrapLegRecipe"), LEG_NAME,
     ((TEDDY_BEAR, 1),), LIMB),
    ((0x04000864, 0x04000865, 0x04000866), 0x00140C56, 0x00137B80, RIGHT_LEG_MODEL,
     ("PAXScrapLegModelRight", "PAXScrapLegRight", "PAXScrapLegRecipeRight"),
     "Scrappy Raider Right Leg", ((COOKING_POT, 1), (HUBCAP, 1)), LIMB),
    # The torso wears a road sign and a lawn flamingo, which are no inventory items: metal for the
    # sign and plastic for the bird. One shotgun stands for the guns built into it.
    ((0x04000867, 0x04000868, 0x04000869), 0x00140C57, 0x00137B7C, r"PAX\Armor\ScrappyTorso.nif",
     ("PAXScrapTorsoModel", "PAXScrapTorso", "PAXScrapTorsoRecipe"),
     "Scrappy Raider Torso", ((PLASTIC, 6), (DOUBLE_BARREL, 1), (STEEL, 4)), TORSO),
    ((0x0400086A, 0x0400086B, 0x0400086C), 0x00140C53, 0x00137B7F, r"PAX\Armor\ScrappyBladedArm.nif",
     ("PAXScrapBladedModel", "PAXScrapBladedArm", "PAXScrapBladedRecipe"),
     "Scrappy Raider Bladed Right Arm", ((STEEL, 6), (ALARM_CLOCK, 1), (BASEBALL_GLOVE, 1)), ARM),
    ((0x04000890, 0x04000891, 0x04000892), 0x00140C52, 0x00137B7D, r"PAX\Armor\ScrappyBrickArm.nif",
     ("PAXScrapBrickModel", "PAXScrapBrickArm", "PAXScrapBrickRecipe"),
     "Scrappy Raider Brick Left Arm", ((SHOTGUN_SHELL, 18), (DOG_BOWL, 1), (STEEL, 2)), ARM),
    # The helmet wears a road sign, no inventory item: the extra steel in HELM pays for it.
    ((0x040008A0, 0x040008A1, 0x040008A2), 0x00140C54, 0x00137B7B, r"PAX\Armor\ScrappyHelmet.nif",
     ("PAXScrapHelmetModel", "PAXScrapHelmet", "PAXScrapHelmetRecipe"),
     "Scrappy Raider Helmet", (), HELM, (HEADLAMP,)),
]
# The station draws from the workshop too, and takes whichever matching piece it likes.
RECIPE_WARNING = SCRAPPY["general"]["recipe"]


def crafted_leg(ids, piece, vanilla_mod, model, edids, name, junk, stats, kept_mods=(), words=None, names=None, warning=None, category=PAX_CATEGORY):
    """A new leg, torso, arm or helmet, its model mod and its recipe. words, names, warning, category: another Raider suit's texts, naming rules, recipe text and crafting tab (build/pal.py)."""
    words = words or SCRAPPY[SCRAPPY_PART[name]]
    own_mod, own, own_recipe = ids
    health_, armor_, energy_, lining, weld_recipe, steel = stats
    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    mod = dict(vanilla("OMOD", vanilla_mod))
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", edids[0]), text("FULL", "Scrap Leg Frame"), text("DESC", ""),
        text("MODL", model), sub("DATA", mod["DATA"])]))
    # One default combination: no keywords, the included mods (7 bytes each).
    included = (own_mod, lining, SLOT.get(name, LEG_PAINT)) + kept_mods
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, seen = [], set()
    for tag, data in vanilla("ARMO", piece):
        seen.add(tag)
        if tag == "EDID":
            body.append(text("EDID", edids[1]))
        elif tag == "KSIZ":
            pass                                    # rewritten with the keywords, just below
        elif tag == "KWDA":                         # no mod slots: the locked mods cannot be swapped or removed
            keys = [k for (k,) in struct.iter_unpack("<I", data) if k not in MOD_KEYWORDS or k == RAIDER_SUIT]
            body += [u32("KSIZ", len(keys)), sub("KWDA", struct.pack("<%dI" % len(keys), *keys))]
        elif tag == "FULL":
            body.append(text("FULL", words["name"]))     # `name` itself is only our key
            if name in BUNDLE:                      # the mods that cannot sit in a slot
                body.append(u32("EITM", BUNDLE[name]))
        elif tag == "DESC":
            body.append(text("DESC", words["description"]))
        elif tag == "DATA":
            value, weight, health = struct.unpack("<IfI", data)
            body.append(sub(tag, struct.pack("<IfI", value, weight, health_)))
        elif tag == "FNAM":
            body.append(sub(tag, struct.pack("<H", armor_) + data[2:]))
        elif tag == "DAMA":
            pairs = [struct.unpack_from("<II", data, i) for i in range(0, len(data), 8)]
            body.append(sub(tag, b"".join(struct.pack("<II", kind, energy_
                                                      if kind == ENERGY else amount) for kind, amount in pairs)))
        elif tag == "INRD":
            body.append(u32("INRD", names or (BLADED_NAMING if "Bladed" in name else
                            BRICK_NAMING if "Brick" in name else OWN_NAMING)))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag != "OBTS":
            body.append(sub(tag, data))
    if not {"DATA", "FNAM", "DAMA", "OBTE", "STOP"} <= seen:
        raise SystemExit("FAIL: the vanilla Raider leg record is not as expected")
    armo = record("ARMO", own, b"".join(body))
    # The cost of welding it: the components of the vanilla Welded Plate recipe, plus steel.
    weld = next((dict(fields)["FVPA"] for _, _, fields in esp.records(str(GAME), {"COBJ"})
                 if esp.edid(fields) == weld_recipe), None)
    if weld is None:
        raise SystemExit("FAIL: the vanilla welding recipe was not found")
    # The matching Raider piece is used up too: the recipe is an upgrade, not armor from nothing.
    from cherrybomb import mod_costs               # the locked mods cost what they do at the vanilla bench
    cost = dict(struct.iter_unpack("<2I", weld))
    for item, n in [(STEEL, steel), *junk, (piece, 1), *mod_costs({SLOT.get(name)} | set(HIDDEN.get(name, ())))[0].items()]:
        cost[item] = cost.get(item, 0) + n
    recipe = record("COBJ", own_recipe, b"".join([
        text("EDID", edids[2]), sub("FVPA", b"".join(struct.pack("<2I", *c) for c in cost.items())),
        text("DESC", warning or RECIPE_WARNING), u32("CNAM", own),
        u32("BNAM", CHEMLAB), u32("FNAM", category), u32("INTV", 1)]
        + [sub("CTDA", struct.pack("<B3xfHH4Ii", 0, 1.0, 448, 0, perk, 0, 2, 0x14, -1)) for perk in PERKS.get(name, ())]))      # HasPerk, asked of the player, as the vanilla recipes do
    return omod, armo, recipe
# A special ingredient is something you would go out and get on purpose (owner, 2026-12-27). Any other junk a piece wears is paid for in what it breaks
# down into, so no junk needs a recipe of its own. Scrappy's three (0x04000870 to 0x04000872) are gone; those ids are retired.
WORTH_FINDING = {TEDDY_BEAR, 0x0022B62A}                 # the teddy bear, Scrappy's one joke, and Big Brother's Yao Guai hide


def plain_materials(recipes):
    """Every recipe with its named junk (MISC items) turned into components, except WORTH_FINDING."""
    junk = {f: dict(r) for _, f, r in esp.records(str(GAME), {"MISC"})}
    for at, rec in enumerate(recipes):
        out, cost = [], {}
        for tag, data in fields_of(rec):
            if tag == "FVPA":
                for item, n in struct.iter_unpack("<2I", data):
                    parts = ((item, 1),)
                    if item in junk and item not in WORTH_FINDING:
                        parts = tuple(struct.iter_unpack("<2I", junk[item].get("CVPA", b"")))
                        if not parts:
                            raise SystemExit("FAIL: %06X breaks down into nothing: name materials for it instead" % item)
                    for part, each in parts:
                        cost[part] = cost.get(part, 0) + n * each
                data = b"".join(struct.pack("<2I", *c) for c in cost.items())
            out.append(sub(tag, data))
        if cost:
            recipes[at] = record("COBJ", struct.unpack_from("<I", rec, 12)[0], b"".join(out), struct.unpack_from("<I", rec, 8)[0])


# The torso's blast: our own copy of the double barrel, one weak pellet a shot.
VOLLEY_GUN, VOLLEY_AIM = 0x040008B2, 0x040008B1    # 8B0 was a short-lived sound record
DOUBLE_BARREL_AIM = 0x0001F63E              # AMDL DoubleBarrelShotgun_AM, cone 12 degrees
DAMAGE_AT, VANILLA_DAMAGE, VOLLEY_DAMAGE = 67, 45, 5       # offset of the damage in a weapon's DNAM
# A script's shot does not spread, so the script fires one pellet from each of several points.
PELLETS_AT, VANILLA_PELLETS, VOLLEY_PELLETS = 28, 8, 1     # offset of the projectile count in FNAM
VANILLA_CONE, VOLLEY_CONE = 12.0, 24.0      # the aim model's least and most cone of fire


def volley_gun():
    """A weapon only the volley script fires (fo4-pax PAX:VolleyProof). It has no object
    templates, mods or naming rules: nothing but the base shot."""
    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    aim = []
    for tag, data in vanilla("AMDL", DOUBLE_BARREL_AIM):
        if tag == "EDID":
            data = b"PAXVolleyAim\0"
        elif tag == "DNAM":
            if struct.unpack_from("<2f", data) != (VANILLA_CONE, VANILLA_CONE):
                raise SystemExit("FAIL: the shotgun's aim model is not as expected")
            data = struct.pack("<2f", VOLLEY_CONE, VOLLEY_CONE) + data[8:]
        aim.append(sub(tag, data))
    body = []
    for tag, data in vanilla("WEAP", DOUBLE_BARREL):
        if tag in ("APPR", "OBTE", "OBTF", "OBTS", "STOP", "INRD") or \
                (tag == "FULL" and any(b.startswith(b"FULL") for b in body)):
            continue
        if tag == "EDID":
            data = b"PAXVolleyGun\0"
        elif tag == "FULL":                 # the master's names are string table numbers
            data = b"PAX Torso Guns\0"
        elif tag == "DESC":
            data = b"\0"
        elif tag == "DNAM":
            if struct.unpack_from("<H", data, DAMAGE_AT)[0] != VANILLA_DAMAGE:
                raise SystemExit("FAIL: the double barrel's damage is not where expected")
            data = data[:DAMAGE_AT] + struct.pack("<H", VOLLEY_DAMAGE) + data[DAMAGE_AT + 2:]
        elif tag == "FNAM":
            if data[PELLETS_AT] != VANILLA_PELLETS:
                raise SystemExit("FAIL: the pellet count is not where expected")
            data = data[:PELLETS_AT] + bytes((VOLLEY_PELLETS,)) + data[PELLETS_AT + 1:]
        elif tag == "WAMD":
            if struct.unpack("<I", data)[0] != DOUBLE_BARREL_AIM:
                raise SystemExit("FAIL: the double barrel has another aim model")
            data = struct.pack("<I", VOLLEY_AIM)
        body.append(sub(tag, data))
    return record("AMDL", VOLLEY_AIM, b"".join(aim)), record("WEAP", VOLLEY_GUN, b"".join(body))
# The torso guns as a worn effect: a constant enchantment on the Scrappy torso whose magic effect
# runs our script (fo4-pax PAX:TorsoVolley), the way the Medic Pump torso mod runs its own.
OWN_VOLLEY_EFFECT = 0x040008C0
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716   # PA_MedicPumpEffect, EnchPA_MedicPump
VOLLEY_SCRIPT = "PAX:TorsoVolley"


def attached_script(name):
    """A VMAD field attaching one script with no properties: version 6, object format 2, one
    script, its name, status 0, no properties."""
    return sub("VMAD", struct.pack("<hhHH", 6, 2, 1, len(name)) + name.encode() + struct.pack("<BH", 0, 0))


def torso_effects():
    """The guns' script effect, and its EFID/EFIT pair for the torso's worn enchantment (BUNDLE)."""
    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    if not medic["VMAD"].startswith(struct.pack("<hhH", 6, 2, 1)):
        raise SystemExit("FAIL: the Medic Pump's script attachment is not laid out as expected")
    effect = record("MGEF", OWN_VOLLEY_EFFECT, b"".join([
        text("EDID", "PAXTorsoVolleyEffect"), attached_script(VOLLEY_SCRIPT), text("FULL", "Torso Guns"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = dict(vanilla("ENCH", MEDIC_ENCH))
    if struct.unpack("<I", ench["EFID"])[0] != MEDIC_EFFECT:
        raise SystemExit("FAIL: the Medic Pump's enchantment is not as expected")
    return effect, u32("EFID", OWN_VOLLEY_EFFECT) + sub("EFIT", ench["EFIT"])


def gun_arms():
    """The arms' two effects, the hip-fire perk, and a worn enchantment for each arm."""
    import berserker
    def vanilla(kind, wanted):
        return dict(next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted))
    data = bytearray(vanilla("MGEF", QUICK_HANDS_EFFECT)["DATA"])
    flags, actor_value = struct.unpack_from("<I", data)[0], struct.unpack_from("<I", data, 68)[0]
    if (flags, actor_value) != (0xA02, 0x2D3):
        raise SystemExit("FAIL: Quick Hands' reload effect is not as expected")
    struct.pack_into("<I", data, 0, flags | 0x8000)         # hidden in the Pip-Boy
    reload_effect = record("MGEF", RELOAD_EFFECT, b"".join([
        text("EDID", "PAXScrapReloadEffect"), text("FULL", "Shell Belts"), sub("DATA", bytes(data)), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    data, old = vanilla("MGEF", berserker.PNEUMATIC_EFFECT)["DATA"], struct.pack("<I", berserker.PNEUMATIC_PERK)
    if data.count(old) != 1:
        raise SystemExit("FAIL: the Pneumatic effect is not as expected")
    hip_effect = record("MGEF", HIP_EFFECT, b"".join([
        text("EDID", "PAXScrapHipFireEffect"), text("FULL", "Steering Wheel"), sub("DATA", data.replace(old, struct.pack("<I", HIP_PERK))), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    perk = record("PERK", HIP_PERK, b"".join([
        text("EDID", "PAXScrapHipFirePerk"), text("FULL", "Steering Wheel"), text("DESC", "Tighter hip fire."), sub("DATA", bytes((0, 0, 1, 0, 1))),
        sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((CONE_OF_FIRE, 3, 2))), sub("PRKC", b"\0"),      # 3: multiply; only while not aiming
        sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0, 0.0, IN_IRON_SIGHTS, 0, 0, 0, 0, -1)),
        sub("EPFT", b"\x01"), sub("EPFB", bytes(2)), sub("EPFD", struct.pack("<f", HIP_SPREAD)), sub("PRKF", b"")]))
    enit = vanilla("ENCH", 0x125C84)["ENIT"]                # a plain worn enchantment, as in bearowl.locked_enchantment
    worn = [record("ENCH", BUNDLE[name], b"".join([text("EDID", edid), sub("OBND", bytes(12)), text("FULL", full), sub("ENIT", enit),
                                                   u32("EFID", effect), sub("EFIT", struct.pack("<fII", size, 0, 0))]))
            for name, edid, full, effect, size in (("Scrappy Raider Brick Left Arm", "PAXScrapReloadEnch", "Shell Belts", RELOAD_EFFECT, RELOAD),
                                                   ("Scrappy Raider Bladed Right Arm", "PAXScrapHipFireEnch", "Steering Wheel", HIP_EFFECT, 1.0))]
    return [reload_effect, hip_effect], perk, worn


MEDIC_ABILITY = 0x0004C93A                          # SPEL AbPerkNightPerson, whose settings an ability copies


def script_effect(effect_id, edid, script, name):
    """A script effect that runs while worn: the Medic Pump's effect data with our script attached."""
    medic = next(dict(f) for _, i, f in esp.records(str(GAME), {"MGEF"}) if i == MEDIC_EFFECT)
    if not medic["VMAD"].startswith(struct.pack("<hhH", 6, 2, 1)):
        raise SystemExit("FAIL: the Medic Pump's script attachment is not laid out as expected")
    return record("MGEF", effect_id, b"".join([
        text("EDID", edid), attached_script(script), text("FULL", name),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))


# Repairs (owner, 2026-12-25: crafting may ask for rare parts, repairs may not). The game takes a repair's cost from a recipe that makes the piece; vanilla
# pieces have one with no workbench and little but steel. Each of ours gets a copy of its base piece's. The id is the place in this list: only ever add
# at the end. Reserved: 0x04000AC0 to 0x04000AFF.
FIRST_REPAIR = 0x04000AC0
REPAIRED = (
    "PAXScrapLegLeft", "PAXScrapLegRight", "PAXScrapTorso", "PAXScrapBladedArm", "PAXScrapBrickArm", "PAXScrapHelmet", "PAXSuperArmLeft",
    "PAXSuperArmRight", "PAXSuperLegLeft", "PAXSuperLegRight", "PAXSuperTorso", "PAXSuperHelmet", "PAXCherryBombTorso", "PAXCherryBombArmLeft",
    "PAXCherryBombArmRight", "PAXCherryBombLegLeft", "PAXCherryBombLegRight", "PAXCherryBombHelmet", "PAXBearOwlArm", "PAXBearOwlTorso",
    "PAXBearOwlArmLeft", "PAXBearOwlLegLeft", "PAXBearOwlLegRight", "PAXBearOwlHelmet", "PAXSapperTorso", "PAXSentryTorso", "PAXSentryArmLeft",
    "PAXSentryArmRight", "PAXSentryLegLeft", "PAXSentryLegRight", "PAXSentryHelm", "PAXBerserkerTorso", "PAXBerserkerArmLeft",
    "PAXBerserkerArmRight", "PAXBerserkerLegLeft", "PAXBerserkerLegRight", "PAXBerserkerHelm", "PAXWhispTorso", "PAXWhispLArm", "PAXWhispRArm",
    "PAXWhispHelmet", "PAXWhispLLeg", "PAXWhispRLeg", "PAXPharosTorso", "PAXPharosArmLeft", "PAXPharosArmRight", "PAXPharosLegLeft", "PAXPharosLegRight",
    "PAXPharosHelmet", "PAXJuggernautTorso", "PAXJuggernautArmLeft", "PAXJuggernautArmRight", "PAXJuggernautLegLeft", "PAXJuggernautLegRight",
    "PAXJuggernautHelmet", "PAXSapperArmLeft", "PAXSapperArmRight", "PAXSapperLegLeft", "PAXSapperLegRight", "PAXSapperHelmet",
)
REPAIR_IDS = {name: FIRST_REPAIR + n for n, name in enumerate(REPAIRED)}
REPAIR_IDS.update({"PAXKaiju" + part: 0x04000BC0 + n for n, part in enumerate(("Torso", "ArmLeft", "ArmRight", "LegLeft", "LegRight", "Helmet"))})      # the last four ids above are too few: his own block


def fields_of(rec):
    """The (tag, data) fields of one of our own records (none is compressed or over 64 KB a field)."""
    at, out = 24, []
    while at < len(rec):
        size = struct.unpack_from("<H", rec, at + 4)[0]
        out.append((rec[at:at + 4].decode(), rec[at + 6:at + 6 + size]))
        at += 6 + size
    return out


def repairs(armors, recipes, ids=None):
    """A repair recipe for every piece that has a crafting recipe, copied from the vanilla piece it is made from."""
    ids = ids or REPAIR_IDS                                     # another plugin brings its own (build/pal.py)
    names = {struct.unpack_from("<I", r, 12)[0]: dict(fields_of(r))["EDID"].rstrip(b"\0").decode() for r in armors}
    vanilla = {}
    for _, i, f in esp.records(str(GAME), {"COBJ"}):
        d = dict(f)
        if d.get("EDID", b"").startswith(b"co_Armor_Power_") and "BNAM" not in d:
            vanilla[struct.unpack("<I", d["CNAM"])[0]] = d["FVPA"]
    made = {}
    for recipe in recipes:
        d = dict(fields_of(recipe))
        piece = struct.unpack("<I", d["CNAM"])[0]
        if piece not in names:
            continue
        base = [item for item, _ in struct.iter_unpack("<2I", d["FVPA"]) if item in vanilla]
        if len(base) != 1 or names[piece] not in ids:
            raise SystemExit("FAIL: no repair recipe for %s: add it to REPAIR_IDS, or its recipe has no one vanilla piece" % names[piece])
        made[names[piece]] = record("COBJ", ids[names[piece]], b"".join([
            text("EDID", names[piece] + "Repair"), sub("FVPA", vanilla[base[0]]), text("DESC", ""), u32("CNAM", piece), u32("INTV", 1)]))
    return [made[name] for name in ids if name in made]


def build(extra=()):
    """The whole plugin. extra: more (tag, [records]) groups, for a test build (build/test/build_bash.py)."""
    leg_mods, legs, leg_recipes = map(list, zip(*(crafted_leg(*spec) for spec in LEGS)))
    volley_aim, volley_weapon = volley_gun()
    torso_effect, guns = torso_effects()
    names = [naming(mod_words=False), naming(BLADED_NAMING, "PAXBladedNaming", BLADED_SWAPS, mod_words=False),
             naming(BRICK_NAMING, "PAXBrickNaming", BRICK_SWAPS, mod_words=False)]
    import bearowl                                              # Pack Pouncer, X-01 (build/bearowl.py); its locked_enchantment is ours too
    bundles = []
    for name, mods in HIDDEN.items():
        bundles += bearowl.locked_enchantment(BUNDLE[name], "PAXScrap" + name.split()[-1], mods, BUNDLE_EFFECT.get(name), guns if name.endswith("Torso") else b"")[0]
    arm_effects, arm_perk, arm_enchants = gun_arms()
    bundles += arm_enchants
    groups = [("KYWD", [category_keyword()]), ("MGEF", [torso_effect, *arm_effects]), ("PERK", [arm_perk]),
              ("AMDL", [volley_aim]), ("WEAP", [volley_weapon]), ("ARMO", legs),
              ("COBJ", leg_recipes),
              ("OMOD", leg_mods), ("INNR", names)]
    import berserker, cherrybomb, hunt, juggernaut, kaiju, paxsplace, pharos, sapper, sentry, supert45, tapes, training, whisperer                                 # the Cherry Bomb T-51 set (build/cherrybomb.py), the Sapper (build/sapper.py)
    for tag, records in supert45.groups() + cherrybomb.groups() + bearowl.groups() + sapper.groups() + sentry.groups() + berserker.groups() + whisperer.groups() + pharos.groups() + juggernaut.groups() + kaiju.groups() + training.groups() + tapes.groups() + paxsplace.groups() + hunt.groups() + [("GLOB", [single_sets_global()]), ("ENCH", [r for r in bundles if r[:4] == b"ENCH"]),
                                                                  ("MGEF", [r for r in bundles if r[:4] == b"MGEF"]), *extra]:
        found = next((g for g in groups if g[0] == tag), None)
        if found:
            found[1].extend(records)
        else:
            groups.append((tag, records))
    parts = dict(groups)
    import materials
    materials.lock(parts)                                       # every suit's fixed material, and no paint slot (build/materials.py)
    plain_materials(parts["COBJ"])                              # junk is paid in what it breaks down into
    tapes.gate(parts)                                           # a suit's recipes show once its tape is found (build/tapes.py)
    parts["COBJ"][:0] = repairs(parts["ARMO"], parts["COBJ"])     # before the crafting recipes, so that a search finds them first
    count = sum(len(r) for _, r in groups) + len(groups)        # records and groups
    import places
    outdoors = paxsplace.outdoors()
    for cell, refs in hunt.markers().items():
        outdoors[cell] = outdoors.get(cell, []) + refs
    placed, more = places.groups(outdoors)                              # what lies in the world, under copies of its cells
    count += more
    room, more = paxsplace.interior()                           # Pax's Place itself
    count += more
    # The next free ID is above every record here. IDs are never reused: saves hold them.
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x990)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8)),
        text("MAST", "DLCNukaWorld.esm"), sub("DATA", bytes(8)),
        text("MAST", "DLCCoast.esm"), sub("DATA", bytes(8)),
        text("MAST", "DLCRobot.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups) + room + placed


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    import ids
    made = build()
    ids.check(made)                                     # a repeated id, or one outside its set's block, stops here and writes nothing
    with open(sys.argv[1], "xb") as f:
        f.write(made)
    import suits
    suits.write()                                       # docs/suits.md, every suit side by side
    print(sys.argv[1])
