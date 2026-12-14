# Handoff: pax

Current state only. History is in [`handoff-log.md`](handoff-log.md): when you rewrite this file, move anything no longer current there (dated, at the top) rather than deleting it. Keep this file under about 60 lines.

Updated: 2026-12-13 (Cherry Bomb paint, chrome, straps and pins played and approved; committed on `feature/cherrybomb-paint`; the rest as before).

## Start here

1. Context prep: `python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-pax`, read the "Read now" docs.
2. This file, then the area notes for the task (table below).
3. **Before reading code, read [`build/MAP.md`](../build/MAP.md)**: which script makes what, where the records are, the next free id.

## State

- **In `main`, built by `build/build.sh`, played:** the Scrappy Raider set (six pieces, torso shotgun volley, arm effects) and the Super T45 set (six pieces, the shield, +1 Strength each, the full-set disguise). Recipes sit on their own **PAX** tab at the chemistry station (keyword `0x010008EF`).
- **Proven in test mods, not in PAX yet:** the discovery mechanism (a picked-up tape sets a global that unlocks recipes; passed 2026-11-29) and the training helmet's model (`PAX Hat Test`, passed 2026-11-29).
- **Built as a test, result not recorded:** the training menu tape (`build/test/training.sh`, MO2 mod `PAX Training Test`, 2026-12-03). Ask the owner whether it was played.
- **Pack Bear-Boar-Bird (X-01 chassis; test mod "PAX BearOwl Test", PRs #26 and #35 merged 2026-12-13; was "Bear-Owl"):** six X-01 pieces with fur, feathers, blades, mask, collar, jetpack nozzles. Locked the Cherry Bomb way: the real vanilla mod replaces the Misc null in each default combination (vents in the legs, Hydraulic Bracers in the arms, Kinetic Dynamo in the torso), jetpack / Rusty Knuckles / Optimized Bracers on a worn enchantment, and on the five non-helmet pieces every `ma_` keyword but `ma_PA_X01` and `ma_PA_Material` is stripped (no Misc, lining or model slot; the helmet keeps its slots). Lining D replaces Lining A there (+60 DR and ER; torso +180 health, limbs +45); played: torso 380/270/300, 740 health, arms 230/170/150, 185, names Dynamo/Hydraulic/Vented. Recipes sum all mods and Lining D plus the X-01 piece and a Pack item, on the vanilla Utility tab. Text in `bearowl/text.md`; `build/test/bearowl.sh`; notes in [`bearowl/notes.md`](bearowl/notes.md). Not re-tested with the slots hidden: landing, Hydraulic, Dynamo effects.
  - **Next, the fold (owner, 2026-12-13, not started):** (1) fold Bear-Boar-Bird into main PAX: renumber ids `0x0200xxxx` to the main plugin's range, add the `DLCNukaWorld.esm` master to the main plugin (Pack items are `0x01xxxxxx`), move `build/test/build_bearowl.py` to `build/` with its steps in `build.sh` (as `build/cherrybomb.py`), retire the "PAX BearOwl Test" mod and `bearowl.sh`; ids, file names and EDIDs keep "BearOwl"; (2) move the recipes of Bear-Boar-Bird **and Cherry Bomb** from the vanilla Utility tab (`RECIPE_UTILITY`) to the PAX tab (`PAX_CATEGORY` `0x010008EF`). Ask the owner first: when to fold, and one branch (`feature/fold-bear-boar-bird`) with a PR at the end. Update notes, map and this file after.
- **Cherry Bomb T-51 frame (folded into main PAX on 2026-12-13; was test mod `PAX CherryBomb Test`, PR #30; played 2026-12-12 and 12-13):** sentry launchers on the torso (housing and tube only, lowered `rise` 21), a car tail fin per forearm, glowing red brake lights (waist on the plate bolts, one per heel), white running lights (a fender-marker look-alike on each leg, a light on each shoulder hinge bolt, facing forward). All played and approved. The lights glow but cast no light. Built by `build/build.sh` (the Cherry Bomb steps are part of the main build) (close the game first). Start with [`cherrybomb/notes.md`](cherrybomb/notes.md); for placing parts, read `fo4-placement-vocabulary` first.
  - **Bowl helmet DONE and played (2026-12-13): "looks good".** Glass dome and the Nuka neck cup (whole, 520 tris) on the torso's Chest bone, so it stays put when the head turns; the head and hair show inside; scale 1.25; one headlamp at the front centre of the ring (`--lamp 0,11,131.5`). Details below.
  - **Paint, chrome, straps and pins (2026-12-13, played, approved):** the car's red (`models/makecherry.py`; a vanilla paint does not change it), chrome launcher tubes and bowl ring that keep their detail (`models/makechrome.py`), leg lights sunk into the legs, black leather collar and straps with chrome pins and buckles (`models/makestraps.py`, runs after `makecherry.py`). The back wheel valve, hose and the pistons and rods are the frame's (`frame.nif`, shared by all power armor), so they stay as they are (owner's call). Details in `cherrybomb/notes.md`.
  - **Mechanics (2026-12-13, played: mods, lock and Lining C; recipes played and working; branch `feature/cherrybomb-mechanics`):** the real vanilla mod is the Misc mod of each piece (legs Overdrive Servos, torso Kinetic Dynamo; arms Kinetic Servos and helmet Optimized Servos are clones of the leg mods with the part's `MNAM`, `CLONES` in `build/cherrybomb.py`), Lining C replaces Lining A (+40 DR and ER a piece), and every `ma_` keyword except T-51 and Material is stripped, so no Misc or lining swap (paint stays). Played: `getav` reads Overdrive 50, Kinetic 3, Optimized 20. Recipes: T-51 piece, the mod's and Lining C's vanilla costs, one car part (`EXTRAS`: torso 2 coolant caps, helmet 3 nuclear material, each arm 2 connecting rods, each leg 1 hubcap), perks the mod's Science and Armorer 1. Detail and the history of the rounds: [`handoff-log.md`](handoff-log.md); lessons in Alexandria `fo4-modular-armor-mods`.
  - **Next, Cherry Bomb:** (1) test the recipes; (2) paint the launcher housings (still sentry grey and orange) and the bowl cowl (Nuka material); (3) optional chrome: 4 hex bolts per forearm, the pauldron hex bolt, the tank-top pipe tips (torso parts 8 and 9, `work/listparts.py`); (4) housekeeping: put the recipes on the PAX tab or fold the set into the main plugin, push and PR (ask first). One unexplained crash to desktop on 2026-12-13 right after a leg install (not repeated; get a crash log first if it returns).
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
