# Sapper: handoff

Phase: Prototype
Updated: 2026-12-27. Branch `feature/sapper-dressing`, worktree `work/wt-sapper`; models installed, **not played**. Everything before it is in `main` (PRs #120 to #123, #131).

- **New (owner's three tweaks):** chest pouches back at the bottom right with the logo in sight (the holotape will be near the Railroad, so it is no surprise); the lamp off the helmet and on the front of the right shoulder; a belt with three bags and a satchel on the back. Forearms and legs unchanged.
- **How the lamp moves:** the helmet's `p-Headlamp` point hangs on `R_Pauldron` (`shoulder_lamp`, `LAMP`), as Aegis's hangs on the chest. The helmet's model never had that bone, so it is added, and a leather band uses it. **Unproven:** that the game finds it. If the lamp is missing or does not move with the shoulder, hang it on `Chest`, which is proven.
- The lamp belongs to the helmet: no helmet, no lamp.

- **Played and good (owner):** Handy, +25% damage on every tool tried; the sight's glow (look 2), and cars light up; the sight at 100 m (cars, a tank and a trap bomb in Sanctuary all light up); the whole fit (before this round); the Railroad material's +1 Perception.
- Longer throws are dropped ([`notes.md`](notes.md) says why).
- Quick rebuild: `build/sapper-quick.sh`. Records: `build/sapper.py`. Models: `models/writesappersuit.py`; every strapped part is one line in `kit`.
- Pictures: `work/renders/sapper/suit_10.png` (whole suit, before the pouches moved), `suit_11_chest.png` (pouches over the logo), `suit_13.png` and `suit_13_close.png` (now).

## Left to check
The three tweaks above, in the [sheet](sheet.md)'s checklist. Look only if something seems off: Dense, Optimized Bracers, Calibrated Shocks and stagger (the same as on other suits).

## Open for the owner
- Should cars light up? A street has many.
- The words in [`text.md`](text.md) are a first draft.

Pieces made before 2026-12-26 keep, or lose, their old effect: craft new ones. New ids: next free in Sapper's block is `0x020009FB`.
