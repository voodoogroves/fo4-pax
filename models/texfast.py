"""juggernaut_scratch/fast.py's six-view picture with the game's real textures, for mockups that move parts about. Standard library plus ffmpeg.

  T = runpy.run_path("texfast.py"); paint = T["paint"](roots); T["coat"](Nif, paint)   # before reading models: every shape then carries "uv" and "paint"
  T["render"](parts, size, path, cols)                                                # parts as fast.py takes them

A shape without "paint" gets its flat color from cols. Both sides of every face are drawn, so an inside-out part does NOT show here (texpreview.py on the
finished model shows that). Plain light, no shine or normal maps. Pictures come from game files: keep them out of every repo.
"""
import math, os, runpy, struct

HERE = os.path.dirname(os.path.abspath(__file__))
F = runpy.run_path(os.path.join(HERE, "juggernaut_scratch/fast.py"))
P = runpy.run_path(os.path.join(HERE, "texpreview.py"))
SHAPES, vb, SIZE = P["nifpreview"]["SHAPES"], F["vb"], P["SIZE"]
paint = P["Paint"]


def coat(cls, brush):
    """Make this reader's shapes() add each vertex's texture coordinates ("uv") and the shape's texture ("paint")."""
    if getattr(cls, "coated", False):
        return
    plain = cls.shapes

    def shapes(self):
        found = []
        for i, (kind, _, _) in enumerate(self.blocks):
            if kind in SHAPES:
                p = self.av_object(i)[2]
                if struct.unpack_from("<I", self.d, p + 42)[0]:      # the plain reader skips a shape with no data too
                    found.append((i, p))
        for (i, p), s in zip(found, list(plain(self)), strict=True):
            stride = (struct.unpack_from("<Q", self.d, p + 28)[0] & 15) * 4
            uv = [struct.unpack_from("<2e", self.d, p + 46 + v * stride + (16 if len_full(self, p) else 8)) for v in range(len(s["verts"]))]
            tex = brush.of(self, i)
            yield s if tex == (255, 0, 255) else dict(s, uv=uv, paint=tex)       # texture not found (it says which): flat color
    cls.shapes, cls.coated = shapes, True


def len_full(nif, p):
    return struct.unpack_from("<Q", nif.d, p + 28)[0] >> 44 & 0x400  # full-precision positions take 16 bytes, not 8


def _view(v):
    parts, size, cols, centre, radius = F["_view"].__globals__["_J"]
    big = size * 2
    scale, B = big * .47 / radius, vb(F["VIEWS"][v][1], F["VIEWS"][v][2])
    px, dep = bytearray([225]) * (big * big * 3), [math.inf] * (big * big)
    for num, (sh, tris) in parts:
        tex = sh.get("paint", cols[(num - 1) % len(cols)][1])
        if tex is None:                                              # an empty decal
            continue
        flat, uv, at = isinstance(tex, tuple), sh.get("uv"), {}
        for i in {i for t in tris for i in t}:
            q = [sh["verts"][i][a] - centre[a] for a in range(3)]
            x, y, z = (sum(q[a] * ax[a] for a in range(3)) for ax in B)
            at[i] = (big / 2 + x * scale, big / 2 - y * scale, z * scale)
        for t in tris:
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = (at[i] for i in t)
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9:
                continue
            nx, ny = (y1 - y0) * (z2 - z0) - (z1 - z0) * (y2 - y0), (z1 - z0) * (x2 - x0) - (x1 - x0) * (z2 - z0)
            k = (-1 if area > 0 else 1) / math.sqrt(nx * nx + ny * ny + area * area)      # turned to face the viewer; screen y runs down
            l = min(1.3, .4 + .85 * max(0, .7 * abs(area) * abs(k) - .55 * ny * k - .3 * nx * k))
            if flat:
                c = bytes(min(255, int(q * l)) for q in tex)
            else:
                (u0, v0), (u1, v1), (u2, v2) = (uv[i] for i in t)
            for py in range(max(0, int(min(y0, y1, y2))), min(big, int(max(y0, y1, y2)) + 1)):
                cy = py + .5
                for x in range(max(0, int(min(x0, x1, x2))), min(big, int(max(x0, x1, x2)) + 1)):
                    b1 = ((x + .5 - x0) * (y2 - y0) - (x2 - x0) * (cy - y0)) / area
                    b2 = ((x1 - x0) * (cy - y0) - (x + .5 - x0) * (y1 - y0)) / area
                    if b1 < 0 or b2 < 0 or b1 + b2 > 1:
                        continue
                    z, o = z0 + b1 * (z1 - z0) + b2 * (z2 - z0), py * big + x
                    if z >= dep[o]:
                        continue
                    dep[o] = z
                    if not flat:
                        b0 = 1 - b1 - b2
                        i = (int((b0 * v0 + b1 * v1 + b2 * v2) * SIZE) % SIZE * SIZE + int((b0 * u0 + b1 * u1 + b2 * u2) * SIZE) % SIZE) * 3
                        c = bytes((min(255, int(tex[i] * l)), min(255, int(tex[i + 1] * l)), min(255, int(tex[i + 2] * l))))
                    px[3 * o:3 * o + 3] = c
    rows = []
    for y in range(size):
        a, b, r = px[6 * big * y:6 * big * y + 3 * big], px[6 * big * y + 3 * big:6 * big * y + 6 * big], bytearray(3 * size)
        for c in range(3):
            r[c::3] = bytes((p + q + s + u) >> 2 for p, q, s, u in zip(a[c::6], a[c + 3::6], b[c::6], b[c + 3::6]))
        rows.append(bytes(r))
    return rows


def render(parts, size, path, cols):
    F["render"].__globals__["_view"] = _view
    F["render"](parts, size, path, cols)


VIEWS = F["VIEWS"]
