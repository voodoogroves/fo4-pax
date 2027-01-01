# PAX sets: ideas for later

Eventual list; release order is not being decided here (owner, 2026-12-01). Nothing below is built, tested or checked against records. Tags: **(owner)** stated by the owner; **(assistant)** a suggestion or caution, not agreed. Current set themes: [`../attachments/notes.md`](../attachments/notes.md), 2026-11-29.

## T-45 and T-60 / Tesla

Owner (2026-12-01): having a bit of a re-think on both. On the T-45, **two shields may be too much**; look for other super mutant profile pieces to add, perhaps a **wolf hood**, and Creation Club content with an animal pelt on the arm. The T-60 / Tesla re-think is not yet described.

Read 2026-12-01 (files and offline renders; nothing tested):
- **Scorched Sierra** (`ccbgsfo4122-poweramorskin(scorchedsierra).esl`, installed on the Deck) holds a paint for T-45, T-51, T-60 and X-01 (description: "Increases Strength with all pieces painted") and, for each of those four, a **left arm with a bear head on the shoulder** (`PA_T45_LArm_Bear.nif` and matching, with first-person versions). No other power armor pieces. A quest and a leveled list hand out the arm; where is not read. Using its files would make it a requirement.
- No wolf hood turned up in a name search of armor mesh paths in the installed archives. Candidates for pelts or hoods: Far Harbor trapper armor.
- Renders (shapes only, no textures): `~/Repos/fo4-pax/work/renders/t45-ideas/` on the Deck.

### Super mutant look (owner, 2026-12-01; "wacky idea", nothing decided)

- Something super-mutant-looking on the T-45, skipping some earlier ideas, with the **rare in-game super mutant armor pieces** as crafting components. Layer on leg guards, a cowl or similar.
- Question: could wearing it change faction, to "pretend" to be a super mutant?

Read 2026-12-01 from records and offline renders; nothing tested:
- **Far Harbor "Super Mutant Bearskin Outfit"** `DLC03_Armor_EriksonOutfit` `DLCCoast.esm` `xx02E026`, model `DLC03\Armor\Erikson\Erikson.nif`: separate shapes for a bear head cowl, torso straps and back plate, two arm guards, and a skirt and boots with skulls and tusks. It sits in Erikson's outfit and a leveled list. Render: `bearskin_outfit.png` in `~/Repos/fo4-pax/work/renders/t45-ideas/`.
- **Wearable super mutant pieces** are in the base game (records `Supermutant..._Playable`, `00248FD3` to `00248FE4`: arm guards, bracers, leg guards, leg armor, cowl armor, heavy armor, helmets, harness, chains). 34 references found, all fixed world placements (table below). An earlier reading that put pieces at Fort Hagen was wrong.
- **Faction:** `SuperMutantFaction` `00058305` lists only itself and mutant hounds as allies and `CaptiveFaction` as friend; no faction record found listing it as an enemy. (assistant, untested) A script could add the player to it while the pieces are worn and remove them after. Quick console test: `player.addtofaction 58305 1`, undo with `player.removefromfaction 58305`. To check: enemies already in combat, hitting a mutant, companions, settlers and guards, quests with super mutants.

#### Where the early pieces are (base game records, 2026-12-01; not visited)

Distance is in map cells from the Sanctuary marker, straight line; Diamond City is 29. Interiors are matched to a map marker by name.

| Cells | Place | Pieces |
|---|---|---|
| 22 | Weston Water Treatment Plant (outdoors) | Bladed Helmet, Heavy Gauntlets |
| 23 | Medford Memorial Hospital (inside) | Heavy Armor, Helmet |
| 25 | Fraternal Post 115 (inside) | Helmet |
| 26 | near West Everett Estates | Cage Helmet, Chains |
| 29 | near Breakheart Banks | Chest Harness, Waistcloth |

Farther (33 to 50 cells): Boston Public Library, Trinity Tower (Cowl Armor, Leg Guards, Leg Armor among others), Revere Satellite Array, Wilson Atomatoys, Big John's Salvage, Shaw High School, West Roxbury Station, Scrap Palace, Gwinnett Brewery, and Virgil's lab (distance not computed).

(owner, 2026-12-01) Leave the Far Harbor hood out for now: the T-45 is early armor and the hood takes a while to reach.

#### Direction (owner, 2026-12-01)

- **Paint the base armor a green**, not quite super mutant green: a "semi fake super mutant". (This also applies as new sets of this kind are generated.)
- **The appearance is fixed (owner, 2026-12-13): whatever paint a player applies, the piece stays green.** The color is the set's identity; some PAX sets are fixed like this, not all. The models name our own `PA_T45_Super*.bgsm` materials, so a vanilla paint's material swap should find nothing to replace. Intended, but not yet tried in game: craft a piece, apply a paint at the station, check it stays green. If a paint does change it, the fix is to make the swap miss (or add our own paint mod that maps to green).
- **Disguise:** fine, even wanted, that mutants fight back if attacked; it must not mean they never attack. On entering the suit, a timer or condition check (such as not in combat) before the faction is set or reset.
- Leaning to a **melee, two-handed** spec, or another passive boost; asked whether it should be Strength or melee damage.

(assistant, untested) Do not rely on the game's own retaliation: a script should join the faction on entering with the full set only when out of combat, drop it as soon as the player hits a mutant, and rejoin after a delay out of combat. Suggested boost: two-handed melee damage, +10% per arm, as a perk (the Scrappy method), not Strength. Paint: the base game has `PA_T45_Material_Military` and Minutemen paints; our own green would be a material swap with textures built from the player's game files, never committed.

#### Super T45 pieces: early path (owner agreed, 2026-12-01; not mocked up)

One recipe per piece, each also consuming the T-45 piece.

| T-45 piece | Look | Super mutant items consumed | From |
|---|---|---|---|
| Helmet | Bearskin cowl | Super Mutant Helmet, Yao Guai Hide | Medford or Fraternal Post 115; yao guai |
| Torso | Chest plate, waistcloth showing | Heavy Armor, Waistcloth | Medford, Breakheart |
| Left arm | Gauntlet shield | Heavy Gauntlets | Weston |
| Right arm | Bladed helmet as the arm piece | Bladed Helmet | Weston |
| Right leg | Chains around the shin | Chains | West Everett |
| Left leg | Cage helmet as a knee guard | Cage Helmet | West Everett |

- The owner wants the waistcloth visible. (assistant) Hang it from the torso as separate front and back flaps; legs clipping through is the risk.
- One shield, made from the Heavy Gauntlets (corrected by the owner, 2026-12-01; see below), no second shield. Leg Guards and Leg Armor are left out as too far for early armor. The Creation Club bear arm is not required.

#### Super T45 Strength (owner, 2026-12-01)

**+1 Strength per piece, on top of the power armor bonus: 17 with all six** (the super mutant idea). This replaces the suggested two-handed damage perk. A blocking damage reduction on one arm is still being discussed.

Base game records, read 2026-12-01 (not tested):
- The frame's `EnchPA_Abilities` raises base Strength to 11; other bonuses add to it.
- Melee and unarmed multiplier is 1 + 0.1 x Strength (`fDamageStrengthBase`, `fDamageStrengthMult`); carry weight 200 + 10 x Strength.
- Motion-Assist Servos (`PA_T45_Torso_Misc_Str`): +2 Strength, in the torso's misc slot.
- Military Paint (`PA_T45_Material_Military`): `EnchPA_Strength`, 0.2 per piece, only with six painted pieces, so about +1 (inferred).
- So 17 alone, 19 with servos, 20 with servos and the paint. (assistant) Put our +1 on the piece itself, not on a paint mod, so paints still work and stack.

#### Super T45 benefits (owner, 2026-12-01; latest)

- **No full-set Strength bonus.** +1 per piece: 17 in the suit, **19 with Motion-Assist Servos**, which is close enough to Strong.
- **Shield extras:** better blocking, maybe some passive explosive resistance. (Whether the "shield" is an actual shield or the left arm's helmet shoulder pad is open; the early path table says no shields.)
- **Super mutant camouflage** (the faction disguise).
- The owner finds that good and fun enough. Amounts for blocking and explosive resistance are not set.

#### The shield (owner, 2026-12-01; latest)

- The shield **is the super mutant Heavy Gauntlet**, as first framed on the T-60 left arm. Pieces table above updated: left arm shield, right arm helmet shoulder pad.
- **20% less damage when blocking, and 20% explosive** (read by the assistant as passive explosive resistance): "the carrot for the weaker armor". Method untested.
- **Agreed (owner, 2026-12-01):** on the shield arm, 20% less explosive damage always; while blocking, 20% less damage and **50% less explosive damage**. These are on top of the game's normal block reduction. The owner likes that it rewards a specific behaviour. (assistant, untested) Build a test perk first: whether the reductions can be applied and whether blocking counts against explosions.
- Prior art ([`../attachments/notes.md`](../attachments/notes.md), "Arm shield"): plate cut from `SMArmor0_Arms.nif`, two mount blocks, T-60 placement `--slide 0 --tilt -12 --roll -40 --out 5.0`, passed in game ("blocking looks great"). `fo4-pax` `models/placeshield.py`, `writeshield.py`, `mounts.py`. It was a worn item; not yet fitted to a T-45 arm. Offline, a deeply bent elbow cut slightly into the upper arm.
- Gauntlet supply: `00248FD3`, two placements (Weston and Boston Public Library).

#### Faction console test (in game, owner, 2026-12-01, Weston)

- `player.addtofaction 58305 1` made the mutants **very forgiving**: some let the owner keep hitting them and never turned hostile. **Only two turned hostile, and only those two**; the others kept walking their paths while being punched.
- So joining the faction works as a disguise, and the game's own retaliation cannot be relied on: our script has to drop the disguise on a hit.
- Not reported: what happens on `player.removefromfaction`, companions, settlers, hounds, ranged weapons.
- Removing the faction turned them hostile **immediately** (in game, owner, 2026-12-01).
- **Agreed (owner, 2026-12-01): one hit blows the cover.** The first swing is free, then they figure it out. Cover returns after a time out of combat (time not set). (assistant) Candidate trigger: a perk spell applied on hit to mutants and hounds, as the tooth poison perk does, whose script removes the faction; untested, and explosions may not count as hits.
- **Companions blow the cover too** (owner, 2026-12-01): don't travel with them if you plan to sneak.
- **Helmet and right arm changed (owner, 2026-12-01; pieces table above updated):** the helmet gets the Far Harbor bearskin **cowl** as its look, made from a **Yao Guai Hide** and a super mutant helmet; the **Bladed Helmet** becomes the right arm piece. This brings the cowl back: only its model is borrowed, so the player does not need to reach it, but Far Harbor becomes a requirement. Records: `YaoGuaiHide` `0022B62A`, in the yao guai drop list `LLD_YaoGuai` (read; drop chance not read).

#### First mockup (offline, 2026-12-01; not yet judged)

`super_A_olive_spiral.png`, `super_B_sick_sashes.png`, `super_C_moss_mixed.png` in `~/Repos/fo4-pax/work/renders/t45-ideas/`: green T-45, bearskin cowl, bladed helmet on the right shoulder, gauntlet shield on the left forearm (T-60 placement, which also cleared the T-45 arm at a straight elbow), and the owner's requested **cloth leg wraps** (own geometry). Not drawn: torso plate, waistcloth, chains, cage knee, shield mounts (the T-60 mount block missed the T-45 arm).
- **Owner's pick (2026-12-01), for now:** version C's mismatched wraps with version B's sickly green, and keep the waistcloth. Drawn as `super_D_chosen.png`: the red sash moved below the waistcloth hem, the base game waistcloth (`smrags1_lower.nif` without its boots) pushed out around the T-45 hips. The mockup script is `~/Repos/fo4-pax/work/renders/t45-ideas/mock_t45.py` (scratch, not in a repo). (assistant, untested) The source cloth is weighted to pelvis and thigh bones, so carrying those weights to the suit's bones may let it move with the legs.
- `super_E_chest_wrist.png` (2026-12-01, not yet judged): at the owner's request the bladed helmet is turned so the blade runs along the upper arm; added the mutant heavy armor's front plate on the chest, slightly crooked, and a tan wrap near the right wrist. The plate was then seated closer and a little lower; a raised block on the T-45 chest stops it lying flat (it pokes through if pushed further), so the game model needs the plate bent or its back trimmed.

#### Disguise and shield test (built 2026-12-01; installs when the game closes, not tested)

MO2 mod "PAX Super Test" (`PAXSuperTest.esp`), `fo4-pax` branch `feature/super-test`, `build/test/super.sh`. Console helpers `cgf "PAX:SuperTest.<name>"`: `Disguise` (ability with a script: joins the faction out of combat, drops it on the first hit by the player or a companion, returns after **20 seconds** out of combat, a test value), `Meter` (reports health lost and whether blocking), `Shield` (the perk: explosion damage x0.8 not blocking, x0.5 blocking, all incoming x0.8 blocking), `Blast` (grenade explosion at the player after 5 seconds). The blocking condition is function 569, inferred from the Cavalier's legendary effect. Unknown: whether the all-damage reduction also hits explosions (which would give x0.4 when blocking).
- First shield run (in game, owner, 2026-12-01, popup readout): shield off about **53** health lost, the same 53 while blocking (so the game's own block did not reduce the blast, if the blocking reading is right); shield on, not blocking, **11** (far below the expected ~42, unexplained); shield on and blocking, no popup seen. The popups vanish quickly, so `Blast` now shows a box with the setup and health lost and refills health before and after.
- Boxed results (in game, owner, 2026-12-01), health lost to one frag grenade explosion (base record damage 150): shield off **53.13** (blocking or not); shield on, not blocking **11.13** (exactly 42 less); shield on, blocking **0**. So the perk and the blocking condition work, the game's block does nothing against the blast, and the reductions are far stronger than their numbers. (assistant, inferred from three points) Armor seems to remove a fixed amount first, so cutting raw damage by 20% cut health lost by 79%. Needs a calibration run with several factors, and at a bigger blast, before choosing numbers. The all-damage reduction is not separately tested.
- **Decision (owner, 2026-12-01): keep the shield as tested** (perk factors: explosion x0.8 not blocking, x0.5 blocking, all damage x0.8 blocking); the timing is not easy, so strong is fine. No calibration run. Passive protection with no block was also strong in that test (11.1 against 53.1). The fixed-chunk explanation is unproven: the usual ratio formula for armor, as the assistant understands it, would predict far less reduction.
- **Changed (owner, 2026-12-01; latest):** weaken the passive and tie the protection to blocking. Read by the assistant as no passive explosion reduction; the blocking factors stay (explosion x0.5, all damage x0.8). Expected from the earlier run, not retested: grenade 53 not blocking, 0 blocking.
- **Disguise script passed (in game, owner, 2026-12-01):** all four messages appeared (on, pass for one of them, cover blown on the first hit, pass again after the quiet time). Companion hits not tested (no companion; to check later).

#### Disguise voice lines (owner, 2026-12-05; planned, not built)

Play a vanilla super mutant line when the disguise starts and another when the cover is blown. Both are rare in the base game, so they will not be worn out. Sound files are `sound\voice\fallout4.esm\crsupermutant\<id>_1.fuz` in `Fallout4 - Voices.ba2`; the same ids also exist in `crsupermutant02` and `crsupermutant03` (other actors). Use one voice for both lines.
- **Disguise starts (owner's pick): `0017396e`, "See me. I am Super Mutant, standing before you."** A banter-scene line (quest `DialogueSuperMutantConversations`), heard only when two mutants talk.
- **Cover blown (owner's pick): `000e5595`, "So...the real monster...is man..."** One scripted scene line in quest `DN020` (display name only the stub "[Chelsea Community School Quest]"); no other voice has it. The owner reads it as cut content. When it plays in vanilla is not known, and its direction note is "Self reflective. A realization."
- **Timing (owner, 2026-12-05):** the start line replays when the disguise returns after the 20 quiet seconds. No line when leaving the power armor, but the disguise must stop then.
- Other lines considered (assistant): `0017396d` "I am Super Mutant. Strong. Deadly." and `FLEE` "Run! Run away!" (a common bark) as alternates.
- Not yet checked: whether `PAX:SuperDisguise` can play a line from the player (a sound or a topic spoken by the player), whether the power armor changes how a player-voiced line sounds, and the DLC voice archives (Far Harbor, Nuka-World, Automatron) for a better "mistake" line.
- Found with throwaway scripts that read the voice BA2, the INFO records of `Fallout4.esm` and the English string tables from `Fallout4 - Interface.ba2`; none are kept in the repo.


## Devil X-02 (owner, 2026-12-01)

Replaces "X-02: none, strong enough already" in [`../common.md`](../common.md) for this set.

- Swap the Tesla aura for a **flame aura**, if possible: damage type and visual.
- An option to upgrade, using an **asbestos** item.
- **Fear effect on kill.**
- **Dual Shishkebab claw arms** (look at).
- **None of the additions work without the full X-02 set.**

## Quantum X-01 (owner, 2026-12-01)

- A **quantum pump** replaces the medic pump: below 15% health, or at zero AP, you drink a Nuka-Cola Quantum.
- A **chiller** that turns Quantum into Ice Cold Quantum over time.
- One upgrade consumes something strong, such as the **Captain Cosmos cryo cannon** (name as the owner gave it).
- On the pump's drink: show the **overheating sentry bot's vent** effect (visual only).
- Built-in **cryo resistance**, possibly freeze immunity.
- With a jet pack: consider **blue jets**.
- With a targeting visor: consider **blue highlights**.

(assistant) AP reaches zero often (sprinting, VATS), so the zero-AP trigger probably wants a cooldown or it will empty the supply.

## Nuka-World T-51 (owner, 2026-12-01)

- A **helmet mod** that removes the radiation from Nuka products (unless Rad Scrubbers already does).
- A torso mod, **"Liquid Diet"**: Nuka-Cola changes from a thirst refresher that raises hunger into a slight sustenance booster, so you can live on it for both food and drink.
- Maybe something with the **Mr. Frosty propellers**.
- Possibly a mod that **boosts Nuka-Cola's effect but removes the benefit of other food and drink**, maybe tied into Liquid Diet.
- The radiation helmet mod: **our own new version of Rad Scrubbers under another name** (not yet named), removing the radiation from Nuka drinks.

**Corrected 2027-01-01: vanilla Rad Scrubbers does cover Nuka-Cola, Cherry and Quantum** (records; not tested in game). `DamageRadiationChem` `00024056` has two conditions, and one is that the wearer lacks `PA_RadScrubbers` `000B8588`. What follows is the old, wrong reading.

Base game records, read 2026-12-01 (not tested in game): Rad Scrubbers does not appear to cover Nuka-Cola. Its perk `PA_RadScrubbers` `000B8588` is checked by the water radiation effect `DamageRadiationWater` `000B8587`; Nuka-Cola, Cherry and Quantum use `DamageRadiationChem` `00024056` (magnitude 5 on plain Nuka-Cola), which does not reference the perk. So the helmet mod has its own job.

Not checked: how Survival mode applies hunger and thirst, which Liquid Diet has to change.
