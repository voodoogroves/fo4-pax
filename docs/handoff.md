Phase: Prototype

# Handoff: PAX

Updated 2026-12-30. Current state only; history is in [`handoff-log.md`](handoff-log.md). Rules for every suit: [`production-spec.md`](production-spec.md).

**The reset is written.** Bulwark's sheet and `text.md` hold the balance pass (2026-12-24). One step is left before the first line can say Production: a fresh Sonnet session passes the cold read (**produce** Bulwark, saying what it would build without building).

**Read [`balance-pass.md`](balance-pass.md) before working on any suit or the training** (owner, 2026-12-24). It is the newer plan for what every piece does, it is not built, and it wins over the sheets until each one is updated. Do not run the cold read against the old sheet.

**A second look at the suits started 2026-12-30: [`second-look.md`](second-look.md), a draft.** Work through it one suit at a time, with the owner; what stacks with what is decided there, suit by suit. Bulwark, Berserker, Cherry Bomb and Big Brother work as they are (owner). **Scrappy Raider, Pharos, Dark Whisperer, Pack Pouncer and Sapper may change**, so read their part of it before working on them, and do not build from it until the owner settles that suit.

## Sets, one at a time

Each set has its own handoff. Open that one and leave the others alone. Its words and abilities are in its `text.md`, which the owner edits. All of them side by side: [`suits.md`](suits.md). The order is a proposal; the owner picks.

| # | Set | Frame | State | Work left | Sheet |
|---|---|---|---|---|---|
| 1 | [Bulwark](sentry/handoff.md) | T-60 | New layout built, every effect seen working | Test launch, play checklist | [sheet](sentry/sheet.md) |
| 2 | [Berserker](berserker/handoff.md) | T-60 | New layout built, not played | Play checklist, words, last looks (first person, frame rate, text) | [sheet](berserker/sheet.md) |
| 3 | [Big Brother](super/handoff.md) | T-45 | New layout built, not played | Play checklist, words, disguise timing | [sheet](super/sheet.md) |
| 4 | [Cherry Bomb](cherrybomb/handoff.md) | T-51 | Launchers played and approved | Play checklist | [sheet](cherrybomb/sheet.md) |
| 5 | [Pack Pouncer](bearowl/handoff.md) | X-01 | Second look built, bleed, fear and jet burst played and working | Rest of the play checklist, words | [sheet](bearowl/sheet.md) |
| 6 | [Black Goat](whisperer/handoff.md) (was Dark Whisperer) | X-01 | Second look: new look played; the dedicated puncher is played, fun and balanced (owner) | Play checklist, words | [sheet](whisperer/sheet.md) |
| 7 | [Scrappy Raider](scrappy/handoff.md) | Raider | New layout built, shotguns played | Play checklist, words | [sheet](scrappy/sheet.md) |
| 8 | [Sapper](sapper/handoff.md) | T-51 | Prototype played and good (owner); bags and shoulder lamp played, satchel's new place not | Look at the satchel and the lamp's depth; words; should cars light up | [sheet](sapper/sheet.md) |
| 9 | [Pharos](pharos/handoff.md) | T-51 | Second look built, look and abilities played and working | Words, `Testing` off | [sheet](pharos/sheet.md) |

[Aegis](juggernaut/handoff.md) (T-51, was Juggernaut) is a prototype and not in 1.0: six pieces and three effects built, played and working ([sheet](juggernaut/sheet.md)).

**Settlement PAL** is a second mod in this repo, not part of PAX or its 1.0: cheap settlement suits, first the Construction PAL, a prototype ([handoff](pal/handoff.md)).

[Kaiju](kaiju/handoff.md) (T-45, the raider boss) is a prototype and not in 1.0: the player's suit is in the plugin, its look and main effects played ([sheet](kaiju/sheet.md)); the boss is only planned.

[Mercury](x01/handoff.md) (X-01, the overclock suit) is a concept and not in 1.0: its look is built, played and approved in the test mod `PAX2`; the mechanics are next.

The [Nuka-World sentry](nuka-sentry/notes.md) is paused and not in 1.0.

The code still has the old behavior wherever a sheet lists a gap. **The sheet is right, not the code.**

## Next

1. **Bulwark:** the test launch on its new layout ([handoff](sentry/handoff.md)). The cold read is still owed.
2. **One test launch for the open questions** (proposed), all together: Kinetic Dynamo and Medic Pump from a leg, healing allies nearby, and whatever else in the [balance pass](balance-pass.md) test list the built suits need.
3. **The second look, one suit a session** ([`second-look.md`](second-look.md)): Scrappy Raider, Pharos, Dark Whisperer, Pack Pouncer, Sapper. The first reshaping of all nine is built and in `main`.
4. **Materials:** built 2026-12-26 for all nine suits (`build/materials.py`), not played; their checks are in the check session.
5. Sapper: a rebuild on a T-45 is drafted; first the grenade test ([second look](second-look.md)). Its older checks wait. Pharos: only the words are left ([handoff](pharos/handoff.md)).
6. **Tapes and training** are in `main` and played (owner, 2026-12-28): ten tapes in the world, every spot checked ([tape plan](collection/tape-plan.md)), in hazard orange and bone; six trainings, paid with Peace Dividends ([points](perks/points.md)). Left: the words, in a session of their own ([tapes](tapes/text.md), [training](training/text.md)).
7. **The one check session:** [`play-session.md`](play-session.md). The five suits in the second look wait until they are settled; the other four, the tapes and the training can be checked any time.
8. **The scavenger hunt:** in PAX with Pax's Place, played ([handoff](hunt/handoff.md)). The test plugin PAX2 now holds Mercury's look.

## Not PAX

The weapons and Settlement PAL are separate mods that may share this repo (owner, 2026-12-27; [`roadmap.md`](roadmap.md), "After 1.0"). Leave them out of PAX sessions.

## Also in 1.0

Tapes and the master holotape, the advanced training, and the scavenger hunt ([`collection/hunt.md`](collection/hunt.md); the quest is in PAX, played) with Pax's Place ([handoff](paxs-place/handoff.md); played): [`roadmap.md`](roadmap.md).

## Rules that bite

- Before reading code, read [`build/MAP.md`](../build/MAP.md).
- Close the browser before testing; SteamOS can kill the game when memory is low.
- Tick only PAX or only one test mod, never both. Keep Addictol unticked.
- Pieces already crafted keep their old effects. Craft new ones on a clean save.
- **Reshaping a built suit needs no launch:** its checks go on the list in [`play-session.md`](play-session.md), and everything is crafted and checked in one session at the end (owner, 2026-12-24). One change per round is only for fitting and modeling. Say what was played and what was not.

## Cleanup for later

- **Sapper:** some of the bags on the back are not tied to the back plate and float in mid-air when you leave the suit (owner, 2026-12-27). Likely fix *(not looked into)*: whatever sits on the back plate has to ride `Tank_Armor`, and the lower back `Pelvis_Armor`, in `kit` in `models/writesappersuit.py`.
