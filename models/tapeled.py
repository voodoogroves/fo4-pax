#!/usr/bin/env python3
"""A small orange light on a tape's grey disc that fades up and down by itself. Standard library.

  python3 -I tapeled.py TAPE.nif OUT.nif

TAPE.nif is maketape.py's model; build/tape-paint.sh runs this on it for all ten tapes. It adds a tiny dome in the middle of the disc on both faces, and a
soft glow round the top one, always turned to the viewer (picked over the domes alone, played 2026-12-28). The light glows but lights nothing round it. The pulse is a looping controller on each glow's own shader, as Pharos's flame has
(models/writepharos.py), so it needs no script; every vanilla model that animates this way has bit 1 of its BSXFlags set, so ours does too. The vanilla
blocks are kept byte for byte, except that flag and the root's list of children. Derived from game files:
keep the output out of every repo.
"""
import math
import os
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
claw = runpy.run_path(os.path.join(HERE, "writeclaw.py"))
header_parts = runpy.run_path(os.path.join(HERE, "writeshield.py"))["header_parts"]
Nif, block_of, unit, sphere = claw["Nif"], claw["block_of"], claw["unit"], claw["sphere"]

TOP, BOTTOM = (2.52, -1.85, 1.188), (2.52, -1.82, 0.004)                     # the disc's middle on each face; its radius is about 0.9
ORANGE = (1.0, 0.36, 0.03)                                                     # a green one read as blue at night (played 2026-12-28)
SOLID, ADDED = 0x10ED, 0x100D                                                  # how it mixes with what is behind it: the bulb covers it, so its own colour shows; the halo is added
PULSE, REST = 3.0, 0.10                                                        # seconds from one pulse to the next, and what is left of the light between them
DOME, BRIGHT = 0.36, 3.0                                                       # the bulb's radius and strength
HALO, GLOW = 1.7, 1.7                                                          # the halo's radius and strength
HALO_TEXTURE = b"textures\\Effects\\LensFlares\\LensGlow01_d.dds"         # the vanilla soft round glow Pharos's flame uses
LAYOUT, SHAPE_FLAGS = 0x0001B00000430205, 14                                   # position, texture place, normal, tangent, as the tape's own shape
NODE_HEAD = 12


def pulse(level):
    """(time, brightness) over one loop: a slow swell and fade with a longer rest, so it breathes rather than blinks."""
    steps = 24
    return [(PULSE * i / steps, level * (REST + (1 - REST) * ((1 - math.cos(2 * math.pi * i / steps)) / 2) ** 2)) for i in range(steps + 1)]


def dome(at, radius, up):
    """A low dome on the disc: (points, normals, triangles seen from outside)."""
    around, points = 12, []
    for lift, out in ((0.0, 1.0), (0.55, 0.8), (0.8, 0.45)):
        points += [(radius * out * math.cos(2 * math.pi * k / around), radius * out * math.sin(2 * math.pi * k / around), radius * lift) for k in range(around)]
    points.append((0.0, 0.0, radius * 0.9))
    tris = []
    for ring in (0, 1):
        for k in range(around):
            a, b = ring * around + k, ring * around + (k + 1) % around
            tris += [(a, b, b + around), (a, b + around, a + around)]
    tris += [(2 * around + k, 2 * around + (k + 1) % around, 3 * around) for k in range(around)]
    normals = [unit((p[0], p[1], p[2] + radius * 0.2)) for p in points]
    if up < 0:
        points, normals, tris = [(x, y, -z) for x, y, z in points], [(x, y, -z) for x, y, z in normals], [t[::-1] for t in tris]
    return [tuple(a + b for a, b in zip(p, at)) for p in points], normals, tris


def disc(radius):
    """A flat round card facing up, for the halo."""
    around = 18
    points = [(0.0, 0.0, 0.0)] + [(radius * math.cos(2 * math.pi * k / around), radius * math.sin(2 * math.pi * k / around), 0.0) for k in range(around)]
    return points, [(0.0, 0.0, 1.0)] * len(points), [(0, 1 + k, 1 + (k + 1) % around) for k in range(around)]


def shape(points, normals, tris, radius, shader, alpha):
    pack = lambda v: bytes(max(0, min(255, round((x + 1) * 127.5))) for x in v)
    middle = [sum(p[i] for p in points) / len(points) for i in range(3)]
    body = b"".join(struct.pack("<4e", *p, 1.0) + struct.pack("<2e", .5 + (p[0] - middle[0]) / radius / 2, .5 - (p[1] - middle[1]) / radius / 2) + pack(n) + b"\x7f" + b"\xff\x7f\x7f\x7f"
                    for p, n in zip(points, normals))
    faces = b"".join(struct.pack("<3H", *t) for t in tris)
    return (struct.pack("<iIiI13fi", -1, 0, -1, SHAPE_FLAGS, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, -1)
            + struct.pack("<4f3iQIHI", *sphere(points), -1, shader, alpha, LAYOUT, len(tris), len(points), len(body) + len(faces)) + body + faces)


def glow(controller, texture, level):
    """An effect shader: its colour at `level`. No soft edge where it meets the tape, which would fade it out this close."""
    return (struct.pack("<iIi2I4fI", -1, 0, controller, 0x80000000, 0x20, 0, 0, 1, 1, len(texture)) + texture + b"\x03\xff\x00\x00"
            + struct.pack("<9f", 1, 1, 0, 0, *ORANGE, 1.0, level) + struct.pack("<f4If", 100.0, 0, 0, 0, 0, 1.0))


def lit(source, out):
    nif = Nif(source)
    blocks = [bytes(block_of(nif, i)) for i in range(len(nif.blocks))]
    names, kept, children = [b[0] for b in nif.blocks], len(nif.blocks), []

    def light(geometry, radius, texture, level, node_at=None):
        at = len(blocks)
        keys = pulse(level)
        blocks.extend([shape(*geometry, radius, at + 1, at + 2), glow(at + 3, texture, level),
                       struct.pack("<iIiHB", -1, 0, -1, ADDED if texture else SOLID, 0x80),
                       struct.pack("<iHffffiiI", -1, 72, 1.0, 0.0, 0.0, PULSE, at + 1, at + 4, 0),          # 72: runs by itself and loops; 0: the glow's strength
                       struct.pack("<fi", -3.4028234663852886e+38, at + 5),
                       struct.pack("<2I", len(keys), 1) + b"".join(struct.pack("<2f", *k) for k in keys)])
        names.extend(["BSTriShape", "BSEffectShaderProperty", "NiAlphaProperty", "BSEffectShaderPropertyFloatController", "NiFloatInterpolator", "NiFloatData"])
        if node_at is None:
            children.append(at)
            return
        blocks.append(struct.pack("<iIiI3f9ffiIiH", -1, 0, -1, SHAPE_FLAGS, *node_at, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1.0, -1, 1, at, 2))      # always turned to the viewer
        names.append("NiBillboardNode")
        children.append(at + 6)

    light(dome(TOP, DOME, 1), DOME, b"", BRIGHT)
    light(dome(BOTTOM, DOME, -1), DOME, b"", BRIGHT)
    light(disc(HALO), HALO, HALO_TEXTURE, GLOW, (TOP[0], TOP[1], TOP[2] + DOME))

    if names[1] != "BSXFlags" or len(blocks[1]) != 8:
        raise SystemExit("FAIL: the model's flags are not where expected")
    name, flags = struct.unpack("<2i", blocks[1])
    blocks[1] = struct.pack("<2i", name, flags | 1)                         # animated
    root = blocks[0]
    at = struct.unpack_from("<I", root, 4)[0] * 4 + 72
    count, = struct.unpack_from("<I", root, at)
    if names[0] != "NiNode" or len(root) != at + 4 + 4 * count:
        raise SystemExit("FAIL: the root node is not laid out as expected")
    blocks[0] = root[:at] + struct.pack("<I", count + len(children)) + root[at + 4:] + struct.pack("<%di" % len(children), *children)
    (before, after), _ = header_parts(nif.d)
    types = list(dict.fromkeys(names))
    d = bytearray(before + struct.pack("<I", len(blocks)) + after + struct.pack("<H", len(types)))
    d += b"".join(struct.pack("<I", len(t)) + t.encode() for t in types)
    d += struct.pack("<%dH" % len(names), *(types.index(t) for t in names)) + struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    strings = list(nif.strings)
    d += struct.pack("<II", len(strings), max(len(s) for s in strings)) + b"".join(struct.pack("<I", len(s)) + s.encode("latin1") for s in strings) + struct.pack("<I", 0)
    d += b"".join(blocks) + nif.d[nif.blocks[-1][1] + nif.blocks[-1][2]:]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "wb").write(d)

    check = Nif(out)
    if len(check.blocks) != len(blocks) or any(bytes(block_of(check, i)) != blocks[i] for i in range(len(blocks))) or any(
            blocks[i] != bytes(block_of(nif, i)) for i in range(2, kept)):
        raise SystemExit("FAIL: the model does not read back")
    if sum(1 for _ in check.shapes()) != 4:
        raise SystemExit("FAIL: a shape is missing")
    print("wrote %s, %d bytes" % (out, len(d)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    lit(*sys.argv[1:])
