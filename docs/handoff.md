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
- **Pack Bear-Boar-Bird (X-01 chassis; test mod, played and merged by PR #26 on 2026-12-12; was "Bear-Owl"):** six X-01 pieces with fur, feathers, blades, mask, collar, jetpack nozzles, and locked vanilla mods (a worn enchantment per piece; the jetpack flies); names in `bearowl/text.md`; `build/test/bearowl.sh`, branch `feature/bear-owl-forearm-test`, notes in [`bearowl/notes.md`](bearowl/notes.md). Frame rate held up in downtown Boston (2026-12-12). All locked bonuses played (Dynamo and Optimized by feel). Branch pushed with a PR; fold into main PAX later (needs the Nuka-World master).
- **Cherry Bomb T-51 frame (test mod `PAX CherryBomb Test`, merged by PR #30 on 2026-12-13; played 2026-12-12 and 12-13):** sentry launchers on the torso (housing and tube only, lowered `rise` 21), a car tail fin per forearm, glowing red brake lights (waist on the plate bolts, one per heel), white running lights (a fender-marker look-alike on each leg, a light on each shoulder hinge bolt, facing forward). All played and approved. The lights glow but cast no light. Built by `build/test/cherrybomb.sh` (close the game first). Start with [`cherrybomb/notes.md`](cherrybomb/notes.md); for placing parts, read `fo4-placement-vocabulary` first.
  - **Bowl helmet DONE and played (2026-12-13): "looks good".** Glass dome and the Nuka neck cup (whole, 520 tris) on the torso's Chest bone, so it stays put when the head turns; the head and hair show inside; scale 1.25; one headlamp at the front centre of the ring (`--lamp 0,11,131.5`). Details below.
  - **Paint, chrome, straps and pins (2026-12-13, played, approved):** the car's red (`models/makecherry.py`; a vanilla paint does not change it), chrome launcher tubes and bowl ring that keep their detail (`models/makechrome.py`), leg lights sunk into the legs, black leather collar and straps with chrome pins and buckles (`models/makestraps.py`, runs after `makecherry.py`). The back wheel valve, hose and the pistons and rods are the frame's (`frame.nif`, shared by all power armor), so they stay as they are (owner's call). Details in `cherrybomb/notes.md`.
  - **Next, Cherry Bomb:** (1) paint the launcher housings (still sentry grey and orange) and the bowl cowl (Nuka material); (2) optional chrome: the 4 hex bolts per forearm, the big hex bolt on each pauldron, the tank-top pipe tips (torso parts 8 and 9, `work/listparts.py` numbering); (3) mechanics: **round 1 (locked enchantments on all six pieces) played 2026-12-13: no difference noticed. Round 2 built and installed, not played: the real mod in each Misc slot, replacing the null placeholder (legs Overdrive Servos, torso Kinetic Dynamo; arms Kinetic Servos and helmet Optimized Servos are copies of the leg mods' records with the arm's or helmet's target keywords, since every Misc mod shares attach point `0x17DAA7` and differs only in `MNAM`; `CLONES` in `build_cherrybomb.py`), still swappable; no enchantments left. **Played 2026-12-13: all six pieces worn read Overdrive 50 (two legs), Kinetic 3 (two arms and the torso), Optimized 20 (helmet), by `player.getav PA_<name>_AV`: the copied mods apply and stack. Lock round 1 (removing `ma_PA_Misc` only) played 2026-12-13: the workbench still showed options, so that keyword is not the gate. Lock round 2 (every `ma_` keyword stripped) played: Misc options gone, but paint and the A to F linings went too. Why: Misc mods need {part, T-51}, linings {part, Lining, T-51}, paints only {Material, T-51}. Owner: paint (Atom Cats benefit) matters more than the linings; DR and ER must then be made up on the pieces. ****Lining C played 2026-12-13, "looks good, it works" (owner: lock it in).** **Recipes (coded 2026-12-13): each piece costs the T-51 piece, its mod's vanilla recipe, the Lining C recipe, one car part each in `EXTRAS` (torso 2 coolant caps, helmet 3 nuclear material, each arm 2 connecting rods, each leg 1 hubcap; halved on the owner's say; counts are ours to tune; owner's choice of parts), perks the mod's Science and Armorer 1.** Lining fixed at C (built and installed 2026-12-13, played): the real vanilla `Lining_C` replaces `Lining_A` in each default combination (`LINING`); a lining adds the same number to DR and ER per piece (B 20, C 40, D 60, E 80, F 100; weight and value +5% a step), so C is +240 each across six pieces.** Round 3 (built and installed, played: paint back, Misc and lining gone): keeps `ma_PA_T51` and `ma_PA_Material` (`KEEP_KEYWORDS`), strips the rest.** Round 1 was: `ma_PA_Misc` (`0x18DFC7`) removed from each piece's keywords, so the workbench should offer no Misc slot (Bear-Boar-Bird built a version of this and dropped it, result unrecorded). Check: no Misc slot at the armor workbench, and the getav values still read 50, 3, 20.** Round 1 was (branch `feature/cherrybomb-mechanics`): one locked worn enchantment per piece (`LOCKED` in `build/test/build_cherrybomb.py`, copies of the vanilla T-51 mods' effects via Bear-Boar-Bird's `locked_enchantment`; legs Overdrive Servos, arms Kinetic Servos, torso Kinetic Dynamo, helmet Optimized Servos, no Pain Train), so the player cannot swap them; to check in game: each effect on a clean save, and the arms plus torso all setting the same actor value (`22B646`) stacking; (4) housekeeping: fold into the main PAX plugin, add the fin lesson to Alexandria. One unexplained crash to desktop on 2026-12-13 right after a leg install (not repeated; get a crash log first if it returns).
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
