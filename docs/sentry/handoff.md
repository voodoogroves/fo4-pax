# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-23. Branch: `feature/bulwark-plain-names`.

- **State:** built, played, locked. **First set through the line.** The taunt, Braced, Pneumatic and Padded are tethered to the torso, played.
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc`; quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game. Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
**No launch per change:** build, read it back, add the checks to [`../play-session.md`](../play-session.md).

1. New layout: move Bulwark's section of [`../balance-pass.md`](../balance-pass.md) into [`sheet.md`](sheet.md) and [`text.md`](text.md), then build it. Take the tether out in the same change.
2. The descriptions in [`text.md`](text.md) are drafts by the assistant (2026-12-23), in the game but not approved; the owner edits them. Then the play checklist.
3. Glance at damage resistance while blocking: it should not change (the old buff is out of the build).

## Know first
- The torso carries the marker keyword `PAXSentryTorsoWorn` (`0x02000A60`), directly on the armor record. A script and a condition both see it on the worn piece, in game.
- Without the torso, a block does nothing.
- The taunt has no cooldown (owner, 2026-12-23). The old one was broken: it saved `Utility.GetCurrentRealTime()`, which restarts at 0 each launch, so after a relaunch it could wait many minutes ("cooling down 800 seconds"). `WhispererPulse`, `WhispererRoar` and `BerserkerRoar` still have that bug.
- Braced, Pneumatic and Padded sit on the piece's worn enchantment with a `WornHasKeyword` condition (`TETHERED` in `build/sentry.py`); their linings keep only the name keyword. Dense stays in the torso's lining.
- Vanilla's Braced gives blocking twice: 25 from its enchantment and 15 written straight on the mod. Both had to move, so ours is one effect of 40. Super T-45's Braced needs the same care.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
