# Berserker: handoff

Phase: Prototype
Updated: 2026-12-24. Branch: `feature/aggro-legs`; the rest is in `main` (PR #83).

- **State:** the new layout is in [`sheet.md`](sheet.md) and [`text.md`](text.md) (2026-12-24), **not built**. The code still makes the old one: tethered, Dense on the torso, Pneumatic on both legs (the right one our own copy, never played). The rest of the old layout is played.
- **Files:** `build/berserker.py`, `models/writeberserker.py`, `papyrus/PAX/BerserkerRoar.psc`; quick build `build/berserker-quick.sh`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
**No launch per change:** build, read it back, add the checks to [`../play-session.md`](../play-session.md).

1. Build the new layout: the five gaps in [`sheet.md`](sheet.md), tether out in the same change. **Do not run `build/text-quick.sh` on this branch before that:** the words already describe the new layout.
2. The owner edits the drafted words in [`text.md`](text.md).
3. The rest of the "Done means" list in the production spec: first-person arms, frame rate, how the text and the new names read in game.

## Know first
- **Until the new layout is built,** the tether copies Bulwark's (old rule: [`../handoff-log.md`](../handoff-log.md), 2026-12-24): marker `0x02000A63` on the torso, leg enchantments `0x02000A64` and `0x02000A65`.
- Check the effects by their perks: `player.hasperk 00245B04` (Dense), `player.hasperk 00245AFE` (Pneumatic).
- Test on a save that never wore an older build of the pieces: a perk from the old Dense leg stayed stuck in one save, and `removeperk` did not clear it.
