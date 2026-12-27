#!/usr/bin/env python3
"""Copy effect nodes (particles, glow, light, their controllers) from one Fallout 4 nif into another. Standard library.
A copied block brings along every block it refers to. Only the block kinds in refs() are known; others stop the copy.
"""
import struct

AV = ("NiNode", "BSTriShape", "BSSubIndexTriShape", "NiPointLight", "NiParticleSystem")
PLAIN = ("NiTransformData", "NiFloatData", "NiPosData", "NiBoolData", "NiPSysData")          # no references
MODIFIERS = {"NiPSysAgeDeathModifier": 14, "BSPSysLODModifier": None, "NiPSysBoxEmitter": 69, "NiPSysSpawnModifier": None,
             "BSPSysSimpleColorModifier": None, "BSPSysSubTexModifier": None, "BSPSysScaleModifier": None,
             "NiPSysDragModifier": 13, "NiPSysGravityModifier": 13, "NiPSysPositionModifier": None,
             "NiPSysBoundUpdateModifier": None}                                              # where the extra reference is
INTERPOLATORS = {"NiTransformInterpolator": 32, "NiPoint3Interpolator": 12, "NiFloatInterpolator": 4,
                 "NiBoolInterpolator": 1, "NiBoolTimelineInterpolator": 1}


def av_end(raw):
    """Where the common part of a scene object ends."""
    return 72 + 4 * struct.unpack_from("<I", raw, 4)[0]


def refs(kind, raw):
    """Offsets of the string numbers and of the block numbers in a block."""
    if kind in PLAIN:
        return [], []
    if kind in INTERPOLATORS:
        return [], [INTERPOLATORS[kind]]
    if kind in MODIFIERS:
        return [0], [8] + ([MODIFIERS[kind]] if MODIFIERS[kind] else [])
    if kind.endswith(("Controller", "Ctlr")):           # next, timing, target, interpolator, then by kind
        out = [0, 22] + ([26] if len(raw) > 26 else [])
        if kind.startswith("NiPSys") and len(raw) >= 34:
            return [30], out + ([34] if len(raw) == 38 else [])
        return [], out
    if kind not in AV + ("BSEffectShaderProperty", "NiAlphaProperty"):
        raise SystemExit("no layout known for " + kind)
    extras = struct.unpack_from("<I", raw, 4)[0]
    out = [8 + 4 * i for i in range(extras + 1)]
    if kind in AV:
        end = av_end(raw)
        out.append(end - 4)
        if kind == "NiNode":
            out += [end + 4 + 4 * i for i in range(struct.unpack_from("<I", raw, end)[0])]
        elif kind in ("BSTriShape", "BSSubIndexTriShape"):
            out += [end + 16, end + 20, end + 24]
        elif kind == "NiParticleSystem":                # skin, shader, alpha, data, modifiers
            out += [end + 16, end + 20, end + 24, end + 44]
            out += [end + 53 + 4 * i for i in range(struct.unpack_from("<I", raw, end + 49)[0])]
    return [0], out


class Target:
    """A nif being added to."""
    def __init__(self, nif):
        self.nif, self.strings = nif, list(nif.strings)
        self.blocks = [[k, bytearray(nif.d[o:o + s])] for k, o, s in nif.blocks]

    def string(self, text):
        if text not in self.strings:
            self.strings.append(text)
        return self.strings.index(text)

    def copy(self, nif, block, seen):
        """Copy a block and all it refers to; seen maps copied block numbers and may name replacements."""
        if block < 0:
            return -1
        if block not in seen:
            kind, o, size = nif.blocks[block]
            raw = bytearray(nif.d[o:o + size])
            seen[block] = len(self.blocks)
            self.blocks.append([kind, raw])
            names, links = refs(kind, raw)
            for at in names:
                old = struct.unpack_from("<i", raw, at)[0]
                struct.pack_into("<i", raw, at, self.string(nif.string(old)) if old >= 0 else -1)
            for at in links:
                struct.pack_into("<i", raw, at, self.copy(nif, struct.unpack_from("<i", raw, at)[0], seen))
        return seen[block]

    def place(self, block, move, rotation=(1, 0, 0, 0, 1, 0, 0, 0, 1), scale=1.0):
        raw = self.blocks[block][1]
        struct.pack_into("<13f", raw, av_end(raw) - 56, *move, *rotation, scale)

    def node(self, name, children, *where):
        self.blocks.append(["NiNode", bytearray(struct.pack("<iIiI", self.string(name), 0, -1, 14) + bytes(52)
                                                + struct.pack("<iI", -1, len(children)) + struct.pack("<%di" % len(children), *children))])
        self.place(len(self.blocks) - 1, *where)
        return len(self.blocks) - 1

    def adopt(self, children, parent=0):
        raw = self.blocks[parent][1]
        end = av_end(raw)
        struct.pack_into("<I", raw, end, struct.unpack_from("<I", raw, end)[0] + len(children))
        raw += struct.pack("<%di" % len(children), *children)

    def save(self, path):
        d, at = self.nif.d, self.nif.d.index(b"\n") + 10    # past version, endian, user version
        p = at + 8
        for _ in range(4):                                  # author, process, export, path
            p += 1 + d[p]
        kinds = list(dict.fromkeys(k for k, _ in self.blocks))
        out = d[:at] + struct.pack("<I", len(self.blocks)) + d[at + 4:p] + struct.pack("<H", len(kinds))
        out += b"".join(struct.pack("<I", len(k)) + k.encode("latin1") for k in kinds)
        out += struct.pack("<%dH" % len(self.blocks), *(kinds.index(k) for k, _ in self.blocks))
        out += struct.pack("<%dI" % len(self.blocks), *(len(r) for _, r in self.blocks))
        out += struct.pack("<2I", len(self.strings), max(map(len, self.strings)))
        out += b"".join(struct.pack("<I", len(s)) + s.encode("latin1") for s in self.strings)
        last = self.nif.blocks[-1]
        out += struct.pack("<I", 0) + b"".join(bytes(r) for _, r in self.blocks) + d[last[1] + last[2]:]
        with open(path, "wb") as f:
            f.write(out)
