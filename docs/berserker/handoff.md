# Berserker: handoff

Phase: Prototype
Updated: 2027-01-01. Branch `feature/balance-pass`: **Bloodlust on the left leg, Spikes on the right, Blacksmith 3 and Big Leagues 3 in the recipes; built, not played.** Craft both legs anew. Bloodlust watches for OnDying, as Pack Pouncer's fear; the war cry still waits for OnKill, which was about 3 seconds late there: if it feels slow in play, give it the same.

- **State:** the new layout in [`sheet.md`](sheet.md) is built and read back from the plugin (2026-12-24), installed, **not played**. The tether is out. Models and look did not change.
- **Files:** `build/berserker.py`, `models/writeberserker.py`, `papyrus/PAX/BerserkerRoar.psc`; quick build `build/berserker-quick.sh`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
**No launch per change:** build, read it back, add the checks to [`../play-session.md`](../play-session.md).

1. The sheet's play checklist, in the one check session.
2. The words in [`text.md`](text.md) are drafts; the owner edits them before release.
3. The rest of the "Done means" list in the production spec: first-person arms, frame rate, how the text and the new names read in game.

## Know first
- **Craft new pieces on a clean save.** Pieces from the old build may keep old effects: a torso crafted before 2026-12-28 still has Welded Rebar.
- Our copy of Pneumatic is still made in `build/berserker.py` (`own_pneumatic`), for the right legs of Bulwark, Aegis and Kaiju.
- Backup of the plugin before this: `work/backups/PAX-before-berserker-new-layout.esp`.
- Check the effects by their perks: `player.hasperk 00245B04` (Dense) and `player.hasperk 00245AFE` (vanilla's Pneumatic) should both read 0 now.
- Test on a save that never wore an older build of the pieces: a perk from the old Dense leg stayed stuck in one save, and `removeperk` did not clear it.
