# Handoff: pax

Current state only. History is in [`handoff-log.md`](handoff-log.md): when you rewrite this file, move anything no longer current there (dated, at the top) rather than deleting it. Keep this file under about 60 lines.

Updated: 2026-12-08 (split from the long handoff; the state below is read from `main` and the notes, nothing new was played).

## Start here

1. Context prep: `python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-pax`, read the "Read now" docs.
2. This file, then the area notes for the task (table below).
3. **Before reading code, read [`build/MAP.md`](../build/MAP.md)**: which script makes what, where the records are, the next free id.

## State

- **In `main`, built by `build/build.sh`, played:** the Scrappy Raider set (six pieces, torso shotgun volley, arm effects) and the Super T45 set (six pieces, the shield, +1 Strength each, the full-set disguise). Recipes sit on their own **PAX** tab at the chemistry station (keyword `0x010008EF`).
- **Proven in test mods, not in PAX yet:** the discovery mechanism (a picked-up tape sets a global that unlocks recipes; passed 2026-11-29) and the training helmet's model (`PAX Hat Test`, passed 2026-11-29).
- **Built as a test, result not recorded:** the training menu tape (`build/test/training.sh`, MO2 mod `PAX Training Test`, 2026-12-03). Ask the owner whether it was played.
- **Planned, nothing built:** the Super T45 disguise voice lines (`docs/sets/notes.md`, "Disguise voice lines": the two line ids, the open playback and filter questions, the done-when list).

## First release scope (owner, 2026-12-03)

Two armor sets (Scrappy Raider, Super T45) plus the advanced training with its helmet and holotapes. No third set.

| Still to build | Notes |
|---|---|
| The master PAX holotape (terminal menu) | Design: `docs/lore/notes.md`, "Master holotape and training menu" |
| Training options: Stability Compensators x2, Crushing Blows (Basher 1), Servo Control x2 (Sniper 1, costs Agility), armor wear x2 | `docs/perks/notes.md`, "First release training options"; the wear method is untested |
| The training helmet in PAX, with a recipe on the tape and a found copy | Model done (`models/writehat.py`) |
| The Scrappy tape and the Super T45 tape, on the proven pickup mechanism | All tapes go in Sanctuary for testing; final places later |
| Release trims: the "PAX disguise: ..." test messages | Owner's call |

## Next, in order

1. The disguise voice lines (one session, that task only; the plan is complete in `sets/notes.md`).
2. Training: the test tape's result, then Stability Compensators, then Crushing Blows and Servo Control, then armor wear after its own test perk.
3. The hat into PAX, then the two set tapes.

## Open (owner's calls)

- Servo Control rank 2's prerequisite; the wear option's name, stat and prerequisite.
- Final places for the tapes and the found helmet; whether the hat is still needed after training.
- Not yet checked in game: companion hits on the disguise, save and reload with all six Super T45 pieces, and the Raider list in the log ("Open", "Raider set").

## Areas

| Area | Notes |
|---|---|
| Sets (built and later) | [`sets/notes.md`](sets/notes.md) |
| Lore, holotapes, discovery, training hat | [`lore/notes.md`](lore/notes.md) |
| Perks and training | [`perks/notes.md`](perks/notes.md), [`perks/power-armor-durability.md`](perks/power-armor-durability.md) |
| Engineer (Paxton), note hunt, places | [`collection/notes.md`](collection/notes.md) |
| Attachments (a dated log) | [`attachments/notes.md`](attachments/notes.md) |
| Later: overclocks, secondary weapons, repair bot, future | [`overclocks/`](overclocks/notes.md), [`secondary-weapons/`](secondary-weapons/notes.md), [`repair-bot/`](repair-bot/notes.md), [`future/`](future/notes.md) |
| What PAX touches in the game | [`compatibility.md`](compatibility.md) |

## Rules that bite

- Record ids are never reused; check `build/MAP.md` for the next free one. Game assets and audio are never committed (`work/` is git-ignored).
- Close the browser before testing (SteamOS's low-memory guard kills the game). Keep Addictol and the test mods unticked with PAX.
- One change per round; say what was played and what was not. Typed branch, PR, merge when the owner asks.
