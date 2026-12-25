# Cherry Bomb: handoff

Phase: Prototype
Updated: 2026-12-24. Branch `feature/cherry-launcher`, not merged.

- **State:** the set is built, played and locked. The torso's launchers are **built, not played**; Kinetic Dynamo is out.
- **Files:** `build/cherrybomb.py`, `papyrus/PAX/CherryLauncher.psc`, `models/writecherrybomb.py`, `writebowl.py`, `makecherry.py`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
1. **Test launch** (small rounds in game are allowed for the launcher). Questions, below.
2. Keep the better way of firing in `CherryLauncher.psc`, set `Testing` to false, tune `up` and `lift`.
3. The rest of the play checklist waits for [`../play-session.md`](../play-session.md). Then the prototype is done.

## What the test launch answers
**The trigger (owner, 2026-12-24, to try):** drinking a Nuka Cherry with a weapon or fists up. Does it fire from a favorites slot, and from the Pip-Boy, in power armor?

Drinks take turns between two shots, named on screen, both from above the tubes: **A** the sentry's shell lobbed at 35 degrees, so it should burst in the air; **B** ten small missiles, five a tube.
- Which one looks right? Where do they land, and how far apart?
- "Biggest hit on you", for each.
- Does a kill give XP? (Scrappy's shots from points gave none.) If not, try `Spell.RemoteCast`, which names an actor to blame.
- Do settlers or a companion get hurt or turn hostile?
- The real trigger is back (the remote signal, weapon out). Does it fire every time with the weapon out, and never with it away? "Cherry, no shot" says why not.

**First launch (2026-12-24): drinking fired nothing.** The exit save showed the script running on the torso with every form found, and most likely no launch: the drink signal did not arrive, or the weapon read as away. The next build counted Cherries to fire anyway and listed the signals.

**Second launch (2026-12-24):** counting Cherries fires every time, from a favorite and from the Pip-Boy, weapon out or not. Shots from points above the tubes look right; shots from the wearer came out behind them and hit them constantly, so that way is out. Only two blasts, close, with little arc: at 15 degrees the shell probably lands before its 0.8 second burst *(worked out, not seen)*. The remote signal arrives and the weapon reads as out ("remote out, etc.", owner), so why the first launch fired nothing is not known. No drinking animation in power armor (owner).

## Know first
- **Clean save, newly crafted torso.** An old one keeps Kinetic Dynamo.
- Backup of the plugin: `work/backups/PAX-before-cherry-launcher.esp`.
