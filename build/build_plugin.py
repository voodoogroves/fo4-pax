#!/usr/bin/env python3
"""Build PAX.esp, the plugin: the six Scrappy Raider pieces, the Super T45, the Cherry Bomb T-51 (build/cherrybomb.py) and
Pack Bear-Boar-Bird (build/bearowl.py). Standard library.

  python3 -I build/build_plugin.py OUT.esp

A light plugin with two masters, Fallout4.esm and DLCNukaWorld.esm (so its own ids read 02xxxxxx and Nuka-World's 01xxxxxx). It copies the vanilla records it changes from
the game at build time, so the output is game-derived: keep it out of git.

Pieces (health / armor / energy, with the Welded Plate they are crafted with): torso 500/220/100,
helmet 250/120/50, each arm and leg 250/70/25. Every recipe uses up the matching Raider piece, from
the inventory or the workshop. Each arm adds 10% to unarmed damage; with the bladed arm punches
also poison, with the brick arm they ignore 10% of armor; the torso runs the script PAX:TorsoVolley, which fires a weak
one-pellet weapon from several points. Backup recipes make a lost teddy bear, cooking pot or hubcap. All recipes sit at the Chemistry Station
in their own "PAX" tab (a new category keyword), not under Utility.

Record IDs are fixed and never reused, because saved games hold them.
"""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp  # noqa: E402

GAME = Path.home() / ".local/share/Steam/steamapps/common/Fallout 4/Data/Fallout4.esm"
FORM_VERSION = 131
GAUNTLET, STEEL = 0x00248FD3, 0x0001FABD            # SupermutantArmor0_Arms_Playable, c_Steel
CHEMLAB, RECIPE_UTILITY = 0x00102158, 0x0006980C    # workbench keyword, and the vanilla Utility tab (the test plugins use it)
PAX_CATEGORY = 0x020008EF                           # our recipe category keyword: the "PAX" tab (never reuse the ID)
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
UNARMED, MACHETE = 0x0005240E, 0x00033FE0           # WeaponTypeUnarmed, Machete
ATTACK_DAMAGE, BASH_DAMAGE = 35, 26                 # perk entry points, as Iron Fist and Basher
HAS_PERK, HAS_KEYWORD = 448, 560                    # condition functions
ADD_PERK_EFFECT, ADD_PERK_ENCH = 0x001F4423, 0x001F4425   # vanilla chain to copy
VANILLA_PERK = struct.pack("<I", 0x001F4166)
RAIDER_LEFT_LEG, RAIDER_LEG_MOD = 0x00140C55, 0x00137B7E   # ARMO, OMOD PA_Raider_LLeg
LEG_LINING, LEG_PAINT = 0x0018418B, 0x00077D3A      # Welded Plate, and the vanilla leg's null mod
LEG_STEEL = 3                                       # test amount, beside the welding aluminum
TEDDY_BEAR = 0x00059B14                             # MISC TeddyBear, the junk this leg wears
# Our model: build it with scripts/nif/writeleg.py and put it at this path under Meshes in the mod.
SPIKE_LEG_MODEL = r"PAX\Armor\ScrappyLeftLeg.nif"
OWN_LEG_MOD, OWN_LEG, OWN_LEG_RECIPE = 0x02000860, 0x02000861, 0x02000862
LEG_HEALTH, LEG_ARMOR, LEG_ENERGY = 200, 50, 25    # as crafted, before the lining
LEG_NAME = "Scrappy Raider Left Leg"
PA_NAMING, OWN_NAMING = 0x00188160, 0x02000863     # INNR dn_PowerArmor and our copy of it
NAME_SWAPS = {"Raider Power": "Scrappy Raider", "Raider Power II": "Scrappy Raider"}
INTERFACE = GAME.with_name("Fallout4 - Interface.ba2")


def english_strings():
    """The base game's English string table, {id: text}, read from the interface archive."""
    with open(INTERFACE, "rb") as f:
        magic, _, kind, count, names_at = struct.unpack("<4sI4sIQ", f.read(24))
        if magic != b"BTDX" or kind != b"GNRL":
            raise SystemExit("FAIL: unexpected interface archive")
        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(count)]
        f.seek(names_at)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("latin1").lower() for _ in range(count)]
        entry = entries[names.index("strings\\fallout4_en.strings")]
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


def naming(formid=OWN_NAMING, edid="PAXScrapNaming", swaps=NAME_SWAPS):
    """Our copy of the power armor naming rules, with the Raider words changed."""
    words = english_strings()
    fields = next(fields for _, formid, fields in esp.records(str(GAME), {"INNR"}) if formid == PA_NAMING)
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
BLADED_NAMING = 0x0200086D                  # its names read "Scrappy Raider Bladed"
BLADED_SWAPS = {"Raider Power": "Scrappy Raider Bladed", "Raider Power II": "Scrappy Raider Bladed"}
SLEDGEHAMMER = 0x000E7AB9                   # WEAP Sledgehammer
ALARM_CLOCK, BASEBALL_GLOVE = 0x00059B27, 0x00059A77   # MISC, worn behind the bladed arm's shoulder
DOG_BOWL, LUNCHBOX = 0x00059A7E, 0x001E55E5            # MISC, behind the brick arm's shoulder
DOUBLE_BARREL = 0x00092217                  # WEAP DoubleBarrelShotgun, for the torso's guns
BRICK_NAMING = 0x02000893
BRICK_SWAPS = {"Raider Power": "Scrappy Raider Brick", "Raider Power II": "Scrappy Raider Brick"}
LEGS = [  # records (model mod, piece, recipe), vanilla piece and its mod, our model, editor ids, name, junk
    ((OWN_LEG_MOD, OWN_LEG, OWN_LEG_RECIPE), RAIDER_LEFT_LEG, RAIDER_LEG_MOD, SPIKE_LEG_MODEL,
     ("PAXScrapLegModel", "PAXScrapLegLeft", "PAXScrapLegRecipe"), LEG_NAME,
     ((TEDDY_BEAR, 1),), LIMB),
    ((0x02000864, 0x02000865, 0x02000866), 0x00140C56, 0x00137B80, RIGHT_LEG_MODEL,
     ("PAXScrapLegModelRight", "PAXScrapLegRight", "PAXScrapLegRecipeRight"),
     "Scrappy Raider Right Leg", ((COOKING_POT, 1), (HUBCAP, 1)), LIMB),
    # The torso wears a road sign and a lawn flamingo, which are no inventory items: metal for the
    # sign and plastic for the bird. One shotgun stands for the guns built into it.
    ((0x02000867, 0x02000868, 0x02000869), 0x00140C57, 0x00137B7C, r"PAX\Armor\ScrappyTorso.nif",
     ("PAXScrapTorsoModel", "PAXScrapTorso", "PAXScrapTorsoRecipe"),
     "Scrappy Raider Torso", ((PLASTIC, 6), (DOUBLE_BARREL, 1)), TORSO),
    ((0x0200086A, 0x0200086B, 0x0200086C), 0x00140C53, 0x00137B7F, r"PAX\Armor\ScrappyBladedArm.nif",
     ("PAXScrapBladedModel", "PAXScrapBladedArm", "PAXScrapBladedRecipe"),
     "Scrappy Raider Bladed Right Arm", ((MACHETE, 1), (ALARM_CLOCK, 1), (BASEBALL_GLOVE, 1)), ARM),
    ((0x02000890, 0x02000891, 0x02000892), 0x00140C52, 0x00137B7D, r"PAX\Armor\ScrappyBrickArm.nif",
     ("PAXScrapBrickModel", "PAXScrapBrickArm", "PAXScrapBrickRecipe"),
     "Scrappy Raider Brick Left Arm", ((SLEDGEHAMMER, 1), (DOG_BOWL, 1), (LUNCHBOX, 1)), ARM),
    # The helmet wears a road sign, no inventory item: the extra steel in HELM pays for it.
    ((0x020008A0, 0x020008A1, 0x020008A2), 0x00140C54, 0x00137B7B, r"PAX\Armor\ScrappyHelmet.nif",
     ("PAXScrapHelmetModel", "PAXScrapHelmet", "PAXScrapHelmetRecipe"),
     "Scrappy Raider Helmet", (), HELM, (HEADLAMP,)),
]
# The station draws from the workshop too, and takes whichever matching piece it likes.
RECIPE_WARNING = ("Uses up a Raider piece, yours or one in the workshop. Nothing from it carries "
                  "over. Keep any you value out of both.")


def crafted_leg(ids, piece, vanilla_mod, model, edids, name, junk, stats, kept_mods=()):
    """A new leg, torso, arm or helmet, its model mod and its recipe."""
    own_mod, own, own_recipe = ids
    health_, armor_, energy_, lining, weld_recipe, steel = stats
    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    mod = dict(vanilla("OMOD", vanilla_mod))
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", edids[0]), text("FULL", "Scrap Leg Frame"), text("DESC", ""),
        text("MODL", model), sub("DATA", mod["DATA"])]))
    # One default combination: no keywords, the included mods (7 bytes each).
    included = (own_mod, lining, LEG_PAINT) + kept_mods
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, seen = [], set()
    for tag, data in vanilla("ARMO", piece):
        seen.add(tag)
        if tag == "EDID":
            body.append(text("EDID", edids[1]))
        elif tag == "FULL":
            body.append(text("FULL", name))
            if "Bladed" in name:                    # worn effect: poisoned punches
                body.append(u32("EITM", OWN_TOOTH_ENCH))
            if "Brick" in name:                     # harder punches that ignore some armor
                body.append(u32("EITM", OWN_BRICK_ENCH))
            if name.endswith("Torso"):              # the guns' script
                body.append(u32("EITM", OWN_VOLLEY_ENCH))
        elif tag == "DESC":
            body.append(text("DESC", ""))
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
            body.append(u32("INRD", BLADED_NAMING if "Bladed" in name else
                            BRICK_NAMING if "Brick" in name else OWN_NAMING))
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
    parts = struct.pack("<2I", STEEL, steel) + b"".join(struct.pack("<2I", *item) for item in junk + ((piece, 1),))
    recipe = record("COBJ", own_recipe, b"".join([
        text("EDID", edids[2]), sub("FVPA", weld + parts),
        text("DESC", RECIPE_WARNING), u32("CNAM", own),
        u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]))
    return omod, armo, recipe
COPPER, LEATHER, CLOTH = 0x0001FA9C, 0x0001FAAE, 0x001223C7        # components
ADHESIVE, ALUMINUM, SCREWS = 0x0001FAA5, 0x0001FA91, 0x0003D294
# Backup recipes for the junk the scrappy pieces ask for, in case it gets scrapped. Each costs
# several times what the item scraps into, so finding one stays the better deal.
BACKUPS = [  # editor id, vanilla item made, cost; append only (form IDs from 0x870)
    ("PAXStitchTeddy", TEDDY_BEAR, ((CLOTH, 10), (LEATHER, 3), (ADHESIVE, 3))),   # scraps: cloth 3, leather 1
    ("PAXHammerPot", 0x00059ABA, ((STEEL, 10), (COPPER, 3))),                     # scraps: steel 2, copper 1
    ("PAXHammerHubcap", 0x0007E941, ((ALUMINUM, 8), (STEEL, 4), (SCREWS, 4))),    # scraps: aluminum 2, screws 2
]


def backups():
    return [record("COBJ", 0x02000870 + n, b"".join([
        text("EDID", edid), sub("FVPA", b"".join(struct.pack("<2I", *part) for part in cost)),
        text("DESC", "A stand-in for one lost to the scrap pile."), u32("CNAM", item),
        u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]))
        for n, (edid, item, cost) in enumerate(BACKUPS)]
OWN_TOOTH_SPELL, OWN_TOOTH_PERK, OWN_TOOTH_EFFECT, OWN_TOOTH_ENCH = 0x02000880, 0x02000881, 0x02000882, 0x02000883
TOOTH_ENCHANTS = (0x00085700,)     # Kremvh's Tooth's legendary poison; its bleed was dropped as too strong
KNUCKLE_SPELL = 0x0014615A                    # SpellPA_RustyKnuckles, a spell delivered by a hit
APPLY_ON_HIT = (51, 10)                       # perk entry point and function, as Rusty Knuckles' perk


def tooth_effects():
    """What wearing the bladed arm does: a hidden perk whose punches carry the Tooth's poison,
    granted by a constant enchantment on the piece. No script."""
    wanted = {KNUCKLE_SPELL, ADD_PERK_EFFECT, ADD_PERK_ENCH, *TOOTH_ENCHANTS}
    vanilla = {formid: fields for _, formid, fields in esp.records(str(GAME), {"MGEF", "ENCH", "SPEL"})
               if formid in wanted}
    if set(vanilla) != wanted:
        raise SystemExit("FAIL: a vanilla record for the Tooth's effects was not found")
    hit = dict(vanilla[KNUCKLE_SPELL])
    # The weapon enchantments' own effect entries, unchanged: same effects, strength and duration.
    effects = []
    for ench in TOOTH_ENCHANTS:
        copied = [sub(tag, data) for tag, data in vanilla[ench] if tag in ("EFID", "EFIT", "CTDA")]
        if not copied:
            raise SystemExit("FAIL: a Tooth enchantment holds no effect")
        effects += copied
    spell = record("SPEL", OWN_TOOTH_SPELL, b"".join([
        text("EDID", "PAXToothHit"), sub("OBND", bytes(12)), text("FULL", "Tooth Blade"),
        sub("ETYP", hit["ETYP"]), text("DESC", ""), sub("SPIT", hit["SPIT"])] + effects))
    # Weapon tab (1 of 3): unarmed attacks only.
    perk_ = record("PERK", OWN_TOOTH_PERK, b"".join([
        text("EDID", "PAXToothPerk"), text("FULL", "Tooth Blade"),
        text("DESC", "Punches hit a little harder and poison."), sub("DATA", bytes((0, 0, 1, 0, 1))),
        sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((*APPLY_ON_HIT, 3))),
        sub("PRKC", bytes((1,))), condition(HAS_KEYWORD, UNARMED),
        sub("EPFT", b"\x05"), sub("EPFB", bytes(2)), u32("EPFD", OWN_TOOTH_SPELL), sub("PRKF", b""),
        # and the same attack damage entry as the brick arm's.
        sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((ATTACK_DAMAGE, 3, 3))),
        sub("PRKC", bytes((1,))), condition(HAS_KEYWORD, UNARMED),
        sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", 1)),
        sub("EPFD", struct.pack("<f", ARM_DAMAGE)), sub("PRKF", b"")]))
    data = dict(vanilla[ADD_PERK_EFFECT])["DATA"]
    if data.count(VANILLA_PERK) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    effect = record("MGEF", OWN_TOOTH_EFFECT, b"".join([
        text("EDID", "PAXToothAddPerk"), text("FULL", "Tooth Blade"),
        sub("DATA", data.replace(VANILLA_PERK, struct.pack("<I", OWN_TOOTH_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = record("ENCH", OWN_TOOTH_ENCH, b"".join([
        text("EDID", "PAXToothEnch"), sub("OBND", bytes(12)), text("FULL", "Tooth Blade"),
        sub("ENIT", dict(vanilla[ADD_PERK_ENCH])["ENIT"]),
        u32("EFID", OWN_TOOTH_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return spell, perk_, effect, ench
OWN_BRICK_PERK, OWN_BRICK_EFFECT, OWN_BRICK_ENCH = 0x02000894, 0x02000895, 0x02000896
# Perk entries, both "multiply value" on unarmed attacks: attack damage up, and the target's damage
# resistance down (entry 37, as the vanilla PlayerPerk's melee armor penetration).
ARM_DAMAGE = 1.10                       # each arm, as a vanilla Brawling arm lining
BRICK_ENTRIES = ((ATTACK_DAMAGE, ARM_DAMAGE), (37, 0.90))      # 10% of armor, as a Weighted lining


def brick_effects():
    """What wearing the brick arm does: a hidden perk (harder punches that ignore some armor),
    granted by a constant enchantment on the piece. No script."""
    vanilla = {formid: dict(fields) for _, formid, fields in esp.records(str(GAME), {"MGEF", "ENCH"})
               if formid in (ADD_PERK_EFFECT, ADD_PERK_ENCH)}
    body = [text("EDID", "PAXBrickPerk"), text("FULL", "Brick Ram"),
            text("DESC", "Punches hit harder and ignore some armor."), sub("DATA", bytes((0, 0, 1, 0, 1)))]
    for number, (entry, value) in enumerate(BRICK_ENTRIES):
        body += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((entry, 3, 3))),
                 sub("PRKC", bytes((1,))), condition(HAS_KEYWORD, UNARMED),
                 sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", number)),
                 sub("EPFD", struct.pack("<f", value)), sub("PRKF", b"")]
    perk_ = record("PERK", OWN_BRICK_PERK, b"".join(body))
    data = vanilla[ADD_PERK_EFFECT]["DATA"]
    if data.count(VANILLA_PERK) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    effect = record("MGEF", OWN_BRICK_EFFECT, b"".join([
        text("EDID", "PAXBrickAddPerk"), text("FULL", "Brick Ram"),
        sub("DATA", data.replace(VANILLA_PERK, struct.pack("<I", OWN_BRICK_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = record("ENCH", OWN_BRICK_ENCH, b"".join([
        text("EDID", "PAXBrickEnch"), sub("OBND", bytes(12)), text("FULL", "Brick Ram"),
        sub("ENIT", vanilla[ADD_PERK_ENCH]["ENIT"]),
        u32("EFID", OWN_BRICK_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return perk_, effect, ench
# The torso's blast: our own copy of the double barrel, one weak pellet a shot.
VOLLEY_GUN, VOLLEY_AIM = 0x020008B2, 0x020008B1    # 8B0 was a short-lived sound record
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
OWN_VOLLEY_EFFECT, OWN_VOLLEY_ENCH = 0x020008C0, 0x020008C1
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716   # PA_MedicPumpEffect, EnchPA_MedicPump
VOLLEY_SCRIPT = "PAX:TorsoVolley"


def attached_script(name):
    """A VMAD field attaching one script with no properties: version 6, object format 2, one
    script, its name, status 0, no properties."""
    return sub("VMAD", struct.pack("<hhHH", 6, 2, 1, len(name)) + name.encode() + struct.pack("<BH", 0, 0))


def torso_effects():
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
    worn = record("ENCH", OWN_VOLLEY_ENCH, b"".join([
        text("EDID", "PAXTorsoVolleyEnch"), sub("OBND", bytes(12)), text("FULL", "Torso Guns"),
        sub("ENIT", ench["ENIT"]), u32("EFID", OWN_VOLLEY_EFFECT), sub("EFIT", ench["EFIT"])]))
    return effect, worn


# The Super T45 left arm: a T-45 arm with the super mutant gauntlet shield. The same stats as the
# T-45 arm, +1 Strength, and while blocking the shield cuts damage (the values the test mod proved).
(SUPER_ARM_MOD, SUPER_ARM, SUPER_ARM_RECIPE, SUPER_SHIELD_PERK, SUPER_SHIELD_EFFECT, SUPER_ARM_ENCH,
 SUPER_NAMING) = range(0x020008D0, 0x020008D7)
BLADED_HELMET = 0x00248FDD                          # ARMO SupermutantHat2_Playable, Super Mutant Bladed Helmet
CAGE_HELMET, CHAINS = 0x00248FDF, 0x00248FE4        # ARMO SupermutantHat4_Playable, SuperMutantSuicideChains_Playable
SM_HELMET, YAO_GUAI_HIDE = 0x00248FDC, 0x0022B62A     # ARMO SupermutantHat1_Playable, MISC YaoGuaiHide (base game)
HEAVY_ARMOR, WAISTCLOTH = 0x00248FDB, 0x00248FE0     # ARMO SupermutantArmor2_Torso_Playable, SupermutantRags1_Lower_Playable
# One entry per Super T45 piece: records (model mod, piece, recipe, enchantment), the T-45 piece and
# its model mod, our model, editor id stem, name, the super mutant item it also uses up, the description,
# what to call that item, and which T-45 part it is.
SUPER_PIECES = [
    ((SUPER_ARM_MOD, SUPER_ARM, SUPER_ARM_RECIPE, SUPER_ARM_ENCH), 0x00154ABD, 0x0018DFC3,
     r"PAX\Armor\SuperT45LeftArm.nif", "PAXSuperArmLeft", "Super T-45 Left Arm", GAUNTLET,
     "A T-45 left arm with a super mutant's Heavy Gauntlet as a shield. +1 Strength. While blocking, "
     "hits and explosions hurt less.", "a super mutant's Heavy Gauntlets", "left arm"),
    ((0x020008D7, 0x020008D8, 0x020008D9, 0x020008DA), 0x00154ABE, 0x00182D02,
     r"PAX\Armor\SuperT45RightArm.nif", "PAXSuperArmRight", "Super T-45 Right Arm", BLADED_HELMET,
     "A T-45 right arm with a super mutant's Bladed Helmet worn on the shoulder, and a cloth wrap. "
     "+1 Strength.", "a super mutant's Bladed Helmet", "right arm"),
    ((0x020008DB, 0x020008DC, 0x020008DD, 0x020008DE), 0x00154AC0, 0x00182D01,
     r"PAX\Armor\SuperT45LeftLeg.nif", "PAXSuperLegLeft", "Super T-45 Left Leg", CAGE_HELMET,
     "A T-45 left leg with a super mutant's Cage Helmet as a knee guard, and cloth wraps. +1 Strength.",
     "a super mutant's Cage Helmet", "left leg"),
    ((0x020008DF, 0x020008E0, 0x020008E1, 0x020008E2), 0x00154AC1, 0x00182D03,
     r"PAX\Armor\SuperT45RightLeg.nif", "PAXSuperLegRight", "Super T-45 Right Leg", CHAINS,
     "A T-45 right leg with super mutant chains round the shin, and a cloth wrap. +1 Strength.",
     "super mutant chains", "right leg"),
    ((0x020008E3, 0x020008E4, 0x020008E5, 0x020008E6), 0x00154AC2, 0x00182D04,
     r"PAX\Armor\SuperT45Torso.nif", "PAXSuperTorso", "Super T-45 Torso", HEAVY_ARMOR,
     "A T-45 torso with a super mutant's Heavy Armor plate on the chest and a waistcloth hanging from it. "
     "+1 Strength.", "a super mutant's Heavy Armor", "torso"),
    ((0x020008E7, 0x020008E8, 0x020008E9, 0x020008EA), 0x00154ABF, 0x00182CFF,
     r"PAX\Armor\SuperT45Helmet.nif", "PAXSuperHelmet", "Super T-45 Helmet", (SM_HELMET, YAO_GUAI_HIDE),
     "A T-45 helmet under a bearskin cowl, from a super mutant's helmet and a yao guai hide. +1 Strength.",
     "a super mutant's Helmet and a Yao Guai Hide", "helmet"),
]
# The full-set disguise: an ability (script PAX:SuperDisguise), the effect that counts worn pieces (PAX:SuperPiece) and
# the global it counts in. PAX:SuperPiece finds them by these numbers.
SUPER_DISGUISE_EFFECT, SUPER_DISGUISE, SUPER_PIECE_EFFECT, SUPER_COUNT = 0x020008EB, 0x020008EC, 0x020008ED, 0x020008EE
MEDIC_ABILITY = 0x0004C93A                          # SPEL AbPerkNightPerson, whose settings an ability copies
SUPER_SWAPS = {w: "Super " + w for w in ("T-45", "T-45b", "T-45c", "T-45d", "T-45e", "T-45f")}
FORTIFY_STRENGTH = 0x0004D885                       # MGEF AbFortifyStrength, as EnchPA_Strength uses
IS_BLOCKING = 569                                   # condition function, as the Cavalier's legendary effect
INCOMING, EXPLOSION = (36, 3), (124, 1)             # perk entry points and their number of condition tabs
SHIELD_ENTRIES = ((EXPLOSION, 0.50), (INCOMING, 0.80))      # only while blocking: explosions x0.5, all damage x0.8


def super_ench(formid, edid, name, shield):
    """One constant enchantment for a Super T45 piece: +1 Strength, a script that counts the piece for the disguise, and the
    shield perk where it has one."""
    strength = next(dict(f) for _, i, f in esp.records(str(GAME), {"ENCH"}) if i == 0x00238383)   # EnchPA_Strength
    add_perk = next(dict(f) for _, i, f in esp.records(str(GAME), {"ENCH"}) if i == ADD_PERK_ENCH)
    if strength["ENIT"] != add_perk["ENIT"] or struct.unpack("<I", strength["EFID"])[0] != FORTIFY_STRENGTH:
        raise SystemExit("FAIL: the vanilla Strength enchantment is not as expected")
    effects = [u32("EFID", FORTIFY_STRENGTH), sub("EFIT", struct.pack("<fII", 1.0, 0, 0)),       # +1 Strength
               u32("EFID", SUPER_PIECE_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]     # counts the piece, for the disguise
    if shield:
        effects += [u32("EFID", SUPER_SHIELD_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]
    return record("ENCH", formid, b"".join([text("EDID", edid), sub("OBND", bytes(12)), text("FULL", name),
                                            sub("ENIT", strength["ENIT"])] + effects))


def script_effect(effect_id, edid, script, name):
    """A script effect that runs while worn: the Medic Pump's effect data with our script attached."""
    medic = next(dict(f) for _, i, f in esp.records(str(GAME), {"MGEF"}) if i == MEDIC_EFFECT)
    if not medic["VMAD"].startswith(struct.pack("<hhH", 6, 2, 1)):
        raise SystemExit("FAIL: the Medic Pump's script attachment is not laid out as expected")
    return record("MGEF", effect_id, b"".join([
        text("EDID", edid), attached_script(script), text("FULL", name),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))


def disguise_records():
    """The disguise ability, the effect that counts the worn pieces and the global it counts in."""
    ability = next(dict(f) for _, i, f in esp.records(str(GAME), {"SPEL"}) if i == MEDIC_ABILITY)
    spell = record("SPEL", SUPER_DISGUISE, b"".join([
        text("EDID", "PAXSuperDisguise"), sub("OBND", bytes(12)), text("FULL", "Super Mutant Disguise"),
        text("DESC", ""), sub("SPIT", ability["SPIT"]), u32("EFID", SUPER_DISGUISE_EFFECT),
        sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    count = record("GLOB", SUPER_COUNT, b"".join([text("EDID", "PAXSuperCount"), sub("FNAM", b"f"),
                                                  sub("FLTV", struct.pack("<f", 0.0))]))
    return (script_effect(SUPER_DISGUISE_EFFECT, "PAXSuperDisguiseEffect", "PAX:SuperDisguise", "Super Mutant Disguise"),
            spell, script_effect(SUPER_PIECE_EFFECT, "PAXSuperPieceEffect", "PAX:SuperPiece", "Super T45 Piece"), count)


def super_arm_effects():
    """The shield perk, the effect that adds it and one constant enchantment: the perk and +1 Strength."""
    vanilla = {formid: dict(fields) for _, formid, fields in esp.records(str(GAME), {"MGEF", "ENCH"})
               if formid in (ADD_PERK_EFFECT, ADD_PERK_ENCH)}
    body = [text("EDID", "PAXSuperShieldPerk"), text("FULL", "Gauntlet Shield"),
            text("DESC", "While blocking, hits hurt less and explosions much less."),
            sub("DATA", bytes((0, 0, 1, 0, 1)))]
    for number, ((entry, tabs), factor) in enumerate(SHIELD_ENTRIES):
        body += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((entry, 3, tabs))),
                 sub("PRKC", bytes((0,))),          # the perk owner
                 sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0, 1.0, IS_BLOCKING, 0, 0, 0, 0, -1)),
                 sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", number)),
                 sub("EPFD", struct.pack("<f", factor)), sub("PRKF", b"")]
    perk_ = record("PERK", SUPER_SHIELD_PERK, b"".join(body))
    data = vanilla[ADD_PERK_EFFECT]["DATA"]
    if data.count(VANILLA_PERK) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    effect = record("MGEF", SUPER_SHIELD_EFFECT, b"".join([
        text("EDID", "PAXSuperShieldAddPerk"), text("FULL", "Gauntlet Shield"),
        sub("DATA", data.replace(VANILLA_PERK, struct.pack("<I", SUPER_SHIELD_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = super_ench(SUPER_ARM_ENCH, "PAXSuperArmEnch", "Super T-45 Arm", True)
    return perk_, effect, ench


def super_arm(spec):
    """A Super T45 arm: its model mod, the piece and the recipe that makes it from a T-45 arm."""
    (own_mod, own, own_recipe, ench), piece, vanilla_mod, model, edid, name, item, desc, item_name, part = spec

    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    mod = dict(vanilla("OMOD", vanilla_mod))
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", edid + "Model"), text("FULL", name), text("DESC", ""),
        text("MODL", model), sub("DATA", mod["DATA"])]))
    body, named, combos = [], False, []
    old = struct.pack("<I", vanilla_mod)
    for tag, data in vanilla("ARMO", piece):
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "FULL" and not named:
            named = True
            body.append(text("FULL", name))
            body.append(u32("EITM", ench))
        elif tag == "DESC":
            body.append(text("DESC", desc))
        elif tag == "INRD":
            body.append(u32("INRD", SUPER_NAMING))
        elif tag in ("OBTE", "OBTF", "FULL", "OBTS"):          # the default combination only
            if tag == "OBTS" and not combos:
                if data.count(old) != 1:
                    raise SystemExit("FAIL: the T-45 arm's default combination is not as expected")
                combos.append(data.replace(old, struct.pack("<I", own_mod)))
        else:
            body.append(sub(tag, data))
    if not combos:
        raise SystemExit("FAIL: the T-45 arm has no default combination")
    stop = body.index(sub("STOP", b""))                     # the combination goes before the end marker
    body[stop:stop] = [u32("OBTE", 1), sub("OBTS", combos[0])]
    armo = record("ARMO", own, b"".join(body))
    # The recipe uses up a T-45 arm and a super mutant item, and costs nothing else.
    recipe = record("COBJ", own_recipe, b"".join([
        text("EDID", edid + "Recipe"),
        sub("FVPA", struct.pack("<2I", piece, 1)
            + b"".join(struct.pack("<2I", i, 1) for i in (item if isinstance(item, tuple) else (item,)))),
        text("DESC", "Uses up a T-45 %s, yours or one in the workshop, and %s. Nothing from the %s "
                     "carries over. Keep any you value out of both." % (part, item_name, part.split()[-1])),
        u32("CNAM", own), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]))
    return omod, armo, recipe


def build():
    leg_mods, legs, leg_recipes = map(list, zip(*(crafted_leg(*spec) for spec in LEGS)))
    tooth_spell, tooth_perk, tooth_effect, tooth_ench = tooth_effects()
    brick_perk, brick_effect, brick_ench = brick_effects()
    volley_aim, volley_weapon = volley_gun()
    torso_effect, torso_ench = torso_effects()
    disguise_effect, disguise_spell, piece_effect, count = disguise_records()
    super_perk, super_effect, left_ench = super_arm_effects()
    super_mods, super_armors, super_recipes = (list(x) for x in zip(*(super_arm(spec) for spec in SUPER_PIECES)))
    plain_enchs = [super_ench(spec[0][3], spec[4] + "Ench", "Super T-45 " + spec[8].split()[-1].capitalize(), False)
                   for spec in SUPER_PIECES[1:]]
    names = [naming(), naming(BLADED_NAMING, "PAXBladedNaming", BLADED_SWAPS),
             naming(BRICK_NAMING, "PAXBrickNaming", BRICK_SWAPS),
             naming(SUPER_NAMING, "PAXSuperNaming", SUPER_SWAPS)]
    groups = [("KYWD", [category_keyword()]), ("MGEF", [tooth_effect, brick_effect, torso_effect, super_effect, disguise_effect, piece_effect]),
              ("GLOB", [count]),
              ("ENCH", [tooth_ench, brick_ench, torso_ench, left_ench] + plain_enchs), ("SPEL", [tooth_spell, disguise_spell]),
              ("AMDL", [volley_aim]), ("WEAP", [volley_weapon]), ("ARMO", legs + super_armors),
              ("COBJ", leg_recipes + backups() + super_recipes), ("PERK", [tooth_perk, brick_perk, super_perk]),
              ("OMOD", leg_mods + super_mods), ("INNR", names)]
    import bearowl                                              # Pack Bear-Boar-Bird, X-01 (build/bearowl.py)
    import cherrybomb                                           # the Cherry Bomb T-51 set (build/cherrybomb.py)
    for tag, records in cherrybomb.groups() + bearowl.groups():
        found = next((g for g in groups if g[0] == tag), None)
        if found:
            found[1].extend(records)
        else:
            groups.append((tag, records))
    count = sum(len(r) for _, r in groups) + len(groups)        # records and groups
    # The next free ID is above every record here. IDs are never reused: saves hold them.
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
