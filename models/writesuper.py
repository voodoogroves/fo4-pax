#!/usr/bin/env python3
"""Merge a placed shield into the base game's T-45 left arm: the Super T45 left arm. Standard library.

  python3 -I writesuper.py MESHES OUT.nif SHIELD.nif
  python3 -I writesuper.py MESHES OUT_1st.nif --first       (the first-person arm: green, no shield)

MESHES is the extracted game meshes (it holds actors/powerarmor/characterassets/mods/pa_t45_larm.nif).
SHIELD.nif is what `placeshield.py --mounts --write` makes for this arm (the super mutant Heavy
Gauntlet's plate, two mount blocks, all weighted to LArm_ForeArm1 in that bone's coordinates).
The vanilla arm's blocks are kept byte for byte; the shield's shape, skin, bone data, shader and
textures are appended after them and the root node gains one child, as writeleg.py does for junk.
The output is derived from game files: keep it out of every repo.
"""
import argparse
import os
import runpy
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
shield = runpy.run_path(os.path.join(HERE, "writeshield.py"))
Nif, NODES, ints, block_of = claw["Nif"], claw["NODES"], claw["ints"], claw["block_of"]
NODE_HEAD, ROOT_MATERIAL = claw["NODE_HEAD"], claw["ROOT_MATERIAL"]
header_parts = shield["header_parts"]
ARM = "actors/powerarmor/characterassets/mods/pa_t45_larm.nif"
ARM_FIRST = "actors/powerarmor/characterassets/mods/pa_t45_larm_1st.nif"
BONE = "LArm_ForeArm1"
MATERIAL = "materials\\actors\\PowerArmor\\T45arm01.BGSM"     # the arm's own look, swapped for ours
GREEN = "materials\\PAX\\PA_T45_Super.bgsm"                      # from makegreen.py
SHAPE_REFS = NODE_HEAD + 16          # skin, shader, alpha references in the shield's shape block


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("out")
    ap.add_argument("shield", nargs="?")
    ap.add_argument("--first", action="store_true", help="the first-person arm: only the green look")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    if bool(args.shield) == args.first:
        raise SystemExit("give a shield model, or --first")
    arm = Nif(os.path.join(meshes, ARM_FIRST if args.first else ARM))
    donor = Nif(args.shield) if args.shield else None
    kinds = [b[0] for b in donor.blocks] if donor else []
    if donor and kinds[2:] != ["BSSubIndexTriShape", "BSSkin::Instance", "BSSkin::BoneData",
                     "BSLightingShaderProperty", "BSShaderTextureSet"]:
        raise SystemExit("FAIL: unexpected blocks in the shield model: %s" % kinds)
    blocks = [bytes(block_of(arm, i)) for i in range(len(arm.blocks))]
    names = [b[0] for b in arm.blocks]
    strings = list(arm.strings)
    same = [i for i, s in enumerate(strings) if s.lower() == MATERIAL.lower()]    # the case differs by file
    if len(same) != 1:
        raise SystemExit("FAIL: the arm's material name is not as expected: %s" % strings)
    strings[same[0]] = GREEN                      # only the name moves; no block changes
    kept = len(blocks)
    bone = next((i for i in range(kept) if names[i] in NODES and arm.av_object(i)[0] == BONE), None)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    first = len(blocks)
    expected = []
    if donor:
        shape, skin, data, shader, textures = (bytearray(block_of(donor, i)) for i in range(2, 7))
        struct.pack_into("<i", shape, 0, string("PAXSuperShield:0"))
        struct.pack_into("<3i", shape, SHAPE_REFS, first + 1, first + 3, -1)
        skin = ints(0, first + 2) + struct.pack("<I", 1) + ints(bone) + struct.pack("<I", 0)
        for at in (4, ROOT_MATERIAL):          # the shader's two string references
            old = struct.unpack_from("<i", shader, at)[0]
            text = donor.string(old) if old >= 0 else None
            struct.pack_into("<i", shader, at, -1 if text is None else string(text))
            expected.append(text)
        struct.pack_into("<i", shader, 40, first + 4)
        for kind, body in zip(kinds[2:], (shape, skin, data, shader, textures)):
            names.append(kind)
            blocks.append(bytes(body))

        root = blocks[0]
        at = NODE_HEAD + 4 * struct.unpack_from("<I", root, 4)[0]
        count = struct.unpack_from("<I", root, at)[0]
        if len(root) != at + 4 + 4 * count:
            raise SystemExit("the root node is not laid out as expected")
        children = struct.unpack_from("<%di" % count, root, at + 4) + (first,)
        blocks[0] = root[:at] + struct.pack("<I", len(children)) + ints(*children)

    (before, after), _ = header_parts(arm.d)
    types = list(dict.fromkeys(names))
    out = bytearray(before + struct.pack("<I", len(blocks)) + after)
    out += struct.pack("<H", len(types))
    for t in types:
        out += struct.pack("<I", len(t)) + t.encode()
    out += struct.pack("<%dH" % len(names), *(types.index(t) for t in names))
    out += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    out += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        out += struct.pack("<I", len(s)) + s.encode("latin1")
    out += struct.pack("<I", 0)                           # no groups
    for b in blocks:
        out += b
    end = arm.blocks[-1][1] + arm.blocks[-1][2]
    out += arm.d[end:]                                    # the vanilla footer
    with open(args.out, "xb") as f:
        f.write(out)

    # Read it back: vanilla blocks untouched, every string reference inside the table.
    check = Nif(args.out)
    for i in range(1, kept):
        if bytes(block_of(check, i)) != bytes(block_of(arm, i)):
            raise SystemExit("FAIL: vanilla block %d changed" % i)
    if check.strings[:len(arm.strings)] != strings[:len(arm.strings)]:
        raise SystemExit("FAIL: vanilla strings moved")
    if not donor:
        print("wrote %s, %d bytes; vanilla arm intact, green" % (args.out, len(out)))
        return
    refs = [struct.unpack_from("<i", check.d, check.blocks[first + 3][1] + a)[0] for a in (4, ROOT_MATERIAL)]
    if any(not -1 <= r < len(check.strings) for r in refs) or \
            [check.strings[r] if r >= 0 else None for r in refs] != expected:
        raise SystemExit("FAIL: shader string references wrong: %s" % refs)
    if struct.unpack_from("<i", check.d, check.blocks[first + 1][1] + 8)[0] != 1 or \
            struct.unpack_from("<i", check.d, check.blocks[first + 1][1] + 12)[0] != bone:
        raise SystemExit("FAIL: the shield's skin does not name %s" % BONE)
    print("wrote %s, %d bytes; vanilla arm intact, shield on %s (block %d); strings %s"
          % (args.out, len(out), BONE, bone, expected))


if __name__ == "__main__":
    main()
