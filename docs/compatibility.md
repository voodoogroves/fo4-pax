# PAX compatibility: what the mod touches

Rule (owner, 2026-12-05): **touch only what we need.** Every change to something that is not ours is listed here with why, so a player can read their mod list against it. Update this note whenever the list changes.

Read from the built `PAX.esp` on 2026-12-05 (first release content: the Scrappy Raider and Super T45 sets). The counts below are from then: Cherry Bomb and Bear-Boar-Bird (12 more armor pieces and their mods, recipes and enchantments) are in the plugin now and the counts are due a re-read. Nothing here was tested against other mods.

## The plugin
- A light plugin (ESL flagged) with **two masters, Fallout4.esm and DLCNukaWorld.esm** (since 2026-12-13: Pack Bear-Boar-Bird's recipes use up Pack items from Nuka-World). No Creation Club master. All DLC is required for PAX 1.0 (decisions, 2026-12-11).
- **It overrides no vanilla record.** The only non-new record is the file header. So no other mod can win a record conflict against PAX, and PAX wins none against them.
- New records only (own ID range `0x020008xx` to `0x020009xx`, the high byte 02 because Nuka-World is the second master): 1 keyword (the "PAX" recipe tab), 6 magic effects, 1 global, 9 enchantments, 2 spells, 3 perks, 12 armor pieces, 12 object mods, 15 recipes, 1 weapon with its aim model (the torso's volley), 4 naming rules.
- Record IDs are fixed and never reused, so saves stay valid across updates.

## Files
- All under our own folders: `Meshes\PAX\Armor` (16 models), `Materials\PAX`, `Textures\PAX`, `Scripts\PAX` (`SuperDisguise`, `SuperPiece`, `TorsoVolley`). No vanilla path is replaced.
- The build needs Nuka-World and the handmade shotgun Creation Club content (README). Whether the shipped files need them to run is not checked, except: the Super T45 helmet's cowl uses Far Harbor's textures (handoff, 2026-12-01).

## Where PAX reaches into the vanilla game
| What | How | Who could notice |
|---|---|---|
| Chemistry Station | Our recipes appear in their own **PAX** tab (a new category keyword), nothing added to vanilla tabs | Mods that rearrange the station's tabs |
| Recipe ingredients | Crafting uses up vanilla gear: Raider power armor pieces, T-45 pieces, super mutant items, junk | Mods that change those items or remove them from the game |
| Armor slots | Our pieces copy the vanilla pieces' slots (paint, lining), so other mods' options for those slots can show on them | Mods that add slot options (More Power Armour Mods, PAMAP); expected, untested |
| Body slots | Power armor pieces on 30 to 39, 41 to 50, 52 and 60 | Mods using the same slots on power armor |
| Super mutant disguise | With all six Super T45 pieces worn, a script adds the player to the vanilla `SuperMutantFaction` while out of combat and removes them after a hit | Mods that read or change that faction or mutant relations |
| Hidden perks | Constant enchantments add hidden perks to the wearer for the shield and the on-hit effects | Mods that list or count perks |

## Planned, not yet built
- **Cambridge Police Station** (`CambridgePD01`): to place the training helmet, tool case or holotape we will override **the cell record only** (its references stay untouched). Any mod that edits that cell, or patches its precombines and previs, will conflict. See `collection/notes.md`.
- Holotapes and the master terminal are new records and place nothing else. Where a tape is found may add more cell overrides: each will be listed here before it ships.
- Test plugins (`PAXDiscovery`, the training and hat tests, `PAX Super Test`) are not part of the release and must stay unticked beside PAX.
