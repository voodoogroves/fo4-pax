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

PERSISTENT = 0x400
NO_RESPAWN = 0x40000000                                  # once taken, gone for good
COMMONWEALTH = 0x0000003C
PERSISTENT_CELL = 0x00018AA2                             # the Commonwealth's: what must exist wherever the player is, such as a door that leads somewhere
FAR_HARBOR = 0x02000B0F                                  # 01000B0F in its own file, where 01 is itself; in ours it is the third master (`far_harbor`)
NUKA_WORLD = 0x0100290F                                  # the outdoor map; the market and the amphitheater are worlds of their own that repeat the same streets
NAMES = {COMMONWEALTH: "Commonwealth", NUKA_WORLD: "Nuka-World", FAR_HARBOR: "The Island"}                   # the base game keeps names in a separate file, which our plugin does not have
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
    0x02000BDE: [(0x03000C6E, PHAROS_TAPE, 56297.0, 32004.0, 576.4, 1.2)],            # FarHarborExt02, the pier where the boat arrives: the crate by the netted barrels (1015540 in
                                                                                      # DLCCoast.esm, boards and collision both at 576; owner's pick), at its open end. Its first place, 0x03000C5A
                                                                                      # on the barge by Kingsport Lighthouse, is retired: another map, so another id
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


# Fields of a Far Harbor worldspace or cell that hold ids: the first one's place and the step to the next. The rest hold none.
HOLDS_IDS = {**dict.fromkeys(("XLCN", "CNAM", "NAM2", "NAM3", "ZNAM", "LTMP", "XCLR", "XPRI", "RVIS"), (0, 1)), "XCRI": (2, 2)}
HOLDS_NONE = {"EDID", "MHDT", "FULL", "NAM4", "DNAM", "ICON", "MNAM", "ONAM", "NAMA", "DATA", "NAM0", "NAM9", "XWEM", "WLEV", "VISI", "PCMB", "XCLC", "XCLW"}


def far_harbor(form):
    """An id as our plugin reads it: Far Harbor is 01 in its own file and 02, the third master, in ours."""
    top = form >> 24
    if top > 1:
        raise SystemExit("FAIL: %08X is not an id of DLCCoast.esm's" % form)
    return form + (top << 24)


def from_far_harbor(rec):
    """A worldspace's or cell's record from DLCCoast.esm with every id in it turned into ours. A field nobody has looked at stops the build."""
    flags, form = struct.unpack_from("<II", rec, 8)
    data, out = rec[24:], []
    if flags & 0x40000:
        data, flags = zlib.decompress(data[4:]), flags & ~0x40000
    for tag, d in esp.subs(data):
        if tag in ("OFST", "RNAM", "CLSZ"):              # a worldspace's lookup tables, which `copied` leaves out anyway
            continue
        if tag in HOLDS_IDS:
            ids = list(struct.unpack("<%dI" % (len(d) // 4), d))
            start, step = HOLDS_IDS[tag]
            if tag == "XCRI":                            # the combined meshes: how many, how many numbers after them, the meshes' hashes, then pairs of a reference and its mesh
                meshes = set(ids[2:2 + ids[0]])
                start += ids[0]
                if len(ids) != start + ids[1] or not set(ids[start + 1::2]) <= meshes:
                    raise SystemExit("FAIL: %08X's list of combined references is not laid out as expected" % form)
            ids[start::step] = [far_harbor(i) for i in ids[start::step]]
            d = struct.pack("<%dI" % len(ids), *ids)
        elif tag not in HOLDS_NONE:
            raise SystemExit("FAIL: %08X has a %s: does it hold ids?" % (form, tag))
        if len(d) > 0xFFFF:
            raise SystemExit("FAIL: %08X has an oversize field" % form)
        out.append(sub(tag, d))
    data = b"".join(out)
    return rec[:4] + struct.pack("<III", len(data), flags, far_harbor(form)) + rec[16:24] + data


def stamped(cell, rec):
    """The cell with the visibility date from VISIBILITY, if it has one there."""
    if cell not in VISIBILITY:
        return rec
    at = rec.index(b"VISI\x02\x00") + 6
    return rec[:at] + VISIBILITY[cell] + rec[at + 2:]


def groups(others):
    """(bytes, how many records and groups they hold): the top groups for the cells in PLACES and in others, {cell: references already made} (build/paxsplace.py)."""
    wanted = set(PLACES) | set(others)
    found = {}                                           # cell: (the groups round it, outermost first; its worldspace's record; its own)
    for path in (GAME, GAME.with_name("DLCNukaWorld.esm"), GAME.with_name("DLCCoast.esm")):      # our masters: the first two's ids read the same in our plugin
        coast = path.name == "DLCCoast.esm"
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
                    elif coast and m[at:at + 4] == b"CELL":
                        if form >> 24 and far_harbor(form) in PLACES:      # only its own cells: its copies of the base game's are not for us
                            heads = [head[:8] + struct.pack("<I", far_harbor(struct.unpack_from("<I", head, 8)[0])) + head[12:] if head[12:16] == struct.pack("<I", 1) else head
                                     for head in above]     # the worldspace's group is labelled with its id
                            found[far_harbor(form)] = (heads, from_far_harbor(m[world[0]:world[0] + 24 + world[1]]), from_far_harbor(m[at:at + 24 + size]))
                    elif m[at:at + 4] == b"CELL" and form in wanted and form not in found:      # the base game's own, not a DLC's copy of it
                        found[form] = (above, m[world[0]:world[0] + 24 + world[1]] if world else None, m[at:at + 24 + size])
                    at += 24 + size
            walk(0, len(m), [], None)
    if set(found) != wanted:
        raise SystemExit("FAIL: cells not found: %s" % ["%X" % c for c in wanted - set(found)])
    ids = [row[0] for rows in PLACES.values() for row in rows] + [struct.unpack_from("<I", ref, 12)[0] for refs in others.values() for ref in refs]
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
                            for own, what, x, y, z, turn in PLACES.get(cell, ())] + others.get(cell, [])
                    lasting = [ref for ref in refs if struct.unpack_from("<I", ref, 8)[0] & PERSISTENT]
                    passing = [ref for ref in refs if ref not in lasting]
                    kids = [children(kind, cell, b"".join(some)) for kind, some in ((8, lasting), (9, passing)) if some]
                    out += [stamped(cell, copied(found[cell][2])), children(6, cell, b"".join(kids))]
                    count += 2 + len(kids) + len(refs)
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
    return nest(sorted(wanted, key=lambda cell: (cell != PERSISTENT_CELL, cell)), 0)       # the persistent cell stands before the blocks
