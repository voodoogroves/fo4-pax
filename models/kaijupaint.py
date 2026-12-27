"""Kaiju's paint, tried on the mockup: a rusted army-green T-45 under plates gone to rust and grime. Standard library only.

  P = runpy.run_path("kaijupaint.py"); P["wear"](brush, rust=.12, crust=.8)     # brush: texpreview.py's Paint; before any model is read

rust: how much of the T-45's green has rusted through (0 to 1); crust: how much of the robot plates is rust, the rest dark steel.
The T-45's own chips and rust (the warm parts of its texture) are kept. In the game the green can be a palette (makegreen.py's way); the added rust and
grime need textures of their own.
"""
import math, random

N = 512
GREEN, OLDGREEN = (94, 104, 60), (74, 82, 50)
RUST, DEEP, BRIGHT = (94, 60, 42), (58, 40, 32), (124, 76, 46)
GRIME, STEEL = (46, 39, 31), (66, 64, 60)


def noise(seed, octaves):
    """N x N values, about 0 to 1 spread evenly, that wrap at the edges."""
    rnd, total = random.Random(seed), [0.0] * (N * N)
    for cells, weight in octaves:
        g = [[rnd.random() for _ in range(cells)] for _ in range(cells)]
        steps = []
        for i in range(N):
            f = i * cells / N
            a = int(f)
            f -= a
            steps.append((a, (a + 1) % cells, f * f * (3 - 2 * f)))
        for y, (r0, r1, fy) in enumerate(steps):
            row = [p + (q - p) * fy for p, q in zip(g[r0], g[r1])]
            o = y * N
            for x, (c0, c1, fx) in enumerate(steps):
                total[o + x] += weight * (row[c0] + (row[c1] - row[c0]) * fx)
    order = sorted(total[::7])
    lo, hi = order[len(order) // 50], order[-len(order) // 50]
    return [min(1.0, max(0.0, (v - lo) / (hi - lo))) for v in total]


def mix(a, b, f):
    return tuple(p + (q - p) * f for p, q in zip(a, b))


def step(v, edge, soft):
    return min(1.0, max(0.0, (v - edge) / soft + .5))


def paint(img, big, fine, suit, amount):
    out, mid = bytearray(len(img)), 80.0 if suit else 50.0
    wide = .3 if suit else .6                                                # small spots on the green, broad sheets on the plates
    ranked = sorted(wide * b + (1 - wide) * f for b, f in zip(big[::11], fine[::11]))
    edge = ranked[min(len(ranked) - 1, int((1 - amount) * len(ranked)))]     # so that `amount` of the surface is past it
    for i in range(N * N):
        r, g, b = img[3 * i:3 * i + 3]
        B, f = big[i], fine[i]
        light = ((r + g + b) / 3 / mid) ** .8
        rusty = step(wide * B + (1 - wide) * f, edge, .16)
        rust = mix(DEEP, RUST, min(1, 2 * f)) if f < .5 else mix(RUST, BRIGHT, 2 * f - 1)
        base = mix(OLDGREEN, GREEN, B) if suit else STEEL
        c = mix(base, rust, max(rusty, step(r - b, 22, 16) if suit else 0))  # the T-45's own rust stays rust
        c = mix(c, GRIME, .7 * step(big[(i + N * N // 2 + 171) % (N * N)], .66, .4))
        out[3 * i:3 * i + 3] = bytes(min(255, int(q * light)) for q in c)
    return bytes(out)


def wear(brush, rust=.12, crust=.8):
    big, fine = noise(45, ((6, 1), (13, .6), (29, .35))), noise(7, ((37, 1), (83, .8), (190, .6)))
    plain = brush.read

    def read(key, nif, textures):
        img = plain(key, nif, textures)
        suit = "powerarmor/t45" in key
        return paint(img, big, fine, suit, rust if suit else crust) if isinstance(img, bytes) and (suit or "wastelandrobotkit" in key) else img
    brush.read = read
