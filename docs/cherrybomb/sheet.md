# Cherry Bomb: build sheet

**Job:** speed, and a pair of launchers that run on Nuka Cherry.
**Frame:** T-51. **State:** played and locked; the launchers are built, not played.
**Look:** cherry red and chrome, tail fins, running lights, glass bowl helmet. Fixed.

| Piece | Effect |
|---|---|
| Torso | Nuka Cherry launchers |
| Arms | Kinetic Servos (a leg mod, moved) |
| Legs | Overdrive Servos |
| Helmet | Optimized Servos (a leg mod, moved) |

The moved servos are allowed off their home slot: odd placement is what makes this suit itself (owner).

**Numbers:** Lining C. Fast and strong, but clearly below a top T-51.

**The launchers:** drinking a Nuka Cherry, warm or cold, with a weapon or fists up lights a 2.5 second fuse, with a message that stays in the game ("Cherry launchers primed. Move!"; owner: picking a favorite while sprinting is hard). When it runs out, the suit fires ten small cherry missiles, five from each tube (owner, 2026-12-24, to try; it replaces the block). They land in five pairs that walk away in a line, each gap a bit longer than the last, with some randomness: the first pair just far enough not to hurt the wearer (4 m), the last at 19 m, the cap (owner's idea; the distances are starting guesses). **Sprint before that** and the ten go up at once like a plane's flares instead, pair by pair, and come down on whoever is chasing (owner's idea, 2026-12-24; keeping both on one button is proposed). The drink does what it always does: 50 health over 10 seconds and 25 AP over 5 (cold: 75 and 35), and its rads. Weapon away: only a drink. Another drink before the launchers are done is only a drink. Kills give XP.

**Recipe:** the torso still costs what Kinetic Dynamo and Lining C cost, plus 2 coolant caps.

## Gaps: the code does not match this yet
1. Play the walking line and the XP fix, tune, and turn `Testing` off in `CherryLauncher.psc`.

## Play checklist
- [ ] The launcher questions in [`handoff.md`](handoff.md)
- [ ] Weapon away: a drink, no shot
- [ ] Another drink, such as Nuka-Cola: no shot
- [ ] Take the torso off and drink: nothing fires
- [ ] "Done means" list in the production spec

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
