# Cherry Bomb: handoff

Phase: Prototype
Updated: 2026-12-25. Branch `feature/cherry-launcher`, not merged.

- **State:** the set is built, played and locked. The torso's launchers fire and are being tuned; Kinetic Dynamo is out.
- **Files:** `build/cherrybomb.py`, `papyrus/PAX/CherryLauncher.psc`, `CherryFlareHit.psc`, `models/writecherrybomb.py`, `writeflare.py`, `writebowl.py`, `makecherry.py`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
1. **Test launch** (small rounds in game are allowed for the launcher). Questions, below.
2. Tune the flares in `CherryLauncher.psc` (`Flare`), then set `Testing` to false in both scripts.
3. The rest of the play checklist waits for [`../play-session.md`](../play-session.md). Then the prototype is done.

## What the test launch answers
**The trigger (owner, 2026-12-24, to try):** drinking a Nuka Cherry. Fires from a favorites slot and from the Pip-Boy (played). Since 2026-12-25 the weapon does not matter (built, not played).

The shot: a trail behind a runner; otherwise two shells straight up.
- **The shell** (built 2026-12-25, not played; replaces the ring, then the random fizz ahead, which the owner had mixed up with the big shell): straight up, bursts into five that float down. Does it burst high enough, spread well, and can you see it? Knobs: `SHELL_SPEED`, `SHELL_FUSE`, `FIZZ_*` in `build/cherrybomb.py`.
- **White glow and light** on every small bomb and the shell (`models/writeflare.py`, `FLARE_LIGHT`). White enough?
- **The fuse:** 1 second after the drink (`Fuse`; was 2.5, the owner found that too long, 2026-12-25). Built, not installed or played. Right message?
- Knobs: `Flare` in the script, `FLARE_SPEED` in `build/cherrybomb.py`.
- **XP works** (played 2026-12-25): the player deals the damage (`CherryFlareHit.psc`).
- **Auto-drink** (built 2026-12-25; first try did nothing: the exit save showed the torso's script had started before the update, with the health and AP lookups empty. It now refreshes itself on load; not played): below 35% health or 10% AP, in combat or not, every 15 seconds at most (`Pump`). Does it drink and fire? Burning Cherries fast is wanted (owner).
- **Enemies only** (built 2026-12-24): the owner took no damage from the bombs (played 2026-12-25). Settlers are unbothered by them (played 2026-12-25). Do ghouls still get hurt? Are a companion and settlers unhurt, and do they stay friendly?

**First launch (2026-12-24): drinking fired nothing.** The exit save showed the script running on the torso with every form found, and most likely no launch: the drink signal did not arrive, or the weapon read as away. The next build counted Cherries to fire anyway and listed the signals.

**Second launch (2026-12-24):** counting Cherries fires every time, from a favorite and from the Pip-Boy, weapon out or not. Shots from points above the tubes look right; shots from the wearer came out behind them and hit them constantly, so that way is out. Only two blasts, close, with little arc: at 15 degrees the shell probably lands before its 0.8 second burst *(worked out, not seen)*. The remote signal arrives and the weapon reads as out ("remote out, etc.", owner), so why the first launch fired nothing is not known. No drinking animation in power armor (owner).

**Third launch (2026-12-24):** the small missiles look better than the sentry's big shell (which may have gone farther), and their kills gave no XP. The owner then asked for a line of pairs instead of a cluster.

**Fourth launch (2026-12-24):** running, the flares land behind as wanted. Stopping dead cost about 28 health in one hit, with only the torso worn; the owner is fine with small hits. Standing, a line of blasts ahead felt odd, because the wearer may have turned by the time the fuse ran out: replaced by the ring.

**Where it stands (2026-12-24, end of session):** the owner loves the flares behind a runner, but **you cannot see them, even in third person**, and that takes the shine off. Still open. Also asked: a Medic Pump that drinks a Nuka Cherry instead of using a Stimpak, and whether that would set off the launchers. Very likely yes: the vanilla `PA_MedicPumpScript` waits for a hit, and under 50% health calls `EquipItem(Stimpak)`, then waits 5 seconds *(source)*. The same call with a Cherry should send the signal the launchers listen for *(inferred)*; if not, our own script can launch directly.

**On hold, 2026-12-25:** an idea that the helmet takes the radiation out of Nuka Cherry. **Optimized Servos stays** (owner: very weak alone, only a small rider; the stronger Nuka-World T-51 ideas are further than they want to lean yet). Vanilla Rad Scrubbers does not seem to cover Nuka drinks (`docs/sets/notes.md`), so that would be our own mod.

**Repair cost (all suits, 2026-12-25, not played):** repairs asked for the crafting recipe's rare parts (connecting rod, hubcap), because our pieces had no other recipe. The owner: crafting big, repairs without the rare parts. Every PAX piece now also has a copy of its vanilla piece's no-workbench recipe (`repairs()` in `build/build_plugin.py`), listed before the crafting one. No official piece has both kinds, so which one the game takes is not known: repair one and see. If it still asks for the rare parts, put them after the crafting recipes instead. Check too that crafting still lists each piece once, at its full cost.

**AP and the helmet (open, 2026-12-25):** sprinting seemed to cost no AP, but the owner had no legs on. Read: each Overdrive leg +25% sprint cost, Optimized helmet -20%, Kinetic arms add AP regen while moving, doubled with both. Being retested in the full suit. If it is still too cheap (owner): the helmet becomes "Liquid Diet" with no rads from any Nuka drink (`docs/sets/notes.md`); the torso stays as it is.

## Know first
- **Clean save, newly crafted torso.** An old one keeps Kinetic Dynamo.
- Backup of the plugin: `work/backups/PAX-before-cherry-launcher.esp`.
