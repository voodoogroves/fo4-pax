# Handoff: pax

Current state only. History is in [`handoff-log.md`](handoff-log.md): when you rewrite this file, move anything no longer current there (dated, at the top) rather than deleting it. Keep this file under about 60 lines.

Updated: 2026-12-13 (Cherry Bomb: launchers, fins and all lights played; Bear-Boar-Bird merged; the rest is as of 2026-12-08, nothing new was played).

## Start here

1. Context prep: `python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-pax`, read the "Read now" docs.
2. This file, then the area notes for the task (table below).
3. **Before reading code, read [`build/MAP.md`](../build/MAP.md)**: which script makes what, where the records are, the next free id.

## State

- **In `main`, built by `build/build.sh`, played:** the Scrappy Raider set (six pieces, torso shotgun volley, arm effects) and the Super T45 set (six pieces, the shield, +1 Strength each, the full-set disguise). Recipes sit on their own **PAX** tab at the chemistry station (keyword `0x010008EF`).
- **Proven in test mods, not in PAX yet:** the discovery mechanism (a picked-up tape sets a global that unlocks recipes; passed 2026-11-29) and the training helmet's model (`PAX Hat Test`, passed 2026-11-29).
- **Built as a test, result not recorded:** the training menu tape (`build/test/training.sh`, MO2 mod `PAX Training Test`, 2026-12-03). Ask the owner whether it was played.
- **Pack Bear-Boar-Bird (X-01 chassis; test mod, played and merged by PR #26 on 2026-12-12; was "Bear-Owl"):** six X-01 pieces with fur, feathers, blades, mask, collar, jetpack nozzles, and locked vanilla mods (a worn enchantment per piece; the jetpack flies); names in `bearowl/text.md`; `build/test/bearowl.sh`, branch `feature/bear-owl-forearm-test`, notes in [`bearowl/notes.md`](bearowl/notes.md). Frame rate held up in downtown Boston (2026-12-12). All locked bonuses played (Dynamo and Optimized by feel). Branch pushed with a PR; fold into main PAX later (needs the Nuka-World master).
- **Cherry Bomb T-51 frame (test mod `PAX CherryBomb Test`, branch `feature/cherrybomb`, commits local, not pushed; played 2026-12-12 and 12-13):** sentry launchers on the torso (housing and tube only, lowered `rise` 21), a car tail fin per forearm, glowing red brake lights (waist on the plate bolts, one per heel), white running lights (a fender-marker look-alike on each leg, a light on each shoulder hinge bolt, facing forward). All played and approved. The lights glow but cast no light. Built by `build/test/cherrybomb.sh` (close the game first). Start with [`cherrybomb/notes.md`](cherrybomb/notes.md); for placing parts, read `fo4-placement-vocabulary` first.
  - **Bowl helmet DONE and played (2026-12-13): "looks good".** Glass dome and the Nuka neck cup (whole, 520 tris) on the torso's Chest bone, so it stays put when the head turns; the head and hair show inside; scale 1.25; one headlamp at the front centre of the ring (`--lamp 0,11,131.5`). Details below.
  - **Bowl helmet, one lamp (2026-12-13): two lamps tested and failed.** Two lamp models with two `AddOnNode121` nodes (the second turned 90 degrees) gave ONE beam, forward: the game spawns one headlamp light per helmet. So the owner's fallback holds: one central lamp. Built (`--lamp 0,11,131.5` (was 134, owner: a bit high), front centre of the ring, Chest bone), not installed (game was running), not seen. The two-lamp code (`--lamps`, `--turn`, plugin `lamps=` option) stays but is off. Next: see where the central lamp sits; own cherry-red paint; enchantments; push and PR (ask first).
  - Two-lamp test (history): round 5 played: "looks great"; the lamp sat in the shoulder. The lamp's light is the `AddOnNode121` value node inside `pa_t51_headlamp.nif` (the OMOD `0016B6E6` has no light data), so a model with two lamps and two such nodes may light twice. `writebowl.py --lamps OUT` writes `CherryBombHeadlamps.nif` (the vanilla lamp twice, +-13 in suit X) and the plugin carries a copy of the headlamp OMOD (`xx000919`) pointing at it, swapped into the helmet's default combination. The connect point is centred (x 0, y 8, z 133, `--lamp`). TEST: Pip-Boy light on, do both lamps light the world? If yes, keep two; if not, one centred lamp. Then place them (front of the ring, probably).
  - Round 5 (history): round 4 played: "solid and doesn't move, fantastic"; gap to the torso, and the lamp floated on the glass. Round 5: the cowl was only half a ring (the loose-part filter split it at a texture seam); it is now the whole neck cup (520 tris, welded by position). The headlamp is the vanilla connect point `p-Headlamp` in the helmet nif (it was on HEAD at the dome top); `writebowl.py --lamp x,y,z` (suit coordinates, default 17,-4,136.5, the right side of the ring) hangs it on the Chest bone. Next: two lamps, if the owner wants.
  - Round 4 (history): round 3 played: bigger and the cowl closed the gap, but when the head turned everything came off the frame (it rides the HEAD bone). Round 4 anchors dome and cowl to the torso's Chest bone (`writebowl.py --bone`, default Chest; `--bone HEAD` is the old way), so the head turns inside a fixed bowl. Fallbacks: put the cowl on the torso piece; hide the helmet and put the parts on the torso.
  - Round 3 (history): round 2 played: it works (head at height) but looked small. Round 3: scale 1.25 (was 1.08) plus the Nuka suit's neck cup as a cowling under the dome (`--cowl`, 140 tris, from `nukaspacesuitf_body.nif`) to close the gap to the torso. Install was refused because the game was running; close it and run `build/test/cherrybomb.sh`. Check size, gap, head/hair visibility.
  - **Bowl helmet, round 2 installed, not played (2026-12-13):** a Cherry Bomb helmet piece (chem lab, Utility tab; uses up a T-51 helmet) with our own model (`models/writebowl.py`: the Nuka-Girl glass bowl and collar on the suit's HEAD bone) and the hair and head slots left free. Round 1 (vanilla model) equipped but sat sunk in the torso. Ask what they saw: head and hair visible, where the bowl sits; see `cherrybomb/notes.md`.
  - **Next, Cherry Bomb:** (1) the helmet lamp pair: needs a talk first, probably its own session (can a mod's helmet get a Pip-Boy-linked lamp that casts light? study the X-01 headlamp: AddOnNode + connect point + glow mesh; the answer may let the other lights cast light too); (2) paint: own cherry red, fallback vanilla Atom Cats; (3) mechanics: a worn enchantment per piece (legs Overdrive Servos, arms Kinetic Servos, torso Kinetic Dynamo, helmet Optimized Servos, no Pain Train); (4) housekeeping: push and open a PR (ask first), fold into the main PAX plugin, add the fin lesson to Alexandria, check the chrome look beside the paint. One unexplained crash to desktop on 2026-12-13 right after a leg install (not repeated; get a crash log first if it returns).
- **Planned, nothing built:** the Super T45 disguise voice lines (`docs/sets/notes.md`, "Disguise voice lines": the two line ids, the open playback and filter questions, the done-when list).

## 1.0 scope (owner, 2026-12-09, logged 2026-12-11)

Frames and options, the advanced training and the tapes, **all DLC required**. Later frames and the future ideas come after 1.0. Builds in between (0.x) are internal. The frames, themes, sources and a pick-up guide with a first step per item are in [`roadmap.md`](roadmap.md); pick any item from it.

Still to build from the older list (unchanged): the master PAX holotape, the training options (design in `docs/perks/notes.md`; the wear method is untested), the training helmet in PAX, and the set tapes on the proven pickup mechanism (all in Sanctuary for testing). Release trims: the "PAX disguise: ..." test messages (owner's call).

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
| Cherry Bomb frame | [`cherrybomb/notes.md`](cherrybomb/notes.md) |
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
