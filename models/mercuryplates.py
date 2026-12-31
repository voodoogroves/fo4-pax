#!/usr/bin/env python3
"""Which plates of the X-01 go chrome on Mercury's two test sets, as points on the armor's texture sheets (1024). Standard library plus ffmpeg (through mockup_mercury.py).

  python3 -I models/mercuryplates.py        # checks that no chrome plate shares its texture with a white one, and draws both to work/renders/mercury/chrome2

The armor's models are made of separate plates; each is known here by how many triangles it has.
"""
import collections, os, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = 1024
PLATES = {"body": {904: "chest", 449: "back", 350: "collar", 257: "groin", 204: "seat", 38: "skirt"},
          "arm": {524: "forearm", 260: "shoulder", 126: "upper arm", 106: "upper arm", 122: "skirt"},
          "leg": {933: "leg", 258: "foot", 144: "heel", 62: "knee disc"}}
MODEL = {"body": "body", "arm": "larm", "leg": "lleg"}     # the right limbs have the same texture
# Panels of the leg's one big plate, by their outline on its sheet: the hip plate (side and front), the riveted one round the thigh's ring, and the back of
# the calf below the band it tucks under
PANELS = {"leg": {"hip plate": [[(743, 527), (750, 445), (768, 408), (795, 382), (832, 368), (880, 368), (940, 380), (978, 400), (996, 432), (1004, 480), (1004, 535), (800, 534)],
                                [(364, 838), (425, 838), (455, 872), (460, 962), (370, 956)]],
                  "thigh panel": [[(0, 856), (30, 850), (75, 850), (112, 860), (142, 882), (160, 915), (171, 966), (100, 984), (48, 1023), (0, 998)]],
                  "lower calf": [[(779, 0), (1023, 0), (1023, 262), (962, 298), (812, 312), (800, 262), (784, 246), (778, 62)]]}}
LOOKS = {"MercUnd": {"body": ("back", "groin", "seat", "skirt"), "arm": ("upper arm", "skirt"), "leg": ("heel", "knee disc", "hip plate", "thigh panel", "lower calf")},      # chrome under white plates
         "MercOvr": {"body": ("collar",), "arm": ("forearm", "shoulder"), "leg": ("foot", "knee disc")}}      # chrome over a white base


def plates(shape):
    """The shape's separate plates, each a list of triangles: corners in the same spot count as joined."""
    spots, up = {}, list(range(len(shape["verts"])))
    ids = [spots.setdefault(tuple(round(c, 2) for c in p), i) for i, p in enumerate(shape["verts"])]

    def top(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    for a, b, c in shape["tris"]:
        up[top(ids[a])] = top(ids[b])
        up[top(ids[b])] = top(ids[c])
    found = collections.defaultdict(list)
    for t in shape["tris"]:
        found[top(ids[t[0]])].append(t)
    return list(found.values())


def drawn(shape, tris):
    """The points of the sheet these triangles use."""
    points = set()
    for t in tris:
        (x0, y0), (x1, y1), (x2, y2) = ([c * SHEET for c in shape["uv"][i]] for i in t)
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-6:
            continue
        for y in range(int(min(y0, y1, y2)), int(max(y0, y1, y2)) + 1):
            for x in range(int(min(x0, x1, x2)), int(max(x0, x1, x2)) + 1):
                b1 = ((x + .5 - x0) * (y2 - y0) - (x2 - x0) * (y + .5 - y0)) / area
                b2 = ((x1 - x0) * (y + .5 - y0) - (x + .5 - x0) * (y1 - y0)) / area
                if b1 >= 0 and b2 >= 0 and b1 + b2 <= 1:
                    points.add((x % SHEET, y % SHEET))
    return points


def within(outline):
    """The points inside an outline drawn on the sheet."""
    out = set()
    for y in range(min(p[1] for p in outline), max(p[1] for p in outline) + 1):
        cross = sorted(a[0] + (y + .5 - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(outline, outline[1:] + outline[:1]) if (a[1] > y + .5) != (b[1] > y + .5))
        for a, b in zip(cross[::2], cross[1::2]):
            out.update((x, y) for x in range(round(a), round(b)) if 0 <= x < SHEET and 0 <= y < SHEET)
    return out


def grown(points, blocked, by=3):
    """A little past the plate's edge, so no white line shows there from afar."""
    edge = points
    for _ in range(by):
        edge = {(x + a, y + b) for x, y in edge for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < SHEET and 0 <= y + b < SHEET} - points - blocked
        points = points | edge
    return points


def chosen(piece, m=None):
    """{look: [the points of each chrome plate]} for a sheet."""
    m = m or runpy.run_path(os.path.join(HERE, "mockup_mercury.py"))
    place, names, others, seen = m["place"], collections.defaultdict(set), set(), set()
    for shape in place["posed"](m["PA"] + "mods/pa_x1_%s.nif" % MODEL[piece], place["skeleton"](m["PA"] + "skeleton.nif")):
        if len(shape["verts"]) < 100:                      # the body's small decals
            continue
        for tris in plates(shape):
            name = PLATES[piece].get(len(tris))
            seen.add(name)
            (names[name] if name else others).update(drawn(shape, tris))
    if not set(PLATES[piece].values()) <= seen:
        raise SystemExit("FAIL: plates missing on the %s: %s" % (piece, set(PLATES[piece].values()) - seen))
    for name, outlines in PANELS.get(piece, {}).items():
        names[name] = set().union(*map(within, outlines)) & names["leg"]
        names["leg"] = names["leg"] - names[name]
    out = {}
    for look, pick in LOOKS.items():
        white = others.union(*(p for n, p in names.items() if n not in pick[piece]))
        for n in pick[piece]:
            shared = sum(not (piece == "body" and x >= 722 and y < 216) for x, y in names[n] & white)      # that strip is bare metal, chrome already
            print("%s %s %s: %d points, %d shared with white" % (look, piece, n, len(names[n]), shared))
            if shared > .02 * len(names[n]):
                raise SystemExit("FAIL: that plate cannot go chrome alone")
        out[look] = [grown(names[n], white) - white for n in pick[piece]]
    return out


def main():
    m = runpy.run_path(os.path.join(HERE, "mockup_mercury.py"))
    res = m["T"]["_view"].__globals__["SIZE"]
    marks = {piece: chosen(piece, m) for piece in PLATES}
    kit = m["look"](True)
    for look in LOOKS:
        masks, done, new = {p: set().union(*marks[p][look]) for p in PLATES}, {}, []
        for c, (q, t) in m["suit"](False) + [(c, p) for c, p in kit]:
            piece = next((p for p, w in (("body", "Torso"), ("body", "Body"), ("arm", "Arm"), ("leg", "Leg")) if c == 1 and w in q["name"]), None)
            tex = q.get("paint")
            if piece and isinstance(tex, (bytes, bytearray)) and len(q["verts"]) > 100:
                if (piece, id(tex)) not in done:
                    b, k = bytearray(tex), SHEET / res
                    for x, y in {(int(x / k), int(y / k)) for x, y in masks[piece]}:
                        i = 3 * (y * res + x)
                        b[i:i + 3] = bytes(min(255, int(v * .5) + o) for v, o in zip(b[i:i + 3], (2, 8, 20)))
                    done[piece, id(tex)] = bytes(b)
                q = dict(q, paint=done[piece, id(tex)])
            new.append((c, (q, t)))
        U = m["UP"]
        os.makedirs(m["OUT"] + "/chrome2", exist_ok=True)
        m["draw"](new, "chrome2/" + look, 640, [("front", (0, -1, 0), U), ("left", (1, -1, -.2), U), ("side", (1, 0, 0), U), ("back", (0, 1, 0), U), ("back left", (1, 1, -.2), U), ("above", (0, -1, -.8), U)])


if __name__ == "__main__":
    main()
