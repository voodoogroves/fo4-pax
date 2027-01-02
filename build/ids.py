"""The id check every plugin build runs (build_plugin.py): stops on a repeated id, one outside what a light plugin may hold, or one outside its set's block.

BLOCKS: by the start of a record's editor id, the ranges its set may use. They are the ranges reserved in build/MAP.md; when a set gets a new block there, add it here.
Records without an editor id (things placed in the world) and our shared records are only checked for the first two.
"""
import struct

OURS = 0x04                                                # our records' high byte: one more than the number of masters, counted from 0
LOWEST, HIGHEST = 0x800, 0xFFF                             # what a light plugin can hold
REPAIRS = (0xAC0, 0xAFF)
BLOCKS = {
    "PAXSuper": ((0x8C0, 0x8EE), (0xA72, 0xA73)),
    "PAXCherry": ((0x900, 0x921), (0x9DD, 0x9DD), (0xA80, 0xA90)),
    "PAXBearOwl": ((0x922, 0x950), (0xA74, 0xA76), (0xA96, 0xAA0)),
    "PAXSapper": ((0x955, 0x958), (0x9E0, 0xA1F)),
    "PAXWhisp": ((0x959, 0x98F), (0x9D8, 0x9DC), (0xA77, 0xA7A), (0xF00, 0xF1F)),
    "PAXSentry": ((0x990, 0x9B2), (0xA60, 0xA62), (0xA6B, 0xA71)),
    "PAXBerserker": ((0x9B3, 0x9D5), (0xA63, 0xA6A)),
    "PAXPharos": ((0xA20, 0xA5F),),
    "PAXJuggernaut": ((0xB00, 0xB5F),),
    "PAXMaterial": ((0xB60, 0xB6A),),
    "PAXKaiju": ((0xB80, 0xBFF),),
    "PAXTraining": ((0xC00, 0xC8F),),
}


def found(data):
    """(type, form id, editor id) of every record of ours in a finished plugin. None of ours is compressed."""
    out = []

    def walk(at, end):
        while at < end:
            tag, size = data[at:at + 4], struct.unpack_from("<I", data, at + 4)[0]
            if tag == b"GRUP":
                walk(at + 24, at + size)
                at += size
                continue
            form, body = struct.unpack_from("<I", data, at + 12)[0], data[at + 24:at + 24 + size]
            name = body[6:body.index(b"\0", 6)].decode("latin1") if body[:4] == b"EDID" else ""
            out.append((tag.decode(), form, name))
            at += 24 + size
    walk(24 + struct.unpack_from("<I", data, 4)[0], len(data))
    return out


def check(data):
    """Stops the build with every problem listed."""
    seen, bad = {}, []
    for tag, form, name in found(data):
        if form in seen:
            bad.append("%08X is both %s and %s" % (form, seen[form], name or tag))
        seen[form] = name or tag
        if form >> 24 < OURS:
            continue                                       # a vanilla record we override: a cell, the worldspace, the power armor race
        low = form & 0xFFFFFF
        if form >> 24 > OURS or not LOWEST <= low <= HIGHEST:
            bad.append("%08X %s is outside %03X to %03X" % (form, name or tag, LOWEST, HIGHEST))
        block = next((BLOCKS[start] for start in BLOCKS if name.startswith(start)), None)
        if name.endswith("Repair") and block:
            block += (REPAIRS,)
        if block and not any(a <= low <= b for a, b in block):
            bad.append("%08X %s is outside its set's block" % (form, name))
    if bad:
        raise SystemExit("FAIL: record ids\n  " + "\n  ".join(bad))
