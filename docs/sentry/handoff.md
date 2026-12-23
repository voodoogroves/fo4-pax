# Bulwark: handoff

Phase: Prototype
Updated: 2026-12-23. No active branch; everything built is in `main`.

- **State:** built, played, locked. **First set through the line.**
- **Files:** `build/sentry.py`, `models/writesentry.py`, `papyrus/PAX/SentryTaunt.psc`; quick build `build/sentry-quick.sh`
- **Words and abilities:** [`text.md`](text.md), the owner edits it; `build/text-quick.sh` puts the words in the game. Compare its `abilities` lines with the sheet at the start of a session; where they differ, the owner changed something.
- **What it should be:** [`sheet.md`](sheet.md). Gap numbers below are the sheet's.

## Next
1. Drop the resist buff (gap 1).
2. Tether the taunt: the script checks for the torso when you block (gap 2). **Build steps 1 and 2 together, then play them.** Test card: craft a new torso and left arm on a clean save; block near enemies who are fighting someone else, with the torso on, off, and on again. They should turn on you only with it on, and your damage resistance should not change.
3. Tether Pneumatic on the right leg with a condition. If it works, do Braced, Padded and the left leg the same way. If not, use Super T-45's script method (gap 2).
4. The owner's words for the left arm and "Needs the Bulwark torso." on the tethered pieces (gap 3), then the play checklist. Draft for the left arm, not approved: "A manhole cover for a shield. Block, and every enemy in the fight comes for you."
5. Write what worked into the production spec, so the other sets copy it.

## Know first
- Test each tethered effect with the torso on, off, and on again.
- The torso needs a marker keyword; take ids from the built sets' block in `build/MAP.md`.
- Braced, Dense, Padded and Pneumatic sit inside our own lining mods today (`LINING_PLUS` in `build/sentry.py`), and a mod cannot carry a condition. To tether one, move it to the piece's worn enchantment. The left arm's worn enchantment already holds the taunt, so Braced has to join it.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
