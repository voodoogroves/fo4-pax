# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-23. Branch: `feature/bulwark-plain-names`.

- **State:** built, played, locked. **First set through the line.** The taunt, Braced, Pneumatic and Padded are tethered to the torso, played.
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc`; quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game. Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
1. The owner's words for the left arm and "Needs the Bulwark torso." on the tethered pieces (gap 3), then the play checklist. Draft for the left arm, not approved: "A manhole cover for a shield. Block, and every enemy in the fight comes for you."
2. Glance at damage resistance while blocking: it should not change (the old buff is out of the build).
3. Look at the names: all six should read "Bulwark Torso", "Bulwark Helmet" and so on, with no "Medical", "Bracers" or "VATS" in front. Built 2026-12-23, not looked at in game. The descriptions have to say what each piece does; the legs' and left arm's do not yet.

## Know first
- The torso carries the marker keyword `PAXSentryTorsoWorn` (`0x02000A60`), directly on the armor record. A script and a condition both see it on the worn piece, in game.
- Without the torso, a block does nothing.
- The taunt has no cooldown (owner, 2026-12-23). The old one was broken: it saved `Utility.GetCurrentRealTime()`, which restarts at 0 each launch, so after a relaunch it could wait many minutes ("cooling down 800 seconds"). `WhispererPulse`, `WhispererRoar` and `BerserkerRoar` still have that bug.
- Braced, Pneumatic and Padded sit on the piece's worn enchantment with a `WornHasKeyword` condition (`TETHERED` in `build/sentry.py`); their linings keep only the name keyword. Dense stays in the torso's lining.
- Vanilla's Braced gives blocking twice: 25 from its enchantment and 15 written straight on the mod. Both had to move, so ours is one effect of 40. Super T-45's Braced needs the same care.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
