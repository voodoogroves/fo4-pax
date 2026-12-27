#!/usr/bin/env python3
"""A slow, low, near-black wisp: the vanilla legendary poison particle system (Effects\\ShaderParticles\\LegendaryPoisonFXSP.nif)
with its emitter and two gravity modifiers turned down, so the smoke drifts off the armor instead of shooting up. Standard library.

  python3 -I models/writeaura.py MESHES OUT.nif      (MESHES holds meshes/effects/shaderparticles/legendarypoisonfxsp.nif)

Edits floats in place (no block changes), found by block type: emitter speed, speed variation, life span and its variation;
the turbulent gravity (block 39 in the vanilla file) and the steady lift (block 43).
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nifpreview import Nif  # noqa: E402

VENOM = (0.35, 1.0, 0.15)       # Kaiju's poison
SMOKE = (0.03, 0.03, 0.04)      # the particle colour: near-black, not the vanilla yellow-grey
# name: (speed, speed variation, life span, life variation, gravity 1, gravity 2). The vanilla file is 30, 48, 0.67, 1.0, 180, 12.6.
VARIANTS = {"A": (10.0, 12.0, 3.0, 1.5, 0.0, 0.0),        # slow, long-lived, no lift: hangs and thins out
            "B": (10.0, 12.0, 3.0, 1.5, -3.0, -1.0),      # the same, sinking slowly (the vanilla motion is 30, 48, 0.67, 1.0, 180, 12.6)
            "C": (10.0, 12.0, 3.0, 1.5, 0.0, 0.0),
            "Smoke": (10.0, 12.0, 3.0, 1.5, 0.0, 0.0),    # Kaiju: A in poison green
            "D": (4.0, 4.0, 4.0, 2.0, -3.0, -1.0)}        # hanging fog, sinking slowly


# fire variant F: the vanilla fire (Fire01FXSP.nif) has three particle systems in this order: flames, sparks, smoke. Per system: speed, life span, gravity factors.
FIRE = ((0.4, 0.6, 0.3), (0.3, 0.5, 0.3), (0.2, 0.35, 0.15))


def swap_path(nif, d, old, new):
    """Replace a length-prefixed string inside a block (every occurrence) and fix that block's size in the header. Returns the new bytes."""
    needle = struct.pack("<I", len(old)) + old
    while (at := bytes(d).find(needle)) >= 0:
        block = next(i for i, (_, o, size) in enumerate(nif.blocks) if o <= at < o + size)
        d[at:at + len(needle)] = struct.pack("<I", len(new)) + new
        struct.pack_into("<I", d, nif.sizes_at + 4 * block, nif.blocks[block][2] + len(new) - len(old))
        nif.blocks[block] = (nif.blocks[block][0], nif.blocks[block][1], nif.blocks[block][2] + len(new) - len(old))
        for k in range(block + 1, len(nif.blocks)):
            nif.blocks[k] = (nif.blocks[k][0], nif.blocks[k][1] + len(new) - len(old), nif.blocks[k][2])
    return d


def fire(meshes, out):
    nif = Nif(str(Path(meshes) / "meshes/effects/shaderparticles/fire01fxsp.nif"))
    d = bytearray(nif.d)
    system = -1
    for kind, at, size in nif.blocks:
        if kind == "NiPSysMeshEmitter":
            system += 1
            speed, life, _ = FIRE[system]
            for off, factor in ((13, speed), (17, speed), (61, life), (65, life)):
                struct.pack_into("<f", d, at + off, struct.unpack_from("<f", d, at + off)[0] * factor)
        elif kind == "NiPSysGravityModifier":      # a gravity modifier follows its system's emitter
            struct.pack_into("<f", d, at + 33, struct.unpack_from("<f", d, at + 33)[0] * FIRE[max(system, 0)][2])
        elif kind == "BSPSysSimpleColorModifier":
            for colour in (37, 53):
                struct.pack_into("<3f", d, at + colour, *SMOKE)
    # the nif's own colour ramp is orange; our dark ramp (the vanilla smoke ramp came out white) turns it dark (the file is swapped last: block sizes change)
    swap_path(nif, d, b"textures\\Effects\\Gradients\\FireFlameBasic03Grad.dds", b"textures\\PAX\\Whisperer\\AuraGrad.dds")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(bytes(d))
    print("wrote", out)


PURPLE = (0.667, 0.333, 1.0)  # #aa55ff: the aura colour; every colour keeps its own brightness (its largest channel)


DEATH = PURPLE                 # the roar's death cloud: the aura's purple (grey and near-black came out invisible: the shader adds light)
MOTES = 0.75                    # how many times the vanilla number of motes


def tint(rgb, colour=PURPLE):
    top = max(rgb)
    return tuple(top * c for c in colour)


def recolour(nif, d):
    """Every particle colour key (the first three RGBA colours of each BSPSysSimpleColorModifier) tinted purple at its own brightness."""
    for kind, at, size in nif.blocks:
        if kind == "BSPSysSimpleColorModifier":
            for colour in (37, 53, 69):
                struct.pack_into("<3f", d, at + colour, *tint(struct.unpack_from("<3f", d, at + colour)))


def radiation(meshes, out, cloud, colour=PURPLE, motes=MOTES):
    """The vanilla legendary radiation particles (LegendaryRadiationFXSP.nif) in purple; cloud=False also switches off the cloud."""
    nif = Nif(str(Path(meshes) / "meshes/effects/shaderparticles/legendaryradiationfxsp.nif"))
    d = bytearray(nif.d)
    for kind, at, size in nif.blocks:
        if kind == "BSPSysSimpleColorModifier":
            for off in (37, 53, 69):
                struct.pack_into("<3f", d, at + off, *tint(struct.unpack_from("<3f", d, at + off), colour))
    # more motes: the first system's birth rate (the first NiFloatInterpolator, 45 a second in the vanilla file) and its particle limit (the first NiPSysData, 57)
    rate = next(at for kind, at, size in nif.blocks if kind == "NiFloatInterpolator")
    struct.pack_into("<f", d, rate, struct.unpack_from("<f", d, rate)[0] * motes)
    limit = next(at for kind, at, size in nif.blocks if kind == "NiPSysData") + 4
    struct.pack_into("<H", d, limit, round(struct.unpack_from("<H", d, limit)[0] * motes))
    if not cloud:
        emitters = [at for kind, at, size in nif.blocks if kind == "NiPSysMeshEmitter"]
        assert len(emitters) == 2
        struct.pack_into("<2f", d, emitters[1] + 61, 0.01, 0.0)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(bytes(d))
    print("wrote", out)


def motes(meshes, out):
    """The vanilla legendary radiation particles (LegendaryRadiationFXSP.nif) with the green cloud switched off and the glowing motes kept.
    The file has two systems: pSmallBits002 (the motes, first) and pPoisionMist002 (the cloud, second): the cloud's life span is set to nothing."""
    nif = Nif(str(Path(meshes) / "meshes/effects/shaderparticles/legendaryradiationfxsp.nif"))
    d = bytearray(nif.d)
    emitters = [at for kind, at, size in nif.blocks if kind == "NiPSysMeshEmitter"]
    assert len(emitters) == 2
    struct.pack_into("<2f", d, emitters[1] + 61, 0.01, 0.0)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(bytes(d))
    print("wrote", out)


def main(meshes, out, variant="A"):
    if variant == "K":                 # K: the death cloud on a kill's corpse: dark grey, the aura's purple, more motes
        return radiation(meshes, out, cloud=True, colour=DEATH, motes=2.0)
    if variant == "Glow":              # Kaiju: the radiation cloud and motes in poison green
        return radiation(meshes, out, cloud=True, colour=VENOM, motes=1.0)
    if variant in ("G", "H"):          # G: purple radiation, motes and cloud (torso); H: motes only (the other pieces)
        return radiation(meshes, out, cloud=variant == "G")
    if variant == "F":
        return fire(meshes, out)
    SPEED, SPEED_VAR, LIFE, LIFE_VAR, *GRAVITY = VARIANTS[variant]
    path = Path(meshes) / "meshes/effects/shaderparticles/legendarypoisonfxsp.nif"
    nif = Nif(str(path))
    d = bytearray(nif.d)
    gravity = iter(GRAVITY)
    for kind, at, size in nif.blocks:
        if kind == "NiPSysMeshEmitter":
            struct.pack_into("<2f", d, at + 13, SPEED, SPEED_VAR)
            struct.pack_into("<2f", d, at + 13 + 12 * 4, LIFE, LIFE_VAR)   # after speeds, angles, colour, radii
        elif kind == "BSPSysSimpleColorModifier":
            # six fade percentages, then three RGBA colours: the vanilla first two are yellow-grey (0.30, 0.31, 0.22) and (0.50, 0.52, 0.27)
            for colour in (13 + 6 * 4, 13 + 6 * 4 + 16):
                struct.pack_into("<3f", d, at + colour, *(tuple(.4 * c for c in VENOM) if variant == "Smoke" else SMOKE))
        elif kind == "NiPSysGravityModifier":
            struct.pack_into("<f", d, at + 13 + 4 + 12 + 4, next(gravity))
    old, new = b"textures\\Effects\\FireFlameAtlas02_d.dds", b"textures\\effects\\smokegreyuniform_d.dds"   # same length: the flame atlas is yellow
    assert len(old) == len(new) and d.count(old) == 1
    d[:] = bytes(d).replace(old, new)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(bytes(d))
    print("wrote", out)


def gradient(out):
    """The colour ramp the shader maps its smoke through (the vanilla poison one is yellow-green): 256x4, near-black to dark grey."""
    w, h = 256, 4
    row = b"".join(bytes((4 + 26 * x // 255, 4 + 26 * x // 255, 5 + 28 * x // 255, 255)) for x in range(w))     # B, G, R, A
    row = b"".join(bytes((b, g, r, a)) for r, g, b, a in [(row[i + 2], row[i + 1], row[i], row[i + 3]) for i in range(0, len(row), 4)])
    header = (b"DDS " + struct.pack("<7I", 124, 0x100F, h, w, w * 4, 0, 1) + bytes(44)
              + struct.pack("<2I4s5I", 32, 0x41, b"", 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) + struct.pack("<5I", 0x1000, 0, 0, 0, 0))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(header + row * h)
    print("wrote", out)


if __name__ == "__main__":
    if sys.argv[1] == "--gradient":
        gradient(sys.argv[2])
    else:
        main(*sys.argv[1:4])
