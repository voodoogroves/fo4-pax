#!/usr/bin/env python3
"""Build PAX2.esp, a throwaway test: can we have an interior? A ladder in the garage with the power armor station in Back Bay (Commonwealth cell 0000E4A7) leads up to Pax's
office, a room of our own, and back. Its own plugin, only Fallout4.esm as master, nothing to do with PAX.esp. Standard library.

  python3 -I build/test/build_pax2.py OUT.esp

- Nothing vanilla outdoors is changed: the plugin holds copies of the Commonwealth's record, of its persistent cell and of two street cells, with our own
  references under them. Across the street a wide stair and a catwalk go up to a low roof. The way on from there to the roof beside the room is paused
  (docs/collection/office.md).
- The room is 2.5 by 1.5 vanilla tiles, built from office() by the plan in docs/collection/office-layout.md: shell and big furniture first. Its navmesh is ours too.
- Its cell record, its navmesh's line in the game's list and its lamps start from vanilla ones (RelayTowerInt06, FraternalPost11501).
- The scavenger hunt's marker test is in it too: hunt.py.
Checks are in docs/collection/hunt.md. In the console: coc PAX2Office
Game-derived output: keep it out of git.
"""
import math
import mmap
import struct
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import esp  # noqa: E402
import hunt  # noqa: E402
import places  # noqa: E402
from build_plugin import GAME, group, record, sub, text, u32  # noqa: E402

COMMONWEALTH, PERSISTENT_CELL = 0x0000003C, 0x00018AA2
ROOM, NAVMESH, OLD_HATCH, NAVI = 0x001B2917, 0x001B5AC3, 0x001B29E6, 0x00000FF1        # RelayTowerInt06, our pattern for the records
LIT_LIKE = 0x0003A16D                                    # FraternalPost11501: its ambient light, warm and not dark
LADDER, LADDER_STATIC, TRAPDOOR = 0x0001D2F9, 0x00076486, 0x00018FA9
PERSISTENT = 0x400

OUR_LADDER, OUR_HATCH = 0x01000800, 0x01000801           # base records
CELL, NAVM, LADDER_REF, TRAPDOOR_REF, UPPER_REF, CEILING_REF = 0x01000810, 0x01000811, 0x01000812, 0x01000813, 0x01000814, 0x01000815
LAYOUT = 14                                              # add one whenever office() changes: a save keeps what a number was, and a wall came back as the window
FIRST_REF = 0x01000900 + 0x100 * LAYOUT                  # that had its number before (played). The room's things, in the order of office()

# The garage, in its own directions: right and ahead when facing its back wall (165 degrees), from the owner's spot. Measured on the vanilla models.
SPOT, FACING = (-7581.75, -17042.55), math.radians(165)
FLOOR, CEILING = 1108.0, 1600.0                          # a beam by the back wall hangs to 1591


def garage(right, ahead, z, turn=0.0):
    s, c = math.sin(FACING), math.cos(FACING)
    return SPOT[0] + right * c + ahead * s, SPOT[1] - right * s + ahead * c, z, 0.0, 0.0, (FACING + math.radians(turn)) % math.tau


LADDER_AT = garage(-166, 526, FLOOR, 90)                 # flat on the brick wall, between the cabinet and the back corner (owner's line)
UPPER_AT = garage(-166, 526, FLOOR + 256, 90)
HATCH_SIZE = 0.85                                        # between the beam (from 544 ahead) and the round hole in the ceiling (to about 476)
CEILING_AT = garage(-126, 511, CEILING, 0)               # upside down: the model has no underside, so its top and handle must look down (played)
CEILING_AT = CEILING_AT[:3] + (math.pi, 0.0, -CEILING_AT[5] % math.tau)       # the game turns by z first and x last, so upside down the turn is mirrored (played)
LANDING = garage(-60, 450, FLOOR + 4, 180)               # coming down: in the open, facing out
TRAPDOOR_AT = (256.0, -136.0, 0.0, 0.0, 0.0, math.pi / 2)      # tight in the southeast corner, its long side along the wall
ARRIVAL = (170.0, -25.0, 4.0, 0.0, 0.0, 1.5 * math.pi)   # coming up: beside the trapdoor, looking west into the room


# The way over the roofs, first part: up the painted brick wall with the Red Rocket sign, to the low roof across the street (owner's pick over a fire escape by the
# parking meters, which would crowd the walkway). Along the wall x is measured from the
# sign's middle, away from the roof's corner; out is the distance from the brick. A catwalk leaves the roof's edge (x -223) over the sign (its top is 281 over the
# garage floor, the catwalk 338), then the quarry's wide stair (126, the fire escape is 86) comes down right of the sign. Straight down at the sign does not fit:
# a parked car leaves only 74 to 93 beside the wall there. The foot is at about x 285; rubble rises from 370.
STREET_CELL, SIGN_CELL = 0x0000E4A8, 0x0000E487          # Fens Bank's and its northern neighbour: the brick wall is on their border
SIGN, SIGN_TURN = (-8588.042, -16319.985), 3.19          # vanilla sign 00113F0A
CATWALK, BRACKET, WIDE_FLIGHT, SHORT_FLIGHT = 0x0005F423, 0x0005F866, 0x0005F429, 0x0005F869
RAIL, HALF_RAIL, STAIR_RAIL = 0x0005F3B2, 0x0005F3F9, 0x0005F42A
CATWALK_REFS = 0x01000830


def catwalk():
    """(what, along, out, up over the garage floor, half a turn). The bracketed landing turns its struts to the brick; the short flight ends in the road."""
    s, c = math.sin(SIGN_TURN), math.cos(SIGN_TURN)
    pieces = [(CATWALK, -225, 65, 338, 0), (BRACKET, -97, 65, 338, 1), (WIDE_FLIGHT, 223, 65, 82, 0), (SHORT_FLIGHT, 153, 65.4, 91, 0),
              (RAIL, -161, 126, 338, 0), (HALF_RAIL, -225, 126, 338, 0), (STAIR_RAIL, 223, 65, 82, 0)]
    return [ref(CATWALK_REFS + i, what, (SIGN[0] - x * c + y * s, SIGN[1] + x * s + y * c, FLOOR + z, 0.0, 0.0, (SIGN_TURN + half * math.pi) % math.tau))
            for i, (what, x, y, z, half) in enumerate(pieces)]


# The roof beside the room, at its floor's height: the door out and a place to sit (owner's spot and view: here ish). In the owner's directions: right and ahead of
# the view. Measured on the vanilla models: the wall behind is flat from -83 to 40, facing 255; to the left a brick face 124 high runs ahead, facing 30, and its top is
# the next roof, where the planters and the barrel stand.
ROOF_SPOT, ROOF_VIEW, ROOF = (-7814.96, -17483.81), math.radians(263.9), 1621.0
BLUE_DOOR = 0x00018C8B                                   # opens a crack, with black behind it; the plain one (00018C93) swings wide open on nothing (played)
ROOM_DOOR_REF, OUTSIDE_DOOR_REF, ROOF_REFS = 0x01000818, 0x01000817, 0x010008E0        # used up: 816, 8C0 to 8CA
COUCH, BARREL, DOORWAY_OUT = 0x00074BB1, 0x000211F4, 0x00022B1D
TRAY, TRAY_TABLES = 0x000EF2F7, (0x000EF2EE, 0x00058A01)          # as in Graygarden (owner): a tray planter on its table


def roof(right, ahead, up, heading):
    s, c = math.sin(ROOF_VIEW), math.cos(ROOF_VIEW)
    return ROOF_SPOT[0] + right * c + ahead * s, ROOF_SPOT[1] - right * s + ahead * c, ROOF + up, 0.0, 0.0, math.radians(heading)


ROOM_DOOR_AT, ROOM_LANDING = (-320.0, 88.0, 0.0, 0.0, 0.0, math.pi / 2), (-232.0, 88.0, 4.0, 0.0, 0.0, math.pi / 2)
OUTSIDE_LANDING = roof(0, 62, 4, 263.9)
# A brick doorway set against the wall, 8 into it, its sill level with the roof; the door stands back in it (owner). Its opening is 160 high, the door 168.
DOORWAY_AT, DOORWAY_SIZE, OUTSIDE_DOOR_AT = roof(-25.8, -36.9, 95.3, 75), 1.06, roof(-27.3, -27, 2, 255)


def roof_things():
    """The doorway, a couch with its back to the brick face, a planter on each of the two roofs above it, a barrel. Plants: (what, along the planter, size, turn)."""
    out = []

    def put(what, at, size=None):
        out.append(ref(ROOF_REFS + len(out), what, at, sub("XSCL", struct.pack("<f", size)) if size else b"", PERSISTENT))
    put(DOORWAY_OUT, DOORWAY_AT, DOORWAY_SIZE)
    put(COUCH, roof(182, 318, 0, 30))         # where the roof above steps down
    put(BARREL, roof(-19, 166, 124, 70))
    s, c = math.sin(math.radians(30) - ROOF_VIEW), math.cos(math.radians(30) - ROOF_VIEW)       # the face's direction, in the view's
    for table, right, ahead, up, plants in ((TRAY_TABLES[0], 57, 302, 124, (("FeverBlossom1", -60, 0.6, 20), ("Thistle", -2, 0.55, 200), ("FeverBlossom2", 56, 0.6, 130))),
                                            (TRAY_TABLES[1], 205, 505, 108, (("FeverBlossom2", -58, 0.55, 250), ("FeverBlossom1", 0, 0.65, 100), ("Thistle", 60, 0.6, 40)))):
        put(table, roof(right, ahead, up, 120))
        put(TRAY, roof(right, ahead, up + 54, 120))
        for name, along, size, turn in plants:
            put(SCENERY[name], roof(right + along * c, ahead - along * s, up + 60, turn), size)       # 60: the soil
    return out


def by_cell(refs):
    """Each reference must sit under the cell it stands in: 4096 units to a cell."""
    cells = {(-3, -5): (STREET_CELL, []), (-3, -4): (SIGN_CELL, [])}
    for r in refs:
        x, y = struct.unpack("<2f", r[-24:-16])
        cells[math.floor(x / 4096), math.floor(y / 4096)][1].append(r)
    return dict(cells.values())


def vanilla(kind, wanted):
    return next(fields for _, form, fields in esp.records(str(GAME), {kind}) if form == wanted)


def renamed(kind, source, own, edid, name=None, keep=None):
    body = [text("EDID", edid)]
    for tag, data in vanilla(kind, source):
        if tag == "FULL" and name:
            body.append(text("FULL", name))
        elif tag not in ("EDID", "FULL") and (keep is None or tag in keep):
            body.append(sub(tag, data))
    return record("STAT" if keep else kind, own, b"".join(body))


def ref(own, what, at, extra=b"", flags=0):
    return record("REFR", own, u32("NAME", what) + extra + sub("DATA", struct.pack("<6f", *at)), flags)


def leads_to(door, at):
    return sub("XTEL", struct.pack("<I6fII", door, *at, 0, 0))


# The room. Its middle is 0, x goes east and y north, as in the plan. A turn is clockwise. It is 2.5 by 1.5 tiles, half a tile more each way than the building
# (owner: it won't show from outside): walls at x -304 and 304, y -176 and 176, ceiling at 224. Tiles are 256; what reaches past a wall is out of sight.
EAST, NORTH = 304, 176
WALL, DOORWAY, WINDOW = 0x00082E42, 0x00082E31, 0x00082E35           # brick, 256 wide; each stands 112 behind its own middle
DOOR_FRAME, WINDOW_FRAME, FROSTED = 0x00082E2F, 0x000CBAA6, 0x001C3D6D
FLOORING, CEILING_TILE = 0x0001A81F, 0x0001A7F8
WINDOW_FILL, LAMP, SOFT_LAMP = 0x000517B0, 0x000560DC, 0x000FDEE8
BED, WALL_SHELF, BIG_TABLE, ROUND_TABLE = 0x0004329F, 0x0023AE15, 0x000E37D5, 0x0004CD67
SWIVEL_CHAIR, KITCHEN_CHAIR, TERMINAL, STOVE, CHEMISTRY = 0x0001F88B, 0x0004D1E4, 0x000F616A, 0x001865B9, 0x0012F2F5
SUIT_FRAME, FUSE_BOX, TOOLBOX = 0x0002079E, 0x000518F3, 0x0022BC83
# For the walls, all the game's own: a robot's blueprint, two power armor recruiting posters, robot and reactor advertisements, a chalkboard.
ROBOT_PLAN, UNCLE_SAM, COURAGE, MISTER_HANDY = 0x00156D47, 0x0009B05F, 0x0009B05D, 0x0009B064
MASS_FUSION, ROBOT_SURGEON, CHALKBOARD = 0x0005A68A, 0x0005A68B, 0x001580A1
BOOKS, FEW_BOOKS = 0x000C9A80, 0x000C9A84
WELCOME_MAT, OVAL_RUG = 0x000CD2A9, 0x00027EB6                  # both worn or plain, neither torn
FILE_BOX, BIG_FILE_BOX, OLD_FILE_BOX, WOOD_BOX, AMMO_BOX = 0x000FD395, 0x000FD396, 0x0003A9ED, 0x00139F9C, 0x0022BC82         # cardboard, wood, metal
WOOD_CRATE, BEER_CRATE, BREAD_BOX = 0x000211F6, 0x001AE1F4, 0x0002018D
# The game's items as scenery of ours: nothing to pick up. A number never changes its thing: add at the end.
SCENERY = {name: 0x01000840 + i for i, name in enumerate((
    "Protectron", "Handy", "Sentry", "Eyebot", "Rocket", "Car", "Wrench", "Wrench3", "Screwdriver", "Hammer", "Blowtorch", "OilCan", "Circuit", "Clipboard",
    "T45Helmet", "T51Helmet", "T60Helmet", "Schematic", "Display"))}
SCENERY.update({name: 0x01000880 + i for i, name in enumerate((           # a second run of numbers: STORAGE sits after the first
    "Paint", "PaintYellow", "Battery", "AntiFreeze", "Coolant", "Turpentine", "Abraxo", "Parts1", "Parts2", "Sensor", "DuctTape", "CoffeeTin", "Beans", "Cram",
    "Cup", "SugarBombs", "Blamco", "Crisps", "Plate", "Bowl", "Examiner", "Cauterizer", "SynthChip", "Spanner", "Thistle", "FeverBlossom1", "FeverBlossom2"))})
ITEMS = {"Paint": 0x00059B3B, "PaintYellow": 0x0001D95B, "Battery": 0x001AAD69, "AntiFreeze": 0x00060E73, "Coolant": 0x000C437F, "Turpentine": 0x00059B1E,
         "Abraxo": 0x00059A71, "Parts1": 0x0022CB6C, "Parts2": 0x0022CB6F, "Sensor": 0x001ACC8E, "DuctTape": 0x001C7F1F, "CoffeeTin": 0x00020194,
         "Beans": 0x000330F0, "Cram": 0x000330EE, "Cup": 0x000211C4, "SugarBombs": 0x000330F2, "Blamco": 0x0002FBE4, "Crisps": 0x000330F1,
         "Plate": 0x00140B27, "Bowl": 0x00140B1A, "Examiner": 0x0013FF44, "Cauterizer": 0x00166B2D, "SynthChip": 0x000CFF74, "Spanner": 0x00166B32, "Thistle": 0x0009F946}
ITEMS.update({"Protectron": 0x0022CB6A, "Handy": 0x0022CB6B, "Sentry": 0x001F2D2D, "Eyebot": 0x001F59B5, "Rocket": 0x00059B2A, "Car": 0x0014DD23,
         "Wrench": 0x0004D1F5, "Wrench3": 0x0004D1F7, "Screwdriver": 0x0004D1F4, "Hammer": 0x0004D1F3, "Blowtorch": 0x0011DA0F, "OilCan": 0x000657FB,
         "Circuit": 0x0022D0F6, "Clipboard": 0x0001F92F, "Schematic": 0x000BAFF8})
HELMETS = "Actors\\PowerArmor\\CharacterAssets\\Mods\\GO_%s_Helmet.nif"
MODELS = {"T45Helmet": (HELMETS % "T45", (-16, -13, 0, 16, 15, 23)), "T51Helmet": (HELMETS % "T51", (-13, -15, -1, 13, 16, 21)),
          "T60Helmet": (HELMETS % "T60", (-16, -16, 0, 16, 19, 22)),
          # Contraptions Workshop's stand, looks only. Without that add-on the model is missing: fine for a test, not for a release.
          "Display": ("DLC05\\SetDressing\\PADisplay\\PowerArmorDisplay01.nif", (-63, -118, -6, 65, 49, 186)),
          # Nuka-World's, the Dark Whisperer's own plant; the same goes for them.
          "FeverBlossom1": ("DLC04\\Landscape\\Plants\\FeverBlossomPlant01.nif", (-52, -49, -16, 51, 51, 107)),
          "FeverBlossom2": ("DLC04\\Landscape\\Plants\\FeverBlossomPlant02.nif", (-58, -71, -14, 59, 61, 87))}
CEILING_LAMP, DESK_LAMP = 0x00001B90, 0x0008E799
WINDOWS = 228                                            # from the middle: near the ends, as outside (191 of 255 there; owner saw it)
GLASS_GLOW, DAYLIGHT = u32("XEMI", 0x00171638), u32("XEMI", 0x00001171)      # the game's own links to the time of day: window glass (off at night), light
AMBIENT = ((11, 10, 9),) * 4 + ((9, 8, 7), (15, 13, 11))        # low, so the lamps show (owner: too bright at 30, a lit vanilla house, and at 17)
# What stands on the floor: west, south, east, north. The navmesh goes round them.
FURNITURE = [(-304, -176, -198, 0), (-194, -176, -60, -6), (-57, -176, 209, -72), (-280, 0, -224, 21), (-114, 76, 28, 176), (28, 100, 116, 176), (116, 98, 304, 176),
             (242, 60, 304, 176), (240, -46, 304, 62)]


def light(own, what, at, reach, fade, day=False):
    """A light that reaches so far (the bases say 256) and is so bright (they say 1)."""
    return ref(own, what, at, sub("XRDS", struct.pack("<f", reach - 256)) + (DAYLIGHT if day else b"") + sub("XLIG", struct.pack("<6f", 0, fade - 1, 0, 1, 0, 0)))


# What somebody has been wiping down (owner: old, with wear and tear, but cleaner): models/makeclean.py's materials instead of the game's, on these references only.
CLEAN = 0x01000865
CLEANED = (("setdressing\\garage\\garagecabinet01", "GarageCabinet"), ("setdressing\\workstations\\workstationcookinga01", "Stove"),
           ("setdressing\\workstations\\workstationcookingb01", "StoveTop"), ("setdressing\\workstations\\workstationchemistrya01", "ChemistryBench"),
           ("setdressing\\workstations\\workstationchemistrya02", "ChemistrySet"), ("dlc05\\setdressing\\padisplay\\dlc05_padisplay01", "Display"),
           ("dlc05\\setdressing\\padisplay\\dlc05_padisplay02", "DisplayBase"))


def swap():
    return record("MSWP", CLEAN, text("EDID", "PAX2OfficeClean") + b"".join(
        text("BNAM", old + ".bgsm") + text("SNAM", "PAX\\Office\\%s.bgsm" % ours) for old, ours in CLEANED))


# Storage: our own empty copies, because the game's restock, which can wipe what the player put in. (base, reference, copied from, name, where, turn, size).
# The numbers stay outside LAYOUT: a container with a new number would lose its contents.
STORAGE = [(0x01000860, 0x01000870, 0x00049DA0, "Storage Cabinet", (273, 2.5, 0), 90, 0.9),         # at the end of the chemistry station; a tenth smaller, to keep the way to the trapdoor
           (0x01000861, 0x01000871, 0x00049D9C, "Wall Cabinet", (-60, NORTH, 152), 0, None),        # over the round table
           (0x01000862, 0x01000872, 0x00175500, "Footlocker", (-252, 9, 0), 180, None)]              # at the foot of the bed


def containers():
    found = {form: fields for _, form, fields in esp.records(str(GAME), {"CONT"}) if form in {row[2] for row in STORAGE}}
    out = []
    for base, _, source, name, *_ in STORAGE:
        body = [text("EDID", "PAX2" + name.replace(" ", ""))]
        for tag, data in found[source]:
            if tag == "FULL":
                body.append(text("FULL", name))
            elif tag == "DATA":
                body.append(sub("DATA", bytes([data[0] & ~2]) + data[1:]))      # 2: restocks
            elif tag in ("OBND", "PTRN", "MODL", "MODT", "SNAM", "QNAM"):
                body.append(sub(tag, data))
        out.append(record("CONT", base, b"".join(body)))
    return out


def scenery():
    """The base records behind SCENERY."""
    found = {form: fields for _, form, fields in esp.records(str(GAME), {"MISC", "ALCH", "ACTI"}) if form in ITEMS.values()}
    out = []
    for name, own in SCENERY.items():
        if name in ITEMS:
            looks = b"".join(sub(tag, data) for tag, data in found[ITEMS[name]] if tag in ("OBND", "MODL", "MODT"))
        else:
            model, box = MODELS[name]
            looks = sub("OBND", struct.pack("<6h", *box)) + text("MODL", model)
        out.append(record("STAT", own, text("EDID", "PAX2" + name) + looks))
    return out


def office():
    """The room's references, from the plan: shell, windows, bed with a shelf over it, work table with the terminal, chess table, shelf, stove, chemistry station, lamps."""
    refs = []

    def put(what, x, y, z=0.0, turn=0.0, size=None, extra=b"", tip=0.0):
        extra += sub("XSCL", struct.pack("<f", size)) if size else b""
        refs.append(ref(FIRST_REF + len(refs), what, (x, y, z, math.radians(tip), 0.0, math.radians(turn)), extra))

    def lamp(what, x, y, z, *more, **day):
        refs.append(light(FIRST_REF + len(refs), what, (x, y, z, 0, 0, 0), *more, **day))
    for x in (-256, 0, 256):
        for y in (-128, 128):
            put(FLOORING, x, y)
            put(CEILING_TILE, x, y)
        put(WALL, x, 112 - NORTH, turn=270)              # south
    for x in (-WINDOWS, WINDOWS):
        put(WINDOW, x, NORTH - 112, turn=90)
        put(WINDOW_FRAME, x, NORTH + 16, turn=90)
        put(FROSTED, x, NORTH + 16, turn=90, extra=GLASS_GLOW)       # only its front glows, the back is black (played)
        lamp(WINDOW_FILL, x, NORTH - 24, 136, 210, 0.4, day=True)
    put(WALL, 0, NORTH - 111.5, turn=90)                 # between the windows; a hair behind them, where they overlap
    for y in (-128, 128):
        put(WALL, EAST - 112, y, turn=180)
    # The door is centred on the west wall's north half (owner): the wall with the opening slides there, a plain one fills the rest. The door itself
    # leads to the roof: see room().
    put(DOORWAY, 112 - EAST, NORTH / 2)
    put(WALL, 112 - EAST, NORTH / 2 - 256)
    put(DOOR_FRAME, -EAST - 16, NORTH / 2)
    put(BED, -255, -89, turn=180)                        # the clean vault bed (owner), the base game's own; its head on the south wall, its side on the west (owner)
    for z in (100, 145):
        put(WALL_SHELF, -304, -89, z)
    lamp(LAMP, -240, -100, 150, 170, 0.2)
    have = SCENERY.get
    put(BOOKS, -304, -138, 114, turn=270)                # pages to the wall (played: they showed)
    for name, y, turn in (("Protectron", -108, 90), ("Handy", -90, 75), ("Sentry", -69, 100), ("Eyebot", -51, 90)):
        put(have(name), -294, y, 101, turn=turn)
    put(have("T51Helmet"), -290, -134, 147, turn=90)
    # Institute things among the rest, the room's quiet hint (owner); one more on the work table.
    put(have("Examiner"), -293, -107, 146, turn=70)
    put(have("Cauterizer"), -294, -34, 103, turn=25)
    put(have("SynthChip"), -290, -22, 101, turn=190)
    put(FEW_BOOKS, -304, -84, 159, turn=270)
    put(have("T45Helmet"), -291, -45, 146, turn=80)
    put(have("Display"), -128, -57, extra=u32("XMSP", CLEAN))                      # the stand fills the gap: 8 to spare on each side, its lamps in line with the foot of the bed
    put(SUIT_FRAME, -128, -57, 1)
    put(BIG_TABLE, 11, -124)                             # the work table, two in a row, the terminal at its east end
    put(BIG_TABLE, 141, -124)
    put(TERMINAL, 174, -112, turn=150)                   # turned to the middle of the table. It leaves the player 61 in front of it: further back that is on the table (played)
    put(DESK_LAMP, -37, -156, 56, turn=140)               # it shines to its own west: this aims it over the tools, not at the wall (owner)
    for what, x, y, turn, *up in ((TOOLBOX, 30, -154, 90), (have("T60Helmet"), 108, -128, 15), (have("Schematic"), 62, -104, 90), (have("Circuit"), 78, -148, 10),
                             (have("Wrench"), 24, -108, 60), (have("Wrench3"), -12, -122, 75, 1.2), (have("Screwdriver"), -18, -90, 80, 1), (have("Hammer"), -28, -106, 100, 0.4),
                             (have("Blowtorch"), -12, -142, 30), (have("OilCan"), 132, -160, 20), (have("Clipboard"), 118, -94, 340),
                             (have("Spanner"), 42, -128, 78, 2.6)):
        put(what, x, y, 56 + sum(up), turn=turn, size=1.6 if what == have("Schematic") else None)
    # The back wall, west to east, and some on the others. A poster that lies flat in its model is tipped up.
    for what, x, z, size in ((MISTER_HANDY, -252, 140, 0.85), (COURAGE, -45, 160, 1.0), (UNCLE_SAM, 195, 160, 0.8)):
        put(what, x, 0.8 - NORTH, z, turn=180, size=size, tip=90)
    put(MASS_FUSION, -127, 0.8 - NORTH, 125, turn=180)
    put(ROBOT_PLAN, 75, 0.8 - NORTH, 155, turn=180, size=0.7)
    put(FUSE_BOX, 262, -NORTH, 130, turn=180, size=0.7)  # over the trapdoor (owner), for looks
    put(ROBOT_SURGEON, EAST - 0.8, -110, 140, turn=90)   # over the trapdoor, south of the tall cabinet
    put(CHALKBOARD, EAST - 1, 116, 152, turn=90, size=0.85)          # over the chemistry station's short leg (owner)
    put(ROUND_TABLE, -50, 138)                           # by the stove (owner)
    put(KITCHEN_CHAIR, 5, 149, turn=180)                 # two that don't match; this one's back to the wall, the other turned to the table (owner)
    put(SWIVEL_CHAIR, -98, 112, turn=62)
    put(STOVE, 43, 81, extra=u32("XMSP", CLEAN))                                   # its counter touches the chemistry station's (owner)
    put(CHEMISTRY, 209, 102, extra=u32("XMSP", CLEAN))                             # its corner is the room's; only this way round do both its legs lie on walls
    for x in (-115, 115):
        put(CEILING_LAMP, x, 0, 224)
        lamp(LAMP, x, 0, 190, 380, 0.18)
        lamp(SOFT_LAMP, x, 0, 110, 330, 0.07)            # what the walls and floor give back
    lamp(SOFT_LAMP, -26, -147, 70, 140, 1.3)             # the desk lamp's, at the mouth of its shade
    for x in (-166, -90):
        lamp(LAMP, x, 5, 40, 170, 2.0)                   # the stand's two front lamps, on the suit. The add-on's own place and strength (25, 0.75) did not show (played)
    lamp(LAMP, -128, -50, 158, 140, 1.6)                 # and the one in its top, over the suit
    # The cabinets: boxes first, one or two loose things around them, nothing in a row, jugs in lengthwise with the handle out; no toys here (owner).
    for what, x, y, z, turn in (
            (BIG_FILE_BOX, 277, 31, 58, 8), (have("Battery"), 266, -7, 58, 24), (have("PaintYellow"), 270, -30, 58, 215),                  # tall one, lowest shelf
            (have("AntiFreeze"), 263, 47, 89.5, 177), (have("Coolant"), 260, 36, 89.5, 189), (WOOD_BOX, 279, 9, 90.5, 94), (AMMO_BOX, 277, -26, 89.5, 86),
            (have("Turpentine"), 277, 45, 121, 65), (have("Abraxo"), 264, 33, 121, 28), (have("Sensor"), 267, 8, 121, 63), (FILE_BOX, 279, -21, 121, 97),
            (WOOD_CRATE, 273, -9, 156, 3), (OLD_FILE_BOX, 277, 44, 156, 95),                                                               # on top of it
            (BREAD_BOX, -73, 160, 124.5, 3), (have("CoffeeTin"), -44, 165, 124.5, 40), (have("Cup"), -40, 150, 124.5, 110),                # wall one
            (FILE_BOX, -78, 160, 154.5, 93), (have("SugarBombs"), -58, 160, 154.5, 6), (have("Plate"), -42, 158, 154.5, 0), (have("Bowl"), -41, 157, 156, 0),
            (BEER_CRATE, -101, 158, 182.5, 6), (BIG_FILE_BOX, -36, 154, 182.5, 356)):                                                      # on top of it
        put(what, x, y, z, turn=turn)
    put(WELCOME_MAT, -273, NORTH / 2, 0.5, turn=90, size=1.3)        # read as you come in from the roof (owner: one by the door)
    put(OVAL_RUG, 75, 5, 0.8, turn=90, size=0.8)                    # between the work table and the stove and chemistry station (owner)
    for base, own, _, _, at, turn, size in STORAGE:
        refs.append(ref(own, base, (*at, 0.0, 0.0, math.radians(turn)), u32("XMSP", CLEAN) + sub("XSCL", struct.pack("<f", size or 1.0))))
    return refs


def navmesh(pattern):
    """The floor as squares of two triangles, round the furniture. Laid out as in the game's own (read to the last byte on 781 interiors). Returns it and the
    triangle under the trapdoor."""
    step_x, step_y, west, south = 32, 16, -288, -160      # 16 from the walls
    free = {(i, j) for i in range(18) for j in range(20) if not any(
        west + step_x * i < e and west + step_x * (i + 1) > w and south + step_y * j < n and south + step_y * (j + 1) > s_ for w, s_, e, n in FURNITURE)}
    start = next(q for q in free if west + step_x * q[0] <= ARRIVAL[0] < west + step_x * (q[0] + 1) and south + step_y * q[1] <= ARRIVAL[1] < south + step_y * (q[1] + 1))
    reach, todo = {start}, [start]
    while todo:
        i, j = todo.pop()
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if q in free and q not in reach:
                reach.add(q)
                todo.append(q)
    points, triangles = [], []

    def point(i, j):
        if (i, j) not in points:
            points.append((i, j))
        return points.index((i, j))
    for i, j in sorted(reach):
        a, b, c, d = point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)
        triangles += [(a, b, c), (a, c, d)]
    sides = {(t[k], t[(k + 1) % 3]): n for n, t in enumerate(triangles) for k in range(3)}
    spots = [(west + step_x * i, south + step_y * j) for i, j in points]
    x, y = TRAPDOOR_AT[:2]

    def under(t):
        q = [spots[k] for k in t]
        return min((q[(k + 1) % 3][0] - q[k][0]) * (y - q[k][1]) - (q[(k + 1) % 3][1] - q[k][1]) * (x - q[k][0]) for k in range(3)) >= 0
    door = next((n for n, t in enumerate(triangles) if under(t)), None)
    if door is None:
        raise SystemExit("FAIL: no floor under the trapdoor")
    version, kind, world, _ = struct.unpack_from("<IIII", pattern, 0)
    if (version, world) != (15, 0):
        raise SystemExit("FAIL: the navmesh is not laid out as expected")
    data = struct.pack("<5I", version, kind, 0, CELL, len(points)) + b"".join(struct.pack("<3f", *q, 0.0) for q in spots) + struct.pack("<I", len(triangles))
    for n, t in enumerate(triangles):
        data += struct.pack("<3H3hfBHH", *t, *(sides.get((t[(k + 1) % 3], t[k]), -1) for k in range(3)), 224.0, 0, 0xC00 if n == door else 0x800, 0)
    old_points, = struct.unpack_from("<I", pattern, 16)
    old_triangles, = struct.unpack_from("<I", pattern, 20 + 12 * old_points)
    word, = struct.unpack_from("<I", pattern, 24 + 12 * old_points + 21 * old_triangles + 10)        # the game's word for a door
    data += struct.pack("<IIHII", 0, 1, door, word, TRAPDOOR_REF) + struct.pack("<3I", 0, 0, 0)       # no links, one door, no cover, no waypoints
    xs, ys = [q[0] for q in spots], [q[1] for q in spots]
    data += struct.pack("<I8f", 1, max(xs) - min(xs), max(ys) - min(ys), min(xs), min(ys), 0.0, max(xs), max(ys), 0.0)
    return data + struct.pack("<I%dH" % len(triangles), len(triangles), *range(len(triangles))), door


def navigation():
    """Our navmesh's line in the game's navmesh list."""
    for tag, data in vanilla("NAVI", NAVI):
        if tag == "NVMI" and struct.unpack_from("<I", data)[0] == NAVMESH:
            for old, new in ((NAVMESH, NAVM), (OLD_HATCH, TRAPDOOR_REF), (ROOM, CELL)):
                old, new = struct.pack("<I", old), struct.pack("<I", new)
                if data.count(old) != 1:
                    raise SystemExit("FAIL: navmesh list entry")
                data = data.replace(old, new)
            data = data[:8] + struct.pack("<3f", 0.0, 0.0, 0.0) + data[20:]        # about where it is
            return record("NAVI", NAVI, sub("NVER", struct.pack("<I", 15)) + sub("NVMI", data))
    raise SystemExit("FAIL: the room's navmesh is not in the list")


def room():
    """(cell record, persistent references, temporary ones)"""
    pattern, floor, lit, now = None, None, None, None
    for kind, form, fields in esp.records(str(GAME), {"CELL"}):
        if kind == "CELL":
            now = form
            if form == ROOM:
                pattern = fields
            elif form == LIT_LIKE:
                lit = {t: d for t, d in fields if t in ("XCLL", "LTMP")}
        elif kind == "NAVM" and form == NAVMESH:
            floor = fields
        if pattern and floor and lit:
            break
    light_ = bytearray(lit["XCLL"])
    light_[40:64] = b"".join(bytes((*colour, 0)) for colour in AMBIENT)
    struct.pack_into("<I", light_, 88, struct.unpack_from("<I", light_, 88)[0] & ~1)       # 1: take the background light from the template, where it is black
    lit["XCLL"] = bytes(light_)
    cell = record("CELL", CELL, text("EDID", "PAX2Office") + text("FULL", "Pax's Place") + b"".join(
        sub(t, lit.get(t, d)) for t, d in pattern if t not in ("EDID", "FULL", "XCRI", "XPRI", "PCMB", "VISI")), 0x80)        # 0x80: no previs, as the vanilla room
    data, triangle = navmesh(dict(floor)["NVNM"])
    passing = [record("NAVM", NAVM, b"".join(sub(t, data if t == "NVNM" else d) for t, d in floor))] + office()
    lasting = [ref(TRAPDOOR_REF, TRAPDOOR, TRAPDOOR_AT, leads_to(LADDER_REF, LANDING) + sub("XNDP", struct.pack("<IHH", NAVM, triangle, 0)), PERSISTENT),
               ref(ROOM_DOOR_REF, BLUE_DOOR, ROOM_DOOR_AT, leads_to(OUTSIDE_DOOR_REF, OUTSIDE_LANDING), PERSISTENT)]      # not in the navmesh: outside there is none
    return cell, lasting, passing


def commonwealth():
    """The worldspace's record, its persistent cell's and the two street cells', as they are, and the two groups round those."""
    found = {}
    with open(GAME, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        def walk(at, end, above):
            while at + 24 <= end and len(found) < 4:
                size, = struct.unpack_from("<I", m, at + 4)
                if m[at:at + 4] == b"GRUP":
                    label, kind = struct.unpack_from("<II", m, at + 8)
                    if kind == 0 and m[at + 8:at + 12] == b"WRLD" or kind == 1 and label == COMMONWEALTH or kind in (4, 5):
                        walk(at + 24, at + size, above + [m[at:at + 24]])
                    at += size
                    continue
                form, = struct.unpack_from("<I", m, at + 12)
                if form in (COMMONWEALTH, PERSISTENT_CELL, STREET_CELL, SIGN_CELL):
                    found[form] = (m[at:at + 24 + size], above[2:])
                at += 24 + size
        walk(0, len(m), [])
    if found[STREET_CELL][1] != found[SIGN_CELL][1]:
        raise SystemExit("FAIL: the two street cells are not in one group")
    return (places.copied(found[COMMONWEALTH][0], ("OFST", "RNAM", "CLSZ")), places.copied(found[PERSISTENT_CELL][0]),
            {cell: places.copied(found[cell][0]) for cell in (STREET_CELL, SIGN_CELL)}, found[STREET_CELL][1])


def build():
    looks = ("OBND", "MODL", "MODT")
    bases = [renamed("DOOR", LADDER, OUR_LADDER, "PAX2Ladder", "Ladder")]
    statics = [renamed("DOOR", TRAPDOOR, OUR_HATCH, "PAX2CeilingHatch", keep=looks)] + scenery()
    cell, lasting, passing = room()
    number = CELL & 0xFFFFFF
    kids = places.children(6, CELL, places.children(8, CELL, b"".join(lasting)) + places.children(9, CELL, b"".join(passing)))
    inside = places.children(3, number // 10 % 10, cell + kids)
    inside = places.children(2, number % 10, inside)
    inside = b"GRUP" + struct.pack("<I4sIII", len(inside) + 24, b"CELL", 0, 0, 0) + inside
    world, everywhere, streets, (block, part) = commonwealth()
    garage_refs = [
        ref(LADDER_REF, OUR_LADDER, LADDER_AT, leads_to(TRAPDOOR_REF, ARRIVAL), PERSISTENT),
        ref(UPPER_REF, LADDER_STATIC, UPPER_AT, flags=PERSISTENT),
        ref(CEILING_REF, OUR_HATCH, CEILING_AT, sub("XSCL", struct.pack("<f", HATCH_SIZE)), PERSISTENT),
        ref(OUTSIDE_DOOR_REF, BLUE_DOOR, OUTSIDE_DOOR_AT, leads_to(ROOM_DOOR_REF, ROOM_LANDING), PERSISTENT), hunt.marker()] + roof_things()
    street = b"".join(streets[cell] + places.children(6, cell, places.children(9, cell, b"".join(refs))) for cell, refs in by_cell(catwalk()).items())
    outside = places.children(1, COMMONWEALTH, everywhere + places.children(6, PERSISTENT_CELL, places.children(8, PERSISTENT_CELL, b"".join(garage_refs)))
                              + places.grup(block, places.grup(part, street)))
    outside = world + outside
    outside = b"GRUP" + struct.pack("<I4sIII", len(outside) + 24, b"WRLD", 0, 0, 0) + outside
    body = group("MSWP", [swap()]) + group("CONT", containers()) + group("STAT", statics) + group("DOOR", bases) + group("NAVI", [navigation()]) + inside + outside + group("QUST", [hunt.quest(LADDER_REF)])

    def things(at, end):
        n = 0
        while at < end:
            size, = struct.unpack_from("<I", body, at + 4)
            if body[at:at + 4] == b"GRUP":
                n += 1 + things(at + 24, at + size)
                at += size
            else:
                n, at = n + 1, at + 24 + size
        if at != end:
            raise SystemExit("FAIL: a group's size is wrong")
        return n
    header = record("TES4", 0, b"".join([sub("HEDR", struct.pack("<fiI", 1.0, things(0, len(body)), 0x2000)), text("CNAM", "voodoogroves"),
                                         text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]))
    return header + body


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
