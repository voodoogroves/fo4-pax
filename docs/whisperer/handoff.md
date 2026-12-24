# Dark Whisperer: handoff

Phase: Prototype
Updated: 2026-12-23. No active branch; everything built is in `main`.

- **State:** built, played, locked. The owner signed the effects off on 2026-12-17.
- **Files:** `build/whisperer.py`, `models/writewhisperer.py`, `papyrus/PAX/WhispererPulse.psc`, `WhispererReach.psc`, `WhispererRoar.psc`
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
**No launch per change:** build, read it back, add the checks to [`../play-session.md`](../play-session.md).

1. Tether the limb and helmet effects (gap 1).
2. Add the "Needs the torso" line to the text (gap 2).
3. Play checklist.

## Know first
- The tether method comes from Bulwark ([`../production-spec.md`](../production-spec.md), "The tether rule"). Do that set first.
- Nothing else about the set changes.
- The pacify bonus is set when the arm goes on, so its script must also notice the torso coming off.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
