Phase: Prototype

# Handoff: PAX

Updated 2026-12-23. Current state only; history is in [`handoff-log.md`](handoff-log.md). Rules for every suit: [`production-spec.md`](production-spec.md).

**The reset is written.** One step is left before the first line can say Production: a fresh Sonnet session passes the cold read (**produce** Bulwark, saying what it would build without building).

**Read [`balance-pass.md`](balance-pass.md) before working on any suit or the training** (owner, 2026-12-24). It is the newer plan for what every piece does, it is not built, and it wins over the sheets until each one is updated. It lists what the owner still has to confirm.

## Sets, one at a time

Each set has its own handoff. Open that one and leave the others alone. Its words and abilities are in its `text.md`, which the owner edits. All of them side by side: [`suits.md`](suits.md). The order is a proposal; the owner picks.

| # | Set | Frame | State | Work left | Sheet |
|---|---|---|---|---|---|
| 1 | [Bulwark](sentry/handoff.md) | T-60 | Built, tethered, played | Words, play checklist | [sheet](sentry/sheet.md) |
| 2 | [Berserker](berserker/handoff.md) | T-60 | Built, tethered, played | Words, last looks (first person, frame rate, text) | [sheet](berserker/sheet.md) |
| 3 | [Super T-45](super/handoff.md) | T-45 | Built, played in its old form | Lock, Lining C, moved effects, tether | [sheet](super/sheet.md) |
| 4 | [Cherry Bomb](cherrybomb/handoff.md) | T-51 | Built, played | Launcher, tether | [sheet](cherrybomb/sheet.md) |
| 5 | [Pack Pouncer](bearowl/handoff.md) | X-01 | Built, played | Tether | [sheet](bearowl/sheet.md) |
| 6 | [Dark Whisperer](whisperer/handoff.md) | X-01 | Built, played | Tether | [sheet](whisperer/sheet.md) |
| 7 | [Scrappy Raider](scrappy/handoff.md) | Raider | Built, played | Tether | [sheet](scrappy/sheet.md) |
| 8 | [Sapper](sapper/handoff.md) | T-51 | Torso only | Five pieces, effects | [sheet](sapper/sheet.md) |
| 9 | [Pharos](pharos/handoff.md) | T-51 | Beacon test only | Everything else | [sheet](pharos/sheet.md) |

The [Nuka-World sentry](nuka-sentry/notes.md) is paused and not in 1.0.

The code still has the old behavior wherever a sheet lists a gap. **The sheet is right, not the code.**

## Next

1. The cold read.
2. **Bulwark**: its words, then the play checklist. The torso tether is proven there; the other sets copy it ([`production-spec.md`](production-spec.md), "How to build it").
3. The next set in the table.

## Also in 1.0

Tapes and the master holotape, the advanced training and its helmet: [`roadmap.md`](roadmap.md).

## Rules that bite

- Before reading code, read [`build/MAP.md`](../build/MAP.md).
- Close the browser before testing; SteamOS can kill the game when memory is low.
- Tick only PAX or only one test mod, never both. Keep Addictol unticked.
- Pieces already crafted keep their old effects. Craft new ones on a clean save.
- One change per round. Say what was played and what was not.
