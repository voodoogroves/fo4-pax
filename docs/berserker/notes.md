# Berserker (second PAX sentry suit)

**Current design: [`sheet.md`](sheet.md).** This file is findings and history; where they disagree, the sheet is right.

Automatron Wasteland sentry armor fitted over the T-60 frame. Taunt on a melee kill plus +10% melee damage for 10 s. The planned armor health repair is dropped (it needs F4SE), and so is the +100 DR (owner, 2026-12-22). First suit of the pair: Bulwark (`docs/sentry/notes.md`).

## Legs (mockup only, 2026-12-19; to be finished in game)

The Sentry Bot Butcher's own plates: 05 and 06 (`sentry{left,right}legwastelandarmor_NN.nif`), worn swapped (left leg wears the right file). Mockup: `models/mockup_berserker.py` (extracted plates in `work/berserker/src`, git-ignored).

```
python3 -I models/mockup_berserker.py legs --left 05 --right 06 --swap --wh 0.65,1.0 --pitch 22 --roll-l=-4.5 --roll-r=4.5 --at-l=-16,7.7,38 --at-r=15.5,7.7,38 --spin-l=40 --spin-r=-40
```

Owner: more tweaking in game. The T-60 ankle loop and its 172-triangle part are cut as in Bulwark; the thin grey spikes beside the feet remain (part not identified).

## Chest, shoulders, arms, head (mockup only, 2026-12-20; the initial modeled placement, to be finished in game)

All from the Sentry Bot Butcher's Wasteland plates (extract with `baunpack "<FO4>/Data/DLCRobot - Main.ba2" -- <substring>` inside `work/berserker/src`; the file names do not always contain "wastelandarmor"). Same mockup script, `models/mockup_berserker.py`.

- **Chest:** `sentrywastelandfrontarmor_06.nif` on the front of the T-60 torso.
  `python3 -I models/mockup_berserker.py chest --scale 0.75 --pitch -45 --at 0,18,119`
- **Shoulders:** the T-60 shoulder cap with the hole is peeled off; the Wasteland caps (`sentryarmleftwastelandarmor_03`, `sentryarmrightwastelandarmor_04`, cap only) go on, scale 1.38, no roll or pitch.
- **Forearms:** leg plate 02 (the half barrel, `sentryleftlegwastelandarmor_02.nif`) mirrored on the right forearm, scale 0.75, spin -90, where the old right sleeve was. Plate 09 on the left forearm with its shin part (everything above z 40) removed, so barrel and barbs only, spin 90.
  `python3 -I models/mockup_berserker.py arms --scale 1.38 --pitch 0 --roll 0 --at-l=-28,-6,135 --at-r=28,-6,135 --lf -33,-6,96 --lf-spin 90 --lf-file sentryleftlegwastelandarmor_09.nif --lf-barrel --rf 33,-6,96 --rf-spin=-90`
- **Head:** `sentryheadwastelandarmortype1_07.nif` with the jaw (its biggest loose part) dropped, on the back of the T-60 helmet, tipped 65, base just above the hoses.
  `python3 -I models/mockup_berserker.py head --file sentryheadwastelandarmortype1_07.nif --dropjaw --scale 1.6 --pitch 65 --at 0,-13.5,150.8`
  (`--flat` squashes the whole plate, spikes too; the owner rejected it.)
- Other head plates seen (proofs in `work/renders/berserker/heads/`): 11 ram-horn skull, 08 bull skull, 10 spiked skull, 05 skull cap, 01/02 face masks, jangles dome, teddy.
- Not started: waist, rear plate, real model, records, the melee-kill taunt, the in-combat power armor health effect.

## Spikes borrowed from other plates (mockup only, 2026-12-20)

Plates from one family share a file space, so loose parts of one can be copied onto another and land in place (`--borrow`, `--rf-borrow`, `--leg-borrow`). Single cones can be placed by hand (`--extra spike:FILE:PART,scale,dx,dy,dz,x,y,z`, tip along (dx,dy,dz), middle at x,y,z). Plate 10's spikes are its loose parts 19-29 (32-tri cones 19-26, 20-tri 27-28, 10-tri 29 and studs 30-37, thin barbs 38-46).

- **Chest:** the four outer cones of front plate 10 (parts 23-26) onto plate 06: add `--borrow sentrywastelandfrontarmor_10.nif:23-26` to the chest command. The rest of plate 10 (rib bands, centre plate) is not used; its front barbs dangle on 06.
- **Forearms:** plate 09's barbs (parts 3-7, 9-11, 18-27, 29-30) onto the right forearm drum: add `--rf-borrow sentryleftlegwastelandarmor_09.nif:3-7,9-11,18-27,29-30` to the arms command (the left forearm is plate 09 with its shin part cut, `--lf-barrel`).
- **Legs:** grafting 09's barbs onto plates 05/06 did not work (the plates are not built on the same drum; spikes bury or poke past the feet). Instead six cones (plate 10 part 23) placed by hand on the shins, asymmetric, scale 0.4 to 0.55:
  `--extra spike:sentrywastelandfrontarmor_10.nif:23,0.55,-0.85,0.25,0.45,-29,10,48` `...:23,0.45,-0.8,0.4,-0.4,-28,16,30` `...:23,0.4,-0.4,0.8,0.45,-24,23,54` `...:23,0.55,0.9,-0.1,0.4,30,6,40` `...:23,0.4,0.5,0.75,0.4,26,23,46` `...:23,0.45,0.85,0.3,-0.4,28,12,24` (each prefixed `--extra spike:sentrywastelandfrontarmor_10.nif:` on the legs command).
- **Other blade and spike plates seen** (proofs in `work/renders/berserker/blades/`): front 10 (rib cage, studded centre plate), front 08 (plain ribs), arm 08 (stacked plates with two big blade cones), arm 09 and 10 (studded bands), waist 03 (spiked half-rings), top 10 (arch with two skulls and a spike). Not placed yet.

## Shoulder spikes (mockup only, 2026-12-20)

Five hand-placed cones (plate 10 part 23, scale 0.4 to 0.6) seated on the shoulder caps, asymmetric: two on the left cap (a tall one by the neck ring, a long one angled out over the edge), three on the right (tall by the ring, a long outer one, a short one pointing back). Add these `--extra`s to the arms command (each `--extra spike:sentrywastelandfrontarmor_10.nif:23,...`):
`0.6,-0.3,0,1,-30,-6,144` `0.5,-0.8,0,0.6,-41,-8,136` `0.5,0.2,0.1,1,24,-8,144` `0.6,0.8,-0.1,0.5,38,-6,136` `0.4,0,-0.6,0.8,16,-4,141`.
The caps span x 10 to 46 (mirrored for the left), z 122 to 148; a first try 6 units higher floated off the caps.

## Chest centre plate spikes (mockup only, 2026-12-20)

Four hand-placed cones (plate 10 part 23, scale 0.3 to 0.4) on the front face of plate 06's centre plate (its loose part 12: x -6 to 6, z 113 to 134, front face normal about (0, 0.97, 0.24)), staggered up the plate and fanned. Add to the chest command (each `--extra spike:sentrywastelandfrontarmor_10.nif:23,...`):
`0.35,-0.3,0.9,0.3,-2,32.7,119` `0.4,0.35,0.9,0.2,3,29.8,125` `0.3,-0.2,0.8,0.55,-3,27.4,130` `0.3,0.5,0.8,0.3,5,31.5,121.5`.
They are short (studs or barbs); longer or more of them is an easy bump.

## Where to pick up (end of the mockup stage, 2026-12-20)

Every piece is placed in the mockups above (legs, chest and chest spikes, shoulders and spikes, both forearm drums, head plate). Owner: finish the tuning in game. Next: build the real model with a `writeberserker.py` in the style of `writesentry.py` (the `moved()` placement function in `mockup_sentry.py` is exposed as `moved.last_move` for the writers), the records and ids in `build/MAP.md` and `build/berserker.py` (next free id `0x020009B3`), the melee-kill taunt script, the in-combat power armor health effect, names and recipes.

## Real model, first pass (2026-12-20; `models/writeberserker.py`, output in `work/berserkermodel/`, not in the build or the plugin yet)

- `python3 -I models/writeberserker.py ~/Games/pax-build/extracted work/berserkermodel [--piece lleg|rleg|larm|rarm|body|helm|all] [--view NAME]` writes `Berserker{LLeg,RLeg,LArm,RArm,Body,Helm}.nif` (overwrites) and, with `--view`, renders the six written pieces posed on the T-60 skeleton to `work/renders/berserker/real_NAME.png`.
- It calls the mockup's own `moved()` and reads the placement back (`moved.last_move`), so the placements are exactly the approved ones above; the plate selections are checked against the mockup's hooks (a different triangle count stops the build). Shapes are merged per (plate file, bone): legs on `LLeg_Calf`/`RLeg_Calf`, shoulder caps and their spikes on `L_Pauldron`/`R_Pauldron` (the bone the T-60 cap rides), forearm drums on `*Arm_ForeArm1`, chest plate and spikes on `Chest`, head plate on `HEAD`.
- T-60 cuts: ankle loop (legs, as Bulwark) and the shoulder cap with the hole (arms, 837 triangles, collapsed to points). Body and helmet are untouched.
- Checked: every file reads back, vanilla blocks unchanged, each added shape reads back on its bone; the plate bounds match the mockup's to 0.1. **Not checked: in game** (no records yet), first-person arms, the right forearm's mirrored shading, clipping of caps against the helmet and torso when the arms move.
- **Records (2026-12-20, installed, not yet played):** `build/berserker.py`, ids `0x020009B3` to `0x020009CA` (model mod, armor, recipe, naming rules per piece; `0x020009CB` to `0x020009D0` held for the effects). Six pieces named "Berserker T60 ..." (draft words in `text.md`, the owner rewrites), each a T-60 copy locked to Lining F with null Misc and material (the free Misc slot is for the taunt and health effects), recipes on the PAX tab (the T-60 piece, Lining F's recipe, 10 steel as a placeholder), first-person arms and torso are the plain T-60's, the helmet uses Bulwark's bright-headlamp mod. Built by `build.sh` (extracts the plates itself) and `build/berserker-quick.sh`. No paint of our own yet: the T-60 default paint shows.
- Not done: the melee-kill taunt, the in-combat power armor health effect, DR/ER and health numbers, paint, a check that the recipes craft.

## Spike tweaks (2026-12-20, owner; the real model only, `writeberserker.py`; the mockup commands above are the earlier numbers)

- **Chest centre plate:** the lower three cones moved back 0.5 along the plate's face normal (0, 0.97, 0.24) so they sink in: `0.35,-0.3,0.9,0.3,-2,32.2,118.9` `0.4,0.35,0.9,0.2,3,29.3,124.9` `0.3,0.5,0.8,0.3,5,31.0,121.4`; the top one (`0.3,-0.2,0.8,0.55,-3,27.4,130`) is unchanged.
- **Shoulder spikes:** the cap has a central ridge at y -6 (about 6 units above the cap beside it) and the cones straddled it. Each is now 4 units fore (+y) or rear (-y) of it, with its base 1 under the cap's surface there (measured against the placed cap): left `0.6,-0.3,0,1,-30,-2,135.8` (fore) and `0.5,-0.8,0,0.6,-41,-10,131.1` (rear); right `0.5,0.2,0.1,1,24,-2,138.4` (fore), `0.6,0.8,-0.1,0.5,38,-10,131.4` and `0.4,0,-0.6,0.8,16,-10,140.1` (rear). Directions unchanged. Built, not yet seen in game.

## Spike tweaks, round two
- Lowest two chest spikes moved back a further 0.5 along the plate normal (y -0.485, z -0.12 each).
- Hoop pipes at the hand end removed from both forearm drums (left: plate 09 parts 6,7; right: plate 02 part 3 and borrowed 09 parts 6,7). The placement centre still counts them.
- Left rear shoulder end spike moved to x -32.2, y -10 (rear half of the cap), seated on the surface.
- Leg plates and leg spikes sheared toward the shin (-y): `LEG_IN` 1 at z 14.5 rising to 4 at z 61 (3 in the first pass). First guess, tune in game.

## Names and default mods (2026-12-20, built, not installed)
- Name word is now "Berserker T-60" (pieces read "Berserker T-60 ...").
- Default paint locked: the null Material (no paint mod). Vanilla has no rusty power-armor paint.
- Chest: **Reactive Plates since 2026-12-28 (owner)**, the T-60 torso's own vanilla mod (`PA_T60_Torso_Misc_Reactive` 0x18102E), so no copy of ours; same recipe rules. Until then: Welded Rebar. Vanilla has it only on the Raider torso (`PA_Raider_Torso_Misc_DMGShield` 0x18419B), so it is our own copy, id 0x020009D1, with the T-60 torso's target keywords.
- Right arm: the vanilla T-60 Optimized Bracers (called "Optimized Servos" here until 2026-12-23, which is a leg mod) (`PA_T60_Arm_Misc_Optimized` 0x1CFE4A). The recipe drops Lining F's Science 1 (station lists two perks; same rule as the Sentry arms).
- This fills the Misc slot on those two pieces, so the taunt and health effects go in a worn enchantment (EITM) rather than a Misc mod.

## Trial defaults (2026-12-20, built, not installed)
- Paint: stock Titanium Plating (`PA_T60_Material_Titanium` 0x1E2152) on all six, to see the look. Replaces the null Material until the owner decides.
- Left arm: Optimized Bracers like the right (arm recipes drop Science 1). Helmet: Blood Cleanser (own copy 0x020009D2 with helmet keywords, as torso Cleanser has none for helmets) and the red tactical lamp (own copy 0x020009D3 pointing at `PA_T60_HeadLampRed.nif`, since the vanilla mod points at the T-45 lamp).
- **Since 2026-12-24: Dense on the torso, Pneumatic on both legs, as Bulwark.** Before that, legs: Lining F plus Dense on the left (0x020009D4, borrows 0x245B14) and Padded on the right (0x020009D5, borrows 0x245AB0), as the Sentry's linings; recipes add the metal armor mods.

- Titanium tried in game and dropped: too close to the Sentry plates. Paint is the null Material again.

## Melee-kill roar (2026-12-20, built, not installed, not played)
- Blood Cleanser is off the helmet (its Misc slot is the null again; the own Cleanser copy 0x020009D2 is gone, id unused).
- `papyrus/PAX/BerserkerRoar.psc`, from `PAXBerserkerRoarEffect` (0x020009CB, a Medic Pump effect copy) in the worn enchantment `PAXBerserkerRoarEnch` (0x020009CC) on the helmet's `EITM`. `ActiveMagicEffect.OnKill` fires when the wearer kills; in power armor with fists or a melee weapon (`GetEquippedItemType(0)` 0 to 6) every hostile actor already in combat within 14 m gets `StartCombat(wearer, true)`, the Bulwark's yell. 3 s cooldown. Whether OnKill fires for a melee kill by a power-armored player is the thing to test.
- **Armor HP repair (5% of max) is blocked:** vanilla Papyrus can only read a piece's condition (`ObjectReference.GetItemHealthPercent`); no setter for a worn piece. F4SE's `InstanceData.SetArmorHealth` might, but PAX does not need F4SE today. Open: owner's choice.

## Armor HP repair research (2026-12-20)
- **Vanilla Papyrus:** `ObjectReference.GetItemHealthPercent` reads only (its comment says "smithed health"); no setter. `Actor.ResetHealthAndLimbs` is the actor's limbs, not armor pieces. The `RestoreCondition*` effects (0x5C529 to 0x5C52E) are the same limb conditions. The Nexus threads found say a power armor piece's condition cannot be read or set with Papyrus alone; a search turned up no Papyrus-only workaround.
- **F4SE 0.7.9** (on this machine in the MO2 downloads cache) adds `Actor.GetWornItem(slot)` and `InstanceData.GetArmorHealth/SetArmorHealth(owner, int)` ("armor instances only"). Unverified: whether that int is the piece's maximum or its current health. If it is the maximum, raising it may or may not heal (the game likely keeps wear as a fraction of max).
- Not F4SE: the duration of a repair needs the workbench (Nexus repair-kit mods), and a script swap of the worn piece for a fresh copy would heal it fully, not 5%.

## No wear after a melee kill (2026-12-20, installed, not played)
- Owner's find: vanilla has `PowerArmorPreventArmorDamageKeyword` (0x1EDF43; BoSKickOutScript puts it on Danse's actor and removes it later). `BerserkerRoar.psc` now adds it to the wearer on a melee kill and removes it 5 s later (`GuardSeconds`; each kill restarts the count; also removed if the helmet comes off). This replaces the resist-spell idea; no extra records.
- To check in game: take a hit-heavy fight, kill something in melee, and see whether the pieces' condition holds for those 5 s (compare before and after in the Pip-Boy). Whether the keyword works on the player (vanilla only uses it on an NPC) is the open question. `PADamageMult` is the wearer's 5%-per-piece damage taken multiplier, not wear.

- Test build: GuardSeconds raised to 60 (was 5) so a long fight can be compared by eye with and without the guard; set back to 5 after the test. Owner 2026-12-20: the war cry works; the no-wear guard "feels" like it helps but is hard to tell.

## Melee-kill boost (2026-12-20)
**The damage resistance is dropped (owner, 2026-12-22); only +10% melee damage for 10 s stays. Not yet removed from the code. The numbers below are history.**
- Keyword guard dropped: it did not stop wear (owner, played), and the other routes need F4SE (owner: avoid F4SE). `BerserkerRoar.psc` now also casts `PAXBerserkerHide` (0x020009CD, vanilla Fortify Damage Resist, no ER) on a melee kill: +75 DR for 5 s (`HIDE_DR`, `HIDE_SECONDS` in `build/berserker.py`, first guess; the script keeps its own `HideSeconds` for the test message). Test messages still on (`Test` property).
- Owner 2026-12-20: Bulwark block boost lowered to 50 DR / 50 ER for 15 s (was 100/100); Berserker melee-kill boost raised to 100 DR for 5 s.
- Owner 2026-12-20: the melee-kill spell also gives +10% melee damage (`HIDE_MELEE` 0.10 on vanilla `FortifyMeleeDamage` 0x4696E, actor value 0x2DE; same timer, restarts on each kill). **Did nothing in game (2026-12-23); replaced by a timed perk, x1.10 on melee and unarmed weapons, which works.** Detail: Alexandria `fo4-perks-and-damage`. `getav meleedamage` does not exist.
- Owner 2026-12-20: the boost lasts 10 s (was 5), played: the 10% melee shows on the dummy and the DR shows in the Pip-Boy. `HIDE_SECONDS` 10 in `build/berserker.py` and `HideSeconds` in the script.

## Recipes (2026-12-20, built)
- Each piece costs: the T-60 piece, Lining F, the installed mods (Reactive Plates, Optimized Bracers, Kinetic Dynamo, Pneumatic, via their vanilla recipes), and the **robot workbench price of the sentry plates it wears** (`PLATES` and `plate_cost()` in `build/berserker.py`; components only, no extra perk checks): torso front satchel armor 10; left arm 03 left plus leg 09; right arm 04 right plus leg 02 and 09; legs 05 and 06; helmet head 07 plus the red lamp. The 10-steel placeholder is gone. Perk checks stay at Armorer, Science (arms: Armorer, Blacksmith).
- Helmet recipe also takes one Psycho (ALCH 0x3377D, `EXTRAS` in `build/berserker.py`). Owner: the right/left leg plate costs stay as they are, a pile of materials is fine.
- Helmet recipe perks (owner, 2026-12-20): Armorer (Lining F's rank) and Intimidation 1; Science dropped. `NO_SCIENCE` and the new `ADD_PERK` in `build/sentry.py`. Read back from the built plugin: perks 0x1797EA and 0x1D02B5.
