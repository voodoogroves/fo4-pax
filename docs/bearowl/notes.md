# Pack Pouncer (X-01 chassis)

Formerly "Bear-Owl", then "Bear-Boar-Bird"; **Pack Pouncer** since 2026-12-13 (owner's call, logged); ids, file names and editor ids keep "BearOwl". **Folded into main PAX on 2026-12-13** (built, not yet played from the main plugin): `build/bearowl.py` holds the records and `build/build.sh` the model steps (`models/writebearowl.py --piece rarm|larm|body|lleg|rleg|helmet`, first-person copies of the plain X-01 arms and torso); the test mod "PAX BearOwl Test" and `build/test/bearowl.sh` are retired. Recipes sit on the PAX tab. Ids are the test mod's moved up by 0x1F (0x903 to 0x950 became 0x922 to 0x950 with 0x02 as the high byte; a test save's pieces do not carry over). The Pack meshes are extracted from Nuka-World by `build.sh`. `models/mockup_bearowl.py` is the flat-colour mockup.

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

## Locked bonuses (owner's design, 2026-12-11/12; simplified 2026-12-12)

Real vanilla mods installed by default in their slots (replacing the Misc null mod 0x77D3A in the default combination; the player may swap them), plus a few that cannot come off, kept as a worn enchantment on the piece (EITM). The recipe is the summed cost of all the mods, the Pack item, and the highest perk of the set, even though some mods are removable.

| Piece | In the slot (real mod) | Hidden (own enchantment) | Pack item (DLCNukaWorld) | Perk gate |
|---|---|---|---|---|
| Right arm | Hydraulic Bracers | Rusty Knuckles | `Heavy_ArmRight` 0x2740D | Blacksmith 3 |
| Left arm | Hydraulic Bracers | Optimized Bracers | `Heavy_ArmLeft` 0x2740B | Blacksmith 3 |
| Torso | Kinetic Dynamo | Jetpack | `UltraLight_Torso_02` 0x3B8A9 | Science 4, Armorer 4 |
| Left leg | Explosive Vent | none | `Underarmor_02` 0x27423 | Science 3 |
| Right leg | Explosive Vent | none | `Underarmor_04` 0x27425 | Science 3 |
| Helmet | none (slots stay open) | none | `Light_Helmet_Mask_02` 0x27709 | none |

The hidden effects: one own ENCH per piece (`locked_enchantment`) copies the effects of the vanilla mod's enchantment and adds an own peak-value effect per actor-value property (`PA_RustyKnuckles_AV`, `PA_OptimizedBracers_AV`). The plugin has DLCNukaWorld as a second master, so own ids start 0x02. The right-arm Pack item is 0x2740D; the owner's first code 0x27412 is `Heavy_LegRight`.

**Played 2026-12-12:** the jetpack (flies, flames, smoke), unarmed damage, Rusty Knuckles' bleed, and two vents (landing took about 100 of 273 HP; one vent would be 50). **Also played, by feel (owner, 2026-12-12; generic mods, not measured):** Kinetic Dynamo (AP rose when hit) and Optimized Bracers (power attacks seemed to cost less AP). The piece names pick up the real mods' prefixes (Vented, Hydraulic, Dynamo).

**What did not work, and why (do not repeat):** a hidden bundle mod, then the vanilla jetpack mod, put in the default combination did nothing, because the vanilla default combination already fills the Misc slot with `PA_Misc_Null` (0x77D3A) and a second Misc mod loses. Stripping the Misc keyword, an own slot keyword and a label mod were all built and dropped for being more than needed.

## Still open

- A set-contingent bonus (the owner dropped the plain jump-height bonus: a big jump triggers the power armor landing all the time).
- Frame rate: the owner took the full set through downtown Boston on the Deck on 2026-12-12 and it "seems to hold up" (no overlay numbers; the set adds about 56k triangles).
- The beak sticks out below the chin line in the mockup; not asked for in game. Dark fur patches: left, owner is fine with it.

## Helmet lock (2026-12-13, played: Detect Life works)

The helmet is locked like the other five: **Detect Life** (`PA_X01_Helmet_Misc_DetectLife` 0x183518, the Targeting HUD cloak enchantment) in the Misc slot, **Lining D** ("Mk. IV" in game) in place of Lining A, every `ma_` keyword but X-01 and Material stripped. Material stays, so paint is allowed; the look should not change with it (check). The recipe adds Detect Life and Lining D's costs and the Science perk 0x264DB. Why Detect Life: it makes "sees prey, then pounces" literal; fallback is Recon (`PA_X01_Helmet_Misc_Recon`, `ReconScopeEquipped`). There is no night vision helmet mod in the base game (keywords only). Played 2026-12-13: it works; living things (Codsworth, through a wall) glow red.
