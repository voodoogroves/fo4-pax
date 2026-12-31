# Sapper: handoff

**2026-12-30: a rebuild on a T-45 is being drafted ([`../second-look.md`](../second-look.md), "Sapper"). Do not polish today's suit until the owner settles it. First step: the grenade test there.**

**2026-12-31: that test is played once.** A thrown frag is found at once (seen for 2.4 s of its 2.5 s fuse, a look about every 0.13 s), and both ways of deleting it leave nothing to find; **whether those two still exploded is not reported yet.** Your own throw is seen too, about 2 m away as it leaves the hand, so Catch has to skip it. The frag at the feet cost 0 of 295 health in only a vault suit: not believable (one cost 53 in power armor on 2026-12-01), god mode suspected, to repeat. Far distances in the box are garbage once the grenade is gone (a fault in the test). Branch `feature/sapper-second-look`, worktree `work/wt-sapper`; `build/test/catch.sh`, script `papyrus/PAX/CatchTest.psc`. Console: `cgf "PAX:CatchTest.Go"` (three thrown frags) and `cgf "PAX:CatchTest.Blast"` (a frag at the feet).

Phase: Prototype
Updated: 2026-12-27. Branch `feature/sapper-dressing`, worktree `work/wt-sapper`; models installed; round 1 played, round 2 not. Everything before it is in `main` (PRs #120 to #123, #131).

- **New (owner's three tweaks):** chest pouches back at the bottom right with the logo in sight (the holotape will be near the Railroad, so it is no surprise); the lamp off the helmet and on the front of the right shoulder; a belt with three bags. Forearms and legs unchanged. Played and good (owner, 2026-12-27).
- **Round 2, not played:** the lamp sunk 2 deeper; the satchel moved from the round valve on the back, which turns when you get in, to the right back tank.
- **How the lamp moves:** the helmet's `p-Headlamp` point hangs on `R_Pauldron` (`shoulder_lamp`, `LAMP`), as Aegis's hangs on the chest. The helmet's model never had that bone, so it is added, and a leather band uses it. **Works in game** (owner, 2026-12-27).
- The lamp belongs to the helmet: no helmet, no lamp.

- **Played and good (owner):** Handy, +25% damage on every tool tried; the sight's glow (look 2), and cars light up; the sight at 100 m (cars, a tank and a trap bomb in Sanctuary all light up); the whole fit (before this round); the Railroad material's +1 Perception.
- Longer throws are dropped ([`notes.md`](notes.md) says why).
- Quick rebuild: `build/sapper-quick.sh`. Records: `build/sapper.py`. Models: `models/writesappersuit.py`; every strapped part is one line in `kit`.
- Pictures: `work/renders/sapper/suit_10.png` (whole suit, before the pouches moved), `suit_11_chest.png` (pouches over the logo), `suit_14.png` and `suit_14_close.png` (now).

## Left to check
Round 2 above, in the [sheet](sheet.md)'s checklist. Look only if something seems off: Dense, Optimized Bracers, Calibrated Shocks and stagger (the same as on other suits).

## Open for the owner
- Should cars light up? A street has many.
- The words in [`text.md`](text.md) are a first draft.

Pieces made before 2026-12-26 keep, or lose, their old effect: craft new ones. New ids: next free in Sapper's block is `0x030009FB`.
