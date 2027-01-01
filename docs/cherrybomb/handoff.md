# Cherry Bomb: handoff

Phase: Prototype
Updated: 2027-01-01. Branch `feature/balance-pass`.

- **State:** the set is built, played and locked. The torso's launchers are played and approved; Kinetic Dynamo is out.
- **New, built, not played (owner, 2027-01-01):** Optimized Servos on both arms, Rad Scrubbers on the helmet, and the torso asks Science 2. Craft new arms and a new helmet to get them.
- **Files:** `build/cherrybomb.py`, `papyrus/PAX/CherryLauncher.psc`, `CherryFlareHit.psc`, `models/writecherrybomb.py`, `writeflare.py`, `writebowl.py`, `makecherry.py`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
1. The play checklist waits for [`../play-session.md`](../play-session.md). Then the prototype is done.
2. Test messages are off (`Testing` in both scripts). Only "Cherry Bomb!" at the launch stays (owner; built, not played).

## What the test launch answers
**The trigger (owner, 2026-12-24, to try):** drinking a Nuka Cherry. Fires from a favorites slot and from the Pip-Boy (played). Since 2026-12-25 the weapon does not matter (built, not played).

The shot: a trail behind a runner; otherwise two shells straight up.
- **The shell: approved** (played 2026-12-25, "they look good and they sound good"): bursts just over the tubes into eight small bombs each, thrown wide. Knobs: `SHELL_SPEED`, `SHELL_FUSE`, `FIZZ_*` in `build/cherrybomb.py`.
- **White glow and light** on every small bomb and the shell (`models/writeflare.py`, `FLARE_LIGHT`). White enough?
- **The fuse:** 1 second after the drink (`Fuse`; was 2.5, the owner found that too long, 2026-12-25). Played, no complaint.
- Knobs: `Flare` in the script, `FLARE_SPEED` in `build/cherrybomb.py`.
- **XP works** (played 2026-12-25): the player deals the damage (`CherryFlareHit.psc`).
- **Auto-drink works** (played 2026-12-25): below 35% health or 10% AP, in combat or not, every 15 seconds at most (`Pump`). Burning Cherries fast is wanted (owner).
- **Enemies only** (built 2026-12-24): the owner took no damage from the bombs (played 2026-12-25). Settlers are unbothered by them (played 2026-12-25). Do ghouls still get hurt? Are a companion and settlers unhurt, and do they stay friendly?

**First launch (2026-12-24): drinking fired nothing.** The exit save showed the script running on the torso with every form found, and most likely no launch: the drink signal did not arrive, or the weapon read as away. The next build counted Cherries to fire anyway and listed the signals.

**Second launch (2026-12-24):** counting Cherries fires every time, from a favorite and from the Pip-Boy, weapon out or not. Shots from points above the tubes look right; shots from the wearer came out behind them and hit them constantly, so that way is out. Only two blasts, close, with little arc: at 15 degrees the shell probably lands before its 0.8 second burst *(worked out, not seen)*. The remote signal arrives and the weapon reads as out ("remote out, etc.", owner), so why the first launch fired nothing is not known. No drinking animation in power armor (owner).

**Third launch (2026-12-24):** the small missiles look better than the sentry's big shell (which may have gone farther), and their kills gave no XP. The owner then asked for a line of pairs instead of a cluster.

**Fourth launch (2026-12-24):** running, the flares land behind as wanted. Stopping dead cost about 28 health in one hit, with only the torso worn; the owner is fine with small hits. Standing, a line of blasts ahead felt odd, because the wearer may have turned by the time the fuse ran out: replaced by the ring.

**Where it stands (2026-12-24, end of session):** the owner loves the flares behind a runner, but **you cannot see them, even in third person**, and that takes the shine off. Still open. Also asked: a Medic Pump that drinks a Nuka Cherry instead of using a Stimpak, and whether that would set off the launchers. Very likely yes: the vanilla `PA_MedicPumpScript` waits for a hit, and under 50% health calls `EquipItem(Stimpak)`, then waits 5 seconds *(source)*. The same call with a Cherry should send the signal the launchers listen for *(inferred)*; if not, our own script can launch directly.

**Settled 2027-01-01: vanilla Rad Scrubbers goes on the helmet; it does cover Nuka drinks (records).** Before that, on hold, 2026-12-25: an idea that the helmet takes the radiation out of Nuka Cherry. **Optimized Servos stays** (owner: very weak alone, only a small rider; the stronger Nuka-World T-51 ideas are further than they want to lean yet). Vanilla Rad Scrubbers does not seem to cover Nuka drinks (`docs/sets/notes.md`), so that would be our own mod.

**Repair cost (all suits): works** (played 2026-12-25). Every PAX piece has a copy of its vanilla piece's no-workbench recipe (`repairs()` in `build/build_plugin.py`), listed before the crafting one. The owner's rule: no less than the base piece, nowhere near the crafting cost, never the rare parts. Not reported: that crafting still lists each piece once, at full cost.

**AP and the helmet: settled** (played 2026-12-25). In the full suit AP drains quickly; it only seemed free because the legs were off. Optimized Servos stayed until 2027-01-01, when it moved to the arms; "Liquid Diet" is an idea for later.

## Know first
- **Clean save, newly crafted torso.** An old one keeps Kinetic Dynamo.
- Backup of the plugin: `work/backups/PAX-before-cherry-launcher.esp`.
