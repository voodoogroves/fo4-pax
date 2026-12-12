# Pack Bear-Boar-Bird (X-01 chassis)

Formerly "Bear-Owl" (renamed 2026-12-12, owner's call; test names, ids and the MO2 mod "PAX BearOwl Test" keep the old name until it folds into PAX). Built as a test mod: `build/test/bearowl.sh` → `build/test/build_bearowl.py` (plugin) and `models/writebearowl.py --piece rarm|larm|body|lleg|rleg|helmet` (models); `models/mockup_bearowl.py` is the flat-colour mockup.

**Every name and description lives in [`text.md`](text.md)**; the build reads it. Edit there and rebuild.

## Settled by playing

- Cutout fur and feather cards (the Pack's own shader, copied) work on a power armor mesh. Light fur (25 cards per 100 square units) is the one kept.
- Test profiles need loose files switched on (`bInvalidateOlderFiles=1`, empty `sResourceDataDirsFinal`), or custom meshes do not load.
- Each piece needs its own naming rule (INNR); the game names pieces from the rule, not the record.
- A recipe's description is the created ARMO's DESC; the vanilla one is a string-table number and reads as junk in our plugin, so we write plain text.
- **Pre-installing vanilla Misc mods in the default combination does nothing** (tried: a hidden bundle mod, then the vanilla jetpack mod itself, both with and without the Misc slot). **A worn enchantment on the ARMO (EITM) works**, as the Scrappy pieces do. The jetpack jumps, flames and smokes from the enchantment alone (played 2026-12-12). The flame bursts where the vanilla jetpack's thrusters would be, not at our nozzles; owner is fine with that.

## Built and played

- Fur and feathers on all six pieces; arm blades (three parallel copies of the middle Bladed Knuckles blade, poking out along the forearm) and foot blades (shorter, unpainted, level, lifted `FOOT_LIFT`); helmet mask leaned back, crown feathers with a fur fringe; chest collar of the mask's crest feathers under a fur scarf.
- **Jetpack nozzles** on the torso: the two thruster cans and tips cut from `jetpack_x01.nif`, capped, moved out/in/down beside the back wheel (`JET_OUT/IN/DOWN`). Owner: "I think you got it".

## Locked bonuses (owner's design, 2026-12-11/12)

Vanilla abilities stacked on one piece, no slot (our own keyword replaces the Misc one on those pieces, and a label mod sits in the slot, replacing the Misc null mod 0x77D3A), paid for with the summed recipes of the real mods, the Pack item, and the highest perk of the set.

| Piece | Locked in | Pack item (DLCNukaWorld) | Perk gate |
|---|---|---|---|
| Right arm | Rusty Knuckles, Hydraulic Bracers | `Heavy_ArmRight` 0x2740D | Blacksmith 3 |
| Left arm | Hydraulic Bracers, Optimized Bracers | `Heavy_ArmLeft` 0x2740B | Blacksmith 3 |
| Torso | Jetpack, Kinetic Dynamo (AP back when hit) | `UltraLight_Torso_02` 0x3B8A9 | Science 4, Armorer 4 |
| Left leg | Explosive Vent | `Underarmor_02` 0x27423 | Science 3 |
| Right leg | Explosive Vent | `Underarmor_04` 0x27425 | Science 3 |
| Helmet | none (slots stay open) | `Light_Helmet_Mask_02` 0x27709 | none |

How: one own ENCH per piece (`locked_enchantment` in the build) copies the effects of the vanilla mods' enchantments and adds an own peak-value effect per actor-value property (the vent's `PowerArmorVent`, `PA_RustyKnuckles_AV`, `PA_Unarmed_AV`, `PA_OptimizedBracers_AV`). The plugin has DLCNukaWorld as a second master, so own ids start 0x02; the next free test id is 0x02000936 for records, effects count up from `NEXT`. The right-arm Pack item is 0x2740D; the owner's first code 0x27412 is `Heavy_LegRight`.

**Not yet checked in game:** the unarmed damage on both arms, Rusty Knuckles' bleed, the AP regeneration, and whether two vents give the tier-2 landing (100 damage, larger radius; the landing tests `PowerArmorVent` = 2).

## Still open

- A set-contingent bonus (the owner dropped the plain jump-height bonus: a big jump triggers the power armor landing all the time).
- Frame rate on the Deck is not measured (the set adds about 56k triangles).
- The beak sticks out below the chin line in the mockup; not asked for in game. Dark fur patches: left, owner is fine with it.
