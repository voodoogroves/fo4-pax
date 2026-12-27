#!/usr/bin/env python3
"""Draw power armor models with their real textures, posed on the skeleton. Standard library plus ffmpeg (which reads the game's textures).

  python3 -I texpreview.py OUT.png SKELETON.nif --root DIR [--root DIR ...] [--view front,back,left,right,fl,br] [--size 420] [--box x0,x1,y0,y1,z0,z1] MODEL.nif ...

--root: folders holding materials/ and textures/ (any case), searched in order. Plain light from the viewer's upper left, no shine or glow, so the game looks
richer; use it to judge color, fit and texture direction. A palette material (power armor) is colored through its palette's first row. A shape whose texture is
not found is drawn magenta and named. Shapes with their own light are drawn in that color. The pictures are derived from game files: keep them out of every repo.
"""
import argparse
import os
import runpy
import struct
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
place = runpy.run_path(os.path.join(HERE, "placeshield.py"))
nifpreview = place["nifpreview"]
Nif = place["Nif"]
VIEWS = {"front": ((0, -1), (-1, 0)), "back": ((0, 1), (1, 0)), "right": ((-1, 0), (0, 1)), "left": ((1, 0), (0, -1)),
         "fl": ((.7071, -.7071), (-.7071, -.7071)), "br": ((-.7071, .7071), (.7071, .7071)), "fr": ((-.7071, -.7071), (-.7071, .7071)), "bl": ((.7071, .7071), (.7071, -.7071))}
SIZE = 512


def index(roots):
    found = {}
    for root in roots:
        for d, _, files in os.walk(root):
            for f in files:
                if f.lower().endswith((".dds", ".bgsm")):
                    p = os.path.join(d, f)
                    key = p[len(root):].lower().strip("/")
                    for top in ("materials/", "textures/"):
                        if top in key:
                            found.setdefault(key[key.index(top):], p)
    return found


def pixels(path, size=SIZE, height=None):
    with open(path, "rb") as f:
        head = f.read(148)
    bgra = head[84:88] == b"DX10" and struct.unpack_from("<I", head, 128)[0] == 87      # ffmpeg reads this one with red and blue the wrong way round (checked on Cherry Bomb's palette)
    swap = "colorchannelmixer=rr=0:rb=1:br=1:bb=0," if bgra else ""
    return subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-vf", "format=gbrp,%sscale=%d:%d:flags=area" % (swap, size, height or size), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          check=True, capture_output=True).stdout


def strings_of(bgsm):
    out, at = [], 63
    for _ in range(9):
        n = struct.unpack_from("<I", bgsm, at)[0]
        out.append(bgsm[at + 4:at + 3 + n].decode("latin1"))
        at += 4 + n
    return out


class Paint:
    def __init__(self, roots):
        self.files, self.made = index(roots), {}

    def of(self, nif, block):
        """The texture (rgb bytes) or flat color for a shape block."""
        shader = struct.unpack_from("<i", nif.d, nif.av_object(block)[2] + 20)[0]
        if shader < 0:
            return (255, 0, 255)
        kind, at, _ = nif.blocks[shader]
        if kind == "BSEffectShaderProperty":
            n = struct.unpack_from("<I", nif.d, at + 36)[0]
            return tuple(min(255, max(0, int(255 * c))) for c in struct.unpack_from("<3f", nif.d, at + 44 + n + 16))
        key = nif.string(struct.unpack_from("<i", nif.d, at + 4)[0]).lower().replace("\\", "/")
        textures = struct.unpack_from("<i", nif.d, at + 40)[0]
        mark = key
        if not key and textures >= 0:                      # no material: remember it by its texture, or all such shapes would share the first one's
            nif.p = nif.blocks[textures][1]
            mark = [nif._sized() for _ in range(nif._u("I"))][0].lower()
        if mark not in self.made:
            self.made[mark] = self.read(key, nif, textures)
        return self.made[mark]

    def read(self, key, nif, textures):
        names = []
        if key in self.files:
            names = strings_of(open(self.files[key], "rb").read())
        elif textures >= 0:                                # no material: the model's own texture list
            nif.p = nif.blocks[textures][1]
            names = [nif._sized().lower().replace("\\", "/").removeprefix("textures/") for _ in range(nif._u("I"))]
        tex = self.files.get("textures/" + names[0].lower().replace("\\", "/")) if names else None
        if names == [""] or "blank" in key:                # an empty decal, invisible in the game
            return None
        if not tex:
            print("no texture:", key or "(none)", names[:1])
            return (255, 0, 255)
        img = pixels(tex)
        if len(names) > 3 and "palette" in names[3].lower():
            row = pixels(self.files["textures/" + names[3].lower()], 128, 128)[:384]
            return b"".join(row[(img[i] >> 1) * 3:(img[i] >> 1) * 3 + 3] for i in range(0, len(img), 3))
        return img


def load(models, bones, paint, box):
    tris = []
    for path in models:
        nif = Nif(path)
        at = [i for i, b in enumerate(nif.blocks) if b[0] in nifpreview["SHAPES"]]
        by_name = {nif.av_object(i)[0]: i for i in at}
        for shape in place["posed"](path, bones):
            i = by_name[shape["name"]]
            p = nif.av_object(i)[2]
            stride = (struct.unpack_from("<Q", nif.d, p + 28)[0] & 15) * 4
            uv = [struct.unpack_from("<2e", nif.d, p + 46 + v * stride + 8) for v in range(len(shape["verts"]))]
            tex = paint.of(nif, i)
            if tex is None:
                continue
            for t in shape["tris"]:
                v = [shape["verts"][k] for k in t]
                if len(set(t)) == 3 and (not box or all(box[2 * k] <= sum(q[k] for q in v) / 3 <= box[2 * k + 1] for k in range(3))):
                    tris.append((v, [uv[k] for k in t], tex))
    return tris


def draw(tris, view, size, span):
    (dx, dy), (rx, ry) = VIEWS[view]                       # where the eye looks, and what is to its right
    cx, cz, scale = span
    zbuf, out = [-1e9] * (size * size), bytearray(b"\x2a\x2d\x33" * (size * size))
    for v, uv, tex in tris:
        s = [(size / 2 + (p[0] * rx + p[1] * ry - cx[0] * rx - cx[1] * ry) * scale, size / 2 - (p[2] - cz) * scale, -(p[0] * dx + p[1] * dy)) for p in v]
        area = (s[1][0] - s[0][0]) * (s[2][1] - s[0][1]) - (s[2][0] - s[0][0]) * (s[1][1] - s[0][1])
        if abs(area) < 1e-9:
            continue
        a, b = [tuple(v[k][q] - v[0][q] for q in range(3)) for k in (1, 2)]
        n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
        ln = (n[0] ** 2 + n[1] ** 2 + n[2] ** 2) ** .5 or 1
        toward = -(n[0] * dx + n[1] * dy) / ln
        if toward <= 0:                                    # the game does not draw back faces either
            continue
        light = 1.0 if isinstance(tex, tuple) else 0.35 + 0.8 * max(0.0, 0.75 * toward + 0.55 * n[2] / ln - 0.25 * (n[0] * rx + n[1] * ry) / ln)
        x0, x1 = max(0, int(min(p[0] for p in s))), min(size - 1, int(max(p[0] for p in s)) + 1)
        y0, y1 = max(0, int(min(p[1] for p in s))), min(size - 1, int(max(p[1] for p in s)) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                w1 = ((x - s[0][0]) * (s[2][1] - s[0][1]) - (s[2][0] - s[0][0]) * (y - s[0][1])) / area
                w2 = ((s[1][0] - s[0][0]) * (y - s[0][1]) - (x - s[0][0]) * (s[1][1] - s[0][1])) / area
                if w1 < 0 or w2 < 0 or w1 + w2 > 1:
                    continue
                w0 = 1 - w1 - w2
                z = w0 * s[0][2] + w1 * s[1][2] + w2 * s[2][2]
                o = y * size + x
                if z <= zbuf[o]:
                    continue
                zbuf[o] = z
                if isinstance(tex, tuple):
                    c = tex
                else:
                    u, w = (w0 * uv[0][k] + w1 * uv[1][k] + w2 * uv[2][k] for k in (0, 1))
                    i = (int(w * SIZE) % SIZE * SIZE + int(u * SIZE) % SIZE) * 3
                    c = tex[i:i + 3]
                out[o * 3:o * 3 + 3] = bytes(min(255, int(q * light)) for q in c)
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("skeleton")
    ap.add_argument("models", nargs="+")
    ap.add_argument("--root", action="append", default=[])
    ap.add_argument("--view", default="front,back,left,right,fl,br")
    ap.add_argument("--size", type=int, default=420)
    ap.add_argument("--box")
    args = ap.parse_args()
    box = [float(x) for x in args.box.split(",")] if args.box else None
    tris = load(args.models, place["skeleton"](args.skeleton), Paint(args.root), box)
    lo, hi = [min(p[k] for t in tris for p in t[0]) for k in range(3)], [max(p[k] for t in tris for p in t[0]) for k in range(3)]
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    scale = args.size * 0.95 / max(b - a for a, b in zip(lo, hi))
    views = args.view.split(",")
    # one process a view
    jobs = []
    for name in views:
        r, w = os.pipe()
        if os.fork() == 0:
            os.close(r)
            with os.fdopen(w, "wb") as f:
                f.write(draw(tris, name, args.size, (mid, mid[2], scale)))
            os._exit(0)
        os.close(w)
        jobs.append(os.fdopen(r, "rb"))
    pics = [j.read() for j in jobs]
    cols = min(3, len(views))
    rows = (len(views) + cols - 1) // cols
    n = args.size
    sheet = bytearray(cols * n * rows * n * 3)
    for k, pic in enumerate(pics):
        for y in range(n):
            o = ((k // cols * n + y) * cols * n + k % cols * n) * 3
            sheet[o:o + n * 3] = pic[y * n * 3:(y + 1) * n * 3]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (cols * n, rows * n), "-i", "-", "-frames:v", "1", args.out], input=bytes(sheet), check=True)
    print("drew %s: %s" % (args.out, ", ".join(views)))


if __name__ == "__main__":
    main()
