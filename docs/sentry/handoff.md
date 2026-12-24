# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-23. Branch: `feature/bulwark-taunt-test`; do not merge it with the test message on.

- **State:** built, played, locked. **First set through the line.** Braced, Pneumatic and Padded are tethered to the torso, played. The taunt's tether is built, **not proven**.
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc`; quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game. Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
0. **Settle the taunt.** Enemies also turn on you when Codsworth goes down, so the earlier tests cannot tell. Each block now shows a message: how many are in range, how many were on someone else, how many of those switched to you 2 s later; or "no torso". Test without a companion, raiders against ghouls. Then set `Testing` to false in `papyrus/PAX/SentryTaunt.psc`.
1. The owner's words for the left arm and "Needs the Bulwark torso." on the tethered pieces (gap 3), then the play checklist. Draft for the left arm, not approved: "A manhole cover for a shield. Block, and every enemy in the fight comes for you."
2. Glance at damage resistance while blocking: it should not change (the old buff is out of the build).

## Know first
- The torso carries the marker keyword `PAXSentryTorsoWorn` (`0x02000A60`), directly on the armor record. A condition sees it on the worn piece, in game; a script seeing it is what the test message shows.
- Without the torso, a block does nothing.
- The taunt has no cooldown (owner, 2026-12-23). The old one was broken: it saved `Utility.GetCurrentRealTime()`, which restarts at 0 each launch, so after a relaunch it could wait many minutes ("cooling down 800 seconds"). `WhispererPulse`, `WhispererRoar` and `BerserkerRoar` still have that bug.
- Braced, Pneumatic and Padded sit on the piece's worn enchantment with a `WornHasKeyword` condition (`TETHERED` in `build/sentry.py`); their linings keep only the name keyword. Dense stays in the torso's lining.
- Vanilla's Braced gives blocking twice: 25 from its enchantment and 15 written straight on the mod. Both had to move, so ours is one effect of 40. Super T-45's Braced needs the same care.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
