# Big Brother (was Super T-45): handoff

Phase: Prototype
Updated: 2026-12-31. No active branch; everything built is in `main` (PR #93, #227).

- **State:** the new layout in [`sheet.md`](sheet.md) is built, read back from the plugin and installed, **not played**. All six pieces are locked. Models and look did not change.
- **Files:** `build/supert45.py`, `models/writesuper.py`, `papyrus/PAX/SuperPiece.psc`, `SuperHelmet.psc`, `SuperDisguise.psc`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
**No launch per change:** the checks are on the list in [`../play-session.md`](../play-session.md).

1. The sheet's play checklist, in the one check session.
2. The words in [`text.md`](text.md): the torso, left arm and helmet descriptions are drafts for the owner.
3. The disguise comes back after 60 seconds out of combat (owner, 2026-12-31; was 20), not played. Its messages off for release.

## Know first
- **Take the old pieces off before loading this build, then craft new ones on a clean save.** Old pieces may keep old effects, and the count can drift.
- The helmet's script is new and unplayed. If the disguise never starts, look there first.
- The left arm's Braced comes from `with_braced` in `build/sentry.py`: only Big Brother uses it since 2026-12-31.
- Recipes now also ask for the parts and perks of Lining C (and the torso's servos, the left arm's Braced). Not crafted yet.
- Backups from before: `work/backups/PAX-before-super-new-layout.esp`, `SuperPiece-` and `SuperDisguise-before-new-layout.pex`.
