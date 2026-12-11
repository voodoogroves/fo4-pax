# PAX roadmap (draft, 2026-12-09)

**Draft sort, not decisions.** Built from every note in `docs/`; the owner's calls are in `Rhodes/docs/decisions.md`. Current state is in [`handoff.md`](handoff.md).

## Targets (owner, 2026-12-09, conversation; not yet logged)

- **1.0:** some number of frames and options, the training and the tapes, **with all DLC required**. Room for grace on the exact count.
- The base-game frames are Raider, T-45, T-51, T-60 and X-01 (read from `Fallout4.esm`, 2026-12-09).
- **Post-1.0:** other frames and the future ideas.
- Builds in between are **internal** (0.x), never published.

## A. Frames and frame-specific ideas

A DLC or CC plugin named under "Needs" becomes a requirement. The Needs lines come from the notes and are not audited.

### Raider (Scrappy Raider)
- State: built and played. Six pieces, torso shotgun volley, arm effects.
- Ideas on file: claws (Kremvh's Tooth, Tessa's Fist arm swap), brick ram arm, "durability over protection" balance.
- Open: the Raider list in the log.
- Needs: handmade shotgun CC (build); Nuka-World (the Overboss link, weakest entry).

### T-45 (Super T45)
- State: built and played. Six pieces, shield, +1 STR each, full-set disguise.
- Planned, nothing built: disguise voice lines.
- Left out: wolf hood, bear arm.
- Needs: Far Harbor textures (cowl); Scorched Sierra CC only if its arm is used.

### T-51: Railroad (owner, 2026-12-10: "could work"; the engineer set)
- Why: the game gives only the T-51 a Railroad paint (`PA_T51_Material_Railroad`, `Fallout4.esm`). The Railroad is the Commonwealth's hiding network and Paxton is in hiding, so this is the suit he kept ready to run in.
- Look ideas: signal lantern, dead-drop pouches, a tinker's tool rack, the crane arms folded to look like a mechanic's rig.
- Perk idea: quiet and tidy (sneak noise, or a lock helper; Suit Lockpick fits here). Not decided.
- Caveat: the Railroad is a faction, though an off-center one. Alternative with no faction: a dockside rigger (chain, buoy, cleat).
- Crane arms and motion: see "Animation" in section B.
- Also on file: the Nuka-World T-51 ideas (Nuka radiation helmet mod, "Liquid Diet", Mr. Frosty propellers, Nuka boost). Not folded into this theme; see Post-1.0.
- Needs: nothing known beyond base game; not audited.

### T-60: Atom Cats and more (owner, 2026-12-10: "hold that")
- Why: the game gives only the T-60 an Atom Cats paint (`PA_T60_Material_AtomCat`). The Atom Cats are the greaser hot-rod gang.
- Direction: lean into the hot rod, not just fins: **extra exhausts and coolant vents**, chrome, flames, bottle caps.
- Perk idea: something that suits a loud hot rod (engine rev on sprint, a small speed boost out of combat). Not decided.
- No cat head or mascot head in FO4 as far as we know (the owner remembers one in Fallout 76); a custom one would be our own model.
- Hot Rod paints (`PA_Material_HotRod01` to `03`) work on every frame.
- The robot and Tesla ideas stay on file for later: Tesla shield (block and reflect shock), arcing Assaultron blades, back Tesla array or lobber, Tessa's Fist swap at the station, Suit Intrusion helmet (Automatron).
- Needs: base game for the hot rod look.

### X-01: glowing, feral, horror, bones (owner, 2026-12-10: locked as the X-01 theme)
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
- Why X-01: the sleek frame gives the biggest contrast with the other four, and the glow is already proven.
- Needs: Far Harbor (whale bones, skull bowls); Nuka-World if its vines are used.

### Post-1.0 frames
- Warmonger Assaultron plates (dropped from the first release 12-03).
- Hellfire, Ultracite, Excavator, Nuka-World T-51 (DLC each).
- **Pack Bear-Owl** on the Raider chassis: see the next section (replaces the earlier Pack X-01 idea).
- Second variants on a shared chassis are fine (owner, 2026-12-10: "we can reuse a chassis").
- Overboss, Hellfire, X-02: judged "strong enough already" (11-27).
- Own project: slim skin-tight Assaultron-style frame (needs a new frame model and skeleton).

### Pack Bear-Owl (owner, 2026-12-10; second suit on the Raider chassis; working name; post-1.0)
- Idea: a Nuka-World Pack suit, bright and silly, a bear-and-owl mix (a play on the D&D owlbear). The name "Owlbear" is D&D's, so a published mod should use its own name.
- Layout (owner): **fur** on the forearms, top of the upper arms, back and legs; **feathers** on the chest and hanging off the bottom of the upper arms, "not a small amount"; **claws** on each arm; **bonus to punching damage**.
- **Feather source (read and rendered 2026-12-10):** `DLC04_Armor_Pack_UltraLight_Torso_02` is the feather necklace: a collar of 324 triangles and 16 flat leaf-shaped feather cards of 15 to 16 triangles each (model `DLC04/Armor/Pack/DLC04_ZooGang_UltraLightChest_02_M.nif`). Cheap to copy, scale and re-skin; they share the Pack body atlas, so a bright look needs our own material and texture (untested).
- The other Pack necklace (`..._Torso_MasonsNecklace`, Chest_04) is a ring of chunky bone or tooth spikes, not feathers.
- **Head sources (rendered, flat-colored):** the Pack **bird mask** (`DLC04_ZooGang_Mask02`; a crest of the same feather cards, round eyes and a beak-like nose; probably the "raven helmet", not confirmed); the **bear mascot** helmet (`DN028_Armor_Bear_Mascot`, base game, cartoon bear); the Pack stag mask (`Mask01`), bull horns (`MaskHat02`, `Hat`), jaguar, buffalo and elephant helmets.
- **Fur sources:** the Far Harbor bear hat texture (`dlc03/armor/erikson/bearhat_d`), the mutated wolf textures (grey, tan, white, red; Far Harbor), and the yao guai textures (base game; not opened). The skinned "hide" textures are leather, not fur. All are UV atlases for their own models, so a patch would be cropped into our own texture at build time (not tried).
- **Furry pants:** the Nuka-World Wildman outfit (`DLC04_Unqiue_Clothes_WildmanOutfit`) is the lead, plus the Pack light-armor legs; neither opened.
- Claws: our own claw work (`placeclaw.py`, `writeclaw.py`) and the claw perk pattern.
- Risks: the feather cards on a power armor arm are untested; fur is panels and cowls, not true fur; our own owl face is not needed if the bird mask works.
- Study meshes and renders: `work/pack-study/`, `work/renders/pack-study/` (git-ignored).

### To settle
- The X-01 name: Dark Whisperer or Wandering Star.
- T-51: the perk, and whether to avoid the faction (Railroad vs dockside rigger).
- T-60: the hot rod perk; the Tesla ideas wait.
- Children of Atom is folded into the X-01 (owner, 2026-12-10), so the T-60 does not carry it.
- Post-1.0 list: the Pack X-01 variant and the second variants on shared chassis.

## B. Mechanics and non-frame things

### In 1.0 as scoped (2026-12-03)
- Master PAX holotape (terminal menu): design only; test tape built, result not recorded.
- Tapes and the discovery mechanism: mechanism proven in a test mod; set tapes not built.
- PAX recipe tab at the chemistry station: in `main`, played.
- Training: Stability Compensators x2, Crushing Blows, Servo Control x2, armor wear x2. Designed; wear method untested.
- Training helmet: model done, not in PAX.
- SPECIAL-cost mechanism: designed; perk-point test done 11-25.
- Paxton lore and the "About this mod" entry: locked, in the notes.

### Designed or sketched, not in 1.0
- Guard stance (Roll with the Punches): waits for a later phase (12-03).
- Suit Lockpick and Locksmith, Suit Intrusion, Fire Suppression: cut from release one. Intrusion is a helmet module for T-60 and X-01 only.
- Actuator Overclock (+1 STR per rank, up to 4): locked design, cut from release one.
- Overclocks and failsafes (Gemini draft: Mr. Handy thrusters, Overdrive Surge, Cryo dump, and others): unverified, mostly needs script.
- Sensor toggles (Low-Light Optics, Deep-Scan): unverified.
- Secondary weapons (shoulder launchers, grenade-slot launcher in the jetpack slot): read, nothing built; leans on X-01 and CC 40mm ammo.
- Companion support (Squad Ballistic Sync, Point-Defense Tesla): unconfirmed.
- Repair bot BARB1E: design and samples read, not built.
- Station-slot arm swap (keep tier on upgrade): spike built, result in game 11-27.

### Future options (12-02, not core)
- Turret mine.
- Auto-firing device.
- Mounted guns.
- Animations in power armor.
- Slim frame (above).

### Animation (owner question, 2026-12-10; read from notes, mostly untested)
- Animation stored in the model (scrolling texture, flicker, glow) copies with the shape and runs on armor: proven in game on the Assaultron suit.
- Parts skinned to the suit's bones swing with them but are rigid (crane arms on the forearm).
- Looping motion inside the model (a spinning fan or bobbing arm) might run on armor: untested, worth one cheap test.
- Reactive motion (a crane that extends on an action) needs animations for the power armor skeleton: post-1.0 at the earliest.

## Working notes

- Where a mechanic feeds a frame it is named in both places: Suit Intrusion (T-60, X-01), launcher (X-01), Liquid Diet (T-51).
- Older notes disagree on suit themes; `common.md` "Suit themes" is the oldest table, "Newer (2026-11-29)" replaces it.
