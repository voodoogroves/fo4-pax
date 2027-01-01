"""The King's stone armor: new color textures for the T-60's body, arms and legs, carved from a stone of the game's own, with our cracks, dust and worn edges.

  K = runpy.run_path("kingstone.py"); rgba = K["carve"](scene, "grave", "body", 1024)     # scene: whisperer2/scene.py

`rgba` is the color, and in its fourth channel the cracks (255 = deepest), which is the map for a glow. Both arms share one texture in the game, as do both legs.
The dark parts of the T-60 (rubber, bare metal) become a darker stone. Sources go to work/king-stone/src; everything made here comes from game files: keep it out of every repo.
"""
import math
import os
import struct
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(os.path.dirname(HERE), "work", "king-stone")
# stone: the game's texture; base: its color on the suit; knobs: size of a tile, contrast, how much of its own hue, width of the cracks, how many (0 to 1), dust
LOOKS = {"chapel": dict(stone="dlc06/interiors/vault/dlc06vaultlimestone01", base=(124, 121, 113), knobs=(46, .8, .5, .17, .46, .5)),
         "grave": dict(stone="architecture/quarry/qrymarblerough01dirtyall", base=(82, 84, 78), knobs=(52, 1.1, .7, .18, .48, .7)),
         "slate": dict(stone="landscape/rocks/commonwealthrockslab01", base=(52, 54, 58), knobs=(60, 1.1, .6, .19, .48, .45))}
PIECES = {"body": ("t60body01", ("body",)), "arm": ("t60arm01", ("larm", "rarm")), "leg": ("t60leg01", ("lleg", "rleg"))}


def pixels(path, size, fmt):
    return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-frames:v", "1", "-vf", "scale=%d:%d:flags=area,format=%s" % (size, size, fmt), "-f", "rawvideo", "-pix_fmt", fmt, "-"],
                          check=True, capture_output=True).stdout


def triangles(scene, piece):
    """(points, normals, texture places) of each triangle, the second side mirrored onto the first."""
    stem, models = PIECES[piece]
    out = []
    for n, m in enumerate(models):
        flip = -1 if n else 1
        path = scene["PA"] + "mods/pa_t60_%s.nif" % m
        for s in scene["read"](path, scene["place"]["posed"](path, scene["place"]["skeleton"](scene["PA"] + "skeleton.nif"))):
            if not s["tex"] or stem not in s["tex"]:
                continue
            V, N = [(x * flip, y, z) for x, y, z in s["verts"]], {}
            key = lambda v: tuple(round(q, 2) for q in v)
            for a, b, c in s["tris"]:
                e, g = [q - p for p, q in zip(V[a], V[b])], [q - p for p, q in zip(V[a], V[c])]
                k = [flip * q for q in (e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0])]
                for i in (a, b, c):
                    N[key(V[i])] = [p + q for p, q in zip(N.get(key(V[i]), (0, 0, 0)), k)]
            out += [struct.pack("<24f", *(q for i in t for q in V[i]), *(q / (math.hypot(*N[key(V[i])]) or 1) for i in t for q in N[key(V[i])]), *(q for i in t for q in s["uv"][i])) for t in s["tris"]]
    return out


def carve(scene, look, piece, size):
    os.makedirs(WORK + "/src", exist_ok=True)
    exe, src = WORK + "/kingstone", HERE + "/kingstone.c"
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.run(["cc", "-O3", "-march=native", "-fopenmp", "-w", "-o", exe + ".%d" % os.getpid(), src, "-lm"], check=True)
        os.replace(exe + ".%d" % os.getpid(), exe)
    L, tris, stem = LOOKS[look], triangles(scene, piece), "actors/powerarmor/" + PIECES[piece][0]
    names = [n + e for n, e in ((stem, "_d.dds"), (stem, "_n.dds"), (L["stone"], "_d.dds"))]
    scene["fetch"]("tex", ["textures/" + n for n in names])
    d, n, stone = (scene["fetch"].__globals__["SRC"] + "/textures/" + q for q in names)
    with tempfile.TemporaryDirectory() as t:
        with open(t + "/in", "wb") as f:
            f.write(struct.pack("<3i9f", size, 1024, len(tris), *L["base"], *L["knobs"]) + b"".join(tris) + pixels(d, size, "gray") + pixels(n, size, "rgb24") + pixels(stone, 1024, "rgb24"))
        subprocess.run([exe, t + "/in", t + "/out"], check=True)
        return open(t + "/out", "rb").read()
