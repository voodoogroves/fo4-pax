# Pack Pouncer: build sheet

**Job:** leap in, blast, claw them so they bleed, and a kill sends the rest running.
**Frame:** X-01. **State:** second look (owner, 2026-12-30): bleed, fear, roar and jet burst built, played and working; locked. **Look:** Pack fur, feathers, blades and bird mask.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Fear:** a kill makes enemies within about 10 m of you run for 10 seconds, every 20 seconds at most, with a roar; friends are left alone | Ours, the Yao Guai roar's effect |
| Torso | **Leap:** every jump is 3 times as high, with one jet burst | Ours |
| Left arm | **Bleed:** punches bleed 4 a second for 3 seconds; 8 with both arms | Our own Rusty Knuckles (vanilla: 3, and 6 with both) |
| Right arm | The same | The same |
| Left leg | Explosive Vent | Its own slot; no change |
| Right leg | Explosive Vent | Its own slot; no change |

**Numbers:** Lining D, +60 DR / +60 ER a piece.

**Material:** Hot Rod Shark: +1 Agility, needs all six pieces on.

Why: a predator's paint (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_Material_HotRod01` `0x001B39AF`. Built 2026-12-26 (`build/materials.py`, `0x04000B63`), not played.

No tether: every piece works without the Pouncer torso.

**Draft, 2026-12-30:** fear on the helmet, tuned bleed on both arms. Not settled, do not build: [`../second-look.md`](../second-look.md).

## Details
- **Leap is on every jump** (owner), so most jumps set off the power armor landing and both vents. The jump bonus was dropped once for that; bringing it back is on purpose. 3x is the starting guess, 4x the other choice (`LEAP` in `build/bearowl.py`).
- **One jet burst at each jump** (owner, 2026-12-30; it was three coughs and a hiss): the vanilla jetpack's flame for 0.7 seconds. Looks only (`PouncerSputter.psc`, `Lit`).
- **Every punch adds another bleed** (played 2026-12-30, on Very Hard, which halves damage: one punch read 2 a second with one arm and 4 with both, three punches 12, a flurry 19). At full strength a flurry should be about 40 a second. Punches only.
- **Fear goes off as the enemy begins to die** (`OnDying`), on a list of nearby enemies made beforehand: the first version waited for `OnKill` and then looked for them, and it was late in play (owner, 2026-12-30). **Played: about 0.3 s now, against about 3 s for `OnKill`; "feels good" (owner).** They run 10 seconds, as from the Yao Guai roar.
- **The roar is the Yao Guai's** (owner; played): its screen jolt, and one of two growls at random. With nobody left to scare it stays silent.
- **Fear picks out enemies** as Pharos's flash does, so companions and settlers should not run. A kill with nobody near does not use it up.
- **Gone:** the jetpack, Kinetic Dynamo, Detect Life, Optimized Bracers (owner, 2026-12-24); Hydraulic Bracers and the helmet's Bite (2026-12-30).
- **The thruster nozzles stay** on the torso's model, and its recipe still costs a jetpack's materials (proposed): the leap has to cost something.
- **Torso and helmet ask for Science 3, like the legs: level 28** (owner, 2027-01-01; the torso asked Science 4 and Armorer 4, the helmet Blacksmith 2). The arms stay at 16.
- **Names** carry no word from a built-in mod ("Pack Pouncer Left Arm", not "Hydraulic ..."), as on the other reshaped suits (proposed).
- **If it still feels plain** (proposed): the first punch within a few seconds of landing hits much harder. Needs a script.

## Gaps
The layout is **built 2026-12-24 and read back from the plugin.** What is left is proof in game.

1. ~~Does the jump bonus work in power armor at all?~~ **Yes, played 2026-12-24.** The stat was not reported.
2. ~~The sputter: is the jump seen, and do the flames light?~~ **Yes, both, played 2026-12-24.**
3. ~~Turn the test messages off.~~ **Off, 2026-12-30.**
4. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [x] A jump is clearly higher (2026-12-24)
- [x] The jetpack coughs a few flames at a jump (2026-12-24)
- [ ] The flames still work, and nothing stays lit, after a save and reload
- [ ] No fall damage from your own leap
- [ ] The landing goes off after a leap, with both vents (about 100 damage before): fun or a nuisance? Does it beat punching? If so, one vent
- [ ] A landing beside settlers does not turn them hostile
- [x] Punches bleed, both arms add up, and each punch adds to the last (2026-12-30)
- [ ] A gun or blade does not bleed them
- [x] A kill makes enemies near you run, with a roar and a jolt (2026-12-30)
- [ ] A companion and settlers do not run; a kill by bleeding sets it off too
- [x] One jet burst at a jump (2026-12-30)
- [ ] Detect Life, the jetpack and Kinetic Dynamo are gone
- [ ] The workbench offers nothing to swap, paint included
- [ ] The material works: +1 Agility, needs all six pieces on
- [ ] "Done means" list in the production spec

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
