# Pack Pouncer: build sheet

**Job:** leap, land on it, punch, and it bleeds.
**Frame:** X-01. **State:** new layout built, leap and sputter played; locked. **Look:** Pack fur, feathers, blades and bird mask.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Bite:** punches bleed | Rusty Knuckles' effect, moved from the right arm to its home slot |
| Torso | **Leap:** every jump is 3 times as high | New, our own effect |
| Left arm | Hydraulic Bracers: +15 unarmed damage | Its own slot; no change |
| Right arm | Hydraulic Bracers: +15 unarmed damage | Its own slot; no change |
| Left leg | Explosive Vent | Its own slot; no change |
| Right leg | Explosive Vent | Its own slot; no change |

**Numbers:** Lining D, +60 DR / +60 ER a piece.

**Material:** Hot Rod Shark: +1 Agility, needs all six pieces on.

Why: a predator's paint (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_Material_HotRod01` `0x001B39AF`. Built 2026-12-26 (`build/materials.py`, `0x03000B63`), not played.

No tether: every piece works without the Pouncer torso.

**Draft, 2026-12-30:** fear on the helmet, tuned bleed on both arms. Not settled, do not build: [`../second-look.md`](../second-look.md).

## Details
- **Leap is on every jump** (owner), so most jumps set off the power armor landing and both vents. The jump bonus was dropped once for that; bringing it back is on purpose. 3x is the starting guess, 4x the other choice (`LEAP` in `build/bearowl.py`).
- **The jetpack sputters at each jump** (owner's idea, 2026-12-24): three short coughs of the vanilla jetpack's flame, then a hiss. Looks only (`PouncerSputter.psc`).
- **Bite is as strong as vanilla's:** 3 damage a second for 3 seconds, on punches only.
- **Gone:** the jetpack, Kinetic Dynamo, Detect Life, Optimized Bracers (owner, 2026-12-24).
- **The thruster nozzles stay** on the torso's model, and its recipe still costs what a jetpack does (proposed): the leap has to cost something.
- **Names** carry no word from a built-in mod ("Pack Pouncer Left Arm", not "Hydraulic ..."), as on the other reshaped suits (proposed).
- **If it still feels plain** (proposed): the first punch within a few seconds of landing hits much harder. Needs a script.

## Gaps
The layout is **built 2026-12-24 and read back from the plugin.** What is left is proof in game.

1. ~~Does the jump bonus work in power armor at all?~~ **Yes, played 2026-12-24.** The stat was not reported.
2. ~~The sputter: is the jump seen, and do the flames light?~~ **Yes, both, played 2026-12-24.**
3. Turn the sputter's test message off for the release build (`TestMessages`).
4. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [x] A jump is clearly higher (2026-12-24)
- [x] The jetpack coughs a few flames at a jump (2026-12-24)
- [ ] The flames still work, and nothing stays lit, after a save and reload
- [ ] No fall damage from your own leap
- [ ] The landing goes off after a leap, with both vents (about 100 damage before): fun or a nuisance? Does it beat punching? If so, one vent
- [ ] A landing beside settlers does not turn them hostile
- [ ] Punches bleed with the helmet on and not without; a gun or blade does not
- [ ] Detect Life, the jetpack and Kinetic Dynamo are gone
- [ ] The workbench offers nothing to swap, paint included
- [ ] The material works: +1 Agility, needs all six pieces on
- [ ] "Done means" list in the production spec

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
