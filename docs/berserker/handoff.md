# Berserker: handoff

Phase: Prototype
Updated: 2026-12-24. Branch: `feature/aggro-legs`; the rest is in `main` (PR #83).

- **State:** built, tethered, played: war cry (pull, torso off, gun kill, second kill), +10% melee damage in the Pip-Boy, Dense on the torso, Pneumatic legs that follow the torso, all six recipes.
- **Files:** `build/berserker.py`, `models/writeberserker.py`, `papyrus/PAX/BerserkerRoar.psc`; quick build `build/berserker-quick.sh`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
**No launch per change:** build, read it back, add the checks to [`../play-session.md`](../play-session.md).

0. Play the right leg's second Pneumatic (our own perk copy, so it should add to the left leg's; built 2026-12-24, not played). If nothing staggers the wearer any more, it is too much.
1. New layout: move Berserker's section of [`../balance-pass.md`](../balance-pass.md) into [`sheet.md`](sheet.md) and [`text.md`](text.md), then build it. Take the tether out in the same change.
2. The owner edits the drafted words in [`text.md`](text.md).
3. The rest of the "Done means" list in the production spec: first-person arms, frame rate, how the text and the new names read in game.

## Know first
- The tether copies Bulwark's (old rule: [`../handoff-log.md`](../handoff-log.md), 2026-12-24): marker `0x02000A63` on the torso, leg enchantments `0x02000A64` and `0x02000A65`.
- Check the effects by their perks: `player.hasperk 00245B04` (Dense), `player.hasperk 00245AFE` (Pneumatic).
- Test on a save that never wore an older build of the pieces: a perk from the old Dense leg stayed stuck in one save, and `removeperk` did not clear it.
