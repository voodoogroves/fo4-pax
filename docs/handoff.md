# Handoff: pax

Current state only. History is in [`handoff-log.md`](handoff-log.md): when you rewrite this file, move anything no longer current there (dated, at the top) rather than deleting it. Keep this file under about 60 lines.

Updated: 2026-12-23 (Pharos beacon built and played as a test).

## Start here

**Do first (2026-12-23):** [`split-handoffs.md`](split-handoffs.md), then [`sapper/pipe-fix.md`](sapper/pipe-fix.md) in a fresh session.

1. Context prep: `python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-pax`, read the "Read now" docs.
2. This file, then the area notes for the task (table below).
3. **Before reading code, read [`build/MAP.md`](../build/MAP.md)**: which script makes what, where the records are, the next free id.

## State

- **In `main`, built by `build/build.sh`, played:** the Scrappy Raider set (six pieces) and the Super T45 set (six pieces, the shield, +1 Strength each, the full-set disguise). Recipes sit on their own **PAX** tab at the chemistry station (keyword `0x010008EF`).
- **Proven in test mods, not in PAX yet:** the discovery mechanism (a picked-up tape sets a global that unlocks recipes; passed 2026-11-29) and the training helmet's model (`PAX Hat Test`, passed 2026-11-29).
- **Scrappy lock pass, Sapper torso, Pack Pouncer, Cherry Bomb, Dark Whisperer:** all built, played and in main PAX (Sapper torso only; its other five pieces not built). Full text of each entry: [`handoff-log.md`](handoff-log.md), 2026-12-18. Notes: `cherrybomb/`, `bearowl/`, `whisperer/`, `sets/`. Unchecked from the Scrappy lock pass: no slots on any piece, Hydraulic and Calibrated felt, Rusty Knuckles bleed, helmet AP cost, recipes craft. Whisperer to check: recipes craft, leg frame rate, text reads well. Sapper to do: arms, legs, helmet, neck guard, effects, final recipe.
- **Bulwark T60 (the Sentry: T-60 in sentry bot armor; in main PAX, built, installed, played 2026-12-19):** six pieces named "Bulwark T60 ..." (editor ids `PAXSentry*`), recipes on the PAX tab (Lining F, Misc mod, light-metal lining mod, steel and a Blood Pack on the shield arm; two perk checks each, the left arm Armorer 4 and Intimidation 1), Bulwark block taunt on the left arm (14 m pull plus 100 DR / ER for 15 s; numbers untuned), fixed hazard-orange paint on the plate bands, bright T-60 headlamp. Notes: `sentry/notes.md`.
  - **Next, Bulwark:** tune the Bulwark numbers in a real fight; first-person pieces; check the cap-sliver fix; more chest detail; the other two T-60 sets (next Sentry-style piece: aggro pull on a melee kill plus armor-HP recovery); arm blades as fist weapons (roadmap).
- **Berserker T-60 (second PAX sentry, Wasteland plates and spikes on the T-60; in game, built, installed, played 2026-12-20; branch `feature/berserker-legs`):** six pieces (`PAXBerserker*`), default null paint, locked mods (Welded Rebar chest, Optimized Servos both arms, Dense and Padded legs, red lamp helmet), melee-kill war cry plus a 10 s spell (+100 DR, +10% melee damage; `papyrus/PAX/BerserkerRoar.psc`), helmet perks Armorer + Intimidation, recipes (Lining F, mods, sentry plate costs, a Psycho in the helmet). Bulwark block dropped to 50/50. Notes: [`berserker/notes.md`](berserker/notes.md). **Open:** `Test = true` on-screen messages still on in the roar script (turn off for release); numbers are first guesses; own paint; first-person arms plain T-60; recipes not crafted in game; real armor-HP repair needs F4SE (ruled out).
- **Pharos (T-51 lighthouse and diver support suit): the beacon is built and played as a test, no real armor yet; branch `feature/pharos-seed`, PR #60 open, not merged.** Test mod **"PAX Wide Lamp Test"** (tick only this; `build/test/widelamp.sh`; overrides the vanilla T-51 helmet, headlamp, chest, and every headlamp light): a wide amber area light from the helmet lamp, moved up to a Fog Condenser pole with a lighthouse lantern-room housing and a flame, all skinned to the helmet's HEAD bone behind the head; the torso has the sentry tubes. **Played 2026-12-23: no crash, pole and housing behind the head.** Not yet reported: whether the light stays in the housing as the head turns, the lamp-off glow, first person. Findings and crashes to avoid (no unskinned shapes in the headlamp model; alpha string index): `roadmap.md`, "Pharos", "The beacon". Other decided looks: red and green T-60 lamps on the shoulders, diver helmet (about 1.35x) with a bronze lamp, diver tank low on the back, Pip-Boy forearm gauges, right forearm in the Broadsider frame, a U-handle pipe on each outside calf, bronze and verdigris by recolour. Lamp toggle cannot be read, so the suit is always the beacon. **Next:** check the unreported items; colour (bronze, verdigris); flicker; the real Pharos helmet and torso as their own pieces; then the rope or boot idea, U roundness, grenade stagger. Scripts: `models/mockup_pharos.py`, `writepharos.py`, `writebeacon.py`.
- **Nuka-World sentry (third T-60 sentry): PAUSED 2026-12-21, mockups only, nothing built.** Owner is thinking and it may not work on the T-60 (the bot's head sits well forward of its shoulders; the frame has no such head). Best look so far: bare T-60 frame, Nuka head and front armor at 1.2x, yoke at 1.0x. Findings, sources and the resume list: `roadmap.md`, "T-60 sentry suits". Scratch is in git-ignored `work/nukasentry/`.
- **Planned, nothing built:** the Super T45 disguise voice lines (`docs/sets/notes.md`, "Disguise voice lines": the two line ids, the open playback and filter questions, the done-when list).

## Balance pass (owner, 2026-12-22): planned, nothing built (all in `roadmap.md`)

Where: [`roadmap.md`](roadmap.md), "Balance pass: the tether rule" (rule, how it is built, audit table, settled items) and each set's "Balance pass" bullet. The rule is logged in `decisions.md`. **Where this section and the Bulwark / Berserker lines above disagree, this section wins** (the dropped buffs below; those lines are not yet edited).
- **Tether rule:** a set's torso is its root; everything that is not a native vanilla power armor mod on its own frame and slot works only while that torso is worn (conditioned worn-enchantment effects). **Untried: a condition on our own worn effects. First job: probe one piece.** Then a build check that fails on an untethered moved effect.
- **Per set:** Super T45 lock all six, Lining C, Braced left arm, shield perk and +1 STR on the torso (limb and helmet STR tethered), disguise on the helmet (counter on all six), back off the blocking after measuring Braced. Bulwark: taunt stays on the left arm, **resist buff dropped**. Berserker: **+100 DR dropped**, +10% melee kept. Both T-60 sets stay Lining F; Whisperer unchanged (C); Scrappy and Whisperer only get the rule; Pouncer: second arm mods tethered, may need a boost (D). Cherry Bomb: servos tethered, **Nuka cherry launcher** on the torso (one cherry per block, both tubes forward, 12.5 HP and 5 AP, replaces the Kinetic Dynamo; first probe: can the player fire the cluster shell `010213A7`, and friendly fire).
- **Text:** externalize all of it (`docs/<set>/text.md`, the build reads it); Super T45 has none yet.
- **Branches and PRs:** these notes were merged by docs-only PRs. Pharos work is on `feature/pharos-seed` (PR #60), and it also edits this file and the log: **merge order is whoever is second rebases; this section sits apart from its edits on purpose.**

## 1.0 scope (owner, 2026-12-09, logged 2026-12-11)

Frames and options, the advanced training and the tapes, **all DLC required**. Later frames and the future ideas come after 1.0. Builds in between (0.x) are internal. The frames, themes, sources and a pick-up guide with a first step per item are in [`roadmap.md`](roadmap.md); pick any item from it.

Still to build from the older list (unchanged): the master PAX holotape, the training options (design in `docs/perks/notes.md`; the wear method is untested), the training helmet in PAX, and the set tapes on the proven pickup mechanism (all in Sanctuary for testing). Release trims: the "PAX disguise: ..." test messages (owner's call).

## Next (owner, 2026-12-13; the order is the owner's pick, see `roadmap.md`, "1.0 in five parts")

1. Two themed sets: **Railroad Engineer / Sapper** (torso done; the other five pieces next; **the likely next session**, owner 2026-12-21) and **Bone / Horror / Glowing** (Railroad on a second T-51; Bone / Horror maybe on the T-60).
2. Holotapes and the master tape, to learn the recipes (the 12-03 training tape's result first).
3. The training concept: Stability Compensators, then Crushing Blows and Servo Control, then armor wear after its own test perk; the hat into PAX.
4. Tweaks on the Super T45: the disguise voice lines and the test messages.

## Open (owner's calls)

- Servo Control rank 2's prerequisite; the wear option's name, stat and prerequisite.
- Final places for the tapes and the found helmet; whether the hat is still needed after training.
- Not yet checked in game: companion hits on the disguise, save and reload with all six Super T45 pieces, and the Raider list in the log ("Open", "Raider set").

## Areas

| Area | Notes |
|---|---|
| Cherry Bomb frame | [`cherrybomb/notes.md`](cherrybomb/notes.md) |
| Dark Whisperer (test build, visuals done) | [`whisperer/notes.md`](whisperer/notes.md) |
| Berserker (T-60, Wasteland plates) | [`berserker/notes.md`](berserker/notes.md) |
| Sentry (T-60 in sentry bot armor) | [`sentry/notes.md`](sentry/notes.md) |
| **Sapper legs: fix the stretched U pipe** | [`sapper/pipe-fix.md`](sapper/pipe-fix.md) |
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
