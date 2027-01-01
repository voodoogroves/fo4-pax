#!/usr/bin/env python3
"""What the finished mod needs from elsewhere: every model, material and texture named by our models, materials and plugin, and who ships it. Standard library.

Usage: build/needs.py [MOD FOLDER]      (default ~/Games/pax-build/PAX). Fails when a file is nowhere, or only in something a player is not told to have.
"""
import os
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_plugin import GAME

NAMED = re.compile(rb"[A-Za-z0-9_\-.()' \\/:]+\.(?:dds|bgsm|bgem|nif|tri)\b", re.I)
REQUIRED = {"ccFRSFO4001-HandmadeShotgun"}                 # Creation Club packs PAX asks for, besides all DLC (owner, 2026-12-31); listed in docs/compatibility.md
ROOT = {"dds": "textures", "bgsm": "materials", "bgem": "materials", "nif": "meshes", "tri": "meshes"}


def archive_names(path):
    with open(path, "rb") as f:
        magic, _, _, count, at = struct.unpack("<4sI4sIQ", f.read(24))
        if magic != b"BTDX":
            raise SystemExit("FAIL: %s is not an archive" % path)
        f.seek(at)
        return [f.read(struct.unpack("<H", f.read(2))[0]).decode("latin1").lower().replace("/", "\\") for _ in range(count)]


def tidy(name):
    """A name as the game looks it up: under its own folder, whatever it was written with."""
    name = re.sub(r"\\+", r"\\", name.decode("latin1").lower().replace("/", "\\")).strip()
    root = ROOT[name.rsplit(".", 1)[1]]
    found = name.rfind(root + "\\")
    return root + "\\" + (name[found + len(root) + 1:] if found >= 0 else name.lstrip("\\"))


def main(mod):
    have = defaultdict(set)
    for path in sorted(GAME.parent.glob("*.ba2")):
        low = path.name.lower()
        pack = path.name.split(" - ")[0]
        who = "base game" if low.startswith("fallout4 - ") else pack if low.startswith("dlc") or pack in REQUIRED else "OTHER: " + pack
        for name in archive_names(path):
            have[name].add(who)
    ours = {str(p.relative_to(mod)).lower().replace("/", "\\"): p for p in mod.rglob("*") if p.is_file()}
    wanted = defaultdict(set)
    for name, path in ours.items():
        if name.endswith((".nif", ".bgsm", ".bgem", ".esp")):
            for found in NAMED.findall(path.read_bytes()):
                if name.endswith(".nif") and not re.search(rb"[\\/]", found):
                    continue                               # a model's own name for itself, as vanilla's have
                wanted[tidy(found)].add(name)
    from_, bad = defaultdict(set), []
    for name, users in sorted(wanted.items()):
        who = {"us"} if name in ours else have.get(name, set())
        if "us" in who or "base game" in who:
            from_["us" if "us" in who else "base game"].add(name)
        elif any(not w.startswith("OTHER") for w in who):
            from_[min(w for w in who if not w.startswith("OTHER"))].add(name)
        elif name.endswith(".dds") and not who and all(u.endswith(".nif") for u in users):
            print("note: %s is nowhere, named in %s. A copied vanilla shape's leftover; its material decides" % (name, ", ".join(sorted(users))))
        else:
            bad.append((name, ", ".join(sorted(who)) or "nowhere", sorted(users)))
    for who, names in sorted(from_.items()):
        print("%4d from %s" % (len(names), who))
    used = {n for n in ours if n in wanted}
    idle = sorted(n for n in ours if n.endswith((".nif", ".bgsm", ".bgem", ".dds")) and n not in used)
    print("%d of our own files are named by nothing%s" % (len(idle), ": " + ", ".join(idle) if idle else ""))
    for name, who, users in bad:
        print("MISSING %s (%s), in %s" % (name, who, ", ".join(users[:4]) + (" and %d more" % (len(users) - 4) if len(users) > 4 else "")))
    if bad:
        raise SystemExit("FAIL: %d files a player may not have" % len(bad))
    print("PASS")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Games/pax-build/PAX")
