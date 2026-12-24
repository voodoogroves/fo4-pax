# Sentry (T-60 dressed in sentry bot armor)

**Current design: [`sheet.md`](sheet.md).** This file is findings and history; where they disagree, the sheet is right.

Built and in the main PAX plugin since 2026-12-18 (six pieces, in-game tests ongoing); the sections up to the "Real model" one are the mockup history. Three T-60 sets are planned from different sentry armor combos (owner, 2026-12-17).

## Combo A, kept for the Nuka World sentry: sentry helmet, hood chest, neck bar, lamp (saved, not used for the basic Sentry)

Coordinates: X wearer's right, Y forward, Z up. All pieces are flat-colour mockups, T-60 helmet off. Scripts that rebuild each render are in `models/sentry_scratch/` (they expect game files in `~/Games/pax-build/extracted` and import `models/mockup_sentry.py`; they were written to run from `work/`, so copy them back there).

- **Helmet:** `DLC01_Armor_Robot_Helmet_SentryBot` (0100864E), mesh `meshes/dlc01/armor/roboarmor/roboarmorsentryhelmet.nif`, scale 1.0, at (0, -1.5, 140.65). Not in `build.sh` yet (extracted by hand from `DLCRobot - Main.ba2`).
- **Chest (the hood):** the 370-triangle loose part of `actors/robot/parts/headsentrytype1.nif`, scale 1.4, sideways scale 0.75, at (0, 9, 130). 63 of 618 torso points poke through it (worst 3.3); 167 of 6001 T-60 triangles poke through (the T-60 front armor, to be sliced). Script: `slice_view.py`.
- **Neck bar:** `sentrytoparmor.nif` (a crescent) plus a copy mirrored across its open edge so it is a full bar. Scale 1.4, sx 0.75, pitch +50, at (0, -17, 143). The hood's rear edge is stretched down onto it (`stretch.py`; farthest vertex move 4.1). Scripts: `neck_cyl.py`, `gap_neck.py`, `stretch.py`.
- **Lamp:** the T-60 helmet's bulb (loose part 11 of `pa_t60_helmet.nif`), shifted by the gap between the two helmet centres plus 2.5 outward; right side, top. Script: `lamp.py`.
- Belly (`sentryfrontarmor.nif`) was not needed. Piece identities: belly = `sentryfrontarmor`, behind-the-neck = `sentrytoparmor`, chest = the hood shell in `headsentrytype1.nif`.

## Basic Sentry (this set): arms and legs kept, new chest

- **Legs:** `sentryleftlegarmor.nif` / `sentryrightlegarmor.nif` over the T-60 lower legs, scale 1.0. Left: `leg --close --scale 1.0 --spin=-45 --roll=-1.5 --pitch=-1.6 --at=-14.0,5.95,48.5`; right: `leg --side R --close --scale 1.0 --spin=45 --roll=1.5 --pitch=-1.6 --calf-axis=-0.15,0.31,0.94 --at=14.0,5.95,48.5` (`legs()` in `sentry_basic.py`).
- **Forearms:** the three forearm armor pieces (parts 2, 4, 5 of `armleftsentryarmor.nif` / `armrightsentryarmor.nif`, bone `LForearm1`) carried bone to bone onto the T-60 `LArm_ForeArm1` / `RArm_ForeArm1`: scale 1.0, lower end level with the forearm's, spun 30 degrees about the forearm axis (left counter-clockwise seen from the hand, right the opposite) so the U's gap faces the inner arm. Script: `forearm_both.py`. Lesson: take axes from the skeleton bones, never from a statistical guess at the mesh.
- **Chest:** the sentry hood shell (see combo A) with the cowl cut off: keep triangles below z 137 (about 184 of 370), tilted back 12 degrees, moved 2 forward of (0, 9, 130), scale 1.4, sx 0.75. With the T-60 body's front wire handles removed (loose parts 12 to 17 of `PA_T60_Body:0`), none of 409 T-60 body points under it poke through (tilt 18 loses coverage; less tilt pokes). The T-60 helmet stays. Not done: fold the cut top edge onto the chest. Script: `sentry_basic.py` (`search`, `render`).
- **Tried and dropped:** the player's robot torso shell (`roboarmortorsolight/medium/heavy`, part 1, 1103 triangles, identical in all three): human-sized, sits inside the T-60 body, a thousand T-60 points still poke at 1.5x scale. The heavy one adds a finned plate (part 7) the owner did not want.

### Chest, approved as a mockup (2026-12-17; render `work/renders/sentry/basic_c.png`)
Replaces the earlier tilted placement. T-60 helmet on, front wire handles (loose parts 12 to 17) removed.
- Plate: hood shell with the cowl cut off (tris with centroid z < 137, pitch-0 placement at scale 1.4, sx 0.75, at (0,9,130)).
- Placement (`plate_folded(theta=-30, dy=6, rise=12)` in `models/sentry_scratch/sentry_basic.py`): top edge first put at the T-60 front armor top (z 132.6), rotated -30 degrees about that edge (bottom swings in), pushed forward dy 6 (sunk into the chest; 12 was the no-poke standoff), then raised 12.
- Fold: everything above z 132.6 is folded back flat onto the top of the armor.
- Cut: 211 T-60 body triangles in front of the plate removed (centroid in front of the plate surface). Known flaw: the cut also took some back triangles (orange shows through the back view); limit it to the front armor when this goes to a real model.
- Run: `python3 -I work/sentry_basic.py render3 basic_c -30 6 12`.

### Shield on the left forearm (2026-12-18; render `work/renders/sentry/shield_f.png`, to be checked in game)
- Model: `meshes/setdressing/sidewalkclutter/roadmanholefree01.nif`, loose cover only (shapes 0, 3, 4: rim and lid; the frame ring is left off). Extract with baunpack from `Fallout4 - Meshes.ba2` (not in `build.sh` yet).
- Placement (`manhole()` in `models/sentry_scratch/sentry_basic.py`): diameter 68 (first try was 34; 2.5x, diameter 85, touches the helmet in the side view), face pointing straight out from the left forearm (perpendicular to the elbow-to-hand axis), back face 13 off the forearm axis, slid 10 toward the hand from the forearm middle (final after the owner's "up 2, closer 1"; 12 and stand 14 was the step before). It leans out and up toward the shoulder, square to the forearm; not tilted flat.
- Not measured: clipping against the arm, shoulder pad and body. Run: `python3 -I work/sentry_basic.py render4 NAME 68 13 10 0`.

### Real model, first pass (2026-12-18; `models/writesentry.py`, output in `work/sentrymodel/`, not in the build or the plugin yet)
- `python3 -I models/writesentry.py ~/Games/pax-build/extracted OUT.nif --piece larm|rarm|lleg|rleg|body` (the output file must not exist). Vanilla blocks are kept byte for byte except the body's triangle list; new shapes ride one bone each: sleeves and shield on the forearm bone, leg shells on the calf bone, chest plate on `Chest`.
- Checked by reading the files back and posing them on the T-60 skeleton (`work/sentrymodel/view.py`, picture `work/renders/sentry/set_real.png`): it matches the approved mockup.
- Differences from the mockup: the shield is now the whole cover (lid and rim; the mockup took the wrong shape indexes and showed the lid alone), so it reads as a thicker disc, 68 across; the plate's normals are recomputed from its faces (the fold flattens its top).
- The T-60 body cut is done by collapsing the covered triangles to points (463: the front handles 12 to 17, part 1 83, parts 5, 6, 7, 10, 11 the small chest-front pieces), not by deleting them, because this body's segment data is not the simple pattern `writesuper.py`'s chop expects.
- Not done: records (armor pieces, mods, recipes, names), the build.sh and build_plugin lines, first-person arms, materials/textures (the sentry shells use the sentry's own), any in-game test.

### In the game (2026-12-18, branch `feature/sentry-model`)
- **Records:** `build/sentry.py` (ids `0x02000990` to `0x020009AE`, Cherry Bomb pattern: ARMO copy of the T-60 piece, locked OBTS combination `[own model OMOD, lining, misc, material null]`, INNR "T-60" to "Sentry"). Names and descriptions: [`text.md`](text.md) (edit, rebuild). Recipes not built (COBJ ids reserved).
- **Stats:** Lining F everywhere, plus own lining OMODs copying a vanilla effect: Dense (torso), Braced (left arm), Pneumatic (each leg), Padded (helmet). Misc: Medic Pump (torso), Optimized Bracers (right arm), VATS Matrix Overlay (helmet). Health +50% on all six (`EXTRA_HP`); DR and ER unchanged (robot parts carry no stats; the bot's are on `LvlSentryBot`).
- **Build:** `build/sentry-quick.sh` (about 8 s: Sentry nifs, PAX.esp, install; `--no-install`) instead of the 8-minute `build.sh`. Install only with the game closed.
- **Arms and legs:** as in "Real model" above, plus the ankle loop removed and the shield on the left arm. Approved in game.
- **Torso, DONE (2026-12-19, played and approved by the owner: "done in one"):** the plain T-60 body with only its **front chest plate** (loose part 1 of `PA_T60_Body:0`, the slab across the chest) moved onto the sentry's own texture, no new geometry. `retex_plate()` in `writesentry.py` (`CHEST = "retex"`) carries part 1 as its own shape `PAXSentryChest:0` on bone `Chest` with the sentry arm shader (`SentryArms`), its texture coordinates squeezed (`PLATE_UV`: u0 .53, v0 .40, k .22) into a flat armor panel of `SentryArms_d`; the part's triangles are collapsed in the T-60 shape, the front handles (parts 12 to 17) are removed. The rest of the torso keeps the T-60 material and paint. Built by `build.sh` and `sentry-quick.sh` (`--piece body`). Lesson: three sessions of fitting an external plate failed; splitting the existing plate and re-skinning it took one.
- **Torso (2026-12-18, shelved attempt, superseded by the line above):** plain T-60 body, as built. A fifth attempt put the human light robot torso's bib (`roboarmortorsolight.nif`, part 1) over the chest: scale 1.6, depth squashed to 70%, lip trimmed by the owner's polygon, sunk 6.5 into the plate, T-60 front cut under it, sides bent back round the plate edge, top stretched to the plate's silhouette (shoulder corners at z 132.5, neck about 128). It was the closest yet but the owner called it: rounded armor on a square plate would not sit right. The code is saved outside the repo at `work/torso-robot-bib.diff` (git-ignored). Chest attempts that failed: cowl plus fold, overlay conformed to the T-60 front, `sentryfrontarmor` (the belly guard), `sentrytoparmor` (back-of-neck cylinder), a procedural bowl (code still in `writesentry.py`, `CHEST = "bowl"`, unused), the robot bib. **Plan:** texture the plain front plate (handles and rails off) with a Sentry look.
- **Helmet cap (approved, "ok good"):** top and back of `roboarmorsentryhelmet.nif`, shapes `HelmetSentryBotCowl:*`, `CAPSET` in `writesentry.py`: scale 1.75 at (0, -7.5, 131.5), real plane clipping (`clip_planes`, a slanted brow edge), an oval cut away on each side (`cut_out`, `oval_region`), shapes `PAXSentryCap:*` on bone `HEAD`. The six small brow bumps of the T-60 helmet (loose parts under 60 triangles, y > 5, z 147 to 152) are chopped off.
- **Rust-orange slivers on the cap's top-front** (the T-60 shell pokes up to about 2 units through the cap at four spots): lifting the cap vertices made it lumpy ("a bad toupee", reverted). Fix installed 2026-12-18: remove the T-60 shell triangles under the cap (centroid |x| < 6.5, -1 < y < 6, z > 145, shell within 2.5 of the cap), 52 triangles; the render is clean. **In-game result not yet reported.**
- **Open on the helmet:** the owner saw "a couple" more T-60 bits to trim "on the very top of the head" (photo, 2026-12-18) but could not describe which. Loose parts of `PA_T60_Helmet:0` still above z 146 (not removed): 3 (135 tris, right side, x 6.8 to 10.5), 6 (87, left), 7 (64, right, x 8.3 to 12), 8 and 9 (60 each, y 3 to 5.5, both sides), 11 (48, right, x 8.5 to 11.8, z to 152.5). List them with `work/sentrymodel/parts.py`; best next step is a render with each part in its own colour and number, then the owner names the ones to cut.

### Block taunt, left arm (2026-12-19, played: "it pulled them off Codsworth")
- `papyrus/PAX/SentryTaunt.psc`, run from `PAXSentryTauntEffect` (a copy of the Medic Pump effect) in the worn enchantment `PAXSentryTauntEnch` on the left arm (`taunt()` in `build/sentry.py`; ids `0x020009AF` to `0x020009B1`). Block in power armor (poll of `IsBlocking`, 30 s cooldown) tells every hostile actor already in combat within 14 m (980 units, 70 units a meter) to `StartCombat(wearer, true)`, searched by actor-type keyword (NPC, creature, robot, super mutant, ghoul), and casts the Bulwark spell (**dropped by the owner 2026-12-22, still in the code**; first +100 / +100, then 50 / 50 for 15 s (vanilla's timed Fortify effects `0x36940` and `0x22699F`; both were first guesses)). Tested with five feral ghouls on a companion. Not yet checked: the resistance boost read with `player.getav damageresist`, tuning, the effect description text.

### Chest plate detail (2026-12-19, played: "much better")
The plate's front band (T-60 texture v < 0.3) is laid on the sentry's own breastplate island of `SentryArms_d` (rivet collar, stitched pocket, vent slats, centre port; u .03-.30, v .755-.99) by where each point stands (x across, z down; `BAND_UV` in `writesentry.py`), not by the T-60 unwrap, which is lopsided between the two halves (first try was wonky on the suit's right). The rest of the plate keeps the flat panel. Next detail step if wanted: a few raised pieces (round hatch discs from the belly guard's side lobes, or cylinders from `torsosentrybot.nif`'s internals), mocked up first.

## Paint (2026-12-19)

- **Fixed hazard orange on the T-60 parts** (not on the sentry-bot gunmetal): `models/makesentrypaint.py` writes our own palette `PA_palette_hazard.dds` (only palette bands 13 to 15, the plate paint, recoloured to hue 24 at lightness 0.2 + 0.7 x original; hoses, rust and dark metal keep vanilla colour) and four materials `PA_T60_Hazard{Arm,Leg,Body,Helmet}.bgsm`, and swaps the T-60 material names in every Sentry nif (first-person arms too). A vanilla paint swap finds nothing to replace (decision 2026-12-13). `build/sentry-paint.sh`, run by `build.sh` and `sentry-quick.sh`.
- First try recoloured the whole palette (too bright, rust and hoses lost); band-only version built and installed, not yet played by the owner. Band choice came from mapping the T-60 body texture to the palette; the arms, legs and helmet textures were not checked separately.
- The arm's effect is named plain "Bulwark" (owner, 2026-12-19; the worn effect and the boost share the name); the next Sentry piece gets its own trigger (melee kill pull, armor-HP recovery).

# From the roadmap (moved here word for word, 2026-12-23)

History and findings. Where it disagrees with [`sheet.md`](sheet.md), the sheet is right.

### T-60 sentry suits (owner, 2026-12-15; "Bulwark T60" built and played 2026-12-19; "Berserker T-60" built and played 2026-12-20; the Nuka-World one is PAUSED 2026-12-21, mockups only)
Two defense-first sets on the T-60, a pair of the same idea from two sentry sources. The horror set left the T-60 on 2026-12-15 (it is on the X-01), so the T-60 carries these two; a second set on a shared chassis is fine (owner, 2026-12-10).
- **Sentry** (name: "or something similar"):
  - Direction: prioritize **defense** by layering **sentry bot armor** onto the T-60, so the suit reads as a walking sentry bot.
  - Shield: maybe a **sewer cover** as a shield. The Super T45 already has a shield (block perk, `sets/notes.md`), so start from how it was built.
  - Open: which sentry bot parts (plates, shoulders, the launcher housings Cherry Bomb already borrowed); the defense numbers (check `fo4-survival-dr-er-benchmarks`; Hydraulic Hands is the baseline); the sewer cover model (name and path unchecked).
- **Star Sentry / Vault Sentry / Cavalier** (name not final; three candidates):
  - Direction: the same concept, but based on the **Nuka-World sentry** instead of the Wasteland one. Which Nuka-World model and records is not yet identified.
  - Open: what separates it from the Sentry beyond the look (a different bonus, or a different feel: shiny and park-themed against scrap), and its shield, if any.
- **Name ideas (2026-12-15, chat; owner undecided, look again later).** Story: Paxton, the creator, came up with the first suit after looking at the Brotherhood knights; the second is her Nuka-World upgrade. Avoid Brotherhood words (Knight, Paladin, Sentinel, Squire, Star Paladin).
  - Pairs (Wasteland, then Nuka-World): **Bulwark / Star Bulwark**; **Man-at-Arms / Cavalier**; **Wasteland Warden / Park Warden or Vault Warden**; **Paxton's Sentry / Paxton's Sentry Deluxe** (plus the owner's own: Sentry; Star Sentry, Vault Sentry or Cavalier).
  - Leaning (assistant, not a decision): Bulwark then Cavalier, or Man-at-Arms then Cavalier. Cavalier reads as the upgrade; Bulwark names the defense idea.
  - A joke fit for tape and item text: the first suit is Paxton's imitation of the Brotherhood.

- **Taunt follow-ups (owner asked 2026-12-18; assistant, 2026-12-21 after finding it was already built):** the Bulwark's block taunt exists and was played (`PAX:SentryTaunt`, `StartCombat(wearer, true)` on hostiles already in combat within 14 m, 30 s cooldown; `sentry/notes.md`, "Block taunt"). Not built, ideas only: (1) a **louder, brighter passive**: our own Muffled and Shadowed peak-value effects (the Whisperer's, AVs `0x183316` / `0x183312`) set negative so enemies notice the wearer first and from farther; (2) **pulling hostiles not yet in combat**, which the current script skips on purpose (neutrals and settlers must not be turned); (3) check whether the engine re-picks targets after the pull (note what was seen in the next test, e.g. how long the ghouls stayed on the wearer). Pharos reuses only the block detection and cooldown pattern for its Flare, not the pull (owner, 2026-12-21: flash and stagger make Pharos different from the taunt and still defensive).
- Needs: Nuka-World for the second; the first is base game unless a DLC part is used.
- First step for either: render the sentry bot parts (and the Nuka-World sentry's) flat-colored, as was done for the Pack study, and pick which pieces fit the T-60's shoulders, chest and legs.

- **Balance pass plan, Bulwark (owner, 2026-12-22, planning only).** Taunt **stays on the left arm** (tether it later, with the rest). **The taunt's resist buff is dropped** (was +50 DR / +50 ER for 15 s; owner: the suit already has great defense and HP, so the taunt is just the 14 m pull). Why it was weak anyway: by the notes' formula (`DamageCoeff` goes with DR to the power -0.365) +50 on 1,580 DR is about 1.1% less damage, and a flat 10% would need about +530 DR; energy resistance may not reduce damage at all (notes call it bugged). A 0.9 incoming-damage multiplier was designed and is the fallback if the taunt needs a reward: a worn enchantment adds a perk (the Super shield's pattern, entry point 36) conditioned on a timed marker effect the taunt script casts; untried part: `HasMagicEffect` on a perk entry for our own effect; the Super test's multipliers read much stronger than their numbers, so measure per hit on the SKK dummy.
  - **Build work when done:** remove the Bulwark spell cast from `papyrus/PAX/SentryTaunt.psc` (and its spell records, or leave them unused; ids are never reused); update the left arm's description in `docs/sentry/text.md` and the notes ("14 m pull plus 100 DR / ER" in `sentry/notes.md` is stale already).
  - **Berserker (owner, 2026-12-22):** the melee-kill boost **drops the +100 DR and keeps only the +10% melee damage for 10 s** ("ride or die on melee"). Build work later: `HIDE_DR` to 0 / remove the Fortify Damage Resist effect from `PAXBerserkerHide` in `build/berserker.py`, update the helmet text and `berserker/notes.md`. **Berserker stays at Lining F, same as Bulwark** (owner: both will get a lot of attention); the two T-60 sets differ by their effects, not their numbers.
  - **Bulwark helmet:** VATS Matrix stays (native, free; not objected to). Tethered later: Braced, taunt, Pneumatic, Padded.

## Shield tests (2026-12-24)

The left arm first had our own perk: all damage x0.85 while blocking (entry point 36 with `IsBlocking`, as the Cavalier's legendary effect). The owner tested it in the full suit with a throwaway script, which is not kept. It alternated the perk hit by hit and read the health lost.

| Test | Without | With the shield |
|---|---|---|
| Frag blasts placed by script, blocking | 30.86 (3) | 30.86 (3) |
| Combat rifle, blocked bullets | 5.25 (5 hits) | 5.58 (4 hits) |
| Sledgehammer, blocked | no hit cost health | 21.10 (2 hits) |

- **31 blocks against one raider with a sledgehammer:** nearly all made the raider recoil and cost nothing. A few, likely power attacks, pushed through (owner).
- One block lasts about 0.57 s. It is an animation, not a hold.
- Not proven: why the perk did nothing. The samples are small, and a script-placed blast has no attacker or weapon. Super T-45's all-damage cut uses the same entry point and condition, so it may do nothing either.
- **Outcome (owner):** vanilla's Braced on every shield arm. The perk is gone and its ids are retired.
- **Braced on the arm (played):** `player.getav ArmorBlockPercent` reads 15 with it, 0 without.
