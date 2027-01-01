# Dark Whisperer (Bone / Horror / Glowing, X-01 chassis): notes

**Current design: [`sheet.md`](sheet.md).** This file is findings and history; where they disagree, the sheet is right.

The vines, horns and drapes are built and played in the test mod `PAX Whisperer Test` (see the 12-15 update at the end); the sections above are the mockup history. Scripts: `models/mockup_whisperer.py`, `models/mockup_vines.py` (renders go to `work/renders/`, git-ignored), `models/writewhisperer.py` (the game model).

## Helmet: settled (owner: "looking real good")

- **Brahmiluff horns** (Nuka-World horn pair, `horn_on`): the cut root flat against the side of each gas-mask canister, sweeping out and slightly down, curl rolled 60 degrees so the tips go forward and up. Knobs (defaults are the approved ones): ear-x 10.7, ear-y 1.8, ear-z 138.5, ear-slope 0.25, ear-roll 60, **ear-len 14**.
- **3 brahmin spikes** on the helmet centre line.
- **One radstag antler on the helmet's left** (the X-01 helmet is asymmetric; the left has the flatter space): the ragged one (taxidermy head part 1, `antler_on`), root at about x 2.5, y -4, sunk 2 into the dome, 18 long.
- Dropped or on hold: the brahmin skull; the whale tusks; the small brahmin horns (to go on the shoulders later).
- Not done: the build. The horns and antler must be HEAD-weighted skinned models so they turn with the head.

## Sources worth knowing

- Radstag antlers are fused to the head in every mesh. The only workable source is `meshes/setdressing/taxidermy/taxidermyradstag01.nif` (two heads as loose parts; cut above z 38, split by x). Radstag.nif's 303-vert shapes are ears.
- Whale ribs: the 9102-vert shape of `dlc03whalebonesvertebrae01.nif`; the ribs are the loose parts longer than 80. The tusk pair (`dlc03whalebonestuskl/r.nif`) gives the "straight" flat blades used as fins/studs.
- Crest of the neck collar (from a height map of body plus arms): z about 143 to 146, circular from above (centre x 0, y -6.5, radius about 15 by 14.5, open about 38 degrees at the front).

## Parked: the whale-rib "skirt" on the shoulders (2026-12-14)

Idea: a ring of whale ribs, vertebra end on the collar crest, hanging over the shoulders and back. **The 6 back ribs work** (hang on the back plate, full size). **The side ribs never did.** What we learned:

- A rigid whale rib has a strong arch. With one end anchored on the crest, the middle of the arch meets the pauldron top first, so the free end hangs past the pauldron edge in the air. Lowering the end sinks the middle.
- Shrinking the ribs to fit makes them tiny wisps (owner: not tiny). Lifting vertices one by one tears the rib (streaks). Yawing each rib to the local plate slope was noisy (neighbours crossed).
- Worked: roll the rib about its root (**negative tilt lifts the free end**, positive folds it inward and down; this sign cost two rounds); a fixed mirrored yaw of -20 degrees (tips toward the back) with extra yaw at the front (-15 more from about y -4 to +1); flattening the arch (`skirt-flat` 0.5) so the ribs lie closer to the plate and can curl down. Left half uses a mirrored tangent so left and right match.
- Next try if resumed: a flatter, shorter rib source (not the whale spine), or ribs only on the back plate; or accept the flat 0.5 version where a few tips overhang the edge. The arm-owned ribs (roots on the arm) must be weighted to the arm.
- Code kept in the script behind `--cage 1` (off by default); fins behind `--fins 1`.

## Parked: tusk fins on the back of the neck

Four flat tusk blades on the back arc (x +-1.9 and +-5.4, 14 long, flare 25 inner and 45 outer, sunk 1.5), standing up and out; seen in a render, not judged. `--fins 1`.

## New direction (2026-12-14): vines and moss, small bones

Owner's call: fewer, smaller bones; the big whale ribs are out. The head gets reworked too (the gas-mask horns do not clear the shoulders). Vines and moss are the main look: dark brown, black and green; armor painted to contrast (dark green or bone); small bones, cloth and rope wraps on the limbs come later.

- **Sources** (all static alpha-card meshes, no skin; none tried in game): `landscape/plants/vinehanging01..11`, `vinehanginglarge01..03`, `smarshmoss01..04`, `smarshmosswall01..02`, `blastedforestvineshanging01..02`; Nuka-World `dlc04/landscape/plants/blastedforestvineshanging03`, `briar_vines*`. Material `Vine.BGSM` (vines), `TreeSMarsh` (moss), `BlastedForestVines`. Extracted to `work/whisperer/vines/meshes/` (git-ignored); candidate renders in `work/renders/vines/`.
- **Mockup:** `models/mockup_vines.py` (`--close` for the torso close-up). Each loose strand is scaled to a length, hung from a row of anchors and draped outside the suit: a height map of the body, frame and legs, with a running outermost value going down so cloth never hangs inside what is above it. Front is -Y (the mockup doc's "Y forward" was wrong), the belt is at z about 98, the collar at about 137.
- **Layout (v8, owner's direction 2026-12-14; not judged yet):** chest clear. Drapes hang UNDER the pauldron line, all the way round: strands from the pauldron's lower rim (arm parts wholly above z 120), tucked up under it by 2.5, a different source mix on each shoulder, ending at the upper-arm plate's bottom (z 102) on the outer side and back and at half length at the front (the arm may come up). The sweep runs from the front inner rim (300 degrees about the shoulder centre, owner's red marks) round the outside to the back inner rim (80); inside 280 and 100 only narrow strands are used (wide cards came out as flaps across the neck). Sweeping further in (335 to 40) was tried and was wrong. Front waistcloth: a V from the belt's lower edge (z 94.5), 19 long at the middle (groin, mid thigh at most), 6 at the hips. Back waistcloth: from the ring's lower edge (z 106; the ring bulge is z 104 to 132), 33 long, ending at z 73 as before. Both hug the body (window 1, margin 0.7, standing off at most 2.5). Knobs: `--waist --vtip --back-top --back-len --elbow --seed`.
- Dropped from the first try: the chest tabard (owner: keep the chest clear for now) and the hairline strands.
- **Next:** owner's call on the look (density, lengths), then the helmet rework; fit for the build is still open (strands must be cut finer and weighted to the chest and hip bones).

### Update (2026-12-14, later): layout v9 to v12, hood, horns

- **Waistcloths:** front starts at the chest plates' bottom (`--front-top 103`) so it hangs under them; back follows the ring's lower arc (`ring` in `main()`).
- **Hood** (`hood_drape`, `hood_crown`, back tails in `main()`): the helmet is an open-top shell. Six rings of strands hang from the crown to z 124, each strand's sideways fan capped (`max_deg`; uncapped, a wide card wrapped 100+ degrees across the face), the face sector left open (`face=90`), a crown of strands lying outward from the middle of the open top, and 7 long tails draped over the back (an `Envelope` over every piece). Owner wanted: from the front you see the whole face and hair above it; from the top a green mass. Approved on renders.
- **Coordinate warning:** in the posed model the mask side and the pauldron discs are at **+Y** (disc at y 12.7), and the renderer's "front" view shows them, so this file's earlier "front is -Y" is doubtful. The hood's polar angle for the face is 90, and the back tails needed `Envelope(sign -1)`. Check the sign before reusing an `Envelope`; the waistcloths have used the signs they were tuned with.
- **Horns:** Brahmiluff pair rooted on the round spot on each pauldron's front face (right side about (18.3, 12.7, 130.9), left mirrored), root sunk 0.5 into the plate so it sits flush, 12 long (the head horns were 14), growing along the plate's outward direction (0.54, 0.72, 0.42), then curling up and back (tip aimed 0.2, -0.6, 0.8). Knobs `--horn-at --horn-out --horn-len --horn-thick --horn-curl`. The far side's root was not checked against its own spot.
- **Debug flags** in `mockup_vines.py`: `--probe view,px,py;...` prints the world point under a pixel of the big render (pixels are twice the PNG's), `--mark x,y,z` drops markers (hidden inside plates), `--only`, `--no-hood`, `--no-tails`, `--no-horns`, `--head`.
- **Plants still to add:** brain fungus `landscape/plants/fungusbrain01..03` (max 3 clusters), blight `dlc03/landscape/plants/blight01.nif` (max 2 clusters), a cluster may be one plant; brambles `bramble01..04` for limb wraps. Whale-bone V banner waits.

### Update (2026-12-15): in game, head parked, horns placed

- **First in-game build** (`build/test/whisperer.sh`, MO2 mod "PAX Whisperer Test"; `models/writewhisperer.py` turns the mockup layout into skinned alpha cards, one bone per shape). Pauldron, front and wheel/chest waistcloth drapes approved. Owner: "absolutely imposing and threatening" (purple paint is only the current test colour).
- **Head parked.** Hood, hair and tails were tried many ways; the helmet is the plain X-01 (`HEAD=1` brings the old look back, `--head-vines` in the mockup). Learning: the Bear-Owl fur works by scattering hundreds of small broad cards on real surface triangles; few big hand-placed strands (vines) read as spikes on a head, and a draped green-hood cloth looked like a flat patch or wrong texture. If resumed, scatter broad leaf cards like the fur. Triangle winding matters (one-sided shader; inward winding hid the hood).
- **Horns:** Brahmiluff pair at original size (`--horn-len 23.2`), weighted to `L_Pauldron`/`R_Pauldron` (upper-arm bone made them move apart from the pad). Right root (25.8, -2, 138) sits above the crease line on the plate and between its two humps; grows along (0.55, 0.45, 0.75) (about 28 degrees forward), tip rolled by `--horn-curl -0.45,0.17,0.9` (about 10 degrees of forward twist). Left mirrors. Last build seen from the front only; side view of the lean and the twist not yet judged.
- **Gotchas:** code zone label "front" is the wheel/back side and "back" is the chest front. Screenshots may be from any side; derive the screen-to-world mapping per picture. `runpy.run_path` returns a copy of globals, so the writer patches via `__globals__`. Shoulder drape sweep starts at 268 to keep strands off the pauldron top.
- **Next:** side-view verdict on the horns, then limb wraps, small bones and accents, paint, finer cuts and fold into the main PAX build.

### Update (2026-12-15, later): thigh bones tried and dropped; plants next

- **Owner's call:** bones as hung trophies were dropped after five rounds ("a ton of time on a little thing"). Do not resume unless asked. Small bone or horn spikes scattered on plates were discussed (fixed seed, like the Bear-Owl fur) but not started.
- **What worked and is reusable** (code in `work/whisperer/dropped/whisperer_bones.py`, git-ignored): vanilla skeleton bones are `setdressing/skeletons/` (hand, forearm with 3 loose bones, femur, snapped femurs, skull fragments; all one Skeleton material; the writer skinned them as solid shapes like the horns). A **front height map** of the suit (largest y at each x, z from every triangle; +Y is the front) gave the surface to lay things on; the rope came from `setdressing/habitat/raidercampropeknot*.nif` (a ClothRope ball, 204 tris) plus a generated tube with its own UVs.
- **Fit facts:** the outer hips are hidden behind the hanging arms. The thigh's front is a rounded cylinder centred at about x +-12, about 12 wide, y 9 to 11, clean from z 60 to 85; above z 88 the leg pieces are open (the hip joint) and belt plates mix in. Leg nifs carry `LLeg_Thigh` / `RLeg_Thigh` nodes, so a piece skinned to them moves with the leg (that needs leg pieces in the test plugin: vanilla X-01 legs `0x00154AC6` / `0x00154AC7`, model mods `0x001681EC` / `0x001681EE`).
- **Plants, next session:** sources and caps from the 12-14 update: brain fungus `landscape/plants/fungusbrain01..03` (max 3 clusters), blight `dlc03/landscape/plants/blight01.nif` (max 2), brambles `bramble01..04`. Lessons to apply: a few big hand-placed cards read as spikes; scatter broad cards on real surface triangles, like the fur; a cluster may be one plant; winding matters (one-sided shader). Keep a small number of clusters on the plates (shoulders, hips, back), nothing that folds. Ask the owner where they want them before placing.

### Update (2026-12-15, plants built, not yet seen in game)

- **Owner's list** (no brambles): a brain fungus cluster (5) on the left pauldron beside the horn, a single brain fungus on the right chest front, a cluster (4) high on the back of the left calf (moved up so it is not level with the blight), a blight (3 pods) outside the right calf, a blight (3 pods) on the back, 3 glowing stalks on the right of the collar between helmet and pauldron. All of it is in `SPECS` in `models/plants.py` (anchor point, facing, count, spread, scale, seed); a ray onto the named piece finds the surface, each whole plant part stands on it. Mockup: `models/mockup_plants.py [--focus "brain calf"]`, renders in `work/renders/plants/`.
- **Sources:** `fungusbrain01..03` (domes), `dlc03/.../blight01` (pods, attach at the top, tip out and a little down: `sag`), `wastelandfungusstalk01..02` (the Glowing Fungus plant: its material has a glow map). Extracted by baunpack to `work/whisperer/plants/meshes/`.
- **Writer:** `writewhisperer.py` adds the plants as solid skinned shapes (like the horns), and now writes `lleg` and `rleg` pieces (calf bones `LLeg_Calf`, `RLeg_Calf`); the test plugin has the vanilla X-01 legs (`0x00154AC6/7`, mods `0x001681EC/EE`), ids `0x0100081C` to `0x01000821`.
- **Not judged in game:** colour and shading of the fungus and blight textures, the stalks' glow, scale.

## To do (2026-12-15)

- **Vines follow the wrong bone.** The front chest vines move with the groin; the back waistcloth ones move with the butt. They should be weighted to the chest and the back (spine) bones. Not started (the vine specs are parked in `models/plants.py`).
- **Shadow aura** (test in `build/test/build_whisperer.py`, particles in `models/writeaura.py`): near-black smoke works, but stops after about 30 s as an armor enchantment even with the shader in both hit and enchant slots. Trying it as an ability next.

## Aura effects: what the tests taught (2026-12-15/16)

Kept for later ideas, whether or not the Whisperer uses any of it. Test code: `build/test/build_whisperer.py` (EFSH/MGEF/ENCH/SPEL), `models/writeaura.py` (particle nifs, colour ramp dds).

- **Chain:** armor `EITM` -> ENCH (constant effect, `ENIT` copied from a vanilla armor enchantment) -> MGEF (copy of `LegendaryRadioactiveEffect` 001FE6AF) -> EFSH (shader record, particle nif in `MODL`). Light plugin (flag 0x200): ids read `FE0A8xxx` in the console.
- **Lasting:** the ENCH `EFIT` duration must be long (900, as the vanilla legendary spell); at 0 the smoke stopped after about 30 s. Put the shader in both MGEF `DATA` slots, offset 32 (hit) and 36 (enchant).
- **MGEF copy traps:** `DATA` offset 136 is a perk (`LegendaryRadioactivePerk`, radiation to those nearby): zero it. A SPEL ability (player.addspell) did nothing visible, even at magnitude 1: the shader plays on armor through the enchantment, not on the body through a spell.
- **EFSH `DNAM`** (157 bytes, unaligned in places): fill colour at 12, edge colour at 52, three colour keys at 108, 112, 116 (RGB bytes). Writing at 120 corrupts a float. The record's `NAM8` is the colour ramp texture (vanilla poison is yellow-green).
- **Particle nif** (vanilla `Effects\ShaderParticles\*.nif`), found by block type: `NiPSysMeshEmitter` (speed at +13, variation +17, life span +61, variation +65), `NiPSysGravityModifier` (strength at +33; positive is up; the poison smoke had 180 and 12.6, which is why it shot up), `BSPSysSimpleColorModifier` (RGB of the first two colours at +37 and +53; vanilla poison is yellow-grey), and the nif's own `BSEffectShaderProperty` texture paths (flame atlas is yellow-orange, ramp `FireFlameBasic03Grad` is orange). Same-length path swaps are safe; others need the block size fixed (`swap_path`).
- **Looks seen in game:** poison smoke recoloured near-black works (slow, low, dense; hanging or sinking by gravity sign). The yellow "haze" was mostly the scene: against a solid grey wall (owner's test walls), leg-only shots with no effect at all show the same olive tint, so judge colour on a neutral wall, not in the wasteland. The shader's first colour key (108) was green in the poison shader and is now near-black. Vanilla fire shader on the torso: large and fast. Black fire: my near-black ramp has no alpha fade, so particles became solid black sheets (do not reuse it as is: give the ramp a see-through edge). Vanilla `LegendaryRadiationFXS01` (green) on the torso: a green glow cloud on the wall plus small moving green motes; the owner likes the motes (fits the fungus theme).
- **Not an aura:** the Glowing One's green is in the creature's skin material, not an effect shader. Fire shaders: `FireFXS01` 000303B0, `CritFireFXS` 0014237D, `CritFireCharFXS` 00145365. Dark ones: `DLC01RoboBrainShadowFXS` (opaque cloud, rejected).

### Aura: final state (2026-12-16, played, owner: "looks good")

- Purple (#aa55ff) legendary-radiation aura. Torso uses variant G (motes + dark grey/black cloud), arms, helmet and legs variant H (motes only: cloud emitter life set to 0.01). Motes are 1.5x vanilla (birth rate and particle limit; 2.5x was too much). `WEARS` in `build_whisperer.py` maps piece to variant; every piece carries an `EITM`.
- Colour: EFSH copy of vanilla `0x0022579E`, DNAM edge colour (52:55) set to AA55FF, fill and colour keys (12, 112, 116) scaled by (0.667, 0.333, 1.0); the particle nif is recoloured in `writeaura.py` with the same factors. Tinting the cloud purple made it read dark grey/black, which the owner liked.
- Ids `0x01000822` to `0x01000837` (aura EFSH/MGEF/ENCH per letter, spare SPEL `0x0100082E`). `AURA_LAB=1` on `whisperer.sh` also builds the smoke (A-D) and fire (F) tests.
- Open: whether the 900 s duration ever runs out in long play (a re-apply trigger may be needed); the unexplained yellow haze on the smoke tests was never resolved (radiation is unaffected).

### Plant glow (2026-12-16, played, owner: "looks good", plants clearly glow through the aura)

- Glowing plants: wasteland fungus stalk (emittance 0.5 in vanilla), brain fungus (1.0, green colour), Fever Blossom (0.55). Blight has no glow map. All three BGSM files are v2 with a glow map and emit on.
- `models/writeglow.py` writes `Materials/PAX/Whisperer/Glow<Name>.bgsm` with the emittance multiple times `GLOW` (default 3; `GLOW=5 build/test/whisperer.sh`). The nif's shader *name* (offset 4) is the material path, so `writewhisperer.py` swaps that string; offset 60 is the template, left alone. Layout found by diffing the three: after the six -1.0 wetness floats, the template string, anisotropic u8, emit u8, colour 3f, multiple f.
- Vanilla BGSMs extracted to `work/whisperer/plants/materials` with `baunpack` (`Fallout4 - Materials.ba2`; Fever Blossom is in the Nuka-World archives).
- Not done: per-plant multiples, colour tint.

### Bones and motes (2026-12-16, played, owner: "move as expected")

- The torso mesh is weighted to Chest (front, z 103-136), Pelvis (front below), Tank_Armor (the whole back plate, y -35 to -10, z 96-146) and Pelvis_Armor (rear low). The back plate is Tank_Armor, which moves when the wearer enters the suit: the back blight on Chest hung in mid air. Now: front waistcloth on Chest, back waistcloth and back blight on Tank_Armor (`PIECES` in `writewhisperer.py`, `SPECS` in `plants.py`). Replaces the 12-15 to-do.
- Motes: 1.5x vanilla looked right standing still but showed far too many when moving (particles spawned inside the big suit appear once it moves). `MOTES = 0.75` in `writeaura.py`. Test aura looks while moving, not only stationary.

## Function plan (2026-12-16; replaced 2026-12-17)

**History.** The set was redesigned as a quiet one: no Stealth Boy, no longer pacify range, Lining C instead of B. What was built is in the sheet.

Role: an ambusher built on dread and utility (Frenzy, pacify, stealth), not a damage dealer. Decision line in `docs/decisions.md`, 2026-12-16.

| Piece | Module | Source / status |
|---|---|---|
| Torso | Stealth Boy | vanilla `PA_X01_Torso_Misc_StealthBoy` `0x00183567` (the four frames each have one) |
| **Left arm (blocking arm)** | Block fires the **Frenzy pulse** | copy of the Nuka-World Frenzy effect; hazard or explosion on block, cooldown; block condition proven (function 569, Super T45 shield) |
| **Right arm (aiming arm, the pointer)** | Pacify and incite range, flat +10 pacify chance, Stealth Boy duration | see below |
| Helmet | open | darkvision is the fallback |
| Left / right leg | **Sleek** (faster while sneaking), **Muffled** (reduced detection), each boosted | clones of `mod_armor_Leather_Lining_LimbLeg_StealthMove` `0x00245BE5` ("Increased Movement Speed while sneaking") and `mod_armor_Leather_Lining_Limb_ReducedDetection` `0x0018E569`; values not read yet; the audio change (footsteps) is a separate, harder test |
| All six | Lining B, fixed very dark purple or green paint | see below |

### How pacify and incite work (read from the game files 2026-12-16)

- **Perks:** Wasteland Whisperer (creatures, Cha 9) and Intimidation (humans, Cha 10), three ranks each. Each rank is a perk entry point (activate) with conditions: aiming down sights (`GetInIronSights`), target below the player's level (`LevelMinusPCLevel < 0`, rank 1), distance to the player below a global, keywords and actor values on the target (`HoldupAV`, `HoldupImmuneAV`, `HoldupCommandAV`). The fragment script (`PRKF_Intimidation01_001D02B5`) casts `HoldupPacifySpell` `0x000E1A53` and sets actor values.
- **Range globals:** `holdupDistanceGlobal` `0x000F4A4F` = **1600** (pacify, ranks 1 and 3); `holdupInciteDistanceGlobal` `0x001C5051` = **600** (rank 2, incite, uses `HoldupFrenzyAV` `0x001C5050`); `holdupBreakDistanceGlobal_Ext` `0x00247251` = **3000** (the pacify breaks past it, so a longer range needs a longer break distance too).
- **The chance** is in the effect script `holdupEffectScript` (MGEF `holdupPacifyEffect` `0x000E1A52`): properties `IntimidateBase` -50, `IntimidateMult` 1.0, `MinChance` 10, `MaxChance` 75, the global `holdupPacifyChanceGlobal` `0x00249AD9` = 40, and a `getperkBonus` that checks Black Widow 2/3 and Lady Killer 2/3 (+5 / +10 via globals `0x001E3A5C/5D`; `getSex` is in the script, so probably opposite sex only). How Charisma enters the formula is **not decoded**; the owner doubts it does, so no Charisma bonus. Entry point 43 `Mod Player Intimidation` exists, no vanilla perk uses it, and nothing shows the script reads it. Not tested.
- **Not in the game files:** "Mod Pacify" (the Gemini Regalia draft's claim) is not among the entry points in xEdit's definitions.

### Right arm: the build plan

- Vanilla records are never edited. The arm carries a **hidden perk copy** (granted by a constant add-perk enchantment, as the Scrappy arms did) with a copy of the fragment script and the effect script, our own globals (for example pacify 2400, incite 900, break distance above both), and **+10 on the roll** added in the script copy.
- It is conditioned on `HasPerk` for the vanilla rank (so it grants nothing) and fires only beyond the vanilla range (so nothing double-fires). Vanilla `.pex` files are in `Fallout4 - Misc.ba2` (extracted with `baunpack`); whether the Papyrus sources ship is unchecked (see `fo4-papyrus`), otherwise decompile.
- **Stealth Boy duration:** Cloak & Dagger (`CompDeaconPerk` `0x0008530E`, Deacon's perk) is two plain entry points: +40% Stealth Boy duration (entry 0x1e, 1.4) and +20% sneak attack damage (entry 0x12, 1.2). Copy the duration entry only, bigger than 1.4; leave out the sneak damage.
- Open risks: attaching or copying the fragment script on a new perk; whether the copy's prompt clashes with the vanilla one; the level gate (rank 1) is a further dial.

### The Frenzy pulse (left arm)

- Vanilla template: `DLC04DisciplesFrenzyGrenadeExplosion` `0x0102618D` -> `DLC04DisciplesFrenzyGrenadeEffect` `0x0102618F` (a Frenzy effect with a few conditions on who it hits). The Intimidation grenade (`DLC04IntimidationGrenadeEffect` `0x01023E5E`) is a Raid-quest tracking script: do not borrow it. Calmex is a Luck chem, not a pacify.
- Build: our own explosion or hazard with the copied effect, fired by the block condition, with a cooldown; a caster is never affected, so the wearer is safe, companions are not unless limited. Needs a mist or glow flare (the aura is cosmetic only today: the legendary-radiation perk at MGEF `DATA` offset 136 is zeroed).

### Lock and paint

- **Lining B** (in game "Mk. II"; to confirm) in place of Lining A on all six pieces, every `ma_` keyword but X-01 and Material stripped, no mod slots, the vanilla mod in the Misc slot (as Pouncer, `build/bearowl.py`). The torso Misc mod is Stealth Boy.
- **Fixed paint, very dark:** our own palette and material so any paint leaves the look unchanged (the Super T45 / Cherry Bomb mechanism, `docs/sets/notes.md`). Not Onyx, not the current purple or green (too light). First round: a `PAINT=` switch on `build/test/whisperer.sh` with a dark green (about `#0b1a12`) and a dark purple (about `#1a0d26`), judged in game one build each. Lean: dark green (contrast with the purple aura; plants already glow green).

### Order of work

1. Lock and paint on the six pieces (visual, same plugin as the test mod).
2. Spike: the Frenzy pulse on block (left arm).
3. Spike: the pacify perk copy (range, break distance, +10), then the Stealth Boy duration entry.
4. Sleek and Muffled clones, values read and boosted; the footstep audio last.
5. Helmet decision; fold into main PAX; recipes (price the on-top abilities under `common.md`).

### Lock and paint round 1 (2026-12-16, built and installed, not seen in game)

- `build/test/build_whisperer.py`: Lining B in place of Lining A in each piece's default combination (torso `0x1834D4`, arms `0x1834D0`, legs `0x1834D1`, helmet `0x1834CF`), every `ma_` keyword but X-01 and Material stripped (7 keywords left per piece). The Misc slot is still the vanilla null placeholder; the Stealth Boy and the other Misc mods come with the function work.
- `models/makedark.py`: palette `PAX/Whisperer/PA_palette_dark.dds` (every vanilla palette entry squeezed into a near-black range at one hue, relative brightness kept) and `PA_X01_Dark{Arm,Leg,Body,Helmet}.bgsm`; `writewhisperer.py` and the first-person arms name them, so a vanilla paint should find nothing to swap (to check in game, as for Cherry Bomb).
- `PAINT=green` (default, hue 145, palette middle about `#06120b`) and `PAINT=purple` (hue 275): one build each. Round 1 installed: **green**. Check: the colour, whether it is too black to read the detail, that a vanilla paint at the station changes nothing, and that the recipes (one steel, Utility tab) still craft; stats should now be Lining B's.
- **Locked 2026-12-16 (owner, after seeing it in game): the dark green.** `PAINT` stays default `green`; `purple` is kept in `makedark.py` but not used. Lining B and the keyword lock came with it. Still unchecked: that a vanilla paint changes nothing, the recipes, Lining B's stats.

## Spike 1: Frenzy pulse on block (2026-12-16) - works in game
Left arm: `papyrus/PAX/WhispererPulse.psc` (timer poll of `IsBlocking`, new block while in power armor, 4 s cooldown) runs from a copy of the Medic Pump effect; the arm's one enchantment holds the aura effect and the pulse effect (`build/test/build_whisperer.py` `pulse()`). The pulse is the vanilla `DLC04DisciplesFrenzyGrenadeExplosion` (0x0002618D in `DLCNukaWorld.esm`, looked up by `GetFormFromFile`, so no extra master). Owner played it: it fires, and feral ghouls turn on each other. Not yet checked: companions, the wearer being hit, radius (vanilla 200), our own explosion copy.

Update (2026-12-16, played): the pulse has a 30 s cooldown (`Cooldown` in the script). The left arm's script also owns the aura: it plays the torso-look shader (`0x01000832`, motes and cloud) on the wearer for `AuraSeconds` (300; was 60 for testing) when the arm goes on, and each pulse restarts it; the constant per-piece aura is off (`SCRIPT_AURA` in `build_whisperer.py`). Owner confirmed the glow and motes reset on the pulse. Radius stays vanilla 200 (works when surrounded in melee); companions hit is fine. Still unchecked: the aura after a cell change or fast travel. Role: at range from stealth, pacify and intimidate easier; the pulse is the escape when rushed.

## Spike 2: the right arm's reach (2026-12-16, built and installed, not played)

- **Finding that changed the plan:** the vanilla fragments (`PRKF_Intimidation01..03`, `PRKF_WastelandWhisperer01..03`) only cast the spell on the target; they never write the range or chance. Range is a global the perk entry's condition reads; the pacify roll in `holdupEffectScript` is `randomFloat(0, 100) + perkBonus < holdupPacifyChanceGlobal` and `perkBonus` is always 0 (the script uses `==` where it means `=`), so the chance is a flat 40 and Charisma never enters. Incite chance is a script property (`FrenzyChance`), not a global, so it is not touched. No vanilla source or global is edited.
- **Built instead of the perk copy:** `papyrus/PAX/WhispererReach.psc`, on a copy of the Medic Pump effect (`0x0100083A`) in a constant enchantment (`0x0100083B`) that is the right arm's `EITM`. On equip it adds to the globals, on unequip it takes the same amount off (deltas, so another mod's change survives): pacify chance +10 (`0x00249AD9`, 40 to 50), pacify range +800 (`0x000F4A4F`, 1600 to 2400), incite range +300 (`0x001C5051`, 600 to 900), break distance +0 (`0x00247251`, 3000, already above both). A notification prints the four values (test only). It grants no perk, so the wearer needs a vanilla rank, as the plan said.
- **Check in game:** with `player.addperk 001D02B5` (Intimidation 1) or `001D248A` (Wasteland Whisperer 1), aim at a lower-level target between 1600 and 2400 units: no prompt without the arm, a prompt with it. Rank 2 (`001D02B6`) for incite at 600 to 900. Take the arm off and the notification should show 40 / 1600 / 600 / 3000 again. Unchecked: whether the prompt's range check is the global itself (read from the perk entry's conditions, not from a played test), and a save while worn then a reload.
- **Not done:** the Stealth Boy duration entry (copy of Cloak & Dagger's `0x1e` entry in a hidden perk), then Sleek and Muffled.

### Spike 2 update (2026-12-16): range dropped, chance kept

- Played: with the range globals nudged (pacify 1600 to 600, incite 600 to 300) the prompt's edge did not follow, and the check was fiddly (draw distance, no crosshair call in Papyrus, notifications queue). **Range is dropped**; the script now touches only `holdupPacifyChanceGlobal` (40). The arm's notes above about range, break distance and the distance readout are history.
- The chance lever is the global alone: the vanilla Black Widow / Lady Killer bonus is dead code (`==` for `=`), so no vanilla perk moves it. Not yet tested: built boosted (+50, a 90% roll) to see it in a few tries; the real value is +10. Incite's chance is a script property, not a global, so the arm does not change it.
- **Played (2026-12-16):** with the arm off the global read 0 in the test profile (pacify never worked, 7 tries) and 50 with the arm on (worked on the second try); the same read on the `assaultron-armor` profile (no Whisperer test mod) was **40**, the vanilla value. The 0 was drift from our own earlier builds (deltas added and taken off across reinstalls). The script now sets absolute values: 40 + 10 on equip, 40 on unequip, which also heals a drifted save. A perk cannot do this (the vanilla Black Widow / Lady Killer bonus is dead code), so the global is the lever. Check: `getglobalvalue 00249AD9` (works in the console).
- **Prior art read (2026-12-16, Pacify Overhaul and Perfect Pacify from Nexus; read only, nothing kept):** Overhaul replaces `holdupeffectscript` with its own formula (-50 + level and Charisma difference + hurt-target and undetected bonuses, clamped 10 to 75) and ignores the global, so the arm would do nothing with it. Perfect Pacify overrides the globals (chance 50, range 3200) and replaces the roll's script too (formula not decoded). Both confirm that a perk cannot add to the roll. The vanilla distance condition is `GetDistance <= holdupDistanceGlobal`, so the range dial is real: our range test ran on globals the earlier builds had drifted, so it may have been invalid (dropped anyway). The script now remembers the value on equip, adds 10, and restores it on unequip (compatible with Perfect Pacify; the absolute 40 / 50 version would have lowered its 50).

## Crafting recipes (locked by the owner 2026-12-17; not built yet: they go in with the fold into main PAX, since fever blossom is a Nuka-World item and the test plugin has one master)

Each recipe uses up the matching vanilla X-01 piece, then adds (all on the PAX tab, no SPECIAL cost; SPECIAL costs live on the advanced training):
- **Lining C** (upgrade from Lining A, which costs nothing): torso 8 aluminum, 8 adhesive, 6 ceramic, 4 circuitry, 4 rubber, 4 nuclear material; every other piece 6 aluminum, 6 adhesive, 5 ceramic, 3 circuitry, 3 rubber.
- **Shadowed** (vanilla gives it on one tier per type only: leather 3B, combat 1B, metal 2B; we use **metal 2B**): torso 21 steel, 18 rubber, 12 cloth, 6 adhesive (`0x184006`); arms and legs 6 steel, 6 rubber, 6 cloth, 3 adhesive (`0x18401F`, `0x184016`); helmet 2 steel, 1 rubber, 1 cloth, 1 adhesive (`0x2267E6`).
- **Muffled** (vanilla limb mod `0x18E569`, same cost on every piece, including torso and helmet): 7 rubber, 5 cloth, 6 adhesive.
- **Sleek** (legs only, `0x245BE5`): 8 adhesive, 10 rubber, 5 fiberglass, 4 oil.
- **Grenade ingredients**, the Disciples Frenzy grenade (2 adhesive, 2 aluminum, 1 springs, 3 fever blossom, 1 antifreeze, 1 dirty water) and the Intimidate grenade (4 adhesive, 2 aluminum, 1 springs, 4 fever blossom) added up and split: torso 2 adhesive, 1 aluminum, 1 fever blossom; helmet 1 adhesive, 1 springs, 2 fever blossom; left arm 1 adhesive, 1 aluminum, 1 fever blossom, 1 antifreeze; right arm 1 adhesive, 1 aluminum, 1 fever blossom (dirty water dropped 2026-12-17: it only exists in survival mode); left leg 1 adhesive, 1 springs, 1 fever blossom; right leg 1 aluminum, 1 fever blossom. (Nuka-World ids: fever blossom is `0x0101CD24` in the main plugin, where Nuka-World is the second master; the grenade recipes are gated by quest stages, not perks, and we copy only the ingredients.)
- **Perks:** torso, arms and legs Science 1 and Armorer 4 (the Armorer 1 to 3 ranks come with it); helmet Science 1 and Armorer 2.

Totals per piece (X-01 piece plus): torso 29 rubber, 22 adhesive, 21 steel, 17 cloth, 9 aluminum, 6 ceramic, 4 circuitry, 4 nuclear material, 1 fever blossom; helmet 14 adhesive, 11 rubber, 6 aluminum, 6 cloth, 5 ceramic, 3 circuitry, 2 steel, 2 fever blossom, 1 springs; each arm 16 rubber, 16 adhesive, 11 cloth, 7 aluminum, 6 steel, 5 ceramic, 3 circuitry, 1 fever blossom and, on the left arm only, 1 antifreeze; each leg about 26 rubber, 23 to 24 adhesive, 11 cloth, 6 to 7 aluminum, 6 steel, 5 ceramic, 5 fiberglass, 4 oil, 3 circuitry, 1 fever blossom (left also 1 springs). Whole set: 124 rubber, 115 adhesive, 67 cloth, 47 steel, 42 aluminum, 31 ceramic, 19 circuitry, 10 fiberglass, 8 oil, 7 fever blossom, 4 nuclear material, 2 springs, 1 antifreeze. Owner: "pricey but ok; it does some fun things you can't easily do otherwise."

Names (2026-12-17): the pieces are "Dark Whisperer Torso / Helmet / Left Arm / Right Arm / Left Leg / Right Leg" (no "(test)"); `PAXWhispNaming` (`0x04000846`) makes "X-01" and Lining C's "X-01 Mk. III" read as "Dark Whisperer". Test-plugin ids moved from `0x01…` to `0x02…` when Nuka-World became the second master.

# From the roadmap (moved here word for word, 2026-12-23)

History and findings. Where it disagrees with [`sheet.md`](sheet.md), the sheet is right.

### Bone / Horror / Glowing (owner, 2026-12-10 as the X-01 theme; back on the X-01 since 2026-12-15; it was "maybe the T-60" on 2026-12-13, when the X-01 went to Pack Pouncer)
- One suit that folds the Dunwich and Pickman horror idea and the Children of Atom into a **glowing, feral, bone-covered** look: **glowing cracks** (if we can work it out), **vines**, bones.
- **Name (owner, 2026-12-10): leaning to *Dark Whisperer* or *Wandering Star*; not final.** Earlier candidates dropped for now: *Starry Wisdom*, *The Whateley*, *Pickman's Model*.
- **Bone sources (read from record names and model paths, 2026-12-10; no model opened, sizes unchecked):**
  - Base game junk items (`Fallout4.esm` `MISC`): skull, upper skull, skull fragments x6, rib cage (x2) and rib cage with pelvis, spine, pelvis, femur (plus snapped x2), tibia, arms, legs, hands and feet (left and right), Brahmin skull.
  - Base game statics, same parts as `Bones...Static` (`setdressing/skeletons/`), plus `armyskeleton01`.
  - Beached whale carcass (`setdressing/whale/whalebeached01`, `02`).
  - Far Harbor whale bones (`DLCCoast.esm`, `dlc03/setdressing/whalebones/`): skull, left and right **tusks** (shoulder or back spikes), left and right fins, four vertebrae, a collapsed rib pile.
  - Far Harbor Children of Atom skull bowls (`dlc03/setdressing/childrenofatom/`, three variants).
- **Vine sources:** `BlastedForestVines...` (base game; Nuka-World adds more clusters, corners and hanging vines), `Briar_Vines` (Nuka-World), roots and brambles (base game and Far Harbor). Not opened; whether they can be skinned to a suit is unknown.
- **Glowing cracks:** the Assaultron suit proved emissive glow in game (Alexandria `fo4-palette-and-glow`): a surface glow set in the material, with a glow map to limit it to chosen parts (the cracks). A glow does not light its surroundings. A separate effect-shape halo is the fallback. Not tried on this suit.
- **Balance pass decision (owner, 2026-12-22, planning only): the Dark Whisperer stays exactly as built; the only change is the tether rule** (see "Balance pass: the tether rule"). Nothing moves: the pulse stays on the left arm, Emergency Protocols and slow time stay on the torso, the roar on the helmet, pacify on the right arm, Sleek on the legs. Why: the rule already stops anyone wearing a Whisperer arm, helmet or leg on another set, and the set's one-job-per-piece spread keeps the torso from piling up. To do when built: a marker keyword on the torso, a condition on the quiet set (arms, helmet, legs), Sleek, the pulse, the roar and pacify; "Needs the Dark Whisperer torso." added to those descriptions in `docs/whisperer/text.md`. Still open, none urgent: tune the pulse (vanilla grenade radius about 200 units, 30 s) against the roar (600 units, 20 s); the torso's +60 health quirk (Lining C); whether Lining C is the right tier.
- **Brainstorm 2026-12-13 (owner, chat; nothing built, nothing checked in the game files yet):**
  - **Role:** an ambusher built on terror and obscured vision, **not** invisibility (not a Stealth Boy or chameleon). Keeps it apart from the Super T45 (social disguise) and the Sapper (quiet, tool-based).
  - **Mist, two layers:** (1) an **always-on mist** around the suit, cosmetic first; whether a looping effect can be attached to a suit is unchecked (Cherry Bomb's lights show attached effects work); (2) a **pulse**, like a Glowing One's radiation burst (the owner's reference, unchecked), fired **on block**, with the mist flaring. The glowing cracks dim while sneaking and flare on block or pulse.
  - **Pulse build (idea):** a Hazard record (lifetime, radius, interval, a spell on every actor in range; the caster is never affected, so the wearer is safe but companions are not unless limited). Start from the Robobrain smoke claw: explosion `DLC01SmokeBombExplosionNoVatsBlock`, hazard spell `DLC01SmokeBombHazardSpell` (vanilla effect is poison damage; we would swap in our own effect and a mist look). A cooldown stops block-spamming.
  - **Pulse effect (owner pick): Frenzy**, enemies attack each other. The effect type is unconfirmed in the game files; fear (flee) and calm were the alternatives. Whether the pulse also warps the wearer's screen as a cost is open. It must work in combat (owner).
  - **Block trigger:** the blocking condition is proven (the Super T45 shield perk, function 569); the owner says Scrappy fires on block too.
  - **Chest aura:** the owner liked a **radiation damage aura on the chest** (a robot's, in place of the Tesla aura; which robot is not yet identified) but prefers the hallucinogen. Whether it ships alongside or is dropped is open.
  - **Dark, quiet:** a bonus in low light or darkness (a light-level condition is unchecked; study the vanilla Night Person perk), **darkvision on the helmet**, and **quiet** footsteps. The Sapper also has quiet legs, so differ in strength or kind.
  - **Charisma (owner):** a boost to Intimidation and related Charisma perks (Intimidation, Wasteland Whisperer). Lean: **+1 Charisma per piece**, the Super T45's +1 Strength pattern; it also moves barter prices and dialogue checks. A narrower intimidation-only bonus is the alternative, feasibility unknown. Price it under the cost rules in `common.md`.
  - **Function plan (owner, 2026-12-16): supersedes the Charisma and darkvision leanings above.** Left arm (blocking): Frenzy pulse on block. Right arm (aiming): longer pacify and incite range, +10 pacify chance, Stealth Boy duration. Torso: vanilla Stealth Boy. Legs: Sleek and Muffled, boosted. No Charisma. Lining B, fixed very dark paint. Detail: `whisperer/notes.md`, "Function plan".
  - **Name:** *Dark Whisperer* fits the Wasteland Whisperer perk; still not final.
  - **Open spikes this adds:** find the mist visual in the game files; copy the smoke hazard and give it the frenzy effect; a light-level condition; whether a looping mist attaches to a suit.
- Why X-01: the sleek frame gives the biggest contrast with the other four, and the glow is already proven.
- Needs: Far Harbor (whale bones, skull bowls); Nuka-World if its vines are used.

## Our own punch effects (built and played 2026-12-30, then retired)
Black Goat's arms had a bleed of our own (4 a second, 8 on the mad) and a poison. The owner chose vanilla's mods instead: four punching limbs are more than enough. The code is `punches()` in `build/whisperer.py` at commit `6b3b512`. For a later suit:

- **Only one spell lands per hit.** With a perk and a spell for each arm, only the poison landed. Put every effect in one spell and let each ask which arm is worn: condition 214 (HasMagicEffect), run on the one who punches.
- **More damage on the mad works:** the same condition for the frenzy effect `0x000E98E2`, run on the one who is hit.
- **The damage effect of vanilla's X-01 bleed stacks** (`0x0024848D`); the poison legendary's restarts instead. Ferals resist poison (200).
- **Very Hard halves the damage** you do, bleeds too. `PAX:BleedReadout` shows what an enemy loses each second.
- **A save keeps a piece's old worn enchantment:** take the piece off and put it on again after a change.

## An explosion's two radii (2026-12-30)
In an `EXPL` record's `DATA`, offset 36 is the blast's reach and offset 40 is how far its screen effect is felt. Read from vanilla: the frag grenade has 500 and 1000, and the Yao Guai roar's screen-only blast has 0 and 512. We set only offset 40 until this day, so the fear roar (meant 600) and the first madness (meant 300) both reached the frenzy grenade's 200.
