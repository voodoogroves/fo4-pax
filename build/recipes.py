#!/usr/bin/env python3
"""Write docs/recipes.md: what every 1.0 piece costs to craft, the perks it asks for and the level those need, and what each training asks for.
Read back from the built plugin, so it shows what the game does. Standard library. Usage: build/recipes.py [PAX.esp]. Not part of the plugin build: run it after changing a recipe.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp
import settext
import suits
import training
from build_plugin import GAME, english_strings

MASTERS = ("DLCNukaWorld.esm", "DLCCoast.esm", "DLCRobot.esm")
LEFT_OUT = ("juggernaut", "kaiju")                         # not in 1.0
STATS = {k: v for k, v in training.SPECIAL.items()}
HAS_PERK, GET_BASE_VALUE = 448, 277
PAGE = settext.DOCS / "recipes.md"


def text_of(data):
    return data.rstrip(b"\0").decode("latin1")


def game_names(wanted):
    """{form: name} for the game's own records, in our plugin's numbering."""
    out = {}
    for n, file in enumerate((GAME.name,) + MASTERS):
        strings = english_strings(*(() if n == 0 else (GAME.parent / (file[:-4] + " - Main.ba2"), file[:-4].lower())))
        for _, form, fields in esp.records(str(GAME.parent / file), {"CMPO", "MISC", "ALCH", "ARMO", "AMMO", "WEAP", "INGR", "KEYM"}):
            own = form & 0xFFFFFF | n << 24                # a DLC's own records are 01 in its file, and its place among our masters in ours
            if own in wanted and form >> 24 == min(n, 1):
                f = dict(reversed(fields))                 # the first FULL is the item's name; an armor piece has more, one for each mod combination
                name = strings.get(struct.unpack("<I", f["FULL"])[0], b"").decode("latin1") if len(f.get("FULL", b"")) == 4 else ""
                out[own] = name or text_of(f["EDID"])
    missing = wanted - set(out)
    if missing:
        raise SystemExit("FAIL: no name for %s" % sorted(map(hex, missing)))
    return out


def perks():
    """{form: (name, level, stat line)}: the rank in the name, the level and the SPECIAL point it asks for."""
    out = {}
    for _, form, fields in esp.records(str(GAME), {"PERK"}):
        edid = esp.edid(fields)
        found = re.match(r"([A-Za-z]+?)(?:Perk)?0?(\d)$", edid)
        if not found:
            continue
        data = next(d for t, d in fields if t == "DATA")
        stat = next(("%s %d" % (STATS[struct.unpack_from("<I", d, 12)[0]], struct.unpack_from("<f", d, 4)[0]) for t, d in fields
                     if t == "CTDA" and struct.unpack_from("<H", d, 8)[0] == GET_BASE_VALUE and struct.unpack_from("<I", d, 12)[0] in STATS), "")
        out[form] = ("%s %s" % (re.sub(r"(?<=[a-z])(?=[A-Z])", " ", found.group(1)), found.group(2)), max(data[1], 1), stat)
    return out


def main(path):
    chart, pieces, recipes = perks(), {}, {}
    for _, form, fields in esp.records(path, {"ARMO"}):
        if "FULL" in dict(fields):
            pieces[form] = text_of(dict(fields)["FULL"])
    for _, _, fields in esp.records(path, {"COBJ"}):
        f = dict(fields)
        if "Recipe" not in esp.edid(fields) or struct.unpack("<I", f.get("CNAM", bytes(4)))[0] not in pieces:
            continue
        asks = [struct.unpack_from("<I", d, 12)[0] for t, d in fields if t == "CTDA" and struct.unpack_from("<H", d, 8)[0] == HAS_PERK]
        recipes[pieces[struct.unpack("<I", f["CNAM"])[0]]] = (list(struct.iter_unpack("<2I", f["FVPA"])), asks)
    names = game_names({i for parts, _ in recipes.values() for i, _ in parts})
    lines = ["# Recipes and requirements", "",
             "Written by `build/recipes.py` from the built plugin; do not edit it here. Every 1.0 piece, and every training. Each suit also needs its tape.", "",
             "**Level** is the earliest character level the perks allow. The game has no level check of its own on a recipe. **Stat** is the SPECIAL point each perk needs.", ""]
    low = []
    for folder in suits.SUITS:
        if folder in LEFT_OUT:
            continue
        words = settext.read_text(folder, ())
        lines += ["## " + words["helmet"]["name"].rsplit(" Helmet", 1)[0], "", "| Piece | Perks | Level | Stat | Materials |", "|---|---|---|---|---|"]
        levels = []
        for part in settext.PARTS:
            name = words[part]["name"]
            if name not in recipes:
                raise SystemExit("FAIL: no recipe makes \"%s\"" % name)
            parts, asks = recipes[name]
            got = [chart[a] for a in asks]
            levels.append(max([g[1] for g in got], default=1))
            lines.append("| %s | %s | %d | %s | %s |" % (part.capitalize(), ", ".join(g[0] for g in got) or "none", levels[-1], ", ".join(g[2] for g in got if g[2]) or "-",
                                                        ", ".join("%d %s" % (n, names[i]) for i, n in parts)))
        low.append((words["helmet"]["name"].rsplit(" Helmet", 1)[0], min(levels), max(levels)))
        lines.append("")
    summary = ["## At a glance", "", "| Suit | First piece at level | Whole suit at level |", "|---|---|---|"] + ["| %s | %d | %d |" % row for row in low] + [""]
    lines[6:6] = summary
    words = settext.read_text("training", ("peace dividends",) + tuple(training.ROWS))
    lines += ["## Trainings", "", "| Training | Perk | Level | Stat | Peace Dividends |", "|---|---|---|---|---|"]
    for key, (_, perk, _, _) in training.ROWS.items():
        name, level, stat = chart[perk]
        lines.append("| %s | %s | %d | %s | %d |" % (words[key]["name"], name, level, stat, training.PRICE[key]))
    PAGE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(PAGE)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path.home() / "Games/pax-build/PAX/PAX.esp"))
