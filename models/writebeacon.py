#!/usr/bin/env python3
"""Add an always-on light node to the T-51 power armor headlamp model. Standard library only.

  python3 -I writebeacon.py IN.nif OUT.nif INDEX [--arm | --move X,Y,Z]

IN is the base game's actors/powerarmor/characterassets/mods/pa_t51_headlamp.nif. The model keeps its own
AddOnNode121 (the helmet lamp the Pip-Boy light key switches) and gets a second BSValueNode, a copy of it with
value INDEX, as another child of its Helper node. An addon node record (ADDN) whose number is INDEX and whose
light is ours (build/test/build_beacon.py) makes the game spawn that light there, switch or no switch.
With --arm, IN is a first-person power armor arm (pa_t51_larm_1st.nif): the game draws no third-person armor in first
person, so the light goes on the arm's forearm bone node as a new value node there instead.
With --move X,Y,Z (INDEX ignored), the model's own AddOnNode121 is shifted by that much in the lamp's frame (+Y is
forward) and no second node is added: the lamp's light, whatever it is, comes from the new place.

  python3 -I writebeacon.py IN.nif OUT.nif INDEX --own X,Y,Z HELMET.nif SKELETON.nif

Pharos's own lamp: the model's one light node becomes AddOnNode<INDEX>, so our ADDN record's light is spawned and no vanilla record is
touched, and it moves to X,Y,Z in suit space (the lamp hangs on the p-Headlamp point of HELMET, on whatever bone that names: HEAD in the game's own, Chest in Pharos's).
The output is derived from game files: keep it out of every repo.
"""
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
leg = runpy.run_path(os.path.join(HERE, "writeleg.py"))
Nif, header_parts, block_of = leg["claw"]["Nif"], leg["header_parts"], leg["block_of"]


def write(nif, blocks, names, strings, out):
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
    return data


def own_lamp(src, out, index, at, helmet, skeleton):
    place = runpy.run_path(os.path.join(HERE, "writesapper.py"))["place"]
    nif = Nif(src)
    blocks = [bytes(block_of(nif, i)) for i in range(len(nif.blocks))]
    names, strings = [b[0] for b in nif.blocks], list(nif.strings)
    raw = bytes(block_of(Nif(helmet), 1))
    w, qx, qy, qz, *t = struct.unpack_from("<7f", raw, raw.index(b"p-Headlamp") + 10)
    size = next(n for n in range(1, 40) if struct.pack("<I", n) == raw[raw.index(b"p-Headlamp") - 8 - n:raw.index(b"p-Headlamp") - 4 - n])
    bone = raw[raw.index(b"p-Headlamp") - 4 - size:raw.index(b"p-Headlamp") - 4].decode()
    turn = ((1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * w), 2 * (qx * qz + qy * w)),
            (2 * (qx * qy + qz * w), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * w)),
            (2 * (qx * qz - qy * w), 2 * (qy * qz + qx * w), 1 - 2 * (qx * qx + qy * qy)))
    head = place["to_bone"](place["skeleton"](skeleton)[bone], at)
    want = tuple(sum(turn[r][c] * (head[r] - t[r]) for r in range(3)) for c in range(3))      # in the lamp's frame
    node = next(i for i, n in enumerate(names) if n == "BSValueNode" and strings[struct.unpack_from("<i", blocks[i])[0]] == "AddOnNode121")
    parent = next(i for i, n in enumerate(names) if n == "NiNode" and struct.pack("<Ii", 1, node) in blocks[i])
    if any(abs(a - b) > 2e-3 for a, b in zip(struct.unpack_from("<9f", blocks[parent], 28), (1, 0, 0, 0, 1, 0, 0, 0, 1))):
        raise SystemExit("FAIL: the node that holds the lamp's light is turned")      # upright: the places simply add up
    low = place["to_bone"](place["skeleton"](skeleton)[bone], (at[0], at[1], at[2] - 1.0))      # the light points along its node's own X: straight down
    down = tuple(sum(turn[r][c] * (low[r] - head[r]) for r in range(3)) for c in range(3))
    size = sum(x * x for x in down) ** 0.5
    down = tuple(x / size for x in down)
    side = (1.0, 0.0, 0.0) if abs(down[0]) < 0.9 else (0.0, 1.0, 0.0)
    along = sum(a * b for a, b in zip(side, down))
    side = tuple(a - along * b for a, b in zip(side, down))
    size = sum(x * x for x in side) ** 0.5
    side = tuple(x / size for x in side)
    third = (down[1] * side[2] - down[2] * side[1], down[2] * side[0] - down[0] * side[2], down[0] * side[1] - down[1] * side[0])
    base = struct.unpack_from("<3f", blocks[parent], 16) if strings[struct.unpack_from("<i", blocks[parent])[0]] == "Helper" else (0.0, 0.0, 0.0)
    was = struct.unpack_from("<3f", blocks[node], 16)
    new = bytearray(blocks[node])
    strings.append("AddOnNode%d" % index)
    struct.pack_into("<i", new, 0, len(strings) - 1)
    struct.pack_into("<3f", new, 16, *(want[k] - base[k] for k in range(3)))
    struct.pack_into("<9f", new, 28, *(axis[r] for r in range(3) for axis in (down, side, third)))
    struct.pack_into("<I", new, len(new) - 5, index)
    blocks[node] = bytes(new)
    shapes = list(nif.shapes())                              # the lamp's own housing shows nothing: it would stick out of the diver helmet, and the lantern is the lamp now
    chop = runpy.run_path(os.path.join(HERE, "writesentry.py"))["chop"]
    for n, shape in enumerate(shapes):
        chop(blocks, names, shape, range(len(shape["tris"])), which=n)
    write(nif, blocks, names, strings, out)
    check = Nif(out)
    if any(len(set(t)) > 1 for q in check.shapes() for t in q["tris"]):
        raise SystemExit("FAIL: the lamp's housing still shows")
    found = [(check.string(struct.unpack_from("<i", check.d, o)[0]), struct.unpack_from("<I", check.d, o + s - 5)[0]) for (k, o, s) in check.blocks if k == "BSValueNode"]
    if found != [("AddOnNode%d" % index, index)]:
        raise SystemExit("FAIL: reads back as %r" % found)
    print("wrote %s; %r; hangs on %s; light moved %r in the lamp's frame" % (out, found, bone, tuple(round(want[k] - base[k] - was[k], 1) for k in range(3))))


def main():
    if len(sys.argv) == 8 and sys.argv[4] == "--own":
        return own_lamp(sys.argv[1], sys.argv[2], int(sys.argv[3]), tuple(float(x) for x in sys.argv[5].split(",")), sys.argv[6], sys.argv[7])
    if len(sys.argv) not in (4, 5, 6):
        sys.exit(__doc__)
    src, out, index = sys.argv[1], sys.argv[2], int(sys.argv[3])
    arm = len(sys.argv) == 5 and sys.argv[4] == "--arm"
    move = tuple(float(x) for x in sys.argv[5].split(",")) if len(sys.argv) == 6 and sys.argv[4] == "--move" else None
    nif = Nif(src)
    blocks = [bytes(block_of(nif, i)) for i in range(len(nif.blocks))]
    names = [b[0] for b in nif.blocks]
    strings = list(nif.strings)
    if arm:
        bone = next(i for i, n in enumerate(names) if n == "NiNode" and strings[struct.unpack_from("<i", blocks[i])[0]].endswith("_ForeArm1"))
        count = struct.unpack_from("<I", blocks[bone], len(blocks[bone]) - 4)[0]
        if count != 0:
            raise SystemExit("FAIL: the forearm node has children")
        strings.append("AddOnNode%d" % index)
        value = struct.pack("<iIiI", len(strings) - 1, 0, -1, 14) + struct.pack("<3f", 0, 0, 0) \
            + struct.pack("<9f", 1, 0, 0, 0, 1, 0, 0, 0, 1) + struct.pack("<fiI", 1.0, -1, 0) + struct.pack("<IB", index, 0)
        blocks.append(value)
        names.append("BSValueNode")
        blocks[bone] = blocks[bone][:-4] + struct.pack("<Ii", 1, len(blocks) - 1)
        write(nif, blocks, names, strings, out)
        check = Nif(out)
        found = [(check.string(struct.unpack_from("<i", check.d, o)[0]), struct.unpack_from("<I", check.d, o + s - 5)[0])
                 for (t, o, s) in check.blocks if t == "BSValueNode"]
        if found != [("AddOnNode%d" % index, index)]:
            raise SystemExit("FAIL: reads back as %r" % found)
        print("wrote %s; value nodes %r" % (out, found))
        return
    node = next(i for i, n in enumerate(names) if n == "BSValueNode" and strings[struct.unpack_from("<i", blocks[i])[0]] == "AddOnNode121")
    if move:
        old = struct.unpack_from("<3f", blocks[node], 16)
        blocks[node] = blocks[node][:16] + struct.pack("<3f", *(old[k] + move[k] for k in range(3))) + blocks[node][28:]
        write(nif, blocks, names, strings, out)
        print("wrote %s; AddOnNode121 moved from %r to %r" % (out, tuple(round(x, 2) for x in old), tuple(round(old[k] + move[k], 2) for k in range(3))))
        return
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
    data = write(nif, blocks, names, strings, out)
    check = Nif(out)
    found = [(check.string(struct.unpack_from("<i", check.d, o)[0]), struct.unpack_from("<I", check.d, o + s - 5)[0])
             for (t, o, s) in check.blocks if t == "BSValueNode"]
    if found != [("AddOnNode121", 121), ("AddOnNode%d" % index, index)]:
        raise SystemExit("FAIL: reads back as %r" % found)
    print("wrote %s, %d bytes; value nodes %r" % (out, len(data), found))


if __name__ == "__main__":
    main()
