# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-24. Branch: `docs/bulwark-new-layout` (documents only).

- **State:** the new layout is in the sheet and `text.md`, **not built**. In the game is still the old one: built, played, locked. **First set through the line.** Its taunt, Braced, Pneumatic and Padded are tethered to the torso, played.
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc`; quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game (**not until the new layout is built:** the words already describe it). Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
**No launch per change:** build, read it back, add the checks to [`../play-session.md`](../play-session.md).

1. The cold read, against the new sheet.
2. The test launch for tests 3, 4 and 5 of [`../balance-pass.md`](../balance-pass.md): the shield, both legs and Guardian wait for it.
3. Build the new layout, the sheet's gaps 1 to 8. The tether comes out in the same change.

## Know first
About the old layout, which is what the code holds:
- The torso carries the marker keyword `PAXSentryTorsoWorn` (`0x02000A60`), directly on the armor record. A script and a condition both see it on the worn piece, in game.
- Without the torso, a block does nothing.
- The taunt has no cooldown (owner, 2026-12-23). The old one was broken: it saved `Utility.GetCurrentRealTime()`, which restarts at 0 each launch, so after a relaunch it could wait many minutes ("cooling down 800 seconds"). `WhispererPulse`, `WhispererRoar` and `BerserkerRoar` still have that bug.
- Braced, Pneumatic and Padded sit on the piece's worn enchantment with a `WornHasKeyword` condition (`TETHERED` in `build/sentry.py`); their linings keep only the name keyword. Dense stays in the torso's lining.
- Vanilla's Braced gives blocking twice: 25 from its enchantment and 15 written straight on the mod. Both had to move, so ours is one effect of 40. Super T-45's Braced needs the same care.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
