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

Drinks take turns between two ways of firing, named on screen: **A** from points above the tubes, **B** from the wearer.
- Do shells fly at all, and which way looks right? Where do they land?
- The message "biggest hit on you": does either way hurt the wearer?
- Does a kill give XP, each way? (Scrappy's shots from points gave none.)
- Do settlers or a companion get hurt or turn hostile?
- Weapon away: only a drink.

If neither way does both, the next thing to try is `Spell.RemoteCast`, which names an actor to blame.

**First launch (2026-12-24): drinking fired nothing.** The exit save showed the script running on the torso with every form found, and most likely no launch: the drink signal did not arrive, or the weapon read as away. The test build now also counts Cherries (one fewer always fires) and says which signals it heard. Keep the signal that works, then put the weapon check back.

## Know first
- **Clean save, newly crafted torso.** An old one keeps Kinetic Dynamo.
- Backup of the plugin: `work/backups/PAX-before-cherry-launcher.esp`.
