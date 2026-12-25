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

**The launchers** (owner, 2026-12-24, still being tried)**:** drinking a Nuka Cherry, warm or cold, with a weapon or fists up lights a 1 second fuse, with a message that stays in the game ("Cherry launchers primed. Move!"), because picking a favorite while sprinting is hard. Then ten small cherry bombs go nearly straight up, in pairs, like a plane's flares. They start at once if you sprint, or when the fuse runs out.

- **Run:** they come down behind you, on whoever is chasing.
- **Stand:** they come down in a ring around you, about 3 to 4 m out (proposed).
- **Only enemies get hurt** (owner): the blast does 20 damage to whoever is hostile to the player, and none to the wearer, companions or settlers.
- The drink does what it always does: 50 health over 10 seconds and 25 AP over 5 (cold: 75 and 35), and its rads. Weapon away out of combat, or the launchers still busy: only a drink. Kills should give XP.
- **The torso drinks one by itself** (owner, 2026-12-25): in combat, below 35% health or 10% AP, weapon out or not, at most once every 15 seconds. It takes warm ones first and lights the fuse like any other.

**Recipe:** the torso still costs what Kinetic Dynamo and Lining C cost, plus 2 coolant caps.

## Gaps: the code does not match this yet
1. Play the ring and the XP fix, tune, and turn `Testing` off in `CherryLauncher.psc`.

## Play checklist
- [ ] The launcher questions in [`handoff.md`](handoff.md)
- [ ] Weapon away: a drink, no shot
- [ ] Another drink, such as Nuka-Cola: no shot
- [ ] Take the torso off and drink: nothing fires
- [ ] "Done means" list in the production spec

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
