#!/usr/bin/env python3
"""Cherry Bomb's launcher shots: the vanilla cluster shell and its small missile with a white glow instead of an orange one. Standard library.

  python3 -I models/writeflare.py MESHES OUT_DIR      (MESHES holds meshes/effects/cluster01projectile.nif and clusterminiprojectile.nif)

The glow's texture is grey and its smoke trail white already: the orange is only the glow shader's base colour, changed in place.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nifpreview import Nif  # noqa: E402

ORANGE = [1.0, 0.737, 0.431]     # the vanilla colour, to be sure of the place
WHITE = (1.0, 0.97, 0.94)
MODELS = {"cluster01projectile.nif": "CherryShell.nif", "clusterminiprojectile.nif": "CherryFlare.nif"}


def main(meshes, out):
    for source, name in MODELS.items():
        nif = Nif(str(Path(meshes) / "meshes/effects" / source))
        d = bytearray(nif.d)
        (at,) = [o for kind, o, size in nif.blocks if kind == "BSEffectShaderProperty"]
        colour = at + 107
        old = struct.unpack_from("<3f", d, colour)
        if [round(x, 3) for x in old] != ORANGE:
            raise SystemExit("FAIL: %s: the glow's colour is not where expected: %s" % (source, old))
        struct.pack_into("<3f", d, colour, *WHITE)
        path = Path(out) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(bytes(d))
        print("wrote", path)


main(*sys.argv[1:3])
