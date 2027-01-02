# Cherry Bomb: build sheet

**Job:** speed, and a pair of launchers that run on Nuka Cherry.
**Frame:** T-51. **State:** played and locked; the launchers are played and approved.
**Look:** cherry red and chrome, tail fins, running lights, glass bowl helmet. Fixed.

| Piece | Effect |
|---|---|
| Torso | Nuka Cherry launchers |
| Arms | Optimized Servos: sprinting costs less AP, 20% an arm (a leg mod, moved; owner, 2027-01-01, was Kinetic Servos) |
| Legs | Overdrive Servos |
| Helmet | Rad Scrubbers: no radiation from food or drink, Nuka Cherry included (its own slot; owner, 2027-01-01, was Optimized Servos) |

The moved servos are allowed off their home slot: odd placement is what makes this suit itself (owner).

**Numbers:** Lining C. Fast and strong, but clearly below a top T-51.

**Material:** Hot Rod Flames: +1 Agility, so more AP; needs all six pieces on.

Why: a hot rod, and AP is its fuel. The owner chose this over the Atom Cats paint (cheaper sprinting, +1 Charisma) (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_Material_HotRod03` `0x001B39B1`. Built 2026-12-26 (`build/materials.py`, `0x04000B62`), not played.

**The launchers** (owner, 2026-12-24)**:** drinking a Nuka Cherry, warm or cold, weapon out or not, lights a 1 second fuse, because picking a favorite while sprinting is hard. One message: "Cherry Bomb!" as they launch (owner). Then the launchers fire. They start at once if you sprint, or when the fuse runs out.

- **Run:** ten small cherry bombs go nearly straight up, in pairs, like a plane's flares, and come down behind you, on whoever is chasing.
- **Stand or walk:** each tube sends a shell straight up; it bursts about 3 m up *(worked out)* into eight small bombs that fly out wide and fizz down around you (owner, 2026-12-25).
- **White, not yellow** (owner, 2026-12-25): the bombs' glow and light.
- **Only enemies get hurt** (owner): the blast does 20 damage to whoever is hostile to the player, and none to the wearer, companions or settlers.
- The drink does what it always does: 50 health over 10 seconds and 25 AP over 5 (cold: 75 and 35), and its rads, unless the helmet is on. While the launchers are still busy, only a drink. Kills give XP.
- **The torso drinks one by itself** (owner, 2026-12-25): below 35% health or 10% AP, in combat or not, at most once every 15 seconds. It takes warm ones first and lights the fuse like any other. It burns through Cherries fast, on purpose: a sports car guzzles fuel.

**Recipe:** the torso still costs what Kinetic Dynamo and Lining C cost, plus aluminum for the chrome and 3 Nuka-Cherries, but asks Science 2 instead of the Dynamo's Science 4 (owner, 2027-01-01).

## Gaps: the code does not match this yet
1. Play the ring and the XP fix, tune, and turn `Testing` off in `CherryLauncher.psc`.
2. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [ ] Sprinting costs clearly less AP with both arms on, and it is not too much
- [ ] Helmet on: a Nuka Cherry adds no rads, drunk by you or by the torso. Helmet off: it does
- [ ] The launcher questions in [`handoff.md`](handoff.md)
- [ ] Weapon away: a drink, no shot
- [ ] Another drink, such as Nuka-Cola: no shot
- [ ] Take the torso off and drink: nothing fires
- [ ] The material works: +1 Agility, so more AP; needs all six pieces on
- [ ] "Done means" list in the production spec

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
