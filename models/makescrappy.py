#!/usr/bin/env python3
"""Scrappy Raider's own paint: his shotguns in safety orange, brighter red shells, and a traffic light with its lenses lit red, amber and green. Standard library plus ffmpeg.

  python3 -I makescrappy.py SRC TEMPLATE.dds MODDIR

SRC holds the vanilla materials/ and textures/ (build/scrappy-quick.sh unpacks them). Light and dark stay as the game's, so wear and scratches still show.
The materials are copies of the game's with only the color texture swapped. The output is derived from game files: keep it out of every repo.
"""
import os, runpy, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
chrome = runpy.run_path(os.path.join(HERE, "makechrome.py"))
P = runpy.run_path(os.path.join(HERE, "texpreview.py"))
SIZE = 512
ORANGE = (225, 92, 24)
# our name -> the vanilla material; every gun on the torso, and nothing else on the suit, uses these
GUNS = {n: "weapons/" + p for n, p in {
    "GunHandReceiver": "handmadeshotgun/handmadeshotgun_receiver", "GunHandBarrels": "handmadeshotgun/handmadeshotgun_barrels",
    "GunHandStocks": "handmadeshotgun/handmadeshotgun_stocks", "GunCombatReceiver": "combatshotgun/combatshotgunreciever",
    "GunCombat": "combatshotgun/combatshotgun", "GunCombatShroud": "combatshotgun/combatshotgunshroudedbarrel",
    "GunDoubleReceiver": "shotgun/shotgunreceiver", "GunDoubleBarrel": "shotgun/shotgunbarrellong", "GunDoubleStock": "shotgun/shotgunstock"}.items()}
LIGHT, SHELL = "setdressing/trafficlights01", "weapons/shotgun/shotgunshell"
LENSES = (((.899, .410), (235, 30, 20)), ((.9325, .431), (250, 165, 20)), ((.909, .4646), (40, 215, 80)))      # each lens's middle on the light's texture
RADIUS = .0195


def swap(strings):
    """A model's string table with the materials painted here replaced by ours (matched by file name: the models spell the folders in several ways)."""
    ours = {os.path.basename(v): k for k, v in GUNS.items()}
    ours.update({os.path.basename(LIGHT): "TrafficLight", os.path.basename(SHELL): "Shell"})

    def one(s):
        if s.lower().endswith("setdressing\\autoparts\\autochromeparts01.bgsm"):      # its texture does not exist (purple in game); the props folder has the good one
            return "materials\\Props\\AutoParts\\AutoChromeParts01.bgsm"
        name = s.lower().replace("\\", "/").rsplit("/", 1)[-1]
        return "materials\\PAX\\Scrappy%s.bgsm" % ours[name[:-5]] if name.endswith(".bgsm") and name[:-5] in ours else s
    return [one(s) for s in strings]


def orange(c):
    light = (c[0] * 3 + c[1] * 6 + c[2]) / 10
    return tuple(min(255, round(.2 * c[k] + 1.8 * light * ORANGE[k] / 128)) for k in range(3))


def main():
    src, template, out = sys.argv[1:4]
    files, template = P["index"]([src]), open(template, "rb").read()
    for d in ("Textures/PAX", "Materials/PAX"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    for name, material in [*GUNS.items(), ("TrafficLight", LIGHT), ("Shell", SHELL)]:
        bgsm = open(files["materials/%s.bgsm" % material], "rb").read()
        old = P["strings_of"](bgsm)[0]
        raw = P["pixels"](files["textures/" + old.lower().replace("\\", "/")], SIZE)
        img = [[tuple(raw[(y * SIZE + x) * 3:(y * SIZE + x) * 3 + 3]) for x in range(SIZE)] for y in range(SIZE)]
        if name == "TrafficLight":
            for (u, v), rgb in LENSES:
                for y in range(int((v - RADIUS) * SIZE), int((v + RADIUS) * SIZE) + 2):
                    for x in range(int((u - RADIUS) * SIZE), int((u + RADIUS) * SIZE) + 2):
                        if ((x + .5) / SIZE - u) ** 2 + ((y + .5) / SIZE - v) ** 2 < RADIUS ** 2:
                            k = .75 + .4 * (sum(img[y][x]) / 3) / 110          # the glass keeps some of its shading
                            img[y][x] = tuple(min(255, round(c * k)) for c in rgb)
        elif name == "Shell":                               # the game's are nearly brown on a dark arm
            img = [[tuple(min(255, round(c * 1.9)) for c in p) for p in row] for row in img]
        else:
            img = [[orange(p) for p in row] for row in img]
        new = "PAX/Scrappy%s_d.dds" % name
        field = struct.pack("<I", len(old) + 1) + old.encode() + b"\0"
        if bgsm.count(field) != 1:
            raise SystemExit("FAIL: %s is not in %s exactly once" % (old, material))
        chrome["write_bgra"](os.path.join(out, "Textures", new), template, img)
        with open(os.path.join(out, "Materials/PAX/Scrappy%s.bgsm" % name), "wb") as f:
            f.write(bgsm.replace(field, struct.pack("<I", len(new) + 1) + new.encode() + b"\0"))
    print("wrote %d textures and materials" % (len(GUNS) + 2))


if __name__ == "__main__":
    main()
