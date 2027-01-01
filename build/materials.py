#!/usr/bin/env python3
"""Each suit's fixed material (owner, 2026-12-26): the effect of a vanilla power armor paint without its look. For build_plugin.py, which runs `lock`
over every finished piece, so the suits' own scripts do not have to know about it. Which suit has what and why: the Material line in docs/<suit>/sheet.md.

One mod per suit, shared by its six pieces. It is our own copy of a vanilla paint's mod, with only the numbers and the effect kept (`KEPT`): no material
swap, no color, no name word. On each piece it takes the place of the null material in the default combination, the "ma_PA_Material" keyword goes, so the workbench offers no paint, and the recipe asks for what the paint costs at the vanilla bench (some
paints are quest rewards and cost nothing). The torso's description ends with the `material` line of the suit's text.md.
The six-piece paints count their pieces themselves, in vanilla's own actor values.
Scrappy Raider is the exception: Raider armor has no paint slot, so a mod could not attach. Its +10% goes straight on the pieces' health (`HEALTH`).
Juggernaut has no material (it is getting its own mod system) and still offers paint.
Ids `0x04000B61` to `0x04000B6A`, never reused (`0x04000B60` was never installed).
"""
import struct

import esp
import settext
from build_plugin import GAME, fields_of, record, sub, text, u32
from cherrybomb import mod_costs

NULL, KEYWORD = 0x77D3B, 0x18DFCB                         # PA_Material_Null, ma_PA_Material
PAINT_SLOT = 0x17DAA8                                     # ap_PowerArmor_Paint: a piece's model mod opens it
SUNLIGHT, NIGHTFALL = 0x7C712, 0x04000B69                 # EnchPA_PhotovotaicCoating, and our copy that works at night
# what a suit's copy has instead: {the vanilla number: ours}
SWAP = {"whisperer": {SUNLIGHT: NIGHTFALL}}
# and an actor value a suit's copy adds more of: {the value: how much a piece}. Explosive Shielding takes 1% off explosions a point, 2 a piece in vanilla;
# Sapper's 8 make about half with all six, what his Dense leg gave before (2027-01-01)
AMOUNT = {"sapper": {0x245AC5: 8.0}}
HOUR = 0x38                                               # GLOB GameHour
SUITS = {  # docs folder: how its pieces' editor ids start, our mod, the vanilla paint
    "scrappy": ("PAXScrap", None, 0x1E2154),              # Titanium Plating, as health
    "super": ("PAXSuper", 0x04000B61, 0x2057D9),          # Lead Plating
    "cherrybomb": ("PAXCherryBomb", 0x04000B62, 0x1B39B1),      # Hot Rod Flames
    "bearowl": ("PAXBearOwl", 0x04000B63, 0x1B39AF),      # Hot Rod Shark
    "whisperer": ("PAXWhisp", 0x04000B64, 0x203A16),      # Photovoltaic, made Nightfall
    "sentry": ("PAXSentry", 0x04000B65, 0x23AB90),        # Minuteman
    "berserker": ("PAXBerserker", 0x04000B66, 0x1979A8),  # Military
    "sapper": ("PAXSapper", 0x04000B67, 0x1979A2),        # Explosive Shielding, the T-45's, stronger
    "pharos": ("PAXPharos", 0x04000B68, 0x203A15),        # Photovoltaic
    "kaiju": ("PAXKaiju", 0x04000B6A, 0x1979A0),          # Military, the T-45's
}
HEALTH = {"scrappy": 1.10}                                # Titanium Plating's health
NO_MATERIAL = ("PAXJuggernaut",)
KEPT = {0, 4, 5, 9, 10, 11}                               # an armor mod's properties: enchantment, weight and value, resistances, actor values, health
HEAD, STEP = 28, 24                                       # a mod's DATA: what comes before its properties, and the size of one


def vanilla(kind, wanted):
    return next(f for _, i, f in esp.records(str(GAME), {kind}) if i == wanted)


def words(folder):
    general = settext.read_text(folder, ())["general"]
    if not general.get("material name") or not general.get("material"):
        raise SystemExit("FAIL: docs/%s/text.md needs `material name` and `material` under general" % folder)
    return general["material name"], general["material"]


def properties(data):
    count = struct.unpack_from("<I", data, 4)[0]
    if len(data) != HEAD + STEP * count:
        raise SystemExit("FAIL: a paint's DATA is not laid out as expected")
    return [data[HEAD + STEP * n:HEAD + STEP * (n + 1)] for n in range(count)]


def material(folder):
    """Our copy of the suit's paint: numbers and effect only."""
    _, own, source = SUITS[folder]
    name, about = words(folder)
    data, kept = dict(vanilla("OMOD", source))["DATA"], []
    swapped, raised = [], []
    if struct.unpack_from("<I", data, 16)[0] != PAINT_SLOT:
        raise SystemExit("FAIL: %s's paint does not go in the paint slot" % folder)
    for p in properties(data):
        if struct.unpack_from("<H", p, 8)[0] not in KEPT:
            continue
        value = struct.unpack_from("<I", p, 12)[0]
        now = SWAP.get(folder, {}).get(value)
        if p[0] in (4, 6) and now:
            p = p[:12] + struct.pack("<I", now) + p[16:]
            swapped.append(value)
        if p[0] == 6 and value in AMOUNT.get(folder, {}):
            p = p[:16] + struct.pack("<f", AMOUNT[folder][value]) + p[20:]
            raised.append(value)
        kept.append(p)
    if set(swapped) != set(SWAP.get(folder, {})) or raised != list(AMOUNT.get(folder, {})):
        raise SystemExit("FAIL: %s's paint does not hold what should be swapped" % folder)
    return record("OMOD", own, b"".join([text("EDID", "PAXMaterial" + folder.capitalize()), text("FULL", name), text("DESC", about),
                                         sub("DATA", data[:4] + struct.pack("<I", len(kept)) + data[8:HEAD] + b"".join(kept))]))


def nightfall():
    """Photovoltaic with the clock turned round: outdoors, and (18:00 or later, or 6:00 or earlier)."""
    body, hours = [], []
    for tag, data in vanilla("ENCH", SUNLIGHT):
        if tag == "EDID":
            data = b"PAXNightfall\0"
        elif tag == "FULL":                               # the master's texts are string table numbers
            data = b"Nightfall\0"
        elif tag == "CTDA" and struct.unpack_from("<I", data, 12)[0] == HOUR:
            hours.append((data[0], struct.unpack_from("<f", data, 4)[0]))
            data = struct.pack("<B", 0x61 if len(hours) == 1 else 0xA0) + data[1:4] + struct.pack("<f", 18.0 if len(hours) == 1 else 6.0) + data[8:]
        body.append(sub(tag, data))                       # 0x61: at least, or; 0xA0: at most
    if hours != [(0x60, 6.0), (0xA0, 18.0)]:
        raise SystemExit("FAIL: the sunlight enchantment's hours are not where expected")
    return record("ENCH", NIGHTFALL, b"".join(body))


def fitted(data, own):
    """The default combination with our material in place of the null one."""
    count = struct.unpack_from("<I", data)[0]
    if len(data) != 18 + 7 * count or data[17]:
        raise SystemExit("FAIL: a default combination is not laid out as expected")
    mods = [m[0] for m in struct.iter_unpack("<IBBB", data[18:])]
    if mods.count(NULL) != 1:
        raise SystemExit("FAIL: a piece needs one null material to replace, it has %d" % mods.count(NULL))
    mods = [own if m == NULL else m for m in mods]
    return struct.pack("<I", len(mods)) + data[4:18] + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in mods), mods


def rebuilt(rec, fields):
    return record(rec[:4].decode(), struct.unpack_from("<I", rec, 12)[0], b"".join(sub(t, d) for t, d in fields), struct.unpack_from("<I", rec, 8)[0])


def lock(parts):
    """Changes the pieces and recipes in parts ({tag: [records]}) in place, and adds our mods."""
    costs = {folder: mod_costs({source})[0] for folder, (_, _, source) in SUITS.items()}
    own_mods = {struct.unpack_from("<I", r, 12)[0]: dict(fields_of(r))["DATA"] for r in parts["OMOD"]}
    pieces, seen = {}, dict.fromkeys(SUITS, 0)
    for at, rec in enumerate(parts["ARMO"]):
        fields = fields_of(rec)
        edid = dict(fields)["EDID"].rstrip(b"\0").decode()
        folder = next((f for f, (start, _, _) in SUITS.items() if edid.startswith(start)), None)
        if folder is None:
            if edid.startswith(NO_MATERIAL):
                continue
            raise SystemExit("FAIL: %s belongs to no suit in materials.py" % edid)
        out = []
        for tag, data in fields:
            if tag == "DATA" and folder in HEALTH:
                value, weight, health = struct.unpack("<IfI", data)
                data = struct.pack("<IfI", value, weight, round(health * HEALTH[folder]))
            elif tag == "OBTS" and folder not in HEALTH:
                data, mods = fitted(data, SUITS[folder][1])
                if not any(struct.pack("<I", PAINT_SLOT) in own_mods[m] for m in mods if m in own_mods):
                    raise SystemExit("FAIL: nothing on %s opens the paint slot" % edid)
            elif tag == "KWDA":
                keys = [k for k, in struct.iter_unpack("<I", data) if k != KEYWORD]
                data = struct.pack("<%dI" % len(keys), *keys)
                out[-1] = ("KSIZ", struct.pack("<I", len(keys)))
            elif tag == "DESC" and "Torso" in edid:
                data = data.rstrip(b"\0") + b" " + words(folder)[1].encode() + b"\0"
            out.append((tag, data))
        parts["ARMO"][at] = rebuilt(rec, out)
        pieces[struct.unpack_from("<I", rec, 12)[0]] = folder
        seen[folder] += 1
    if set(seen.values()) != {6}:
        raise SystemExit("FAIL: every suit needs its material on six pieces: %s" % seen)
    for at, rec in enumerate(parts["COBJ"]):
        fields = fields_of(rec)
        folder = pieces.get(struct.unpack("<I", dict(fields)["CNAM"])[0])
        if folder and costs[folder]:
            out = []
            for tag, data in fields:
                if tag == "FVPA":
                    total = dict(struct.iter_unpack("<2I", data))
                    for item, n in costs[folder].items():
                        total[item] = total.get(item, 0) + n
                    data = b"".join(struct.pack("<2I", *x) for x in total.items())
                out.append((tag, data))
            parts["COBJ"][at] = rebuilt(rec, out)
    parts["OMOD"] += [material(folder) for folder in SUITS if folder not in HEALTH]
    parts["ENCH"].append(nightfall())
