# Pack Pouncer: handoff

Phase: Prototype
Updated: 2026-12-30. Worktree: `work/wt-pouncer`, branch `feature/pouncer-second-look`.

- **State:** the new layout in [`sheet.md`](sheet.md) is built and installed. **Played and working (2026-12-24):** the leap and the sputtering jetpack. The rest is not played. Models and look did not change.
- **Files:** `build/bearowl.py` (`LEAP`, `HIDDEN`, `SLOT`), `papyrus/PAX/PouncerSputter.psc`, `models/writebearowl.py`
- **What it should be:** [`sheet.md`](sheet.md).

## Second look, in progress (2026-12-30)
Plan: [`../second-look.md`](../second-look.md), "Pack Pouncer". `sheet.md` and `text.md` still describe the build before it.
- **Built, not played: the arms' bleed,** in place of Hydraulic Bracers: 4 a second for 3 seconds with one arm, 8 with both (owner; it was 3 for 4 seconds). `claws` and `BLEED` in `build/bearowl.py`. The helmet's bleed is gone, so the helmet does nothing until its fear is built.
- **The test:** does each punch add to the last? The right arm shows what the enemy loses each second (`READOUT`, `BleedReadout.psc`; off for a release). Kaiju's punches use the same kind of effect and did not stack in play, so expect a restart.
- **Then:** the fear on a kill (helmet), one jet burst instead of three coughs (owner: fine), and the words. The look stays unless the owner says otherwise.
- Quick rebuild: `build/pouncer-quick.sh`. Plugin from before: `work/backups/PAX-before-pouncer-second-look.esp`.

## Next
**No launch per change:** the checks are on the list in [`../play-session.md`](../play-session.md).

1. The rest of the sheet's play checklist, in the one check session: the landing blasts, the bite, save and reload.
2. The descriptions in [`text.md`](text.md) are drafts for the owner.

## Know first
- Files and ids say "BearOwl". That stays.
- **Take the old pieces off before loading this build, then craft new ones on a clean save.** Old pieces keep the jetpack and the arms' second mods.
- Recipes changed on the arms, torso and helmet. Not crafted yet.
- Backup from before: `work/backups/PAX-before-pouncer-new-layout.esp`.
