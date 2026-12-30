# Scrappy Raider: handoff

Phase: Prototype
Updated: 2026-12-30. Branch `feature/scrappy-second-look`, worktree `work/wt-scrappy`, PR open.

- **State:** the second look in [`sheet.md`](sheet.md) is built and installed. **Working in game (owner, 2026-12-30):** the name, the traffic light's glow, the car grille, the two blasts, first person, the reload, the hip fire. **Not seen yet:** the shell straps, redone after the play so they go round the last shell. From before, played: the shotguns fire on a block and on a gun bash (one gun then).
- **Files:** `build/scrappy-quick.sh` (everything), `build/build_plugin.py` (`SLOT`, `HIDDEN`, `BUNDLE`, `gun_arms`), `models/writeleg.py` (the bases), `models/writescrappylook.py` (the second look; `kit` places everything), `models/makescrappy.py` (paint), `papyrus/PAX/TorsoVolley.psc` (on `Defend.psc`).

## Next
1. What is left of the sheet's checklist, small things.
2. If two guns feel good, try 3 or 4 (`Guns`).
3. The three changed descriptions in [`text.md`](text.md) (torso, both arms) are drafts for the owner.
4. `build.sh` now calls the quick script; a whole `build.sh` run has not been done since.

## Know first
- **Take the old pieces off before loading this build, then craft new ones on a clean save.**
- Backup from before: `work/backups/scrappy-before-second-look/` in the main checkout.
- **`PAX.esp` is one file for every suit:** a build from another branch without this one puts the old Scrappy records back.
