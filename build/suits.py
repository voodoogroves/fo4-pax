#!/usr/bin/env python3
"""Write docs/suits.md: every suit side by side, for the balance pass. Standard library. Usage: build/suits.py (every plugin build runs it too).

Nothing is typed in here: the grid is the `abilities` lines of docs/<suit>/text.md, and the job, frame, state, numbers and gaps come from
docs/<suit>/sheet.md. Change those, not the page.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # run with -I, Python leaves this folder out
import settext

SUITS = ("sentry", "berserker", "super", "cherrybomb", "bearowl", "whisperer", "scrappy", "sapper", "pharos", "juggernaut", "kaiju", "buddy")      # the order of docs/handoff.md
PAGE = settext.DOCS / "suits.md"
LOCK = "\U0001F512"
WHOLE = r"\s*\b(?:Needs|(?:Both|All) need) the torso\."      # a sentence of its own: everything on the piece


def cell(words):
    """One ability line for the grid: the torso rule becomes a lock (behind the one effect, or in front for the whole piece); ideas are in italics."""
    words = words.replace("|", "/").replace(" (needs the torso)", " " + LOCK)
    words, whole = re.subn(WHOLE, "", words)
    words = words.strip()
    if words.startswith(("Idea", "Undecided")):
        words = "*%s*" % words
    return (LOCK + " " if whole else "") + words


def field(sheet, name, where):
    found = re.search(r"\*\*%s:\*\*\s*(.+?)(?=\s*\*\*[A-Z]\w+:\*\*|\n|$)" % name, sheet)
    if not found:
        raise SystemExit("FAIL: %s has no **%s:** line" % (where, name))
    return found.group(1).strip().replace("|", "/")


def gaps(sheet):
    """How many numbered gaps are still open (struck-through ones are done)."""
    part = re.search(r"^## Gaps[^\n]*\n(.*?)(?=^## |\Z)", sheet, re.M | re.S)
    return len(re.findall(r"^\d+\. (?!~~)", part.group(1), re.M)) if part else 0


def page():
    grid, facts = [], []
    for folder in SUITS:
        path = settext.DOCS / folder / "sheet.md"
        sheet, text = path.read_text(encoding="utf-8"), settext.read_text(folder, ())     # (): planned pieces have no description yet
        name = re.match(r"# (.+?): build sheet", sheet).group(1)
        parts = []
        for part in settext.PARTS:
            if not text.get(part, {}).get("abilities"):
                raise SystemExit("FAIL: docs/%s/text.md has no abilities line in \"%s\"" % (folder, part))
            parts.append(cell(text[part]["abilities"]))
        for left, right in ((1, 2), (3, 4)):
            if parts[left] == parts[right]:
                parts[right] = "same"
        grid.append("| **%s** | %s |" % (name, " | ".join(parts)))
        material = field(sheet, "Material", path) if "**Material:**" in sheet else "none"      # Juggernaut has none
        facts.append("| [%s](%s/sheet.md) | %s | %s | %s | %s | %s | %d |" % (name, folder, field(sheet, "Frame", path).rstrip("."), field(sheet, "Job", path),
                                                                   field(sheet, "Numbers", path), material, field(sheet, "State", path), gaps(sheet)))
    return "\n".join(["# Every suit, side by side", "",
                      "Made by `build/suits.py` at every build. **Do not edit this page:** change the `abilities` lines in `<suit>/text.md` or the suit's `sheet.md`.", "",
                      "This is the plan, not proof of what is built: a suit with open gaps does not match it yet.", "",
                      "## What is on each piece", "",
                      LOCK + " works only with that suit's torso on: behind one effect it means that effect, in front it means everything on the piece. *Italics*: an idea, or undecided.", "",
                      "| Suit | Torso | Left arm | Right arm | Left leg | Right leg | Helmet |", "|---|---|---|---|---|---|---|"] + grid
                     + ["", "## Job, armor and state", "", "| Suit | Frame | Job | Numbers | Material | State | Open gaps |", "|---|---|---|---|---|---|---|"] + facts) + "\n"


def write():
    PAGE.write_text(page(), encoding="utf-8")


if __name__ == "__main__":
    write()
    print(PAGE)
