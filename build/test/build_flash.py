#!/usr/bin/env python3
"""Build PAX.esp with Pharos's flash and sensors in it: the whole normal plugin, build/pharos.py's records, and stand-in pieces:
a torso with the launchers and the beacon that wears the flash (and a second one with short launch tubes, to compare), a plain T-51 left arm that wears Recon Sensors, and a plain T-51 helmet whose lamp is the beacon's light. Each costs 1 steel on the PAX tab. Game-derived output: keep it out of git.
In PAX itself, so there is no second test mod to tick. The pieces hold the ids the real ones will keep.

  python3 -I build/test/build_flash.py OUT.esp
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_plugin  # noqa: E402
import pharos  # noqa: E402
from build_plugin import CHEMLAB, PAX_CATEGORY, STEEL, naming, record, sub, text, u32  # noqa: E402
from cherrybomb import vanilla  # noqa: E402

NAMING = 0x02000A34
# vanilla piece, our piece, recipe, editor id, name, what it says, worn enchantment, (vanilla mod, ours) swapped in its default mods
PIECES = ((0x140C51, 0x02000A30, 0x02000A31, "PAXPharosTorso", "Pharos Torso", "TEST: a block or a gun bash fires two flashbangs that stagger enemies.",
           pharos.FLASH_ENCH, (pharos.T51_TORSO, pharos.TORSO_MOD)),
          (0x140C4C, 0x02000A32, 0x02000A33, "PAXPharosArmLeft", "Pharos Left Arm", "TEST: Recon Sensors. Sighted aiming marks enemies.", pharos.RECON_ENCH, None),
          (0x140C4E, 0x02000A35, 0x02000A36, "PAXPharosHelmet", "Pharos Helmet", "TEST: the lamp lights the beacon on the Pharos torso.", None,
           (pharos.T51_LAMP, pharos.LAMP_MOD)),
          (0x140C51, 0x02000A37, 0x02000A38, "PAXPharosTorsoShort", "Pharos Torso Short", "TEST: as the Pharos Torso, with short launch tubes.",
           pharos.FLASH_ENCH, (pharos.T51_TORSO, pharos.TORSO_SHORT)))


def piece(source, armor, recipe, edid, name, about, worn, swap):
    body, named, swapped = [], False, 0
    for tag, data in vanilla("ARMO", source):
        if tag == "EITM":
            raise SystemExit("FAIL: %s already wears an enchantment" % edid)
        if tag == "FULL" and not named:                # later ones name the lining choices
            named, data = True, name.encode() + b"\0"
        if tag == "OBTS" and swap:                      # each lining choice lists the piece's mods
            old, new = (struct.pack("<I", m) for m in swap)
            swapped += data.count(old)
            data = data.replace(old, new)
        data = {"EDID": edid.encode() + b"\0", "DESC": about.encode() + b"\0", "INRD": struct.pack("<I", NAMING)}.get(tag, data)
        body.append(sub(tag, data))
    if swap and swapped != 6:
        raise SystemExit("FAIL: %s: swapped %d mods, expected one in each of 6 lining choices" % (edid, swapped))
    if worn:
        body.append(u32("EITM", worn))
    return record("ARMO", armor, b"".join(body)), record("COBJ", recipe, b"".join([
        text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", STEEL, 1)), text("DESC", ""),
        u32("CNAM", armor), u32("BNAM", CHEMLAB), u32("FNAM", PAX_CATEGORY), u32("INTV", 1)]))


def build():
    made = [piece(*p) for p in PIECES]
    ours = {p[2] for p in PIECES}
    repairs = build_plugin.repairs                     # the stand-ins have no vanilla piece in their recipe, so they get no repair recipe
    build_plugin.repairs = lambda armors, recipes: repairs(armors, [r for r in recipes if struct.unpack_from("<I", r, 12)[0] not in ours])
    return build_plugin.build(pharos.flash() + pharos.beacon() + [("ARMO", [m[0] for m in made]), ("COBJ", [m[1] for m in made]),
                                                ("INNR", [naming(NAMING, "PAXPharosNaming", {"T-51": "Pharos", "T-51c": "Pharos"})])])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "xb") as f:
        f.write(build())
    print(sys.argv[1])
