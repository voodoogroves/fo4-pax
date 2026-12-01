#!/usr/bin/env python3
"""Mock up the PAX training hat on a head. Standard library only.

  python3 -I mockup_hat.py MESHES OUTDIR [--pick | --bases | --helmet]

MESHES holds these, extracted with baunpack (paths start meshes/):
  from "Fallout4 - Meshes.ba2": actors/character/characterassets/basemalehead.nif,
  clothes/hats/mininghelmet.nif, props/vacuumtube01.nif, props/ms11powerrelaycoil.nif,
  actors/eyebot/characterassets/eyebotdish.nif, props/bosreflexcapacitor/bosreflexcapacitor.nif,
  actors/robot/parts/headprotectron.nif, actors/protectron/protectron.nif,
  actors/character/characterassets/malebody.nif
Writes hat_<letter>_<name>.png (six views each) hat_compare.png (A to C, then D to F),
and hat_f2_chosen.png (--pick draws only that one). --bases instead draws the same junk on the hood,
two flight helmets and the hazmat helmet (hat_base_<name>.png), on the female head with hair; also
extract armor/flighthelmet/, armor/hazmatsuit/fhelmet.nif, characterassets/basefemalehead.nif and
hair/female/femalehair21.nif.
--helmet --wires MODEL.nif draws the light and wires on a built helmet. --helmet --sign N draws the lopsided set with Vault 88 construction sign N on the back (extract
dlc06/setdressing/vaultworkshop/ from "DLCworkshop03 - Main.ba2"). --helmet draws three sets of bolt-ons on the T-45 helmet (helmet_bolts_<name>.png; the pick builds
on "lopsided"); also extract actors/powerarmor/characterassets/mods/pa_t45_helmet.nif. Coordinates: X to the wearer's right, Y forward,
Z up, as the head model. Previews only: no game model is written. The pictures are derived from
game files: keep them out of every repo. Shared scripts are only read.
"""
import argparse
import math
import os
import runpy
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
harness = runpy.run_path(os.path.join(HERE, "placeharness.py"))
nifpreview, Nif, render, model, prism = (harness[n] for n in ("nifpreview", "Nif", "render", "model", "prism"))

# Preview colours (nifpreview part numbers).
RED, BLUE, GREEN, ORANGE, PURPLE, TEAL, YELLOW, PINK, BROWN, GREY = range(1, 11)
HOOD = dict(scale=0.56, at=(0.0, 2.5, 2.0))   # the Protectron's shell: its middle on the head model
# The shoulder notches: how far the shell keeps above the shoulders, and an arch cut into each
# side (from this far out, its middle front to back, its bottom, half length and height).
CLEAR = 2.0
NOTCH = dict(x=6.0, y=-0.5, z=-12.0, long=7.5, high=7.0)
HAT_AT = (0.0, 0.0, 6.0)          # the helmet model's shift onto the head model


def part(colour, verts, tris):
    return (colour, ({"verts": verts, "tris": tris, "weights": [], "bones": []}, tris))


def turn(v, angles):
    """Rotate about X, then Y, then Z (degrees)."""
    v = list(v)
    for axis, degrees in enumerate(angles):
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        a, b = (axis + 1) % 3, (axis + 2) % 3
        v[a], v[b] = v[a] * c - v[b] * s, v[a] * s + v[b] * c
    return v


def placed(shapes, colour, at, size, angles=(0, 0, 0)):
    """The shapes as one object: middle moved to `at`, largest side scaled to `size`."""
    used = [s["verts"][i] for s in shapes for t in s["tris"] for i in t]
    low = [min(v[k] for v in used) for k in range(3)]
    high = [max(v[k] for v in used) for k in range(3)]
    scale = size / max(h - l for h, l in zip(high, low))

    def world(v):
        local = turn([(v[k] - (low[k] + high[k]) / 2) * scale for k in range(3)], angles)
        return tuple(local[k] + at[k] for k in range(3))
    return [part(colour, [world(v) for v in s["verts"]], s["tris"]) for s in shapes]


def wire(colour, points, radius=0.28, steps=24):
    """A cable along a Bezier curve through the control points."""
    def curve(t):
        p = list(points)
        while len(p) > 1:
            p = [tuple(a[k] + (b[k] - a[k]) * t for k in range(3)) for a, b in zip(p, p[1:])]
        return p[0]
    out = []
    for i in range(steps):
        a, b = curve(i / steps), curve((i + 1) / steps)
        q = prism(a, tuple(b[k] - a[k] for k in range(3)), radius, math.dist(a, b), 6)
        out.append(part(colour, q["verts"], q["tris"]))
    return out


class Parts:
    def __init__(self, meshes):
        self.meshes = meshes

    def static(self, path):
        return model(self.meshes, path)

    def skinned(self, path):
        return list(Nif(os.path.join(self.meshes, path + ".nif")).shapes())

    def head(self):
        return [part(GREY, s["verts"], s["tris"]) for s in self.skinned("actors/character/characterassets/basemalehead")]

    def helmet(self):
        out = []
        for n, s in enumerate(self.skinned("clothes/hats/mininghelmet")):
            moved = [tuple(v[k] + HAT_AT[k] for k in range(3)) for v in s["verts"]]
            for m, tris in enumerate(nifpreview["loose_parts"](s)):
                out.append(part(YELLOW if m == 0 else BROWN, moved, tris))
        # The lamp's lens, lit.
        lens = prism((0.0, 8.3, 8.2), (0.0, 1.0, 0.25), 1.7, 1.4, 12)
        return out + [part(RED, lens["verts"], lens["tris"])]

    def innards(self, at, size, angles=(0, 0, 0)):
        """The Protectron head's insides, without its flat effect cards. The model lies in bone
        space (X up, Y forward, Z across), so it is stood up first."""
        out = []
        for s in self.skinned("actors/robot/parts/headprotectron"):
            if s["name"].startswith("LightPlane"):
                continue
            tris = [t for group in nifpreview["loose_parts"](s) if len(group) > 4 for t in group]
            out.append(dict(s, tris=tris, verts=[(-v[2], v[1], v[0]) for v in s["verts"]]))
        return placed(out, PINK, at, size, angles)

    def shoulders(self):
        s = self.skinned("actors/character/characterassets/malebody")
        return [part(GREY, q["verts"], [t for t in q["tris"]
                     if all(q["verts"][i][2] > -26 and abs(q["verts"][i][0]) < 20 for i in t)]) for q in s]

    def hood(self, window):
        """The Protectron head's shell shrunk over the whole head; `window` keeps its glass."""
        s = next(s for s in self.skinned("actors/protectron/protectron") if s["name"] == "ProtectronHead")
        groups = nifpreview["loose_parts"](s)          # largest first: shell, glass, neck block, trim
        used = [s["verts"][i] for t in groups[0] + groups[1] for i in t]
        middle = [(min(v[k] for v in used) + max(v[k] for v in used)) / 2 for k in range(3)]
        verts = [tuple((v[k] - middle[k]) * HOOD["scale"] + HOOD["at"][k] for k in range(3)) for v in s["verts"]]
        body = [v for q in self.skinned("actors/character/characterassets/malebody") for v in q["verts"]
                if v[2] > -26]
        under = {}                                    # the shoulders' height over a coarse grid
        for x, y, z in body:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    cell = (round(x) + dx, round(y) + dy)
                    under[cell] = max(z, under.get(cell, z))

        def keep(c):
            if c[2] < under.get((round(c[0]), round(c[1])), -math.inf) + CLEAR:
                return False
            n = NOTCH
            return not (abs(c[0]) > n["x"] and ((c[1] - n["y"]) / n["long"]) ** 2
                        + (max(c[2] - n["z"], 0.0) / n["high"]) ** 2 < 1)

        def cut(tris):
            """Split into small triangles, so a cut edge is smooth, and drop those in the way."""
            points, tris = list(verts), list(tris)
            for _ in range(3):
                mids, split = {}, []

                def mid(a, b):
                    key = (min(a, b), max(a, b))
                    if key not in mids:
                        mids[key] = len(points)
                        points.append(tuple((points[a][k] + points[b][k]) / 2 for k in range(3)))
                    return mids[key]
                for a, b, c in tris:
                    ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
                    split += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
                tris = split
            return points, [t for t in tris if keep([sum(points[i][k] for i in t) / 3 for k in range(3)])]
        out = [part(YELLOW, *cut(groups[0]))]
        return out + ([part(TEAL, *cut(groups[1]))] if window else [])

    def tube(self, at, size, angles):
        return placed(self.static("props/vacuumtube01"), TEAL, at, size, angles)

    def coil(self, at, size, angles):
        return placed(self.static("props/ms11powerrelaycoil"), ORANGE, at, size, angles)

    def dish(self, at, size, angles):
        return placed(self.skinned("actors/eyebot/characterassets/eyebotdish"), BLUE, at, size, angles)

    def capacitor(self, at, size, angles):
        return placed(self.static("props/bosreflexcapacitor/bosreflexcapacitor"), PURPLE, at, size, angles)


def junk(p):
    """A: base game only."""
    out = p.helmet()
    for side in (-1, 1):
        out += p.coil((side * 8.0, -1.0, 8.0), 6.5, (0, 0, side * 90))
        out += p.tube((side * 4.4, 1.0, 15.8), 7.5, (0, side * 24, 0))
        out += wire(RED, ((side * 9.0, -1, 9.5), (side * 12, -3, 17), (side * 6, 0, 22), (side * 5.9, 1, 19.5)))
        out += wire(GREEN, ((side * 8.0, -3, 7.0), (side * 9, -12, 5), (side * 3, -12, 8), (side * 1.5, -9, 9)))
    out += p.tube((0.0, -3.0, 17.2), 9.0, (12, 0, 0))
    out += wire(BROWN, ((0, -6.5, 12.0), (0, -9, 15), (0, -9.5, 18)), 0.45)
    out += p.dish((0.0, -10.5, 20.0), 9.0, (115, 0, 0))
    out += p.capacitor((0.0, -9.5, 9.0), 6.0, (-18, 0, 0))
    return out


def caged(p):
    """B: the Protectron's insides worn on top, in a cage of bars."""
    out = p.helmet() + p.innards((0.0, -1.0, 19.5), 15.0)
    for side in (-1, 1):
        out += p.coil((side * 8.0, -1.0, 8.0), 6.5, (0, 0, side * 90))
        out += wire(RED, ((side * 9.0, -1, 9.5), (side * 12, 0, 17), (side * 7, 2, 18), (side * 3, 1, 17)))
        out += wire(GREEN, ((side * 8.0, -3, 7.0), (side * 11, -11, 9), (side * 5, -10, 17), (side * 2, -5, 15)))
    # Two bent bars as a cage, where a glass dome could go.
    out += wire(BROWN, ((0, 8.0, 11.5), (0, 11.0, 36), (0, -13.0, 36), (0, -9.5, 10.5)), 0.35)
    out += wire(BROWN, ((-7.2, -1, 11.0), (-11.5, -1, 36), (11.5, -1, 36), (7.2, -1, 11.0)), 0.35)
    return out


def both(p):
    """C: the insides open to the air, with tubes and the dish."""
    out = p.helmet() + p.innards((0.0, 0.0, 19.0), 14.0)
    for side in (-1, 1):
        out += p.coil((side * 8.0, -1.0, 8.0), 6.5, (0, 0, side * 90))
        out += p.tube((side * 7.8, -3.0, 15.0), 7.5, (8, side * 34, 0))
        out += wire(RED, ((side * 9.5, -3.5, 18.0), (side * 11, 0, 27), (side * 5, 1, 25), (side * 2.5, 0, 20)))
        out += wire(GREEN, ((side * 8.0, -3, 7.0), (side * 9, -12, 5), (side * 3, -12, 9), (side * 2, -7, 13)))
    out += wire(BROWN, ((0, -7.0, 12.0), (0, -12, 15), (0, -12, 20)), 0.45)
    out += p.dish((0.0, -12.5, 23.0), 9.0, (115, 0, 0))
    return out


def hood_closed(p):
    """D: the whole shell as a hood, window in."""
    return p.shoulders() + p.hood(True)


def hood_open(p):
    """E: window out, so the face shows, the insides strutted over the back of the open crown."""
    out = p.shoulders() + p.hood(False) + p.innards((0.0, -3.5, 16.0), 10.0)
    for side in (-1, 1):
        out += wire(BROWN, ((side * 7.0, -2.0, 11.5), (side * 3.0, -3.5, 14.0)), 0.5, 1)
        out += p.coil((side * 10.6, 1.0, 3.0), 6.5, (0, 0, side * 90))
        out += p.tube((side * 7.4, 1.0, 14.0), 7.5, (0, side * 28, 0))
        out += wire(RED, ((side * 11.5, 1, 5), (side * 15, 1, 15), (side * 12, 1, 21), (side * 9.0, 1, 17.0)))
        out += wire(GREEN, ((side * 10.0, -2, 1), (side * 13, -12, 6), (side * 5, -11, 17), (side * 2, -5, 15)))
    return out


def hood_dressed(p):
    """F: the closed hood with the junk on the outside and the insides carried behind."""
    out = p.shoulders() + p.hood(True) + p.innards((0.0, -9.5, 11.0), 10.0)
    for side in (-1, 1):
        out += p.coil((side * 10.6, 1.0, 3.0), 6.5, (0, 0, side * 90))
        out += p.tube((side * 8.8, 0.0, 13.0), 7.5, (0, side * 32, 0))
        out += wire(RED, ((side * 11.5, 1, 5), (side * 16, 0, 14), (side * 14, 0, 20), (side * 10.6, 0, 16.0)))
        out += wire(GREEN, ((side * 10.0, -2, 1), (side * 13, -11, 2), (side * 6, -13, 6), (side * 2, -10, 8)))
    return out


def chosen(p, window=True):
    """F2, the pick: closed hood, the insides on top over the back of the glass, one light."""
    out = p.shoulders() + p.hood(window) + p.innards((0.0, -1.5, 17.2), 9.0)
    # The light on a short stalk, standing on the insides.
    out += wire(BROWN, ((0.0, -0.5, 20.2), (0.0, 1.0, 23.2)), 0.4, 1)
    for z, radius, height in ((23.0, 0.9, 0.6), (23.6, 1.6, 1.4), (25.0, 1.1, 0.7)):
        q = prism((0.0, 1.1, z), (0.0, 0.0, 1.0), radius, height, 12)
        out.append(part(RED, q["verts"], q["tris"]))
    for side in (-1, 1):
        out += p.coil((side * 10.6, 1.0, 3.0), 6.5, (0, 0, side * 90))
        out += p.tube((side * 8.8, 0.0, 13.0), 7.5, (0, side * 32, 0))
        out += wire(RED, ((side * 11.5, 1, 5), (side * 16, 0, 14), (side * 14, 0, 20), (side * 10.6, 0, 16.0)))
        out += wire(GREEN, ((side * 7.5, -0.5, 10.5), (side * 8, -3, 18), (side * 5, -2.5, 20), (side * 2.0, -1.5, 18)))
    return out


# Other bases, shown on the female head with hair, which stays now the hat takes no head slot.
FLIGHT_AT = (0.0, 0.882, -120.844)     # the plain flight helmet is stored in suit coordinates


def worn(p, paths, colour, shift=(0.0, 0.0, 0.0), glass=None):
    """The shapes of worn models; those named in `glass` are left out when it is False."""
    out = []
    for path in paths:
        for s in p.skinned(path):
            see_through = s["name"] in ("glass:0", "Helmet01:1")
            if see_through and glass is False:
                continue
            out.append(part(TEAL if see_through else colour,
                            [tuple(v[k] + shift[k] for k in range(3)) for v in s["verts"]], s["tris"]))
    return out


def wearer(p):
    head = "actors/character/characterassets/"
    return (worn(p, [head + "basefemalehead"], GREY) + worn(p, [head + "hair/female/femalehair21"], BROWN)
            + p.shoulders())


def junk_on(p, side_x, coil_z, top):
    """The chosen design's junk, fitted to a smaller shell: coils on the sides, tubes, the
    insides and the light on a crown `top` high."""
    out = p.innards((0.0, -1.5, top + 3.5), 8.0)
    out += wire(BROWN, ((0.0, -0.5, top + 6.5), (0.0, 1.0, top + 9.0)), 0.4, 1)
    q = prism((0.0, 1.1, top + 8.8), (0.0, 0.0, 1.0), 1.5, 2.0, 12)
    out.append(part(RED, q["verts"], q["tris"]))
    for side in (-1, 1):
        out += p.coil((side * side_x, 0.0, coil_z), 5.5, (0, 0, side * 90))
        out += p.tube((side * (side_x - 3.0), 0.0, top + 0.5), 6.5, (0, side * 36, 0))
        out += wire(RED, ((side * (side_x + 0.8), 0, coil_z + 2), (side * (side_x + 5), 0, top),
                          (side * (side_x + 2), 0, top + 6), (side * (side_x - 1), 0, top + 3)))
        out += wire(GREEN, ((side * (side_x - 3.5), -0.5, top - 1.5), (side * 6.5, -3, top + 5),
                            (side * 4, -2.5, top + 6), (side * 1.8, -1.5, top + 4)))
    return out


BASES = (("hood", lambda p, glass: p.hood(glass) + junk_on(p, 10.6, 3.0, 13.0)),
         ("flight_plain", lambda p, glass: worn(p, ["armor/flighthelmet/helmet"], YELLOW, FLIGHT_AT, glass)
          + junk_on(p, 8.8, 1.0, 11.5)),
         ("flight_visor", lambda p, glass: worn(p, ["armor/flighthelmet/helmet01"], YELLOW, glass=glass)
          + junk_on(p, 8.6, 1.0, 11.5)),
         ("hazmat", lambda p, glass: worn(p, ["armor/hazmatsuit/fhelmet"], YELLOW) + junk_on(p, 10.6, 1.0, 11.5)))


# The bolt-ons on the chosen base, the T-45 helmet as writehat.py wears it.
HELMET_AT = (0.0, 3.67, -139.25)


def bolted(p, insides):
    """The T-45 helmet with a coil over each ear, two tubes and a light on the crown, and loose
    wires; `insides` adds the Protectron's insides behind the light."""
    out = p.shoulders() + worn(p, ["actors/powerarmor/characterassets/mods/pa_t45_helmet"], YELLOW, HELMET_AT)
    light = (0.0, -1.0 if not insides else 2.0, 21.0 if not insides else 23.5)
    if insides:
        out += p.innards((0.0, -3.0, 18.5), 9.0)
    foot = 15.0 if not insides else 20.5
    out += wire(BROWN, ((0.0, light[1] - 1.5, foot), light), 0.4, 1)
    q = prism((light[0], light[1], light[2] - 0.2), (0.0, 0.0, 1.0), 1.5, 2.0, 12)
    out.append(part(RED, q["verts"], q["tris"]))
    for side in (-1, 1):
        out += p.coil((side * 12.8, -2.0, 6.0), 5.5, (0, 0, side * 90))
        out += p.tube((side * 6.0, -1.0, 17.5), 6.5, (0, side * 32, 0))
        out += wire(RED, ((side * 14.0, -2, 8), (side * 17, -2, 17), (side * 13, -1.5, 23),
                          (side * 7.6, -1, 20.0)))
        end = (side * 2.0, -3.0, 20.0) if insides else (side * 0.5, -2.0, 18.5)
        out += wire(GREEN, ((side * 4.8, -1.5, 15.5), (side * 6, -5, 21), (side * 4, -5, 23), end))
        out += wire(BROWN, ((side * 12.8, -3.0, 4.0), (side * 12, -10, 5), (side * 6, -13, 12),
                            (side * 2.0, -8, 14.5)))
    return out


def wiring():
    """The light on its kinked stalk, standing on the crown, and the uneven wires of the
    "lopsided" set."""
    out = []
    for a, b in (((3.5, 1.5, 14.8), (4.4, 2.0, 20.0)), ((4.4, 2.0, 20.0), (7.0, 2.5, 22.6))):
        out += wire(BROWN, (a, b), 0.4, 1)
    q = prism((7.0, 2.5, 22.2), (0.5, 0.0, 0.85), 1.5, 2.0, 12)
    out.append(part(RED, q["verts"], q["tris"]))
    # Ear to tall tube, tall tube to insides, short tube to insides, capacitor to the back of the
    # insides, and one from the coil round the back.
    out += wire(RED, ((-14.5, -2, 8), (-20, -2, 17), (-17, -1, 27), (-10.8, 0, 20.5)))
    out += wire(GREEN, ((-6.2, -0.5, 14.5), (-8, -5, 21), (-6, -6, 23), (-2.4, -3.5, 20.0)))
    out += wire(GREEN, ((7.0, -4.3, 18.4), (7, -7, 23), (4, -6, 22.5), (2.4, -3.5, 19.5)))
    out += wire(RED, ((15.0, -3, 9.0), (17, -7, 16), (10, -8, 18), (2.0, -5.0, 16.5)))
    out += wire(BROWN, ((-12.8, -3.0, 4.0), (-14, -12, 6), (-8, -13, 15), (-2.0, -6.0, 16.0)))
    return out


def lopsided(p):
    """The full set, off balance, weighted away from the helmet's own side lamp (which is on +X):
    the insides on the centre line, a coil on that ear and a capacitor on the other, one tall tube and
    one short, the light on a bent stalk towards +X."""
    out = p.shoulders() + worn(p, ["actors/powerarmor/characterassets/mods/pa_t45_helmet"], YELLOW, HELMET_AT)
    out += p.innards((0.0, -3.0, 18.5), 9.5)
    out += p.coil((-13.0, -2.0, 6.0), 6.5, (0, 0, -90))
    out += p.capacitor((13.0, -3.0, 6.0), 7.25, (0, 0, 90))
    out += p.tube((-8.2, 0.0, 17.2), 9.0, (0, -40, 0))
    out += p.tube((5.8, -4.0, 16.4), 5.5, (14, 22, 0))
    out += wiring()
    return out


# A Vault 88 construction sign on the back: its width, its bottom edge, and the helmet's rearmost
# y at some heights, which the plate is bent to follow (it also wraps round, by WRAP at x = 6).
SIGN_WIDE, SIGN_BOTTOM, WRAP = 11.0, 2.8, 1.3
BACK = ((2.0, -12.3), (4.0, -10.9), (6.0, -10.5), (8.0, -10.0), (10.0, -9.7), (12.0, -9.0), (14.0, -7.8))
STANDOFF = 0.5


def behind(z):
    for (a, ya), (b, yb) in zip(BACK, BACK[1:]):
        if z <= b:
            return ya + (yb - ya) * max(z - a, 0.0) / (b - a)
    return BACK[-1][1]


def sign(p, number):
    s = p.skinned("dlc06/setdressing/vaultworkshop/dlc06vaultsignconstruct%02d" % number)[0]
    verts, tris = list(s["verts"]), list(s["tris"])
    for _ in range(3):                  # cut finer, so the plate can bend
        mids, cut = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in mids:
                mids[key] = len(verts)
                verts.append(tuple((verts[a][k] + verts[b][k]) / 2 for k in range(3)))
            return mids[key]
        for a, b, c in tris:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            cut += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        tris = cut
    low = [min(v[k] for v in verts) for k in range(3)]
    high = [max(v[k] for v in verts) for k in range(3)]
    scale = SIGN_WIDE / (high[1] - low[1])
    out = []
    for v in verts:                     # it faces +X as stored: turned to face back
        x = (v[1] - (low[1] + high[1]) / 2) * scale
        z = SIGN_BOTTOM + (v[2] - low[2]) * scale
        out.append((x, behind(z) - STANDOFF + WRAP * (x / 6.0) ** 2 - (v[0] - low[0]) * scale, z))
    return [part(TEAL, out, tris)]


BOLTED = (("full", True), ("light", False))


def pixels(path):
    """The unfiltered image data of a picture render() wrote, and its header chunk."""
    data = open(path, "rb").read()
    at, packed, header = 8, b"", b""
    while at < len(data):
        n, tag = struct.unpack_from(">I4s", data, at)
        if tag == b"IHDR":
            header = data[at + 8:at + 8 + n]
        if tag == b"IDAT":
            packed += data[at + 8:at + 8 + n]
        at += n + 12
    return header, zlib.decompress(packed)


def save(path, header, rows):
    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
                + chunk(b"IEND", b""))


def glassy(p, path, solid=0.3):
    """The pick with see-through glass, faked: the pictures with and without it, mixed."""
    see_through(lambda window: p.head() + chosen(p, window), path, solid)


def see_through(make, path, solid=0.3):
    """Draw make(True) and make(False), the glass faked by mixing the two."""
    render(make(True), 500, path)
    header, with_glass = pixels(path)
    render(make(False), 500, path)
    without = pixels(path)[1]
    save(path, header, bytes(a if a == b else round(a * solid + b * (1 - solid))
                             for a, b in zip(with_glass, without)))


def sheet(paths, out, tile=500):
    """The last view of each picture, three across, in order."""
    tiles = []
    for path in paths:
        data = open(path, "rb").read()
        at, packed = 8, b""
        while at < len(data):
            n, tag = struct.unpack_from(">I4s", data, at)
            if tag == b"IDAT":
                packed += data[at + 8:at + 8 + n]
            at += n + 12
        raw, stride = zlib.decompress(packed), tile * 9 + 1
        tiles.append([raw[y * stride + 1 + tile * 6:(y + 1) * stride] for y in range(tile, tile * 2)])
    across = 3
    tiles += [[b"\xf5" * (tile * 3)] * tile] * (-len(tiles) % across)
    rows = bytearray()
    for r in range(0, len(tiles), across):
        for y in range(tile):
            rows += b"\x00" + b"\x80\x80\x80".join(t[y] for t in tiles[r:r + across])

    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
    width, height = tile * across + across - 1, tile * (len(tiles) // across)
    with open(out, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


VARIANTS = (("a", "junk", junk), ("b", "protectron_caged", caged), ("c", "protectron_everything", both),
            ("d", "hood_window", hood_closed), ("e", "hood_open", hood_open),
            ("f", "hood_dressed", hood_dressed))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("outdir")
    ap.add_argument("--pick", action="store_true", help="draw only the chosen design")
    ap.add_argument("--lopsided", action="store_true", help="with --helmet, draw only that set")
    ap.add_argument("--wires", help="with --helmet, draw the light and wires on this built model")
    ap.add_argument("--sign", type=int, help="with --helmet, add Vault 88 construction sign N to the back")
    ap.add_argument("--bases", action="store_true", help="draw the junk on other bases, with hair")
    ap.add_argument("--helmet", action="store_true", help="draw the bolt-ons on the T-45 helmet")
    args = ap.parse_args()
    meshes = args.meshes
    if os.path.isdir(os.path.join(meshes, "meshes")):
        meshes = os.path.join(meshes, "meshes")
    p = Parts(meshes)
    os.makedirs(args.outdir, exist_ok=True)
    if args.helmet and args.wires:
        shapes = [q for q in Nif(args.wires).shapes() if not q["name"].startswith("HelmetNeck")]
        colours = (PINK, YELLOW, ORANGE, PURPLE, TEAL, TEAL, TEAL, TEAL, PINK, TEAL, GREY)
        built = [part(colours[min(n, 10)], q["verts"], q["tris"]) for n, q in enumerate(shapes)]
        path = os.path.join(args.outdir, "helmet_wires.png")
        render(p.shoulders() + built + wiring(), 500, path)
        print("drawn", path)
        return
    if args.helmet and args.sign:
        path = os.path.join(args.outdir, "helmet_sign_%02d.png" % args.sign)
        render(lopsided(p) + sign(p, args.sign), 500, path)
        print("drawn", path)
        return
    if args.helmet:
        for name, insides in () if args.lopsided else BOLTED:
            path = os.path.join(args.outdir, "helmet_bolts_%s.png" % name)
            render(bolted(p, insides), 500, path)
            print("drawn", path, flush=True)
        path = os.path.join(args.outdir, "helmet_bolts_lopsided.png")
        render(lopsided(p), 500, path)
        print("drawn", path)
        return
    if args.bases:
        for name, make in BASES:
            path = os.path.join(args.outdir, "hat_base_%s.png" % name)
            see_through(lambda glass: wearer(p) + make(p, glass), path)
            print("drawn", path, flush=True)
        return
    drawn = []
    for letter, name, make in () if args.pick else VARIANTS:
        path = os.path.join(args.outdir, "hat_%s_%s.png" % (letter, name))
        render(p.head() + make(p), 500, path)
        drawn.append(path)
        print("drawn", path)
    if not args.pick:
        sheet(drawn, os.path.join(args.outdir, "hat_compare.png"))
    path = os.path.join(args.outdir, "hat_f2_chosen.png")
    glassy(p, path)
    print("drawn", path)


if __name__ == "__main__":
    main()
