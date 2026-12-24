# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-24. Branch: `feature/bulwark-new-layout`.

- **State:** the new layout is **built, not played**; every piece was read back from the plugin. The tether is out. Models and look did not change.
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc` (helmet), `papyrus/PAX/SentryGuardian.psc` (torso); quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game. Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md).

## Next
1. The test launch: the sheet's gaps 1 to 3, on a clean save with newly crafted pieces. The rest of its play checklist can wait for [`../play-session.md`](../play-session.md).
2. Tune from what was seen: `Share` in `SentryGuardian.psc` (0.05), `SHIELD_FACTOR` in `build/sentry.py` (0.85).
3. The cold read is still owed before Production. A set that is not built yet, such as Berserker, tests the documents better.

## Know first
- **Clean save, new pieces.** The shield is a perk added by a worn piece, and such a perk has stayed on for good in a save where the plugin changed under the piece.
- Guardian shows a test message on each block in combat: how many friends are near, and how many it healed.
- The taunt has no cooldown (owner, 2026-12-23). The old one was broken: it saved `Utility.GetCurrentRealTime()`, which restarts at 0 each launch. `WhispererPulse` and `WhispererRoar` still have that bug.
- The five plain linings keep their old ids because pieces already crafted hold them. Those pieces lose Dense, Braced, Pneumatic and Padded.
- The shield perk (`PAXShieldPerk`, `0x02000A6D`) is meant for Super T-45's shield arm too.
- Backup of the plugin before this: `work/backups/PAX-before-bulwark-new-layout.esp`.
