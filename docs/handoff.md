Phase: Prototype

# Handoff: PAX

Updated 2026-12-23. Current state only; history is in [`handoff-log.md`](handoff-log.md). Rules for every suit: [`production-spec.md`](production-spec.md).

**The reset is under way.** The spec, sheets and handoffs are written, and old documents are archived. Before the first line can say Production:

1. The tether is proven on one piece in game (below).
2. A fresh Sonnet session passes the cold read.

## Sets

| Set | Frame | State | Work left |
|---|---|---|---|
| [Scrappy Raider](scrappy/sheet.md) | Raider | Built, played | Tether, text file |
| [Super T-45](super/sheet.md) | T-45 | Built, played in its old form | Lock, Lining C, moved effects, tether, text file |
| [Cherry Bomb](cherrybomb/sheet.md) | T-51 | Built, played | Launcher, tether, text file |
| [Pack Pouncer](bearowl/sheet.md) | X-01 | Built, played | Tether |
| [Dark Whisperer](whisperer/sheet.md) | X-01 | Built, played | Tether |
| [Bulwark](sentry/sheet.md) | T-60 | Built, played | **Drop the resist buff**, tether |
| [Berserker](berserker/sheet.md) | T-60 | Built, played | **Drop the +100 DR, test messages off**, tether |
| [Sapper](sapper/handoff.md) | T-51 | Torso only | Five pieces, effects |
| [Pharos](pharos/handoff.md) | T-51 | Beacon test only | Everything else |
| [Nuka-World sentry](nuka-sentry/notes.md) | T-60 | Paused, mockups only | Not in 1.0 |

The code still has the old behavior wherever a sheet lists a gap. **The sheet is right, not the code.**

## Next

1. **Prove the tether on one piece.** Bulwark's right leg is a good one: Pneumatic, no script. Put a marker on the torso and the condition on the leg, then check on a clean save with the torso on, off, and on again. Then one scripted effect: Bulwark's taunt.
2. Drop the two resist buffs and the Berserker's test messages (small, no dependency).
3. Sapper: agree on its effects, then its other five pieces.

## Also in 1.0

Tapes and the master holotape, the advanced training and its helmet: [`roadmap.md`](roadmap.md).

## Rules that bite

- Before reading code, read [`build/MAP.md`](../build/MAP.md).
- Close the browser before testing; SteamOS can kill the game when memory is low.
- Tick only PAX or only one test mod, never both. Keep Addictol unticked.
- Pieces already crafted keep their old effects. Craft new ones on a clean save.
- One change per round. Say what was played and what was not.
