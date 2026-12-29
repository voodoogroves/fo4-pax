#!/usr/bin/env python3
"""Build PAX2.esp, a throwaway test: can we have an interior? A ladder in the garage with the power armor station in Back Bay (Commonwealth cell 0000E4A7) leads up to a
copy of a small vanilla room (RelayTowerInt06) and back. Its own plugin, only Fallout4.esm as master, nothing to do with PAX.esp. Standard library.

  python3 -I build/test/build_pax2.py OUT.esp

- Nothing vanilla outdoors is changed: the plugin holds copies of the Commonwealth's record, of its persistent cell and of two street cells, with our own
  references under them. Across the street a wide stair and a catwalk go up to a low roof, and a shack bridge from there to the roof beside the room, where a door
  will be.
- The room keeps its walls, lights and navmesh. It loses its precombined meshes (they belong to the vanilla cell's id), the relay tower's receiver and a locket.
- Its way in was a roof hatch over a stair. Here you come from below, so a trapdoor in the floor is the way out, and the hatch is only for looks.
- The navmesh's door link moves from the hatch's triangle to the trapdoor's.
Checks are in docs/collection/hunt.md. In the console: coc PAX2Office
Game-derived output: keep it out of git.
"""
import math
import mmap
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import esp  # noqa: E402
import places  # noqa: E402
from build_plugin import GAME, group, record, sub, text, u32  # noqa: E402

COMMONWEALTH, PERSISTENT_CELL = 0x0000003C, 0x00018AA2
ROOM, NAVMESH, OLD_HATCH, NAVI = 0x001B2917, 0x001B5AC3, 0x001B29E6, 0x00000FF1
LEAVE_OUT = {0x001E2303, 0x0021FC36}                     # the relay tower's receiver, a silver locket
LADDER, LADDER_STATIC, TRAPDOOR, ROOF_HATCH = 0x0001D2F9, 0x00076486, 0x00018FA9, 0x0001F65A
PERSISTENT = 0x400

OUR_LADDER, OUR_HATCH, OUR_ROOF_HATCH = 0x01000800, 0x01000801, 0x01000802       # base records
CELL, NAVM, LADDER_REF, TRAPDOOR_REF, UPPER_REF, CEILING_REF = 0x01000810, 0x01000811, 0x01000812, 0x01000813, 0x01000814, 0x01000815
FIRST_REF = 0x01000900                                   # the room's things, in the vanilla order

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
TRAPDOOR_AT = (-180.0, 330.0, 899.3, 0.0, 0.0, 0.0)
ARRIVAL = (-78.2, 363.4, 904.8, 0.0, 0.0, 4.7)           # coming up: the vanilla room's own marker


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


# Second part, square to the far roof (owner; the first try crossed both edges at 33 degrees and looked thrown there): two steps up to a wooden deck that lies on the
# low roof and juts out over the street, then a shack bridge straight across to the roof beside our room. A brick wall right of the landing (from 960) keeps the
# bridge left; the sign's stair keeps the deck beyond -828. All in the garage's directions, heights over its floor.
DECK, BRIDGE, STEPS, LEGS = 0x0003476B, 0x00082550, 0x000224FF, 0x000349F5
WALK_REFS = 0x01000840
DECK_TOP, DECK_AT, DECK_OUT = 379, -747, 778             # height; its middle line (ahead); its outer end (right). Far roof: 512, its edge at -207 ahead
BRIDGE_AT, BRIDGE_FOOT, BRIDGE_SIZE = 872, -690, 0.95    # its middle line (right), its foot (ahead). Whole, it is 30 too long


def scaled(own, what, at, size):
    return ref(own, what, at, sub("XSCL", struct.pack("<f", size)))


def bridge(own):
    x, y, z = garage(BRIDGE_AT, BRIDGE_FOOT, FLOOR + DECK_TOP + 6)[:3]
    pitch = math.atan2(516 - DECK_TOP - 6, -207 - BRIDGE_FOOT)
    s, c, sp, cp = math.sin(FACING), math.cos(FACING), math.sin(pitch), math.cos(pitch)
    side, along = (c, -s, 0.0), (s * cp, c * cp, sp)     # the model's x and y in the world; its walkable foot is at y -258, z -2
    up = (side[1] * along[2] - side[2] * along[1], side[2] * along[0] - side[0] * along[2], side[0] * along[1] - side[1] * along[0])
    at = tuple(v + BRIDGE_SIZE * (258 * a + 2 * u) for v, a, u in zip((x, y, z), along, up))
    # The game turns by z first, then y, then x, each clockwise (read from vanilla roads and tracks on slopes: 46 of 57 joints meet, 9 the other way round).
    turns = math.atan2(up[1], up[2]), math.asin(-up[0]), math.atan2(along[0], side[0]) % math.tau
    return scaled(own, BRIDGE, at + turns, BRIDGE_SIZE)


def walkway():
    top = FLOOR + DECK_TOP
    return [bridge(WALK_REFS),
            ref(WALK_REFS + 1, DECK, garage(DECK_OUT, DECK_AT, top, -90)),
            scaled(WALK_REFS + 2, DECK, garage(DECK_OUT + 137, DECK_AT, top - 2, -90), 0.99),       # the part on the roof, tucked under the first
            ref(WALK_REFS + 3, STEPS, garage(1118, DECK_AT - 81, top - 43, 90)),
            ref(WALK_REFS + 4, LEGS, garage(1000, DECK_AT, top - 6, -90)),
            ref(WALK_REFS + 5, LEGS, garage(1000, DECK_AT, top - 6 - 217, -90))]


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


def navmesh(data):
    """The room's navmesh for our cell: its cell, its door and the triangle under that door. Returns it and the triangle's number."""
    d = bytearray(data)
    version, _, world, cell, count = struct.unpack_from("<IIIII", d, 0)
    if (version, world, cell) != (15, 0, ROOM):
        raise SystemExit("FAIL: the navmesh is not laid out as expected")
    struct.pack_into("<I", d, 12, CELL)
    points = [struct.unpack_from("<3f", d, 20 + 12 * i) for i in range(count)]
    at = 20 + 12 * count
    triangles, = struct.unpack_from("<I", d, at)
    first = at + 4
    x, y, z = TRAPDOOR_AT[:3]

    def holds(i):
        a, b, c = (points[k] for k in struct.unpack_from("<3H", d, first + 21 * i))
        side = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in ((a, b), (b, c), (c, a))]
        return (min(side) >= 0 or max(side) <= 0) and abs((a[2] + b[2] + c[2]) / 3 - z) < 60
    under = [i for i in range(triangles) if holds(i)]
    if len(under) != 1:
        raise SystemExit("FAIL: %d triangles under the trapdoor" % len(under))
    end = first + 21 * triangles
    links, = struct.unpack_from("<I", d, end)
    doors, old, _, door = struct.unpack_from("<IHII", d, end + 4 + 0 * links)
    if links or doors != 1 or door != OLD_HATCH:
        raise SystemExit("FAIL: the navmesh's door is not where expected")
    for i, on in ((old, False), (under[0], True)):       # flag 0x400: a door is here
        flags, = struct.unpack_from("<H", d, first + 21 * i + 17)
        if bool(flags & 0x400) == on:
            raise SystemExit("FAIL: door flag of triangle %d is %04X" % (i, flags))
        struct.pack_into("<H", d, first + 21 * i + 17, flags ^ 0x400)
    struct.pack_into("<HII", d, end + 8, under[0], struct.unpack_from("<I", d, end + 10)[0], TRAPDOOR_REF)
    return bytes(d), under[0]


def navigation():
    """Our navmesh's line in the game's navmesh list."""
    for tag, data in vanilla("NAVI", NAVI):
        if tag == "NVMI" and struct.unpack_from("<I", data)[0] == NAVMESH:
            for old, new in ((NAVMESH, NAVM), (OLD_HATCH, TRAPDOOR_REF), (ROOM, CELL)):
                old, new = struct.pack("<I", old), struct.pack("<I", new)
                if data.count(old) != 1:
                    raise SystemExit("FAIL: navmesh list entry")
                data = data.replace(old, new)
            return record("NAVI", NAVI, sub("NVER", struct.pack("<I", 15)) + sub("NVMI", data))
    raise SystemExit("FAIL: the room's navmesh is not in the list")


def room():
    """(cell record, persistent references, temporary ones)"""
    cell, lasting, passing, inside, own = None, [], [], False, FIRST_REF
    for kind, form, fields in esp.records(str(GAME), {"CELL"}):
        if kind == "CELL":
            if inside:
                break
            inside = form == ROOM
            if inside:
                cell = record("CELL", CELL, text("EDID", "PAX2Office") + text("FULL", "Pax's Office") + b"".join(
                    sub(t, d) for t, d in fields if t not in ("EDID", "FULL", "XCRI", "XPRI", "PCMB", "VISI")), 0x80)        # 0x80: no previs, as the vanilla room
            continue
        if not inside or form in LEAVE_OUT:
            continue
        if kind == "NAVM":
            data, triangle = navmesh(dict(fields)["NVNM"])
            passing.append(record("NAVM", NAVM, b"".join(sub(t, data if t == "NVNM" else d) for t, d in fields)))
        elif kind == "REFR":
            if form == OLD_HATCH:
                passing.append(ref(own, OUR_ROOF_HATCH, struct.unpack("<6f", dict(fields)["DATA"])))
            else:
                passing.append(record("REFR", own, b"".join(sub(t, d) for t, d in fields if t != "EDID"), 0x100 if "XLIG" in dict(fields) else 0))        # the only flag in the room (read 2026-12-28)
            own += 1
        else:
            raise SystemExit("FAIL: a %s in the room" % kind)
    lasting.append(ref(TRAPDOOR_REF, TRAPDOOR, TRAPDOOR_AT, leads_to(LADDER_REF, LANDING) + sub("XNDP", struct.pack("<IHH", NAVM, triangle, 0)), PERSISTENT))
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
    statics = [renamed("DOOR", TRAPDOOR, OUR_HATCH, "PAX2CeilingHatch", keep=looks), renamed("DOOR", ROOF_HATCH, OUR_ROOF_HATCH, "PAX2RoofHatch", keep=looks)]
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
        ref(CEILING_REF, OUR_HATCH, CEILING_AT, sub("XSCL", struct.pack("<f", HATCH_SIZE)), PERSISTENT)]
    street = b"".join(streets[cell] + places.children(6, cell, places.children(9, cell, b"".join(refs))) for cell, refs in by_cell(catwalk() + walkway()).items())
    outside = places.children(1, COMMONWEALTH, everywhere + places.children(6, PERSISTENT_CELL, places.children(8, PERSISTENT_CELL, b"".join(garage_refs)))
                              + places.grup(block, places.grup(part, street)))
    outside = world + outside
    outside = b"GRUP" + struct.pack("<I4sIII", len(outside) + 24, b"WRLD", 0, 0, 0) + outside
    body = group("STAT", statics) + group("DOOR", bases) + group("NAVI", [navigation()]) + inside + outside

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
