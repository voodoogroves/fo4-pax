# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-24. No active branch; everything built is in `main` (PR #91).

- **State:** the new layout is built, and every piece was read back from the plugin. **Played and working (2026-12-24):** Guardian's heal, the taunt from the helmet, Kinetic Dynamo and Medic Pump from the legs. The left arm is now vanilla's Braced instead of our own shield perk, and reads 15 in game (0 without it). The tether is out. Models and look did not change.
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc` (helmet), `papyrus/PAX/SentryGuardian.psc` (torso); quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game. Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md).

## Next
1. The rest of the sheet's play checklist can wait for [`../play-session.md`](../play-session.md).
2. Tune from what was seen: `Share` in `SentryGuardian.psc` (0.1).
3. The cold read is still owed before Production. A set that is not built yet, such as Berserker, tests the documents better.

## Know first
- **Clean save, new pieces.** The left arm changed again (Braced), and pieces crafted before may not follow. The owner's test save read 15 in the blocking stat with a build that gave none; the source is not known.
- Guardian shows a test message on each block in combat: how many friends are near, how many it healed, and the health of up to four before and after.
- The taunt has no cooldown (owner, 2026-12-23). The old one was broken: it saved `Utility.GetCurrentRealTime()`, which restarts at 0 each launch. `WhispererPulse` and `WhispererRoar` still have that bug.
- The five plain linings keep their old ids because pieces already crafted hold them. Those pieces lose Dense, Pneumatic and Padded.
- Super T-45's shield arm is to get the same Braced, in its own session: `with_braced` in `build/sentry.py`.
- Backups of the plugin: `work/backups/PAX-before-bulwark-new-layout.esp`, and `PAX-before-bulwark-braced.esp` (with the shield perk).
