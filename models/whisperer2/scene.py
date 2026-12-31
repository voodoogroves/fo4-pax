"""Fast textured pictures for mockups: reads the game's models and textures, unpacking what is missing, and draws with draw.c.

  R = runpy.run_path("scene.py"); parts = R["load"]("dlc03/setdressing/whalebones/dlc03whalebonestuskl")
  R["picture"](parts, "out.png", views, size)

A part is a dict: verts, tris, uv, tex (a texture key or None), col (tint, 255 = as is), glow. Coordinates: X the wearer's right, Y forward, Z up.
Sources and pictures come from game files: they stay in the git-ignored work folder. Standard library, ffmpeg, a C compiler and baunpack.
"""
import math, os, runpy, struct, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(HERE)
MAIN = os.path.dirname(MODELS).split("/work/wt-")[0]
SRC, OUT = MAIN + "/work/whisperer2/src", MAIN + "/work/renders/whisperer2"
DATA = os.path.expanduser("~/.local/share/Steam/steamapps/common/Fallout 4/Data/")
UNPACK = os.path.expanduser("~/.local/bin/baunpack")
P = runpy.run_path(MODELS + "/texpreview.py")
place, NP = P["place"], P["nifpreview"]
Nif, SHAPES, PA = place["Nif"], NP["SHAPES"], os.path.expanduser("~/Games/pax-build/extracted/meshes/actors/powerarmor/characterassets/")
os.makedirs(SRC, exist_ok=True); os.makedirs(OUT, exist_ok=True)
ARCHIVES = {k: sorted(DATA + f for f in os.listdir(DATA) if f.endswith(".ba2") and not f.startswith("cc") and any(w in f for w in ws))
            for k, ws in (("mesh", ("Meshes.ba2", "MeshesExtra", "- Main.ba2")), ("mat", ("Materials", "- Main.ba2")), ("tex", ("Textures",)))}
TEX, MATS, OF = {}, {}, {}      # OF: texture key -> (model file, shape block, material file) it was first met on


def fetch(kind, names):
    names = [n for n in names if not os.path.exists(SRC + "/" + n)]
    if names:
        subprocess.run([UNPACK, *ARCHIVES[kind], "--", *names], cwd=SRC, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for d, _, fs in os.walk(SRC):                       # the archives mix upper and lower case
            for f in fs:
                p = os.path.join(d, f)
                q = SRC + p[len(SRC):].lower()
                if p != q:
                    os.makedirs(os.path.dirname(q), exist_ok=True); os.replace(p, q)


def texture(name, size=512):
    """Key of a texture (path below textures/), read as RGBA; None if there is none."""
    name = name.lower().replace("\\", "/").removeprefix("textures/")
    if name not in TEX:
        path = SRC + "/textures/" + name
        fetch("tex", ["textures/" + name])
        if not os.path.exists(path):
            print("no texture", name); TEX[name] = None; return None
        px = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-vf", "scale=%d:%d:flags=area,format=rgba" % (size, size), "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True, check=True).stdout
        TEX[name] = (size, size, px)
    return name if TEX[name] else None


LAST = [None]


def material(nif, i):
    """(texture key, alpha tested) of a shape."""
    shader = struct.unpack_from("<i", nif.d, nif.av_object(i)[2] + 20)[0]
    if shader < 0 or nif.blocks[shader][0] == "BSEffectShaderProperty":
        return None
    at = nif.blocks[shader][1]
    key = nif.string(struct.unpack_from("<i", nif.d, at + 4)[0]).lower().replace("\\", "/")
    if key and not key.startswith("materials/"):
        key = "materials/" + key.split("materials/")[-1]
    LAST[:] = [key]
    if key and key not in MATS:
        fetch("mat", [key]); names = []
        if os.path.exists(SRC + "/" + key):
            names = P["strings_of"](open(SRC + "/" + key, "rb").read())
        MATS[key] = names
    names = MATS.get(key) or []
    if not names or not names[0]:
        ts = struct.unpack_from("<i", nif.d, at + 40)[0]
        if ts < 0: return None
        nif.p = nif.blocks[ts][1]
        names = [nif._sized() for _ in range(nif._u("I"))]
    return texture(names[0]) if names and names[0] else None


def read(path, shapes=None):
    """Every shape of a model file with its texture coordinates; shapes: ready (posed) shapes to take the points from, by name."""
    nif, out = Nif(path), []
    found = [i for i, b in enumerate(nif.blocks) if b[0] in SHAPES and struct.unpack_from("<I", nif.d, nif.av_object(i)[2] + 42)[0]]
    for n, (i, s) in enumerate(zip(found, list(shapes or nif.shapes()))):
        p = nif.av_object(i)[2]
        desc = struct.unpack_from("<Q", nif.d, p + 28)[0]
        stride, off = (desc & 15) * 4, 16 if desc >> 44 & 0x400 else 8
        uv = [struct.unpack_from("<2e", nif.d, p + 46 + v * stride + off) for v in range(len(s["verts"]))]
        LAST[:] = [None]; tex = material(nif, i)
        if tex: OF.setdefault(tex, (path, i, LAST[0]))
        out.append(dict(verts=[tuple(v) for v in s["verts"]], tris=[tuple(t) for t in s["tris"] if len(set(t)) == 3], uv=uv, tex=tex, col=(255, 255, 255), glow=0, name=s["name"], of=os.path.basename(path)[:-4], index=n))
    return out


def load(name):
    name = "meshes/" + name.lower().removesuffix(".nif") + ".nif"
    fetch("mesh", [name])
    return read(SRC + "/" + name)


def suit(pieces=("body", "helmet", "larm", "rarm", "lleg", "rleg"), frame=True, col=(48, 62, 50), fcol=(60, 60, 60), model="x1"):
    """The posed X-01, tinted dark, on its frame."""
    bones, out = place["skeleton"](PA + "skeleton.nif"), []
    for path, c, piece in [(PA + "mods/pa_%s_%s.nif" % (model, n), col, n) for n in pieces] + [(PA + "frame.nif", fcol, "frame")] * bool(frame):
        for s in read(path, place["posed"](path, bones)):
            if "decal" in s["name"].lower(): continue
            out.append(dict(s, col=c, piece=piece))
    return out


def picture(parts, path, views, size=(700, 900), cols=3, bg=(150, 154, 156), centre=(0, -4, 78), half=88, persp=700):
    """views: list of (forward vector, optional dict overriding centre, half, persp)."""
    keys, blob, tris = [], [], []
    for s in parts:
        V, N, at = s["verts"], {}, []
        if s.get("tex") and s["tex"] not in keys: keys.append(s["tex"])
        k = keys.index(s["tex"]) if s.get("tex") else -1
        spot = [(round(v[0], 2), round(v[1], 2), round(v[2], 2)) for v in V]
        flat = []
        for a, b, c in s["tris"]:
            p, q, r = V[a], V[b], V[c]
            e, g = (q[0]-p[0], q[1]-p[1], q[2]-p[2]), (r[0]-p[0], r[1]-p[1], r[2]-p[2])
            n = (e[1]*g[2]-e[2]*g[1], e[2]*g[0]-e[0]*g[2], e[0]*g[1]-e[1]*g[0]); flat.append(n)
            for i in (a, b, c):
                m = N.setdefault(spot[i], [0, 0, 0]); m[0] += n[0]; m[1] += n[1]; m[2] += n[2]
        col, glow, uv = bytes(int(min(255, x)) for x in s.get("col", (255,)*3)) + b"\0", s.get("glow", 0), s.get("uv") or [(0, 0)] * len(V)
        for (a, b, c), n in zip(s["tris"], flat):
            ns = []
            for i in (a, b, c):
                m = N[spot[i]]; d = m[0]*n[0]+m[1]*n[1]+m[2]*n[2]; l = math.sqrt((m[0]**2+m[1]**2+m[2]**2)*(n[0]**2+n[1]**2+n[2]**2)) or 1
                ns += m if d > .45 * l else n
            blob.append(struct.pack("<24ffi", *V[a], *V[b], *V[c], *uv[a], *uv[b], *uv[c], *ns, glow, k) + col)
    w, h = size; rows = -(-len(views) // cols); cams = []
    for n, (f, *o) in enumerate(views):
        o = dict(dict(centre=centre, half=half, persp=persp), **(o[0] if o else {}))
        l = math.sqrt(sum(x*x for x in f)); f = [x/l for x in f]
        up = (0, 0, 1) if abs(f[2]) < .98 else (0, 1, 0)
        r = [f[1]*up[2]-f[2]*up[1], f[2]*up[0]-f[0]*up[2], f[0]*up[1]-f[1]*up[0]]; l = math.sqrt(sum(x*x for x in r)); r = [x/l for x in r]
        u = [r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]]
        cams.append(struct.pack("<14f4i", *o["centre"], *r, *u, *f, o["half"], o["persp"], n % cols * w, n // cols * h, w, h))
    exe = MAIN + "/work/whisperer2/draw"
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(HERE + "/draw.c"):
        subprocess.run(["cc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-w", "-o", exe, HERE + "/draw.c", "-lm"], check=True)
    if not os.path.isabs(path): path = OUT + "/" + path
    with tempfile.NamedTemporaryFile(suffix=".scene") as t:
        t.write(struct.pack("<i", len(keys)))
        for k in keys: t.write(struct.pack("<2i", *TEX[k][:2])); t.write(TEX[k][2])
        t.write(struct.pack("<i", len(blob))); t.write(b"".join(blob)); t.write(struct.pack("<i", len(cams))); t.write(b"".join(cams)); t.write(struct.pack("<3f", *bg)); t.flush()
        ppm = path[:-4] + ".ppm"
        subprocess.run([exe, t.name, ppm, str(w * min(cols, len(views))), str(h * rows)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ppm, path], check=True); os.remove(ppm)
    print(path, len(blob), "triangles")


def sheet(names, path, cols=6, cell=(330, 330), turn=(0.5, 1, -.35)):
    """Each model on its own in a cell, scaled to fit, laid out along X far apart."""
    parts, views, x = [], [], 0
    for n in names:
        ps = [p for p in load(n) if p["tris"]]
        vs = [v for p in ps for v in p["verts"]]
        if not vs: print("empty", n); continue
        lo, hi = [min(v[k] for v in vs) for k in range(3)], [max(v[k] for v in vs) for k in range(3)]
        big = max(hi[k] - lo[k] for k in range(3)); s = 10 / big; m = [(a + b) / 2 for a, b in zip(lo, hi)]
        print("%2d %-28s size %s tris %d %s" % (len(views), n.split("/")[-1], " ".join("%.0f" % (hi[k]-lo[k]) for k in range(3)), sum(len(p["tris"]) for p in ps), {p["tex"] for p in ps}))
        parts += [dict(p, verts=[(x + (v[0]-m[0])*s, (v[1]-m[1])*s, (v[2]-m[2])*s) for v in p["verts"]]) for p in ps]
        views.append((turn, dict(centre=(x, 0, 0), half=6.4, persp=0))); x += 30
    picture(parts, path, views, cell, cols)
