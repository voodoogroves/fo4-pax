Phase: Prototype

# Handoff: PAX

Updated 2026-12-31. Current state only; history is in [`handoff-log.md`](handoff-log.md). Rules for every suit: [`production-spec.md`](production-spec.md).

**The reset is written.** Bulwark's sheet and `text.md` hold the balance pass (2026-12-24). One step is left before the first line can say Production: a fresh Sonnet session passes the cold read (**produce** Bulwark, saying what it would build without building).

**Why each piece does what it does:** [`balance-pass.md`](balance-pass.md). It is built; where it differs from a suit's sheet, the sheet is newer.

**The second look at the suits is built for all nine** ([`second-look.md`](second-look.md) is how it got there; the sheets are right). What is left for 1.0: [`punch-list.md`](punch-list.md).

**Installed in MO2's PAX, the same as `main` (2026-12-31, evening):** Bulwark's pieces moved round, Optimized Servos on Berserker's legs, Pharos's reload at 15%, a minute for Big Brother's disguise, Scrappy's "Insufficient shotgun shells to fire." **None of these five is played.** Test messages are still on in six scripts (punch list, D1). Build from `main` or a branch that has it, or they drop out of the game.

**Requirements (owner, 2026-12-31):** all DLC and the Creation Club bundle; of the bundle PAX uses only the Handmade Shotgun. Nexus Mods first.

## Sets, one at a time

Each set has its own handoff. Open that one and leave the others alone. Its words and abilities are in its `text.md`, which the owner edits. All of them side by side: [`suits.md`](suits.md). The order is a proposal; the owner picks.

| # | Set | Frame | State | Work left | Sheet |
|---|---|---|---|---|---|
| 1 | [Bulwark](sentry/handoff.md) | T-60 | Pieces moved round 2026-12-31, left leg and perks 2027-01-01, not played | Play checklist | [sheet](sentry/sheet.md) |
| 2 | [Berserker](berserker/handoff.md) | T-60 | Built, not played; new legs 2027-01-01 | Play checklist, words | [sheet](berserker/sheet.md) |
| 3 | [Big Brother](super/handoff.md) | T-45 | Built, not played; the disguise comes back after 60 seconds (2026-12-31) | Play checklist, words | [sheet](super/sheet.md) |
| 4 | [Cherry Bomb](cherrybomb/handoff.md) | T-51 | Launchers played and approved; new arms and helmet 2027-01-01, not played | Play checklist | [sheet](cherrybomb/sheet.md) |
| 5 | [Pack Pouncer](bearowl/handoff.md) | X-01 | Second look built, bleed, fear and jet burst played and working | Rest of the play checklist, words | [sheet](bearowl/sheet.md) |
| 6 | [Black Goat](whisperer/handoff.md) (was Dark Whisperer) | X-01 | Second look: new look played; the puncher is played, fun and balanced (owner); limbs and torso moved round 2027-01-01, not played | Play checklist, words | [sheet](whisperer/sheet.md) |
| 7 | [Scrappy Raider](scrappy/handoff.md) | Raider | Second look built, guns, reload and hip fire played | Rest of the play checklist, words | [sheet](scrappy/sheet.md) |
| 8 | [Sapper](sapper/handoff.md) | T-45 | Second look: rebuilt 2026-12-31 as a bomb disposal suit, right arm played; Stimpak and frag split, new material 2027-01-01, not played | Rest of the play checklist, words | [sheet](sapper/sheet.md) |
| 9 | [Pharos](pharos/handoff.md) | T-51 | Second look played and working; flash, Stimpak and friends' shelter moved round 2027-01-01, not played | Play checklist, words, `Testing` off | [sheet](pharos/sheet.md) |

[Aegis](juggernaut/handoff.md) (T-51, was Juggernaut) is a prototype and not in 1.0: six pieces and three effects built, played and working ([sheet](juggernaut/sheet.md)).

**Settlement PAL** is a second mod in this repo, not part of PAX or its 1.0: cheap settlement suits, first the Construction PAL, a prototype ([handoff](pal/handoff.md)).

[Kaiju](kaiju/handoff.md) (T-45, the raider boss) is a prototype and not in 1.0: the player's suit is in the plugin, its look and main effects played ([sheet](kaiju/sheet.md)); the boss is only planned.

[Mercury](x01/handoff.md) (X-01, the overclock suit) is a concept and not in 1.0: its look is built, played and approved; the first abilities are being tested.

[Zaku](zaku/handoff.md) (T-51, working title, Aegis's offensive partner) is a concept and not in 1.0: sketches only.

**The T-51 suits should become one family whose pieces mix** (owner, 2027-01-02), after 1.0: [`t51-parts.md`](t51-parts.md).

**Phase 2 (Aegis, Kaiju, Mercury) ships as an update to PAX** (owner, 2026-12-31). Aegis and Kaiju stay in `PAX.esp`, also in 1.0: not placed, recipes hidden (`PAXShowSingleSets`), and nothing has to move. Mercury is worked on in the MO2 mod `PAX2` and goes into PAX for phase 2; its ids change then, so pieces in a save are lost.

The [Nuka-World sentry](nuka-sentry/notes.md) is paused and not in 1.0.

The code still has the old behavior wherever a sheet lists a gap. **The sheet is right, not the code.**

## Next

1. [`punch-list.md`](punch-list.md), from the top: the one list for 1.0.
2. **Next up (owner):** the text pass: each `<suit>/text.md`, [`tapes/text.md`](tapes/text.md) (mostly placeholders) and [`training/text.md`](training/text.md).
3. Then levels: the owner gives the order players should reach the suits, and the recipes and perks are tuned to spread them. Where they stand: [`recipes.md`](recipes.md).
4. The check session ([`play-session.md`](play-session.md)): Bulwark, Berserker and Big Brother first.

Tapes, training, the hunt and Pax's Place are in and played. PAX2 is taken by Mercury, so it is not free for tests.

## Not PAX

The weapons and Settlement PAL are separate mods that may share this repo (owner, 2026-12-27; [`roadmap.md`](roadmap.md), "After 1.0"). Leave them out of PAX sessions.

## Also in 1.0

Tapes and the master holotape, the advanced training, and the scavenger hunt ([`collection/hunt.md`](collection/hunt.md); the quest is in PAX, played) with Pax's Place ([handoff](paxs-place/handoff.md); played): [`roadmap.md`](roadmap.md).

## Rules that bite

- **Our own ids read `0x04000xxx` in the file since 2026-12-31** (Automatron became a fourth master). A branch or worktree from before that writes `0x03000xxx`: change them when it comes in, or its records point into Automatron.
- Keep the MO2 mod PAX Training Test (`PAXAtEase.esp`) unticked: its race edit switches At Ease and Fine Manipulation off.
- Before reading code, read [`build/MAP.md`](../build/MAP.md).
- Close the browser before testing; SteamOS can kill the game when memory is low.
- Tick only PAX or only one test mod, never both. Keep Addictol unticked.
- Pieces already crafted keep their old effects. Craft new ones on a clean save.
- **Reshaping a built suit needs no launch:** its checks go on the list in [`play-session.md`](play-session.md), and everything is crafted and checked in one session at the end (owner, 2026-12-24). One change per round is only for fitting and modeling. Say what was played and what was not.

## Cleanup for later
