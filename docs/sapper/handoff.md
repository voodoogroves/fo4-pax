# Sapper: handoff

Phase: Prototype
Updated: 2026-12-26. Branch `feature/sapper-no-throws` (PR #131), worktree `work/wt-sapper`. Installed.

- **Played and good (owner):** Handy, +25% damage on every tool tried; the sight's glow (look 2), and cars light up; the chest pouches over the logo.
- **Installed, no word from play yet:** the sight's 100 m range.
- Longer throws are dropped ([`notes.md`](notes.md) says why).
- Quick rebuild: `build/sapper-quick.sh`. Records: `build/sapper.py`. Models: `models/writesappersuit.py`; every strapped part is one line in `kit`.
- Pictures: `work/renders/sapper/suit_10.png` (whole suit, before the pouches moved), `suit_11_chest.png` (the pouches now).

## Left to check
1. **Sight at 100 m:** far enough, and the frame rate on a street? Do a tank and a mine light up? If far cars stay dark, raise `Most` (40) in `papyrus/PAX/SapperSight.psc`.
2. **Fit, the rest of round 3:** straps and extinguishers up close; hands against the thigh tools; crouching; the neck guard when turning the head; the sight in front of the eye.
3. **Railroad material:** +1 Perception with all six pieces on.
4. Dense, Optimized Bracers, Calibrated Shocks and stagger work the same way on other suits; look only if something seems off.

## Open for the owner
- Should cars light up? A street has many.
- The words in [`text.md`](text.md) are a first draft.

Pieces made before 2026-12-26 keep, or lose, their old effect: craft new ones. New ids: next free in Sapper's block is `0x020009FB`.
