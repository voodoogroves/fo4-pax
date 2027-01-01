# PAX compatibility: what the mod touches

Rule (owner, 2026-12-05): **touch only what we need.** Every change to something that is not ours is listed here with why, so a player can read their mod list against it. Update this note whenever the list changes.

Counts read from the `PAX.esp` built on 2026-12-20 (seven full sets and the Sapper torso). Nothing here was tested against other mods.

## The plugin
- A light plugin (ESL flagged) with **four masters, Fallout4.esm, DLCNukaWorld.esm, DLCCoast.esm and DLCRobot.esm** (Automatron since 2026-12-31, for the robot workbench in Fine Manipulation; Far Harbor since 2026-12-29; Nuka-World since 2026-12-13: Pack Pouncer's recipes use up Pack items from Nuka-World). No Creation Club master yet; they are allowed (owner, 2026-12-24), and each one used gets listed here. All DLC is required for PAX 1.0 (decisions, 2026-12-11).
- **It overrides only the cells our things lie in (since 2026-12-27), and the Commonwealth worldspace record that comes with an outdoor cell.** Both are the base game's own bytes (the worldspace without its lookup tables); nothing vanilla in them is moved or removed, so precombines and previs stay valid. A mod that edits one of these cells' own record (lighting, water, rebuilt precombines) or the worldspace record should load after PAX. `build/places.py` has the list:
  - `WestonWaterTreatmentExt02` (`0000E431`): the Big Brother tape and four super mutant pieces. 
  - The overpass by Outpost Zimonja (`0000DD0E`, grid -4, 23): the Scrappy Raider tape.
  - The camp by the tank at Fort Hagen (`0000E438`): the Bulwark tape.
  - The Red Rocket near Big John's Salvage (`0000E173`): the Berserker tape.
  - `FarHarborExt02` (`01000BDE` in DLCCoast.esm, `02000BDE` in ours; its worldspace record comes along): the Pharos tape. No plugin installed on the owner's machine edits it (2026-12-29).
  - `AtomCatsGarageExt` (`0000E246`): the Cherry Bomb tape.
  - The persistent cells of Nuka-World (`01007B9C`, DLCNukaWorld.esm) and the Island (`01001942` in DLCCoast.esm, `02001942` in ours), since 2026-12-29: the hunt's markers at the tapes there. Not checked against other plugins.
  - `TiconderogaStationExt` (`0000E01F`): the Sapper tape.
  - `DLC04GrandchesterMansionEXT` (`010033A4`, DLCNukaWorld.esm): the Dark Whisperer tape.
  - `NukaWorldNukaTownUSAGate01` (`01003197`, DLCNukaWorld.esm; its worldspace record `0100290F` comes along): the Pack Pouncer tape.
  - **Pax's Place** (2026-12-29; `build/paxsplace.py`): the Commonwealth's persistent cell (`00018AA2`: the ladder, the roof door, a couch and planters, and the hunt's markers) and two street cells by the Red Rocket sign in Back Bay (`0000E4A8`, `0000E487`: a stair and a catwalk). The garage's own cell is not copied. Checked the same day: no DLC and no plugin on the owner's machine edits the two street cells; several copy the persistent cell, all with only its unused grid position different.
  - **Checked 2026-12-27 against 407 plugin files on the owner's machine:** only two edit any of these cells, `ccsbjfo4001-solarflare.esl` (`0000E173`) and `ccsbjfo4002_manwellrifle.esl` (`0000DD0E`). Neither changes anything our copies lose, and nothing of theirs is near a tape.
  - DLCRobot.esm and DLCCoast.esm ship newer visibility data for `0000E438` and `0000E01F`; our copies carry their dates (`VISIBILITY` in `build/places.py`).
- **An interior of our own, `PAXPlace`** (2026-12-29), with its own navmesh, so the plugin adds one line to the game's navmesh list (`NAVI`), as every mod with an interior does. A Creation Club plugin of the same light kind has one too (`ccFSVFO4007-Halloween`).
- **One vanilla override that others could fight over: the power armor race, `PowerArmorRace` `0001D31E`** (owner, 2026-12-31), for At Ease and Fine Manipulation. Only one mod's edit of it counts; if another's wins, only those two trainings stop working, and if ours wins, the other mod's race change is lost. Of all plugins on the owner's Deck only WarFist.esp has one, with no real change. `build/furniture.py`.
- New records only (own ID range `0x040008xx` to `0x040009xx`, the high byte 04 because there are four masters): 1 keyword (the "PAX" recipe tab), 18 magic effects, 1 global, 24 enchantments, 3 spells, 2 perks, 43 armor pieces (with 1 armor addon), 55 object mods, 46 recipes, 1 weapon (the torso's volley), 30 naming rules, 3 effect shaders, 1 explosion.
- Record IDs are fixed and never reused, so saves stay valid across updates.

## Files
- All under our own folders: `Meshes\PAX` (60 models), `Materials\PAX`, `Textures\PAX`, `Scripts\PAX` (`Defend`, `CherryLauncher`, `SuperDisguise`, `SuperPiece`, `SuperHelmet`, `TorsoVolley`, `SentryTaunt`, `BerserkerRoar`, `PouncerSputter`, `GoatBreath`, `GoatMadness`). No vanilla path is replaced.
- The build needs Nuka-World and the handmade shotgun Creation Club content (README). Whether the shipped files need them to run is not checked, except: the Big Brother helmet's cowl uses Far Harbor's textures (handoff, 2026-12-01).
- **Pharos uses other content's textures and materials** (2026-12-25), so without them those parts show wrong: Far Harbor (diver helmet, tank, beacon pole, buoy) and Automatron (the running lights' holders). The Creation Club Manwell Rifle is no longer used: the long scope is gone (2026-12-30). Far Harbor is a master of the plugin since 2026-12-29, so the game says so when it is missing; Automatron is not. **Dark Whisperer** uses Far Harbor too (whale bones, blight).

## Where PAX reaches into the vanilla game
| What | How | Who could notice |
|---|---|---|
| Chemistry Station | Our recipes appear in their own **PAX** tab (a new category keyword), nothing added to vanilla tabs | Mods that rearrange the station's tabs |
| Recipe ingredients | Crafting uses up vanilla gear: Raider power armor pieces, T-45 pieces, super mutant items, junk | Mods that change those items or remove them from the game |
| Armor slots | Our pieces copy the vanilla pieces' slots (paint, lining), so other mods' options for those slots can show on them | Mods that add slot options (More Power Armour Mods, PAMAP); expected, untested |
| Body slots | Power armor pieces on 30 to 39, 41 to 50, 52 and 60 | Mods using the same slots on power armor |
| Super mutant disguise | With all six Big Brother pieces worn, a script adds the player to the vanilla `SuperMutantFaction` while out of combat and removes them after a hit | Mods that read or change that faction or mutant relations |
| Pacify chance | The Whisperer's helmet raises the vanilla global `holdupPacifyChanceGlobal` by 10 while worn and puts the old value back | Pacify Overhaul ignores that global, so the bonus does nothing beside it; Perfect Pacify works with it (both read, not tested) |
| Friends' resistances | Pharos's helmet gives everyone near who is not hostile +50 damage and energy resistance, by a spell that runs out in seconds | Mods that rebalance settlers or companions |
| Enemy targeting | Bulwark's block and Berserker's melee kill make enemies already in combat attack the wearer | Mods that change combat AI |
| Frenzy and fear | Black Goat's madness uses the HalluciGen grenade's frenzy effect, on explosions of our own | Mods that change those effects |
| Hidden perks | Constant enchantments add hidden perks to the wearer for the shield and the on-hit effects | Mods that list or count perks |

## Planned, not yet built
- Holotapes and the master terminal are new records and place nothing else. Where a tape is found may add more cell overrides: each will be listed here before it ships.
- Test plugins (the training and hat tests; the discovery and Super tests were deleted 2026-12-13) are not part of the release and must stay unticked beside PAX.
