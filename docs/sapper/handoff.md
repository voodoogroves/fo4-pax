# Sapper: handoff

Phase: Prototype
Updated: 2026-12-26. Rounds 1 to 3 are in `main` (PRs #120 to #123); worktree `work/wt-sapper`.

- **Played 2026-12-26, first look (owner):** the sight's look 2 is the one ("could barely see" 1 and 3): kept, the others removed, `Testing` off. The fit had faults, fixed in round 3.
- **Look round 3, installed 2026-12-26, not played:** pouches right way up and flat on the armor; screwdriver and cutters on the left forearm, wrench on the right, all under leather straps; thigh tools between front and side; two extinguishers, higher, strapped; the blowtorch is gone (it looked strange and the wrench took its place).
- **Longer throws dropped, installed 2026-12-26 (owner):** they worked, but the aiming arc did not follow. Handy is now tool damage only.
- Quick rebuild: `build/sapper-quick.sh`. Records: `build/sapper.py`. Models: `models/writesappersuit.py`; every strapped part is one line in `kit`.
- Picture: `work/renders/sapper/suit_10.png` and `suit_9_close.png`; `work/sapper/look.sh NAME` draws a new one.

## Next: one play
1. **Fit:** the chest pouches in the middle, over the logo (installed 2026-12-26, not played; `work/renders/sapper/suit_11_chest.png`); straps and the extinguishers up close; hands against the thigh tools; crouching; the neck guard when turning the head; the sight in front of the eye.
2. **Sight:** cars light up (played). Range raised from 28 to 100 m, near things first; installed 2026-12-26, not played. Still to see: a tank, a mine, the frame rate on a street.
3. ~~Handy~~: played 2026-12-26, all working: Pipe Wrench, both Sledgehammers, Saw Blade Launcher (97 to 121), Nail Gun (11 to 13).
4. Railroad material: +1 Perception with all six pieces on.
5. Dense, Optimized Bracers, Calibrated Shocks and stagger work the same way on other suits; look only if something seems off.

Take the old torso off before loading the new build. Craft a new torso, right arm and left leg: ones made before the change keep, or lose, their old effect.

New ids: next free in Sapper's block is `0x020009FB`.
