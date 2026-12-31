# Black Goat: handoff

Was the Dark Whisperer; renamed by the owner, 2026-12-30. Files, folders and ids keep `whisperer` and `PAXWhisp`.

Phase: Prototype
Updated: 2026-12-30. Branch `feature/black-goat-madness` (worktree `work/wt-whisperer`): the second look.

- **The second look is in PAX; first round played 2026-12-30** (owner: it works, the old purple glow with the candles too; walking, aiming and getting out are fine). Round two played (owner: looks good): teeth closed and rooted, the hand wrapped to the thigh, thigh bones higher and tighter, a candle in the collar slot. **Round three, played:** the thin hose threaded low over the antler's root and under the wrapped root (owner's sketch; `hose_line` in `looks.py`), a ridged goat horn of our own in place of the small one (`goat_horn`), no stray wax inside the collar, and the new name in the plugin, the tape and `Tapes.psc`. The mechanics did not change. Near-black brown armor, silver wood, bleached bone: stag antler and a small horn, brahmin skull and dead tree on the left shoulder, whale ribs and a skull candle on the right, an arm of teeth, a tusk blade held by roots, a bandolier of bones along the right thigh bone, lit candles in the neck ring and melted on the back (more on the right).
  - **Files:** `models/whisperer2/looks.py` (`kit()`: every part and its bone; run it to draw), `models/writewhisperer2.py`, `makedark.py` (paint `bark`), `build/whisperer-quick.sh`. The old look: `work/backups/whisperer-first-look`, and `models/writewhisperer.py`.
  - **Round three played** (owner: the hose looks good). Round four, played 2026-12-30 (owner: looks great; the look is done): the goat horn stands on the brow over the right eye, clear of the eye; the two collar candles are melted onto the rim and its root (`neck_candles`, `pool(soft=)`).
  - **After a change of a piece's worn enchantment,** take the piece off and put it on again: a save keeps the old one (seen in the saves, 2026-12-30).
  - **Look at in game:** the horn against the shoulder ribs and the skull candle at a hard right turn (0.4 to 0.6 clear on paper). The flames flicker but light nothing.
- **Mechanics, 2026-12-30 (owner):** a melee ram: madness from a kill (helmet) and from dropping under 20% health (torso), neither with a cooldown; punches bleed, more on the mad (right arm), and poison (left arm); Optimized Servos on the legs; no stealth. **Built, installed and played (owner, 2026-12-30):** kill madness (also from a bleed), low-health madness with slowed time, the bleed and its double on the mad. Not checked: poison on anything but ferals, half damage, servos, levels over 50, settlers. Test messages are off. Next: tuning if play asks for it, the words in `text.md`.
- **State:** the new layout in [`sheet.md`](sheet.md) is built, installed and played for its look (2026-12-30); what the pieces do is built and mostly played.
- **Files:** `build/whisperer.py` (`layout()`, `getaway()`, `punches()`, `WORN`), `madness()`, `papyrus/PAX/GoatBreath.psc` (torso) and `GoatMadness.psc` (helmet), `models/writewhisperer.py`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
**No launch per change:** the checks are on the list in [`../play-session.md`](../play-session.md).

1. The sheet's play checklist, in the one check session.
2. The descriptions in [`text.md`](text.md) are drafts for the owner.

## Know first
- **Take the old pieces off before loading this build, then craft new ones on a clean save.** The old right arm changes the pacify chance while worn and has to put it back.
- Backups from before: `work/backups/PAX-before-whisperer-new-layout.esp` and `Whisperer*-before-new-layout.pex`.
