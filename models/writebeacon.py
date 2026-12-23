#!/usr/bin/env python3
"""Add an always-on light node to the T-51 power armor headlamp model. Standard library only.

  python3 -I writebeacon.py IN.nif OUT.nif INDEX

IN is the base game's actors/powerarmor/characterassets/mods/pa_t51_headlamp.nif. The model keeps its own
AddOnNode121 (the helmet lamp the Pip-Boy light key switches) and gets a second BSValueNode, a copy of it with
value INDEX, as another child of its Helper node. An addon node record (ADDN) whose number is INDEX and whose
light is ours (build/test/build_beacon.py) makes the game spawn that light there, switch or no switch.
The output is derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
Nif, header_parts, block_of = leg["claw"]["Nif"], leg["header_parts"], leg["block_of"]


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src, out, index = sys.argv[1], sys.argv[2], int(sys.argv[3])
    nif = Nif(src)
    blocks = [bytes(block_of(nif, i)) for i in range(len(nif.blocks))]
    names = [b[0] for b in nif.blocks]
    strings = list(nif.strings)
    node = next(i for i, n in enumerate(names) if n == "BSValueNode" and strings[struct.unpack_from("<i", blocks[i])[0]] == "AddOnNode121")
    helper = next(i for i, n in enumerate(names) if n == "NiNode" and strings[struct.unpack_from("<i", blocks[i])[0]] == "Helper")
    if struct.unpack_from("<I", blocks[node], len(blocks[node]) - 5)[0] != 121 or len(blocks[node]) != 81:
        raise SystemExit("FAIL: the lamp's value node is not laid out as expected")
    count = struct.unpack_from("<I", blocks[helper], len(blocks[helper]) - 4 - 4 * 1)[0]
    if count != 1 or struct.unpack_from("<i", blocks[helper], len(blocks[helper]) - 4)[0] != node:
        raise SystemExit("FAIL: the Helper node does not hold only the lamp node")
    strings.append("AddOnNode%d" % index)
    new = bytearray(blocks[node])
    struct.pack_into("<i", new, 0, len(strings) - 1)
    struct.pack_into("<I", new, len(new) - 5, index)
    blocks.append(bytes(new))
    names.append("BSValueNode")
    blocks[helper] = blocks[helper][:-8] + struct.pack("<Iii", 2, node, len(blocks) - 1)
    (before, after), _ = header_parts(nif.d)
    types = list(dict.fromkeys(names))
    data = bytearray(before + struct.pack("<I", len(blocks)) + after)
    data += struct.pack("<H", len(types))
    for t in types:
        data += struct.pack("<I", len(t)) + t.encode()
    data += struct.pack("<%dH" % len(names), *(types.index(t) for t in names))
    data += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    data += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        data += struct.pack("<I", len(s)) + s.encode("latin1")
    data += struct.pack("<I", 0)
    for b in blocks:
        data += b
    data += nif.d[nif.blocks[-1][1] + nif.blocks[-1][2]:]
    with open(out, "xb") as f:
        f.write(data)
    check = Nif(out)
    found = [(check.string(struct.unpack_from("<i", check.d, o)[0]), struct.unpack_from("<I", check.d, o + s - 5)[0])
             for (t, o, s) in check.blocks if t == "BSValueNode"]
    if found != [("AddOnNode121", 121), ("AddOnNode%d" % index, index)]:
        raise SystemExit("FAIL: reads back as %r" % found)
    print("wrote %s, %d bytes; value nodes %r" % (out, len(data), found))


if __name__ == "__main__":
    main()
