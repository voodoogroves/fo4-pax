#!/usr/bin/env python3
"""Write docs/suits.md: every suit side by side, for the balance pass. Standard library. Usage: build/suits.py (every plugin build runs it too).

Nothing is typed in here: the grid is the `abilities` lines of docs/<suit>/text.md, and the job, frame, state, numbers and gaps come from
docs/<suit>/sheet.md. Change those, not the page.
"""
import re

import settext

SUITS = ("sentry", "berserker", "super", "cherrybomb", "bearowl", "whisperer", "scrappy", "sapper", "pharos")      # the order of docs/handoff.md
PAGE = settext.DOCS / "suits.md"
LOCK = "\U0001F512"
TETHER = ((r"\s*\(needs the torso\)", ""), (r"\s*\bNeeds the torso\.", ""), (r"\s*\b(?:Both|All) need the torso\.", ""))


def cell(words):
    """One ability line for the grid: the torso rule becomes a lock, ideas and undecided ones are in italics."""
    locked = False
    for pattern, new in TETHER:
        words, n = re.subn(pattern, new, words)
        locked = locked or n > 0
    words = words.strip().replace("|", "/")
    if words.startswith(("Idea", "Undecided")):
        words = "*%s*" % words
    return words + (" " + LOCK if locked else "")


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
        facts.append("| [%s](%s/sheet.md) | %s | %s | %s | %s | %d |" % (name, folder, field(sheet, "Frame", path).rstrip("."), field(sheet, "Job", path),
                                                                   field(sheet, "Numbers", path), field(sheet, "State", path), gaps(sheet)))
    return "\n".join(["# Every suit, side by side", "",
                      "Made by `build/suits.py` at every build. **Do not edit this page:** change the `abilities` lines in `<suit>/text.md` or the suit's `sheet.md`.", "",
                      "This is the plan, not proof of what is built: a suit with open gaps does not match it yet.", "",
                      "## What is on each piece", "",
                      LOCK + " works only with that suit's torso on. *Italics*: an idea, or undecided.", "",
                      "| Suit | Torso | Left arm | Right arm | Left leg | Right leg | Helmet |", "|---|---|---|---|---|---|---|"] + grid
                     + ["", "## Job, armor and state", "", "| Suit | Frame | Job | Numbers | State | Open gaps |", "|---|---|---|---|---|---|"] + facts) + "\n"


def write():
    PAGE.write_text(page(), encoding="utf-8")


if __name__ == "__main__":
    write()
    print(PAGE)
