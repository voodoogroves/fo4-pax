"""The words of every set, from docs/<folder>/text.md: {section: {key: value}}. Standard library.

The owner edits those files; the build reads them here. `abilities` lines are the plan in plain words and are not put in the game.
Curly quotes, long dashes and ellipses are turned into plain ones, since the plugin's text is ASCII; anything else stops the build.
"""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
PARTS = ("torso", "left arm", "right arm", "left leg", "right leg", "helmet")
KEYS = {"word", "word bladed", "word brick", "recipe", "name", "description", "abilities", "made from", "lining name", "lining description", "material name", "material", "read this first", "spoilers", "hint", "spot", "hunt done", "suits menu", "suits page", "no suits", "suits missing", "cheats menu", "area", "intro menu", "first page", "hint page", "found page", "missing page", "missing found", "button spot", "button unlock suit", "button unlock training", "suit unlocked", "training unlocked", "hunt count", "hunt name", "hunt start", "hunt going", "hunt end", "hunt first stop", "hunt search", "invest", "refund"}
PLAIN = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " "}


def read_text(folder, parts=PARTS):
    """One set's text file, checked: every part has a name and a description, no unknown or repeated keys."""
    path, out, here = DOCS / folder / "text.md", {}, None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        where = "FAIL: %s line %d" % (path, number)
        if line.startswith("## "):
            title = line[3:].strip()
            if title in out:
                raise SystemExit("%s: a second section \"%s\"" % (where, title))
            if title != "general" and title not in PARTS and title not in parts:
                raise SystemExit("%s: \"%s\" is not a section; use general, %s" % (where, title, ", ".join(PARTS)))
            here = out.setdefault(title, {})
        elif here is not None and line.strip():
            key, colon, value = line.partition(":")
            key = key.strip()
            if not colon or key not in KEYS:
                raise SystemExit("%s: every line here starts with one of: %s. Keep each text on one line." % (where, ", ".join(sorted(KEYS))))
            if key in here:
                raise SystemExit("%s: a second \"%s\" in this section" % (where, key))
            for fancy, plain in PLAIN.items():
                value = value.replace(fancy, plain)
            if key != "abilities" and not value.isascii():
                raise SystemExit("%s: the game text has a character it cannot show: %s" % (where, [c for c in value if not c.isascii()]))
            here[key] = value.strip()
    missing = [(s, k) for s in ("general",) + tuple(parts) for k in (("word",) if s == "general" else ("name", "description")) if not out.get(s, {}).get(k)]
    if missing:
        raise SystemExit("FAIL: %s is missing: %s" % (path, ", ".join("%s in \"%s\"" % (k, s) for s, k in missing)))
    return out
