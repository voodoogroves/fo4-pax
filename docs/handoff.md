# Handoff: pax

Current state only. History is in [`handoff-log.md`](handoff-log.md): when you rewrite this file, move anything no longer current there (dated, at the top) rather than deleting it. Keep this file under about 60 lines.

Updated: 2026-12-15 (Dark Whisperer: horns approved, thigh bones tried and dropped, plants next; Sapper torso built and approved 2026-12-14; the rest as before).

## Start here

1. Context prep: `python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-pax`, read the "Read now" docs.
2. This file, then the area notes for the task (table below).
3. **Before reading code, read [`build/MAP.md`](../build/MAP.md)**: which script makes what, where the records are, the next free id.

## State

- **In `main`, built by `build/build.sh`, played:** the Scrappy Raider set (six pieces) and the Super T45 set (six pieces, the shield, +1 Strength each, the full-set disguise). Recipes sit on their own **PAX** tab at the chemistry station (keyword `0x010008EF`).
- **Proven in test mods, not in PAX yet:** the discovery mechanism (a picked-up tape sets a global that unlocks recipes; passed 2026-11-29) and the training helmet's model (`PAX Hat Test`, passed 2026-11-29).
- **Built as a test, result not recorded:** the training menu tape (`build/test/training.sh`, MO2 mod `PAX Training Test`, 2026-12-03). Ask the owner whether it was played.
- **Scrappy lock pass (2026-12-14, branch `feature/scrappy-lock`, built, installed, welded stats confirmed in game 2026-12-14; the effects are not all checked yet):** Scrappy now locks vanilla mods the Cherry Bomb way (no mod slots; paint and look unchanged). Left and right leg: Calibrated Shocks. Bladed right arm: Hydraulic Bracers in the Misc slot plus Rusty Knuckles on a worn bundle enchantment (the poison Tooth Blade is gone). Brick left arm: Hydraulic Bracers plus the Brick Ram perk cut down to the 10% armor ignore (its +10% damage is gone). Torso: the shotguns, as before. Helmet: Optimized Bracers (power attacks cost 25% less) on a bundle, plus the headlamp. Recipes now add the locked mods' vanilla costs, no perk gates (owner's call pending). New text on each piece. Health stays 4x vanilla (owner: an ablative layer of scrap); DR and ER are vanilla Raider. Ids `0x02000951` to `0x02000954` are new; the Tooth ids `0x02000880` to `0x02000883` are retired, never reused. Stats seen in game match the table (torso 500/220/100, helmet 250/120/50, arms and legs 250/70/25). Still to check: no slots on any piece, Hydraulic and Calibrated effects felt, Rusty Knuckles bleed, power-attack AP cost with the helmet, recipes craft.
- **Sapper torso (Railroad Engineer, second T-51; branch `feature/sapper`, 2026-12-14, played and approved by the owner piece by piece):** one Mr. Handy arm on the back plate between the tanks, up and round the left shoulder, ending in the pincer. Crafted at Chem Lab, PAX tab (T-51 torso + Kinetic Dynamo + Lining C + 3 connecting rods, **placeholder**). Ids `0x02000955` to `0x02000958`. Pose values live in `models/writesapper.py` (`Namespace`); how the arm is posed is in `build/MAP.md`. Not done: the rest of the set (arms, legs, helmet, neck guard), the effects (torso explosion DR, arm tool damage, leg stagger), the final recipe, colour polish, trimming the leftover Cherry Bomb code in `writesapper.py`. Decision logged: many sets before publishing, T-45 models may be duplicated (`decisions.md`, PR #45).
- **Pack Pouncer (X-01 chassis): folded into main PAX on 2026-12-13, built, installed and played from the main plugin, "looks good" (owner, 2026-12-13; PR #37 merged). Six X-01 pieces with fur, feathers, blades, mask, collar and jetpack nozzles, locked the Cherry Bomb way (Misc mod in its slot, Lining D, every `ma_` keyword but X-01 and Material stripped, the rest on a worn enchantment); records in `build/bearowl.py`, model steps in `build/build.sh`; the six models are byte-identical to the played test mod's. The plugin now has **two masters** (Fallout4 and `DLCNukaWorld.esm`), so own ids read `02xxxxxx`; Pack Pouncer's ids moved up 0x1F (now `0x02000922` to `0x02000950`). All 27 recipes, Pack Pouncer's and Cherry Bomb's included, are on the PAX tab (Cherry Bomb already was). Test mod and `bearowl.sh` retired. Notes: [`bearowl/notes.md`](bearowl/notes.md).
  - **Helmet locked (2026-12-13, branch `feature/pouncer-helmet-lock`, built, installed, names and Detect Life seen in game):** Detect Life in the Misc slot, Lining D ("Mk. IV"), no mod slots, paint allowed. Detect Life works (owner, 2026-12-13: Codsworth glows red through the scenery). Still to check: no slots left, paint does not change the look, the recipe lists. Untested still: landing, Hydraulic and Dynamo effects with the slots hidden.
  - **Renamed Pack Pouncer (2026-12-13, owner's call, logged in `decisions.md`):** names in `bearowl/text.md`; ids, files and EDIDs keep BearOwl. Played: all six pieces read "... Pack Pouncer ..." (Lining D's own name word "X-01 Mk. IV" is swapped too; the suit word alone never showed). Helmet DMG 280/200/150 in the screenshot.
- **Cherry Bomb T-51 frame (the Atom Cats / hot rod set, moved to the T-51 from the T-60 for its shoulders and look; folded into main PAX on 2026-12-13; was test mod `PAX CherryBomb Test`, PR #30; played 2026-12-12 and 12-13):** sentry launchers on the torso (housing and tube only, lowered `rise` 21), a car tail fin per forearm, glowing red brake lights (waist on the plate bolts, one per heel), white running lights (a fender-marker look-alike on each leg, a light on each shoulder hinge bolt, facing forward). All played and approved. The lights glow but cast no light. Built by `build/build.sh` (the Cherry Bomb steps are part of the main build) (close the game first). Start with [`cherrybomb/notes.md`](cherrybomb/notes.md); for placing parts, read `fo4-placement-vocabulary` first.
  - **Bowl helmet DONE and played (2026-12-13): "looks good".** Glass dome and the Nuka neck cup (whole, 520 tris) on the torso's Chest bone, so it stays put when the head turns; the head and hair show inside; scale 1.25; one headlamp at the front centre of the ring (`--lamp 0,11,131.5`). Details below.
  - **Paint, chrome, straps and pins (2026-12-13, played, approved):** the car's red (`models/makecherry.py`; a vanilla paint does not change it), chrome launcher tubes and bowl ring that keep their detail (`models/makechrome.py`), leg lights sunk into the legs, black leather collar and straps with chrome pins and buckles (`models/makestraps.py`, runs after `makecherry.py`). The back wheel valve, hose and the pistons and rods are the frame's (`frame.nif`, shared by all power armor), so they stay as they are (owner's call). Details in `cherrybomb/notes.md`.
  - **Mechanics (2026-12-13, played: mods, lock and Lining C; recipes played and working; branch `feature/cherrybomb-mechanics`):** the real vanilla mod is the Misc mod of each piece (legs Overdrive Servos, torso Kinetic Dynamo; arms Kinetic Servos and helmet Optimized Servos are clones of the leg mods with the part's `MNAM`, `CLONES` in `build/cherrybomb.py`), Lining C replaces Lining A (+40 DR and ER a piece), and every `ma_` keyword except T-51 and Material is stripped, so no Misc or lining swap (paint stays). Played: `getav` reads Overdrive 50, Kinetic 3, Optimized 20. Recipes: T-51 piece, the mod's and Lining C's vanilla costs, one car part (`EXTRAS`: torso 2 coolant caps, helmet 3 nuclear material, each arm 2 connecting rods, each leg 1 hubcap), perks the mod's Science and Armorer 1. Detail and the history of the rounds: [`handoff-log.md`](handoff-log.md); lessons in Alexandria `fo4-modular-armor-mods`.
  - **Next, Cherry Bomb:** (1) test the recipes; (2) paint the launcher housings (still sentry grey and orange) and the bowl cowl (Nuka material); (3) optional chrome: 4 hex bolts per forearm, the pauldron hex bolt, the tank-top pipe tips (torso parts 8 and 9, `work/listparts.py`); (4) housekeeping is done (in the main plugin, recipes on the PAX tab). One unexplained crash to desktop on 2026-12-13 right after a leg install (not repeated; get a crash log first if it returns).
- **Dark Whisperer (Bone / Horror / Glowing, X-01 chassis; in-game test build, branch `feature/dark-whisperer`, merged 2026-12-15):** test mod `PAX Whisperer Test` (`build/test/whisperer.sh`, close the game first; `HEAD=1` for the old helmet; the script now clears the mod's old `Meshes/PAX/Whisperer` before copying). Played and approved: shoulder drapes, front and back waistcloths ("imposing and threatening"), Brahmiluff pauldron horns ("horns are good", side view included). Head cover parked (helmet plain X-01). **Thigh bones tried and dropped (2026-12-15, owner's call: too many rounds on a small detail):** a hand, a forearm bone and a femur lying on the thighs with rope knots and a rope wrap; code kept only in git-ignored `work/whisperer/dropped/`, learnings in [`whisperer/notes.md`](whisperer/notes.md). **Next: plants** (brain fungus, blight, brambles; sources and plan in the notes), then maybe small spikes, paint, finer cuts, fold into main PAX. The installed test mod may still hold the dropped leg pieces until the next `whisperer.sh` run with the game closed.
- **Planned, nothing built:** the Super T45 disguise voice lines (`docs/sets/notes.md`, "Disguise voice lines": the two line ids, the open playback and filter questions, the done-when list).

## 1.0 scope (owner, 2026-12-09, logged 2026-12-11)

Frames and options, the advanced training and the tapes, **all DLC required**. Later frames and the future ideas come after 1.0. Builds in between (0.x) are internal. The frames, themes, sources and a pick-up guide with a first step per item are in [`roadmap.md`](roadmap.md); pick any item from it.

Still to build from the older list (unchanged): the master PAX holotape, the training options (design in `docs/perks/notes.md`; the wear method is untested), the training helmet in PAX, and the set tapes on the proven pickup mechanism (all in Sanctuary for testing). Release trims: the "PAX disguise: ..." test messages (owner's call).

## Next (owner, 2026-12-13; the order is the owner's pick, see `roadmap.md`, "1.0 in five parts")

1. Two themed sets: **Railroad Engineer / Sapper** (torso done; the other five pieces next) and **Bone / Horror / Glowing** (Railroad on a second T-51; Bone / Horror maybe on the T-60).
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
| Dark Whisperer (test build, plants next) | [`whisperer/notes.md`](whisperer/notes.md) |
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
