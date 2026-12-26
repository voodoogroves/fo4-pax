# Sapper: handoff

Phase: Prototype
Updated: 2026-12-26. Branch `feature/sapper-prototype`, worktree `work/wt-sapper`. It holds `feature/juggernaut-finish` (Aegis) too, since that was installed: merge that one first.

- **Built and installed 2026-12-26, not played:** all six pieces, look and effects ([`sheet.md`](sheet.md)). Only the torso's Mr. Handy arm was played before.
- Quick rebuild: `build/sapper-quick.sh`. Records: `build/sapper.py`. Models: `models/writesappersuit.py`; every strapped part is one line in `kit`.
- Picture: `work/renders/sapper/suit_3.png`; `work/sapper/look.sh NAME` draws a new one.

## Next: one play
1. **Fit:** neck guard against the helmet when turning the head; thigh tools when running and crouching; hands against the thigh tools; the sight in front of the eye.
2. **Sight:** does anything light up, and which of the three looks? It changes each time the helmet goes on. Tanks, cars and mines each, and the frame rate on a street.
3. **Handy, throws:** farther than without the torso? Does a grenade blow up in the air? Do mines and Molotovs go farther too?
4. **Handy, tools:** Pip-Boy damage of a Pipe Wrench with the torso on and off, and of a Nailgun.
5. Dense, Kinetic Dynamo and stagger work the same way on other suits; look only if something seems off.

Craft a new torso: one made before today keeps its old effect.

New ids: next free in Sapper's block is `0x020009FA`.
