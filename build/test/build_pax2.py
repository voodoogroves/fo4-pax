#!/usr/bin/env python3
"""Build PAX2.esp, a throwaway test: can we have an interior? A ladder in the garage with the power armor station in Back Bay (Commonwealth cell 0000E4A7) leads up to a
copy of a small vanilla room (RelayTowerInt06) and back. Its own plugin, only Fallout4.esm as master, nothing to do with PAX.esp. Standard library.

  python3 -I build/test/build_pax2.py OUT.esp

- Nothing vanilla outdoors is changed: the plugin holds copies of the Commonwealth's record, of its persistent cell and of the street's cell, with our own
  references under them. Across the street a fire escape goes up to a low roof, the first part of a way over the roofs to a door into the room.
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
STAIR_REFS = 0x01000820                                  # and up, in the order of stair()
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


# The way over the roofs, first part: a fire escape up the low building across the street (the one with the parking meters; Commonwealth cell 0000E4A8, Fens
# Bank's). In the wall's own directions: x along it (north, down the stair), y negative out over the sidewalk. The wall pieces and the kit share one turn.
STREET_CELL = 0x0000E4A8
WALL, WALL_TURN = (-8890.562, -16946.139), 4.761         # vanilla wall piece 00113EF1; the building's corner is at x -128
ROOF, OUT = 1444.2, -16.0                                # the roof's height; the kit stands this much farther out, so the roof's edge (to -49) is not over the steps
FLIGHT, PLATFORM, CAP_LEFT, SUPPORT = 0x001234A3, 0x00122E8B, 0x00122E8E, 0x001451CA


def stair():
    """The landing at roof height, one flight (256 down), and a second one below it that is mostly under the sidewalk: only its first 72 units show."""
    s, c = math.sin(WALL_TURN), math.cos(WALL_TURN)
    pieces = [(PLATFORM, 0, 0), (SUPPORT, 0, 0), (CAP_LEFT, -128, 0), (FLIGHT, 0, 0), (FLIGHT, 256, -256)]
    return [ref(STAIR_REFS + i, what, (WALL[0] + x * c + OUT * s, WALL[1] - x * s + OUT * c, ROOF + z, 0.0, 0.0, WALL_TURN)) for i, (what, x, z) in enumerate(pieces)]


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
    """The worldspace's record, its persistent cell's and the street cell's, as they are, and the two groups round the street cell."""
    found = {}
    with open(GAME, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        def walk(at, end, above):
            while at + 24 <= end and len(found) < 3:
                size, = struct.unpack_from("<I", m, at + 4)
                if m[at:at + 4] == b"GRUP":
                    label, kind = struct.unpack_from("<II", m, at + 8)
                    if kind == 0 and m[at + 8:at + 12] == b"WRLD" or kind == 1 and label == COMMONWEALTH or kind in (4, 5):
                        walk(at + 24, at + size, above + [m[at:at + 24]])
                    at += size
                    continue
                form, = struct.unpack_from("<I", m, at + 12)
                if form in (COMMONWEALTH, PERSISTENT_CELL, STREET_CELL):
                    found[form] = (m[at:at + 24 + size], above[2:])
                at += 24 + size
        walk(0, len(m), [])
    return (places.copied(found[COMMONWEALTH][0], ("OFST", "RNAM", "CLSZ")), places.copied(found[PERSISTENT_CELL][0]),
            places.copied(found[STREET_CELL][0]), found[STREET_CELL][1])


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
    world, everywhere, street, (block, part) = commonwealth()
    garage_refs = [
        ref(LADDER_REF, OUR_LADDER, LADDER_AT, leads_to(TRAPDOOR_REF, ARRIVAL), PERSISTENT),
        ref(UPPER_REF, LADDER_STATIC, UPPER_AT, flags=PERSISTENT),
        ref(CEILING_REF, OUR_HATCH, CEILING_AT, sub("XSCL", struct.pack("<f", HATCH_SIZE)), PERSISTENT)]
    outside = places.children(1, COMMONWEALTH, everywhere + places.children(6, PERSISTENT_CELL, places.children(8, PERSISTENT_CELL, b"".join(garage_refs)))
                              + places.grup(block, places.grup(part, street + places.children(6, STREET_CELL, places.children(9, STREET_CELL, b"".join(stair()))))))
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
