"""Where our things lie in the world: the suit tapes and what goes with them. Imported by build_plugin.build().

To put something in a vanilla cell the plugin must hold a copy of that cell's record (and, outdoors, of the worldspace's), with our new references under it.
The copies are the base game's own bytes: no vanilla reference is touched, so the cell's precombined meshes and visibility stay valid (proven for a light
plugin in fo4-regalia-of-mystery; Alexandria, fo4-world-placement). Every cell here is listed in docs/compatibility.md.
Positions: stand on the spot and type "player.getpos x", "y", "z". Loose things drop onto what is under them, so give the height of the surface or a little more. **The tapes do not drop:** PAX:SuitTape pins each one exactly here, so no blast moves
it, and its height must be the surface's own (measured on the vanilla models, **times the reference's XSCL scale**). **Measure the collision too (`models/collision.py`):**
where it is above the visible surface it covers the tape, which can then be seen but not taken. On a slope give all three angles: x = -(rise per unit north), y = rise per unit east.
Ids: 0x03000C51 on, never reused. **A placed thing keeps its id when it moves;** in a save that has already seen it, it may stay where it was.
"""
import mmap
import struct
import zlib

import esp
import supert45
from build_plugin import GAME, record, sub, text, u32

NO_RESPAWN = 0x40000000                                  # once taken, gone for good
COMMONWEALTH = 0x0000003C
NUKA_WORLD = 0x0100290F                                  # the outdoor map; the market and the amphitheater are worlds of their own that repeat the same streets
NAMES = {COMMONWEALTH: "Commonwealth", NUKA_WORLD: "Nuka-World"}                   # the base game keeps names in a separate file, which our plugin does not have
BULWARK_TAPE, BERSERKER_TAPE, SUPER_TAPE, CHERRY_TAPE, POUNCER_TAPE, WHISPERER_TAPE, SCRAPPY_TAPE, SAPPER_TAPE, PHAROS_TAPE, TRAINING_TAPE = (
    0x03000C42, 0x03000C43, 0x03000C44, 0x03000C45, 0x03000C46, 0x03000C47, 0x03000C48, 0x03000C49, 0x03000C4A, 0x03000C50)
DESK, FLOOR = 1222.0, 1164.0                             # heights in Weston's rooftop control room

# The date of a cell's visibility data where a DLC ships newer data for a base game cell (its .uvd file and its own copy of the cell; nothing else in the copy differs).
# An older date than the file's could switch that data off there.
VISIBILITY = {0x0000E438: b"\x62\x20", 0x0000E01F: b"\xad\x20"}      # DLCRobot.esm, DLCCoast.esm

# cell: [(our id, what, x, y, z, turn in radians, or all three angles on a tilted surface)]
PLACES = {
    0x0000E431: [                                        # WestonWaterTreatmentExt02: the control room on the roof (owner: "on the roof"). Four of the suit's six super mutant pieces:
                                                         # the game itself has the heavy gauntlets (-62678, -363, 623) and the bladed helmet (-59496, -1988, 668) at Weston
        (0x03000C51, SUPER_TAPE, -64166.0, -1022.0, 1220.5, 1.2),
        (0x03000C52, supert45.SM_HELMET, -64168.0, -978.0, DESK + 1, 0.4),
        (0x03000C53, supert45.HEAVY_ARMOR, -64072.0, -1010.0, FLOOR, 2.4),
        (0x03000C54, supert45.CHAINS, -64062.0, -1100.0, FLOOR, 0.0),
        (0x03000C55, supert45.CAGE_HELMET, -64000.0, -1062.0, FLOOR, 5.2),
    ],
    0x0000DD0E: [(0x03000C56, SCRAPPY_TAPE, -14322.0, 97869.0, 5057.7, (-0.07, -0.006, 2.791))],     # the overpass by Outpost Zimonja: in the green trailer, on the lone crate (1D5D12; owner's pick), on its
                                                                                      # raised batten: elsewhere on the lid the crate's collision covers the tape and it cannot be taken (played)
    0x0000E438: [(0x03000C57, BULWARK_TAPE, -91221.0, -3195.0, 6288.2, 1.2)],         # the camp by the tank at Fort Hagen: on the wheeled cart (20DB1D), beside the lantern (owner's pick)
    0x0000E173: [(0x03000C58, BERSERKER_TAPE, 10152.0, -41060.0, 1264.6, 0.5)],       # the Red Rocket by Big John's Salvage, garage: the metal shelf's (13AB7C) lowest board (owner's pick)
    0x010033A4: [(0x03000C5F, WHISPERER_TAPE, -36492.0, -39590.0, 584.2, 0.9)],       # DLC04GrandchesterMansionEXT, the back porch: the corner left of the door (floor 101FD5B; owner's pick). Its
                                                                                      # first place, 0x03000C59 at the Museum of Witchcraft, is retired: another map, so another id
    0x0000DA79: [(0x03000C5A, PHAROS_TAPE, 87238.0, 54720.0, 507.3, (-0.105, -0.118, 4.726))],      # the wrecked barge down the coast from Kingsport Lighthouse: the small crate (1B59C1; owner's pick)
    0x0000E246: [(0x03000C5B, CHERRY_TAPE, 35239.9, -72257.5, 782.6, (0.102, 0.15, 1.0))],          # AtomCatsGarageExt: the walkway under the Cherry Bomb car billboard (52289; owner's pick), where the
                                                                                      # collision meets the boards; 16 units west it covered the tape
    0x0000DD16: [(0x03000C6D, TRAINING_TAPE, -46830.0, 95948.6, 7983.6, (-0.36, -0.27, 0.785))],     # POIMilitaryMC04, the crashed vertibird by USAF Olivia: on the seat (part of the wreck, 1531A1, and
                                                                                      # tilted as it is), by its back edge, where the cloth sags least below its collision (owner's pick). Its first
                                                                                      # place, 0x03000C5C in the Cambridge police garage, is retired: that area changes with quests
    0x0000E01F: [(0x03000C5D, SAPPER_TAPE, 4556.0, 3961.0, 624.3, 0.5)],             # TiconderogaStationExt, the lobby: on the floor beside the suitcase (1FFF1; owner's pick)
    0x01003197: [(0x03000C5E, POUNCER_TAPE, -1402.0, -19944.0, 517.2, 0.9)],         # NukaWorldNukaTownUSAGate01, outside the market near the Pack: on the table (1029FE0) between the tray
                                                                                      # and the basket (owner's pick)
}


def grup(head, body):
    """A group with a vanilla group's own label, kind and stamps, round our content."""
    return b"GRUP" + struct.pack("<I", len(body) + 24) + head[8:24] + body


def children(kind, label, body):
    return b"GRUP" + struct.pack("<IIIII", len(body) + 24, label, kind, 0, 0) + body


def copied(rec, drop=()):
    """A vanilla record as it is, uncompressed, without the fields in drop, and with its name written out."""
    flags, form = struct.unpack_from("<II", rec, 8)
    data = rec[24:]
    if flags & 0x40000:
        data, flags = zlib.decompress(data[4:]), flags & ~0x40000
    names = [d for t, d in esp.subs(data) if t == "FULL"]
    if drop or names:
        if names and form not in NAMES:
            raise SystemExit("FAIL: %08X has a name: add it to NAMES" % form)
        fields = [(t, d) for t, d in esp.subs(data) if t not in drop]
        if any(len(d) > 0xFFFF for _, d in fields):
            raise SystemExit("FAIL: %08X has an oversize field" % form)
        data = b"".join(text(t, NAMES[form]) if t == "FULL" else sub(t, d) for t, d in fields)
    return rec[:4] + struct.pack("<II", len(data), flags) + rec[12:24] + data


def stamped(cell, rec):
    """The cell with the visibility date from VISIBILITY, if it has one there."""
    if cell not in VISIBILITY:
        return rec
    at = rec.index(b"VISI\x02\x00") + 6
    return rec[:at] + VISIBILITY[cell] + rec[at + 2:]


def groups():
    """(bytes, how many records and groups they hold): the top groups for the cells in PLACES."""
    found = {}                                           # cell: (the groups round it, outermost first; its worldspace's record; its own)
    for path in (GAME, GAME.with_name("DLCNukaWorld.esm")):      # our first two masters, in this order, so their ids read the same in our plugin
        with open(path, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            def walk(at, end, above, world):
                while at + 24 <= end:
                    size, = struct.unpack_from("<I", m, at + 4)
                    if m[at:at + 4] == b"GRUP":
                        kind, = struct.unpack_from("<I", m, at + 12)
                        if kind not in (6, 8, 9, 10) and (kind or m[at + 8:at + 12] in (b"CELL", b"WRLD")):      # not into a cell's own content
                            walk(at + 24, at + size, above + [m[at:at + 24]], world)
                        at += size
                        continue
                    form, = struct.unpack_from("<I", m, at + 12)
                    if m[at:at + 4] == b"WRLD":
                        world = (at, size)
                    elif m[at:at + 4] == b"CELL" and form in PLACES:
                        found[form] = (above, m[world[0]:world[0] + 24 + world[1]] if world else None, m[at:at + 24 + size])
                    at += 24 + size
            walk(0, len(m), [], None)
    if set(found) != set(PLACES):
        raise SystemExit("FAIL: cells not found: %s" % ["%X" % c for c in set(PLACES) - set(found)])
    ids = [row[0] for rows in PLACES.values() for row in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit("FAIL: a placed id is used twice")

    def nest(cells, depth):
        """The cells that share the groups down to this depth, inside the rest of their groups."""
        out, count, by = [], 0, {}
        for cell in cells:
            above = found[cell][0]
            by.setdefault(above[depth][8:16] if depth < len(above) else None, []).append(cell)      # by label and kind: the two masters' groups differ in size and stamps
        for key, inside in by.items():
            if key is None:
                for cell in inside:
                    refs = [record("REFR", own, b"".join([u32("NAME", what), sub("DATA", struct.pack("<6f", x, y, z, *(turn if isinstance(turn, tuple) else (0, 0, turn))))]), NO_RESPAWN)
                            for own, what, x, y, z, turn in PLACES[cell]]
                    out += [stamped(cell, copied(found[cell][2])), children(6, cell, children(9, cell, b"".join(refs)))]
                    count += 3 + len(refs)
                continue
            head = found[inside[0]][0][depth]
            if depth == 0 and head[8:12] == b"WRLD":     # each worldspace's record, then its cells; its lookup tables are left out, as xEdit does
                body, n = b"", 0
                for world in dict.fromkeys(found[cell][1] for cell in inside):
                    more, m = nest([cell for cell in inside if found[cell][1] == world], depth + 1)
                    body, n = body + copied(world, ("OFST", "RNAM", "CLSZ")) + more, n + 1 + m
            else:
                body, n = nest(inside, depth + 1)
            out.append(grup(head, body))
            count += 1 + n
        return b"".join(out), count
    return nest(sorted(PLACES), 0)
