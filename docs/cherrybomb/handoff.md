# Cherry Bomb: handoff

Phase: Prototype
Updated: 2026-12-23. No active branch; everything built is in `main`.

- **State:** built, played, locked, recipes work.
- **Files:** `build/cherrybomb.py`, `models/writecherrybomb.py`, `writebowl.py`, `makecherry.py`
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
**No launch per change:** build, read it back, add the checks to [`../play-session.md`](../play-session.md).

1. Launcher probe: can the player fire the cluster shell, and whom does it hurt (gap 1)?
2. Tether the arm and helmet servos (gap 3).
3. If the probe passes, build the launcher and drop Kinetic Dynamo (gap 2).
4. Play checklist.

## Know first
- The tether method comes from Bulwark ([`../production-spec.md`](../production-spec.md), "The tether rule"). Do that set first.
- The launcher is unproven; the rest of the set does not wait for it.
- The shell's records and numbers are in [`notes.md`](notes.md), "From the roadmap".
- Pieces already crafted keep their old effects: craft new ones on a clean save.
