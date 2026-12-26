#!/usr/bin/env python3
"""Color ideas for the Juggernaut, drawn on the real models: a rough recolor of each part's texture that keeps its shading, wear and rust. Not the paint itself.

  python3 -I colors.py SCHEME VIEW OUT.png SKELETON.nif PAINTROOT MODEL.nif ...      (VIEW as in texpreview.py; one picture each, so run them side by side)
"""
import os
import runpy
import subprocess
import sys

T = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texpreview.py"))
SIZE = 520
GROUPS = {"t51": ("t51",), "cowl": ("sentryhead",), "belly": ("sentrytorsoarmor",), "legs": ("sentrylegarmor",), "arms": ("sentryarms",), "tubes": ("sentryshoulderlauncher",),
          "neck": ("sentrytorso",), "tank": ("tank1",), "helmet": ("robosentryhelmet", "roboarmorassaultronhelm", "roboneckcuff")}
IVORY, DARK, TANK, GOLD = (178, 168, 142), (73, 72, 70), (58, 59, 61), (126, 98, 52)
GRAY, RED = (104, 111, 115), (96, 42, 35)
OCHRE, BLACK, WHITE = (148, 106, 40), (42, 41, 40), (178, 173, 158)
METAL, BRASS = (66, 69, 74), (134, 106, 62)
SCHEMES = {"ivory": dict(t51=IVORY, cowl=DARK, belly=DARK, legs=DARK, arms=DARK, tubes=GOLD, neck=DARK, tank=TANK, helmet=GOLD),
           "gray": dict(t51=GRAY, cowl=GRAY, belly=GRAY, legs=RED, arms=GRAY, tubes=DARK, neck=DARK, tank=DARK, helmet=GRAY),
           "ochre": dict(t51=OCHRE, cowl=OCHRE, belly=BLACK, legs=OCHRE, arms=BLACK, tubes=BLACK, neck=BLACK, tank=BLACK, helmet=WHITE),
           "brass": dict(t51=METAL, cowl=METAL, belly=METAL, legs=METAL, arms=METAL, tubes=BRASS, neck=BRASS, tank=TANK, helmet=BRASS)}


def tone(c, to, middle, gain=1.15, most=1.45, least=0.0):
    """One color of a texture in paint `to`: its light and dark kept (`middle` is the texture's usual brightness), rust and deep shade mostly left alone,
    unless `least` says how light the paint stays even there."""
    r, g, b = c
    top = max(c)
    shade = max(least, min(most, (top / middle) ** 1.5))
    rust = min(1.0, max(0.0, ((r - b) / (top + 1) - 0.42) * 5)) * (r > g > b)
    keep = max(0.2, 0.85 * rust, 0.5 * max(0.0, 1 - top / (0.45 * middle)))
    if least:
        keep = min(keep, 0.25)
    return bytes(min(255, int(gain * (keep * o + (1 - keep) * t * shade))) for o, t in zip(c, to))


def recolor(img, to):
    light = sorted(max(img[i:i + 3]) for i in range(0, len(img), 3 * 37))
    middle, seen = max(30, light[len(light) // 2]), {}
    return b"".join(seen[c] if c in seen else seen.setdefault(c, tone(c, to, middle)) for c in (tuple(img[i:i + 3]) for i in range(0, len(img), 3)))


def main():
    scheme, view, out, skeleton, root, models = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6:]

    class Paint(T["Paint"]):
        def read(self, key, nif, textures):
            img = super().read(key, nif, textures)
            name = os.path.basename(key)
            group = next((g for g, starts in sorted(GROUPS.items(), key=lambda q: -max(map(len, q[1]))) if name.startswith(starts)), None)
            if not isinstance(img, bytes) or group is None:
                print("left as it is:", key)
                return img
            return recolor(img, SCHEMES[scheme][group])
    tris = T["load"](models, T["place"]["skeleton"](skeleton), Paint([root]), None)
    lo, hi = [min(p[k] for t in tris for p in t[0]) for k in range(3)], [max(p[k] for t in tris for p in t[0]) for k in range(3)]
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    pic = T["draw"](tris, view, SIZE, (mid, mid[2], SIZE * 0.95 / max(b - a for a, b in zip(lo, hi))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SIZE, SIZE), "-i", "-", "-frames:v", "1", out], input=pic, check=True)


if __name__ == "__main__":
    main()
