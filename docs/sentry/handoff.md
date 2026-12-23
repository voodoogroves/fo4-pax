# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-23. Branch: `feature/bulwark-tether`.

- **State:** built, played, locked. **First set through the line.** The tethered taunt is played (the owner: "the taunt works"). The other tethers are built, **not played**.
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc`; quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game. Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
1. **Play the condition tether:** Braced, both Pneumatic legs and Padded are built, not played. Craft a new left arm, leg and helmet on a clean save (the torso from the taunt test is fine). With the torso on, off, and on again, `player.getav ArmorBlockPercent` should read 40, 0, 40; `player.hasperk 00245AFE` (Pneumatic) and `player.hasperk 00245AC3` (Padded) should read 1, 0, 1. If they do not follow the torso, use Super T-45's script method.
2. Still to confirm from the taunt test: a block with the torso off does nothing, and resistance does not change.
3. The owner's words for the left arm and "Needs the Bulwark torso." on the tethered pieces (gap 3), then the play checklist. Draft for the left arm, not approved: "A manhole cover for a shield. Block, and every enemy in the fight comes for you."
4. Write what worked into the production spec, so the other sets copy it.

## Know first
- Test each tethered effect with the torso on, off, and on again.
- The torso carries the marker keyword `PAXSentryTorsoWorn` (`0x02000A60`), directly on the armor record. A script sees it on the worn piece (the taunt works in game).
- Without the torso, a block does nothing and does not start the 30 s cooldown.
- Braced, Pneumatic and Padded sit on the piece's worn enchantment with a `WornHasKeyword` condition (`TETHERED` in `build/sentry.py`); their linings keep only the name keyword. Dense stays in the torso's lining.
- Vanilla's Braced gives blocking twice: 25 from its enchantment and 15 written straight on the mod. Both had to move, so ours is one effect of 40. Super T-45's Braced needs the same care.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
