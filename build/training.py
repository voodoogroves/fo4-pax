"""The advanced training and the tape that sells it: nine perks that work only in power armor, a page for each, and the first plain master tape.

Imported by build_plugin.build(). Words: docs/training/text.md. Design: docs/lore/notes.md ("Master holotape and training menu") and docs/balance-pass.md.
No script runs while you play, but for At Ease and Fine Manipulation (build/furniture.py) and Force Entry (build/forceentry.py): every other effect is a perk entry or an ability with the condition "wears ArmorTypePower", which is true in a bare frame too
(played 2026-12-27). A page shows only one text, the first that fits, so each state has a full text of its own. Confirm runs PAX:Training.Learn through
the terminal's fragment script; check() stops the build if the numbers there are not the ones here.
Price (owner, 2026-12-28): one Peace Dividend each, but two for Looming Presence and Force Entry, because they grow (2026-12-31): PRICE. A dividend is bought with a point of any SPECIAL stat from 2 to 10 and refunded as a perk point; the count is
our own global, because no script can read the game's unspent perk points (docs/perks/points.md).
Ids: 0x04000C00 to 0x04000C0F, 0x04000C3F to 0x04000C41 and 0x04000C60 to 0x04000C6C (dividends), 0x04000C7E to 0x04000C87 (At Ease and Fine Manipulation, with furniture.py), 0x04000C88 and 0x04000C89 (Force Entry); never reused. Retired: 0x04000C02, 0x04000C05 and 0x04000C06, Guard Stance (played, then replaced by Blast Drill,
owner, 2026-12-27: the shields keep Braced and a suit should not repeat a training). No helmet is needed to train (owner, 2026-12-27).
"""
import re
import struct
from pathlib import Path

import forceentry
import furniture
import perkchart
import settext
from build_plugin import UNARMED, condition, record, sub, text, u32
from cherrybomb import vanilla

PAGES = (0x04000C08, 0x04000C09, 0x04000C0A, 0x04000C0B, 0x04000C0C, 0x04000C41, 0x04000C80, 0x04000C81, 0x04000C89)       # by place in ROWS
TRAINING_MENU, MENU, TAPE = 0x04000C0D, 0x04000C0E, 0x04000C0F
FRAGMENT_SCRIPT, DIVIDEND_SCRIPT = "Fragments:Terminals:PAXTraining", "Fragments:Terminals:PAXDividends"
DIVIDENDS, DIVIDEND_PAGE, INVEST_PAGE, REFUND_PAGE = 0x04000C60, 0x04000C61, 0x04000C62, 0x04000C63      # the count (GLOB), then its three pages
CHART_LISTS, FIRST_HELD_PAGE = (0x04000C64, 0x04000C65), 0x04000C66      # the perk chart for the script, men's and women's; "held by a perk", one page for each stat
SOURCES = Path(__file__).resolve().parents[1] / "papyrus"
COMMON_HOLOTAPE = 0x0020B00E                             # a vanilla terminal holotape, copied for its look
HAS_PERK, GET_BASE_VALUE, WORN_HAS_KEYWORD, GET_IS_ID, SPELL_HAS_KEYWORD = 448, 277, 682, 72, 693
POWER_ARMOR = 0x0004D8A1                                 # ArmorTypePower
EQUAL, UNEQUAL, GREATER, AT_LEAST, LESS_EQUAL, OR = 0x00, 0x20, 0x40, 0x60, 0xA0, 0x01
GET_GLOBAL_VALUE = 74
SPECIAL = {0x2C2: "Strength", 0x2C3: "Perception", 0x2C4: "Endurance", 0x2C5: "Charisma", 0x2C6: "Intelligence", 0x2C7: "Agility", 0x2C8: "Luck"}
LOWEST, HIGHEST = 1.0, 10.0                              # a stat can be invested above the first, up to the second: the perk chart sells none back above 10

# key in text.md: (our perk, the perk it needs, that perk's name). What each costs: PRICE.
ROWS = {
    "stability compensators": (0x04000C00, 0x0004C92D, "AdamantiumSkeleton01", "Adamantium Skeleton 1"),
    "crushing blows": (0x04000C01, 0x00065DF9, "Basher01", "Basher 1"),
    "blast drill": (0x04000C3F, 0x0004C923, "DemolitionExpert01", "Demolition Expert 1"),
    "servo control": (0x04000C03, 0x0004C92A, "Sniper01", "Sniper 1"),
    "fire suppression": (0x04000C04, 0x000CA99D, "Refractor01", "Refractor 1"),
    "looming presence": (0x04000C40, 0x0004A0D6, "HeavyGunner01", "Heavy Gunner 1"),
    "at ease": (0x04000C7E, 0x0004B24E, "StrongBack01", "Strong Back 1"),
    "fine manipulation": (0x04000C7F, 0x0004B254, "Armorer01", "Armorer 1"),
    "force entry": (0x04000C88, 0x00065DF9, "Basher01", "Basher 1"),
}
PRICE = {key: 2 if key in ("looming presence", "force entry") else 1 for key in ROWS}      # Peace Dividends; the same numbers are in PAXTraining.psc, and check() compares them
IGNORED_ARMOR, BLAST, STEADIER = 0.10, 0.75, 0.04       # Crushing Blows, Blast Drill (what is left of the damage), Servo Control
STAGGER, TARGET_ARMOR, SCOPE, SPELL_MAGNITUDE, EXPLOSION, PERSUASION = 0x21, 0x25, 0x66, 0x29, 0x7C, 0x5F      # perk entry points
SET, ADD, MULTIPLY = 1, 2, 3                             # what an entry does with its number
MELEE = (0x00226453, 0x0004A0A5, 0x0004A0A4, UNARMED)    # the weapon types vanilla's Weighted perk asks for
PADDED = 0x00245AC3                                      # mod_armor_Explosion1Perk: Blast Drill is a copy of its entry
FIRE_TYPE = 0x0004A0C8                                   # DamageTypeFire, on the weapons' burning effects
# Looming Presence: half of Lady Killer (10, 20, 30), growing with Heavy Gunner (owner, 2026-12-27). It works on everyone, except where the real perk
# does: never on women with Lady Killer, never on men with Black Widow.
LOOMING = (5.0, 10.0, 15.0)
HEAVY_GUNNER = ((0x0004A0D7, "HeavyGunner02"), (0x0004A0D8, "HeavyGunner03"))
CHARMERS = ((0x0004A0D4, "BlackWidow01", 0), (0x00019AA3, "LadyKiller01", 1))     # the perk, and the sex it works on (0 men, 1 women)
GET_IS_SEX, WOMAN = 70, 1
# Fire without that keyword, by record. Left out on purpose: the rocket exhausts (DN017_*) and FireHazardDeadly, which are meant to kill.
FIRES = {
    0x2407FC: "FXEnchFireHitMolotov", 0x240487: "EnchWeapMod_JunkJetFire", 0x23A168: "FlamerFXEnchFireHit", 0x1E84D4: "FXEnchFireHit",
    0x20003B: "enchMod_LaserReceiver_Fire1", 0x20003C: "enchMod_LaserReceiver_Fire2", 0x1B88D2: "EnchIncendiaryBurn", 0x1478EC: "CritFire",
    0x240C1E: "FireHazardLight01", 0x195904: "FireHazard", 0x238355: "FireHazardModerate", 0x023C62: "FireHazardStrong", 0x23C9C3: "ExplosionFireHazardSpell",
    0x23C9C2: "FlameThrowerFireHazardSpell", 0x204143: "WorkshopTrapFlamethrowerSpell", 0x0F248B: "TrapOilFireHazard", 0x1A7C7A: "DN121FireHazardStrongSmall",
    0x1A7C6B: "DN121FireHazardStrong",
}
DIVIDEND_WORDS = "peace dividends"
WORDS = settext.read_text("training", (*ROWS, DIVIDEND_WORDS))


def edid_of(kind, form):
    return dict(vanilla(kind, form))["EDID"].rstrip(b"\0").decode()


def check():
    """The vanilla records are the ones we think, and the scripts teach, invest and refund what the pages say."""
    for _, perk, edid, _ in ROWS.values():
        if edid_of("PERK", perk) != edid:
            raise SystemExit("FAIL: %06X is not %s" % (perk, edid))
    for perk, edid, *_ in HEAVY_GUNNER + CHARMERS:
        if edid_of("PERK", perk) != edid:
            raise SystemExit("FAIL: %06X is not %s" % (perk, edid))
    for perk, edid, sex in CHARMERS:                       # each has the persuasion entry, for that sex, at twice our first step
        body = b"".join(sub(t, d) for t, d in vanilla("PERK", perk))      # [10:22]: the condition's value, function and sex; the bytes before are junk
        if sub("DATA", bytes((PERSUASION, ADD, 2))) not in body or sub("EPFD", struct.pack("<f", 2 * LOOMING[0])) not in body or asked(GET_IS_SEX, sex, 1.0)[10:22] not in body:
            raise SystemExit("FAIL: %s is not as expected" % edid)
    from cherrybomb import GAME, esp
    found = {i: esp.edid(f) for _, i, f in esp.records(str(GAME), {"SPEL", "ENCH"}) if i in FIRES}
    if found != FIRES:
        raise SystemExit("FAIL: the fire spells are not as expected")
    padded = dict(vanilla("PERK", PADDED))                # the last DATA is the entry's
    if (padded["DATA"], padded["EPFD"]) != (bytes((EXPLOSION, MULTIPLY, 1)), struct.pack("<f", BLAST)):
        raise SystemExit("FAIL: Padded is not as expected")
    source = (SOURCES / "Fragments/Terminals/PAXTraining.psc").read_text()
    pays = re.findall(r"Function Fragment_Terminal_(\d\d)\(.*?PAX:Training\.Learn\((0x\w+), (\d+)\)", source, re.S)
    if [(int(n), int(p, 16), int(price)) for n, p, price in pays] != [(n + 1, row[0] & 0xFFF, PRICE[key]) for n, (key, row) in enumerate(ROWS.items())]:
        raise SystemExit("FAIL: PAXTraining.psc does not match the trainings in build/training.py")
    from cherrybomb import GAME, esp
    names = {i: esp.edid(f) for _, i, f in esp.records(str(GAME), {"AVIF"}) if i in SPECIAL}
    if names != SPECIAL:
        raise SystemExit("FAIL: the SPECIAL stats are not as expected: %s" % names)
    source = (SOURCES / "Fragments/Terminals/PAXDividends.psc").read_text()
    pays = re.findall(r"Function Fragment_Terminal_(\d\d)\(.*?PAX:Training\.(Invest\(0x\w+\)|Refund\(\))", source, re.S)
    if pays != [("%02d" % (n + 1), "Invest(0x%X)" % stat) for n, stat in enumerate(SPECIAL)] + [("08", "Refund()")]:
        raise SystemExit("FAIL: PAXDividends.psc does not match the stats in build/training.py")
    source = (SOURCES / "PAX/Training.psc").read_text()
    for words in ("return Ours(0x%X) as GlobalVariable" % (DIVIDENDS & 0xFFF), "base <= %.1f || base > %.1f" % (LOWEST, HIGHEST), "Ours(0x%X)" % (CHART_LISTS[0] & 0xFFF), "Ours(0x%X)" % (CHART_LISTS[1] & 0xFFF)):
        if words not in source:
            raise SystemExit("FAIL: PAX:Training has no %s" % words)


def on_player(function, form, value, op=EQUAL):
    """A menu condition: asked of the player by reference."""
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", op, value, function, form, 0, 2, 0x14, -1))


def asked(function, form, value):
    """A condition on the tab's own subject: equal to value."""
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", EQUAL, value, function, form, 0, 0, 0, -1))


def either(function, form):
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", OR, 1.0, function, form, 0, 0, 0, -1))


def entry(point, does, tabs, value, second=(), first=(), number=0):
    """One perk entry that counts only in power armor; second: conditions on the entry's next tab (the weapon, the spell or the
    other person); first: more conditions on the player; number: the entry's own number, when a perk has several."""
    body = [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((point, does, tabs))), sub("PRKC", b"\0"), condition(WORN_HAS_KEYWORD, POWER_ARMOR), *first]
    if second:
        body += [sub("PRKC", b"\x01"), *second]
    return b"".join(body + [sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", number)), sub("EPFD", struct.pack("<f", value)), sub("PRKF", b"")])


def looming():
    """Persuasion: one entry for each step, for women and for everyone else, so exactly one fits. "Everyone else" and not "men": an intercom is neither, and
    Vault 81's door is one (played 2026-12-27: no effect there when this asked for a man)."""
    (second, _), (third, _) = HEAVY_GUNNER
    steps = ([asked(HAS_PERK, second, 0.0), asked(HAS_PERK, third, 0.0)], [asked(HAS_PERK, second, 1.0), asked(HAS_PERK, third, 0.0)], [asked(HAS_PERK, third, 1.0)])
    return b"".join(entry(PERSUASION, ADD, 2, LOOMING[n], [asked(GET_IS_SEX, WOMAN, float(sex))], [*step, asked(HAS_PERK, charmer, 0.0)], 2 * n + k)
                    for n, step in enumerate(steps) for k, (charmer, _, sex) in enumerate(CHARMERS))


def effects():
    """What each training does, by key."""
    return {
        "stability compensators": entry(STAGGER, ADD, 2, -1.0),
        "crushing blows": entry(TARGET_ARMOR, MULTIPLY, 3, 1 - IGNORED_ARMOR, [either(560, k) for k in MELEE]),
        "blast drill": entry(EXPLOSION, MULTIPLY, 1, BLAST),
        "servo control": entry(SCOPE, MULTIPLY, 1, 1 + STEADIER),
        "fire suppression": entry(SPELL_MAGNITUDE, SET, 2, 0.0, [either(SPELL_HAS_KEYWORD, FIRE_TYPE)] + [either(GET_IS_ID, f) for f in FIRES]),
        "looming presence": looming(),
        "at ease": furniture.perk_entry(0),
        "fine manipulation": furniture.perk_entry(1),
        "force entry": forceentry.entries(),
    }


def lenstr(value):
    return struct.pack("<H", len(value)) + value.encode("ascii")


def fragments(numbers, script=FRAGMENT_SCRIPT):
    """VMAD for a terminal: one fragment script, with one function for each menu item listed by number."""
    return sub("VMAD", struct.pack("<hhH", 6, 2, 0) + struct.pack("<b", 3) + lenstr(script) + struct.pack("<BH", 0, 0) + struct.pack("<H", len(numbers))
               + b"".join(struct.pack("<IB", n, 1) + lenstr(script) + lenstr("Fragment_Terminal_%02d" % n) for n in numbers))


def fragment(index, script=FRAGMENT_SCRIPT):
    return fragments([index], script)


def terminal(form, edid, title, welcome, bodies, items, script=b""):
    """bodies: [(text, [conditions])]; items: [(text, type, number, submenu, [conditions])]. Types: 4 submenu, 5 return, 6 redraw."""
    body = [text("EDID", edid), script, sub("OBND", bytes(12)), text("WNAM", welcome), text("FULL", title), sub("PNAM", bytes.fromhex("cc4c3300")),
            sub("FNAM", bytes(2)), sub("MNAM", bytes.fromhex("01000040")), sub("WBDT", bytes(1)), sub("SNAM", bytes(20) + b"\xff\xff\xff\xff"), u32("BSIZ", len(bodies))]
    for words, conditions in bodies:
        body += [text("BTXT", words), *conditions]
    body.append(u32("ISIZ", len(items)))
    for words, kind, number, submenu, conditions in items:
        body += [text("ITXT", words), sub("ANAM", bytes((kind,))), sub("ITID", struct.pack("<H", number))] + ([u32("TNAM", submenu)] if submenu else []) + conditions
    return record("TERM", form, b"".join(body))


def have(count, op=EQUAL):
    """A menu condition on how many dividends the player holds."""
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", op, count, GET_GLOBAL_VALUE, DIVIDENDS, 0, 0, 0, -1))


def with_count(words, conditions=()):
    """The same text once for each count, since a page cannot print a number: 0 to 9, then "10 or more"."""
    return [("%s You have %s Peace Dividend%s." % (words, "no" if n == 0 else n, "" if n == 1 else "s"), [*conditions, have(float(n))]) for n in range(10)] + [
        (words + " You have 10 or more Peace Dividends.", [*conditions, have(10.0, AT_LEAST)])]


def page(n, key):
    perk, needs, _, needs_name = ROWS[key]
    words = WORDS[key]
    price = PRICE[key]
    offer = "%s Costs %d Peace Dividend%s. Needs %s." % (words["description"], price, "" if price == 1 else "s", needs_name)
    new, out = on_player(HAS_PERK, perk, 0.0), on_player(WORN_HAS_KEYWORD, POWER_ARMOR, 0.0)
    ready = on_player(HAS_PERK, needs, 1.0)
    can = [new, out, ready, have(float(price), AT_LEAST)]
    return terminal(PAGES[n], "PAXTrainingPage%d" % (n + 1), words["name"], "Advanced Training", [
        (offer, can),
        (words["description"] + " Learned. See Perks in your Pip-Boy.", [on_player(HAS_PERK, perk, 1.0)]),
        (offer + " Get out of your power armor first.", [new, on_player(WORN_HAS_KEYWORD, POWER_ARMOR, 1.0)]),
        (offer + " You don't have that perk yet.", [new, out, on_player(HAS_PERK, needs, 0.0)]),
        (offer + " You have none. Invest a SPECIAL point under Peace Dividends.", [new, out, ready, have(0.0)]),
        *[(offer + " You have only %d. Invest a SPECIAL point under Peace Dividends." % n, [new, out, ready, have(float(n))]) for n in range(1, price)],
    ], [("Confirm training (-%d Dividend%s)" % (price, "" if price == 1 else "s"), 6, n + 1, 0, can), ("Return", 5, 10, 0, [])], fragment(n + 1))


def held(stat, rows, yes):
    """Whether the point on top of this stat holds up a perk: the stat is exactly what a perk you have needs. Written as "for every level: the stat is not
    that, or the perk is (or is not) there", because a list of conditions can only be an AND of ORs."""
    out = []
    for level, row in enumerate(rows[1:], 2):
        other = on_player(GET_BASE_VALUE, stat, float(level), UNEQUAL | OR)
        if yes:
            out += [other] + [on_player(HAS_PERK, form, 1.0, EQUAL | (OR if n + 1 < len(row) else 0)) for n, (form, _) in enumerate(row)]
        else:
            for form, _ in row:
                out += [other, on_player(HAS_PERK, form, 0.0)]
    return out


def chart_lists(chart):
    """The chart as two form lists, stat by stat, 1 to 10 each: PAX:Training.Holds counts into them."""
    return [record("FLST", form, b"".join([text("EDID", edid)] + [u32("LNAM", row[at if at < len(row) else 0][0]) for rows in chart.values() for row in rows]))
            for at, (form, edid) in enumerate(zip(CHART_LISTS, ("PAXPerkChartMen", "PAXPerkChartWomen")))]


def dividend_pages(chart):
    """The explainer, with the count and the two ways on; investing, one item for each stat, or why not; the refund."""
    words, title, back = WORDS[DIVIDEND_WORDS], WORDS[DIVIDEND_WORDS]["name"], ("Return", 5, 10, 0, [])
    out, worn = on_player(WORN_HAS_KEYWORD, POWER_ARMOR, 0.0), on_player(WORN_HAS_KEYWORD, POWER_ARMOR, 1.0)
    return [
        terminal(DIVIDEND_PAGE, "PAXDividends", title, title, with_count(words["description"]), [
            ("Invest a SPECIAL point", 4, 1, INVEST_PAGE, []), ("Refund a dividend", 4, 2, REFUND_PAGE, []), back]),
        terminal(INVEST_PAGE, "PAXDividendsInvest", "Invest", title,
                 [(words["invest"] + " Get out of your power armor first.", [worn])] + with_count(words["invest"], [out]),
                 [item for n, (stat, name) in enumerate(SPECIAL.items())
                  for can in [[out, on_player(GET_BASE_VALUE, stat, LOWEST, GREATER), on_player(GET_BASE_VALUE, stat, HIGHEST, LESS_EQUAL)]]
                  for item in (("Invest a point of " + name, 6, n + 1, 0, can + held(stat, chart[stat], False)),
                               (name + " is holding up a perk", 4, n + 11, FIRST_HELD_PAGE + n, can + held(stat, chart[stat], True)))] + [("Return", 5, 20, 0, [])], fragments(range(1, len(SPECIAL) + 1), DIVIDEND_SCRIPT)),
        terminal(REFUND_PAGE, "PAXDividendsRefund", "Refund", title, with_count(words["refund"]),
                 [("Refund 1 dividend (+1 perk point)", 6, 8, 0, [have(1.0, AT_LEAST)]), back], fragment(8, DIVIDEND_SCRIPT))] + [
        terminal(FIRST_HELD_PAGE + n, "PAXDividendsHeld" + name, name, title,
                 [("%s needs %d %s, so this point stays. Raise %s first if you want to invest from it." % (perk, level, name, name),
                   [on_player(GET_BASE_VALUE, stat, float(level)), on_player(HAS_PERK, form, 1.0)])
                  for level, row in enumerate(chart[stat], 1) for form, perk in row if level > 1], [back]) for n, (stat, name) in enumerate(SPECIAL.items())]


def groups():
    """The records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    import tapes                                         # it uses terminal() and the like from here
    check()
    chart = perkchart.forms()
    does, tape = effects(), WORDS["general"]["word"]
    perks = [record("PERK", ROWS[key][0], b"".join([
        text("EDID", "PAXTraining" + key.title().replace(" ", "")), forceentry.script() if key == "force entry" else b"", text("FULL", WORDS[key]["name"]), text("DESC", WORDS[key]["description"]),
        sub("DATA", bytes((0, 0, 1, 0, 0))), does[key]])) for key in ROWS]
    training = terminal(TRAINING_MENU, "PAXTrainingMenu", "Advanced Training", "Advanced Training", 
        with_count("Each one costs Peace Dividends; its page says how many. They work in any power armor, even a bare frame."),
        [(WORDS[DIVIDEND_WORDS]["name"], 4, 20, DIVIDEND_PAGE, [])] + [(WORDS[key]["name"], 4, n + 1, PAGES[n], []) for n, key in enumerate(ROWS)] + [("Return", 5, 10, 0, [])])
    menu = terminal(MENU, "PAXMasterMenu", tape, tape, [(tapes.say("first page"), [])], tapes.menu_items(("Advanced Training", TRAINING_MENU)))
    own = {"EDID": b"PAXMasterTape\0", "FULL": tape.encode() + b"\0"}
    note = record("NOTE", TAPE, b"".join([sub(t, own.get(t, d)) for t, d in vanilla("NOTE", COMMON_HOLOTAPE) if t not in ("VMAD", "SNAM")] + [u32("SNAM", MENU)]))
    return [("PERK", perks), ("TERM", [page(n, key) for n, key in enumerate(ROWS)] + dividend_pages(chart) + [training, menu]), ("NOTE", [note]), ("FLST", chart_lists(chart)),
            ("GLOB", [tapes.flag_record(DIVIDENDS, "PAXPeaceDividends")]), *furniture.groups()]
