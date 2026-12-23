# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-23. No active branch; everything built is in `main`.

- **State:** built, played, locked. **First set through the line.**
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc`; quick build `build/sentry-quick.sh`
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
1. Drop the resist buff (gap 1).
2. Tether the taunt: the script checks for the torso when you block (gap 2).
3. Tether Pneumatic on the right leg with a condition. If it works, do Braced, Padded and the left leg the same way. If not, use Super T-45's script method (gap 2).
4. Left arm text (gap 3), then the play checklist.
5. Write what worked into the production spec, so the other sets copy it.

## Know first
- Test each tethered effect with the torso on, off, and on again.
- The torso needs a marker keyword; take ids from the built sets' block in `build/MAP.md`.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
