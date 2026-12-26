# Sapper: handoff

Phase: Prototype
Updated: 2026-12-26. Branch `feature/sapper-abilities`, worktree `work/wt-sapper`. The first build is in `main` (PR #120), look round 2 too (PR #121).

- **Built and installed 2026-12-26, not played:** all six pieces, look and effects ([`sheet.md`](sheet.md)). Only the torso's Mr. Handy arm was played before.
- **Look round 2, installed 2026-12-26 (owner's notes):** tools along the limbs' bones, thigh tools outside, fire extinguisher on the lower back, two chest pouches, wire cutters.
- Quick rebuild: `build/sapper-quick.sh`. Records: `build/sapper.py`. Models: `models/writesappersuit.py`; every strapped part is one line in `kit`.
- Picture: `work/renders/sapper/suit_6.png`; `work/sapper/look.sh NAME` draws a new one.

## Next: one play
1. **Fit:** neck guard against the helmet when turning the head; hands against the thigh tools, standing and running; the extinguisher and thigh tools when crouching; the sight in front of the eye.
2. **Sight:** does anything light up, and which of the three looks? It changes each time the helmet goes on. Tanks, cars and mines each, and the frame rate on a street.
3. **Handy, throws:** farther than without the torso? Does a grenade blow up in the air? Do mines and Molotovs go farther too?
4. **Handy, tools:** Pip-Boy damage of a Pipe Wrench with the torso on and off, and of a Nailgun.
5. Dense, Optimized Bracers, Calibrated Shocks and stagger work the same way on other suits; look only if something seems off.

Craft a new torso, right arm and left leg: ones made before the change keep, or lose, their old effect.

New ids: next free in Sapper's block is `0x020009FB`.
