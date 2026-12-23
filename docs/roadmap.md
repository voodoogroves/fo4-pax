# PAX roadmap (draft, updated 2026-12-15)

**Draft sort, not decisions.** Built from every note in `docs/`; the owner's calls are in [`decisions.md`](decisions.md). Current state is in [`handoff.md`](handoff.md).

## Targets (owner, 2026-12-09, conversation; not yet logged)

- **1.0:** some number of frames and options, the training and the tapes, **with all DLC required**. Room for grace on the exact count.
- The base-game frames are Raider, T-45, T-51, T-60 and X-01 (read from `Fallout4.esm`, 2026-12-09).
- **Post-1.0:** other frames and the future ideas.
- Builds in between are **internal** (0.x), never published.

## 1.0 in five parts (owner, 2026-12-13; no set order, the owner picks)

Start a session by naming one part. Details are in the sections below and the area notes.

1. **Built and played sets (done):** Scrappy Raider (Raider), Super T45 (T-45), **Cherry Bomb (T-51; the Atom Cats / hot rod set, moved off the T-60 because the T-51's shoulders and look suit it better)** and **Pack Pouncer (X-01; Nuka-World Pack)**.
2. **Two themed sets still to build:**
   - **Railroad Engineer / Sapper** (the old T-51 tool-rig idea): strapped tools like the Operator legs, swan-neck crane or Mr. Handy arms, the Railroad paint. First step: pick the chassis (see "To settle"), then render the Mr. Handy hand pieces (`mrhandy.nif`, `Arms:0` and `Arms:1`) for a blade and a pincer. The tool bonus waits for spike 1.
   - **Two T-60 sentry suits** (owner, 2026-12-15): **the Berserker T-60 (Wasteland plates and spikes, melee-kill war cry and resistance) is built, installed and played 2026-12-20 (`berserker/notes.md`)**; **Sentry is built and played, in game as "Bulwark T60" (2026-12-19; recipes, locked mods, Bulwark block taunt, fixed hazard-orange paint, bright headlamp; `sentry/notes.md`)**. The second suit: **Sentry** (defense-first, sentry bot armor layered on the T-60, a sewer cover shield) and **Star Sentry / Vault Sentry / Cavalier** (the same idea from the Nuka-World sentry). See "T-60 sentry suits" in section A.
  - **Before release:** set `Test = false` in `papyrus/PAX/BerserkerRoar.psc` (the on-screen test messages), then rebuild.
   - **Bone / Horror / Glowing** (the old X-01 horror theme: bone, glowing cracks, vines, Children of Atom; chassis: the X-01 again, pivoted back from the T-60 on 2026-12-15; the test build `Dark Whisperer` is in progress, see the handoff): first step: one Far Harbor whale tusk fitted to a shoulder with a bone material, then one glowing crack (spike 4).
3. **Holotapes and the master tape, to learn the recipes:** the master PAX tape (design in `lore/notes.md`), the discovery mechanism (proven in a test mod) and one tape per set. The training menu tape from 12-03 has no recorded result: ask whether it was played.
4. **The training concept:** the advanced training and its helmet (Stability Compensators x2, Crushing Blows, Servo Control x2, armor wear x2; design in `perks/notes.md`; the wear method is untested; the helmet model is done and not in PAX).
5. **Tweaks on the Super T45:** the disguise voice lines (plan in `sets/notes.md`), the "PAX disguise" test messages to trim, and the unchecked items on the handoff's Open list.

**Spikes (cheap tests, each settles one risk):**
1. Tool-only perk matching: check the offline Creation Kit wiki, then a throwaway perk with a weapon-tab condition. Blocks the Railroad tool bonus.
2. ~~Feather cards on a power armor mesh~~ done (Pack Pouncer).
3. A looping animation inside a model running on armor (a spinning fan or bobbing arm). Informs the crane arms.
4. A glow map giving cracks on a suit. Blocks the Bone / Horror look. (Cherry Bomb's lights glow but cast no light; cracks are untried.)
5. Vines skinned to a suit: check one vine model for skinning. Blocks the vines.

## Balance pass: the tether rule (owner, 2026-12-22; planning only, nothing built; logged in `decisions.md`)

**Rule.** Every set's torso is its root. An effect is **native** if it is a vanilla power armor mod on a frame and slot it can already go on. Native effects run free, so mixing them across sets is allowed and fun. Everything else is **tethered**: it works only while its own set's torso is worn. That covers a mod cloned or moved onto another slot, a non-power-armor effect on armor (Shadowed, Muffled, Sleek, Braced, Dense, Padded, Pneumatic, Emergency Protocols off its torso), a mod from another frame, and every custom effect (scripts, perks, our own enchantments), on a limb or the helmet. What the torso itself hosts is never tethered. Optional on top: the very best effect of a set (the Super T45 disguise) can also need all six pieces.

**Why (owner's reasoning).** Moving and stacking abilities is part of the fun, and weird combinations are welcome. What we avoid is the Frankenstein build: crafting every set and wearing the best leg, the best right arm, the best left arm, the best helmet of each, so that no set's identity means anything. Tying non-native effects to the set's torso means a borrowed or custom effect is useful in its own set and dead weight in another, with no per-piece rules to remember. Signature effects sit on the torso and helmet for the same reason, and the helmet's depends on its torso, so a "torso A plus helmet B" pair gets only A's signature.

**How it is built (to prove, not yet tried).**
- Each set's torso gets a marker keyword. A tethered effect carries one condition: `WornHasKeyword` for that marker (the condition is verified in game on perk entries, `fo4-perks-and-damage`; on enchantment effects the notes say it works, `fo4-armor-and-clothing`; we have not used it on a worn effect of ours).
- A mod's own properties cannot carry a condition, so a tethered effect has to be an effect on a worn enchantment, not a property of a mod in a slot. Pouncer's hidden bundle (`locked_enchantment` in `build/bearowl.py`) is the pattern. Risk: copied effects read 0 in game before (Cherry Bomb round 1, the Whisperer's shared effects, 2026-12-17), so probe one piece first.
- The build finds "moved" by comparing a mod's target keywords (`MNAM`) with the piece it sits on. Sensor: the build prints every moved or custom effect with its condition and fails when one has none.
- A dead effect should say why: add "Needs the <set> torso." to the descriptions.
- Saves keep old effects on pieces already crafted; test on a clean save.

**Per-set audit (from the build scripts, 2026-12-22; "check" means I did not confirm which frame a vanilla mod belongs to).**

| Set | Tethered under the rule | Free |
|---|---|---|
| Super T45 | left arm Braced; +1 STR on the five non-torso pieces (decide: tether or exception); disguise on the helmet (also needs all six) | torso shield perk (root) |
| Scrappy | Brick Ram (armor ignore on punches); helmet Optimized Bracers | torso volley (root); Hydraulic and Rusty Knuckles on Raider arms, Calibrated Shocks on Raider legs, headlamp (native; check) |
| Cherry Bomb | arm Kinetic Servos and helmet Optimized Servos (non-standard slots; tethered even as standard mods); an OMOD rework | Overdrive Servos on legs; the new torso launcher (root); Kinetic Dynamo if kept |
| Pack Pouncer (owner 2026-12-22, option B) | the second arm mods in the hidden bundle (Rusty Knuckles right, Optimized Bracers left) | Hydraulic Bracers, Kinetic Dynamo, jetpack, Explosive Vent, Detect Life (all native X-01) |
| Dark Whisperer (unchanged, owner 2026-12-22) | Shadowed and Muffled on the five non-torso pieces; Sleek on the legs; pulse (left arm); pacify (right arm); roar (helmet) | Emergency Protocols, slow time, aura (torso, root) |
| Bulwark | Braced (left arm), Pneumatic (legs), Padded (helmet); taunt (helmet) | Medic Pump, Dense (torso); Optimized Bracers on the T-60 arm (native) |
| Berserker | Dense and Padded (legs); war cry (helmet) | Welded Rebar (torso); Optimized Servos on T-60 arms (native); red lamp |
| Sapper, Pharos, Nuka sentry | not built: design every limb and helmet effect under the rule from the start | |

Open: lining tiers on shared frames still let a player pick the best lining (X-01: Pouncer D against Whisperer C; T-60: Bulwark and Berserker are both F). A vanilla lining cannot be tethered; either match the tier per frame or leave it.

### Balance pass: open items settled (owner, 2026-12-22, planning only)
- **Super T45 +1 STR on the arms, legs and helmet: tethered** to the Super torso (it is a custom effect on a limb). The torso's own +1 STR is free.
- **Lining tiers on shared frames: differ by role, not matched.** Both T-60 sets are strong combat sets and stay at Lining F. The Dark Whisperer stays at C (fine as a utility set). **The Pack Pouncer may need a boost** (it is on D); to look at when we tune numbers.
- **Scrappy:** Brick Ram and the helmet Optimized Bracers are tethered to the Scrappy torso. Its numbers: about 1750 HP (torso 500, helmet 250, four limbs 250, all seen in game; health is 4x vanilla, an ablative layer of scrap) but only 620 DR and 250 ER (vanilla Raider). That is the lowest protection of any set, and the owner expects it: it is still raider armor and the weakest set. No change.
- **Super T45 blocking:** measure Braced first, then back off the shield perk. The set's identity is the +1 STR (a super mutant analog), so the blocking can be weaker.
- **Disguise test values** (20 s quiet, on-screen messages): settle before release.
- **Cherry Bomb launcher probe:** needs testing; the shells can hurt the player, so the player will have to be careful (friendly fire stays).
- **Tether proof and the build check:** agreed (probe a condition on a worn enchantment effect, then the sensor that fails on an untethered moved effect).
- **Text: externalize all of it.** Every set's names and descriptions live in `docs/<set>/text.md` and the build reads them; Super T45 has none yet, so it needs one. Tethered effects say "Needs the <set> torso."

## A. Frames and frame-specific ideas

A DLC or CC plugin named under "Needs" becomes a requirement. The Needs lines come from the notes and are not audited.

### Raider (Scrappy Raider)
- State: built and played. Six pieces, torso shotgun volley, arm effects.
- Ideas on file: claws (Kremvh's Tooth, Tessa's Fist arm swap), brick ram arm, "durability over protection" balance. **Arm blades as unarmed-type fist weapons so the suit keeps the unarmed block animation (owner, 2026-12-19): see `attachments/notes.md`, last section.**
- Open: the Raider list in the log.
- Needs: handmade shotgun CC (build); Nuka-World (the Overboss link, weakest entry).

### T-45 (Super T45)
- State: built and played. Six pieces, shield, +1 STR each, full-set disguise.
- Planned, nothing built: disguise voice lines.
- Left out: wolf hood, bear arm.
- Needs: Far Harbor textures (cowl); Scorched Sierra CC only if its arm is used.
- **Balance pass plan (owner, 2026-12-22, planning only, nothing built; not yet logged).** Rule for the pass: the strong unique effects move to the torso or helmet; "mod" in the owner's shorthand means a special ability, a vanilla mod or a custom enchantment. Super T45 plan:
  - **Lock all six pieces** the Cherry Bomb way (strip every `ma_` keyword but T-45 and Material, no slots), **Lining C** fixed (+40 DR / ER a piece; full set about 740 / 550, from 500 / 310 at Lining A). Strength stays the one effect on the arms, legs and helmet (+1 each; owner is happy with that). Lost by locking: the Motion-Assist Servos option (+2 STR).
  - **Left arm:** Braced lining (own copy "Lining C, Braced", the Bulwark pattern in `build/sentry.py` `LINING_PLUS`) in place of the shield perk. **Torso:** gets the shield perk (while blocking: explosions x0.5, all damage x0.8) plus +1 STR. **Helmet:** the disguise (see below) plus +1 STR.
  - **Braced, read from the game files (2026-12-22):** vanilla `mod_armor_Universal_Lining_LimbArm_BetterBlocking` `0x1833A0` (the metal version is `0x194093`): enchantment `enchArmorBlockMod` with one effect, `ArmorBlockModEffect` `0x18330F`, magnitude 25; an actor value `0x18330E` set to 15; two float properties (0.25 and 0.2, same as the Lining F pair slot). Not measured in game: what 25 means in percent of blocked damage. Bulwark's left arm already uses it (Lining F plus these entries).
  - **Stacking risk:** the shield perk alone took a grenade to 0 while blocking (2026-12-01 test), so Braced on the arm plus the perk on the torso may be too much. Plan: measure Braced on the Bulwark arm first (block a known hit with and without), then trim the perk (all-damage x0.8, explosions x0.5) if needed.
  - **Disguise, how it works now (read 2026-12-22):** `PAX:SuperPiece` runs from an effect on every piece's enchantment and counts worn pieces in the global `0x8EE`; at six it adds the ability (`PAX:SuperDisguise`, spell `0x8EC`) and below six removes it. So the ability is already a full-set bonus, not tied to a piece. Helmet options were A (leave), B (helmet alone grants it), C; **owner chose C (2026-12-22):** keep the counter on all six but let only the helmet's effect add and remove the ability, so it needs the set and reads as the helmet's. Test values to settle before release: 20 s quiet time, the on-screen "PAX disguise" messages.
  - **Build work this implies (later):** the Super pieces are made with the older pattern (vanilla default combination, model mod swapped, `super_arm`/`SUPER_PIECES` in `build_plugin.py`); the lock needs the Cherry Bomb `piece()` pattern or an equivalent. Lining C and Braced costs go in the recipes (two perk checks at most). Names and text move to a new `docs/super/text.md` the build reads. Ids stay (never renumber); pieces already crafted keep old effects until crafted again, so test on a clean save.
  - **Still open from before:** paint leaves the green alone (stripping the mod keywords may settle it); companion hits on the disguise; save and reload with all six pieces.

### Railroad Engineer / Sapper (owner, 2026-12-10; on a second T-51 since 2026-12-13, Cherry Bomb has the first)
- Why: the game gives only the T-51 a Railroad paint (`PA_T51_Material_Railroad`, `Fallout4.esm`). The Railroad is the Commonwealth's hiding network and Paxton is in hiding, so this is the suit he kept ready to run in. The Railway Rifle is the Railroad's own spike gun.
- **Idea (owner):** a bonus to certain equipment only: tools. Nail guns, Railway Rifles, saw blade launchers, hammers, wrenches, tire irons.
- **Look (owner):** tools mounted on the armor in a usable way, **not haphazard like Scrappy**: strapped, looped and pouched like the Nuka-World **Operator** leg armor. Plus **two gantry/crane arms** like the ones on the Automatron robot workbench.
- **Tool weapons in the game:**
  - Base game player weapons: Pipe Wrench, Tire Iron, Lead Pipe, Sledgehammer, Anchor Hammer, Ripper, Railway Rifle, the pipe guns.
  - Creation Club `ccsbjfo4003-grenade.esl` (the grenade pack; the owner's "makeshift weapon pack", name not confirmed): **Nailgun**, **Saw Blade Launcher**, Pipe Grenade Launcher, Baseball Launcher, Piggy Bank Bomb and Mine, Chinese Grenade Launcher.
  - Robot-arm weapons only (nail guns and saws on Protectron, Handy and Gutsy bots): not player weapons.
  - Not the CC "Scavenger" pack (`ccrpsfo4001-scavenger.esl`): that is armor, a 12.7mm rifle and batons.
- **Bonus mechanism (open):** a perk entry with a weapon-tab condition. Keyword conditions are proven (`fo4-perks-and-damage`), but there is no "tool" keyword; the known keywords are broad (one-handed melee, two-handed melee, unarmed) and would include swords and bats. How to match specific weapons is unconfirmed; check the offline Creation Kit wiki, then test with a throwaway perk. Editing vanilla weapons to add a keyword is ruled out.
- **Strapped tools (rendered 2026-12-10):** the Operator light-armor legs (`meshes/dlc04/armor/operators/dlc04_clean_cut_set_lightarmor01_leg...`) carry a **sledgehammer strapped to a thigh plate** and a **wrench through a loop with a pouch**; the tool, straps and pouch look like separate shapes. Needs Nuka-World. Plan: lift tool, strap and pouch and fit each where it would hang (thigh, hip, back, forearm); the fitting method is in `fo4-fitting-to-the-player`. The strapped tools would be the weapons that get the bonus.
- **Crane arms (read and rendered 2026-12-10):** `BotStationArm_01` and `_02` in `dlc01/furniture/workstations/workbenchrobot/workbenchrobot.nif` (Automatron). The station is a round platform about 235 units wide with two jointed arms (a base plus links A to E, tool tips) and a hoist. Each arm is about 61 parts and 7,900 triangles, so trim or decimate; scale to about a third for a power armor torso. Rigid, mounted over the shoulders or back, holding the larger tools.
- **Pose (owner, 2026-12-10):** swan neck style: the arms come up from the back or shoulder, arch over, and the tool end hangs down a little (not held straight out).
- **Mr. Handy arms (owner idea, checked 2026-12-10):** two Handy arms on a back mount, one with a **blade** (saw hand) and one with a **pincer**, posed swan neck (the reverse of the Handy's hang-down-then-up curve). Source: `actors/robot/characterassets/mrhandy.nif`, shapes `Arms:0` and `Arms:1`. Segments are about 200 to 250 triangles each (workbench arms are about 7,900), each skinned 100% to one bone (`LArm_1`, `RArm_1`, `MArm_1`, `LArm_Palm`), so rebinding to power armor bones gives rigid parts. Saw records: `MrHandy_Hand_*_Saw`, `DLC01MrHandyBuzzBlade`. Pose is set at build time by re-seating the segments as a fixed chain.
  - Still to check: render the hand pieces to pick blade and pincer; confirm the arm shapes separate cleanly from the body (the mesh is posed oddly in bone space). Preferred over the workbench arms because of the triangle count.
- **Simpler arm options:**
  - `macmechtrackarmb01` (Automatron `mechanisttrackarm/`): 13 parts, 880 triangles; a pincer hand, not a whole arm. Best candidate for a hand on an arm we generate ourselves (cylinders for the links).
  - Heavier than the workbench arm: `macrobotarm01` (7,500 triangles), `macrobotarm02` (16,700), `indmachinerobotarm01` (11,900), `indmachinerobotarm02` (17,100), `macmechtrackarma01` (26,100). `macrobotarmgantry01` has the same counts as `macrobotarm01`.
  - Also named, not opened: the boat crane (`setdressing/boats/crane_01`), the Institute synth-lab arm (`inssynthproduction`), a forklift.
- Look ideas still open: signal lantern, dead-drop pouches, the Automatron Handy "construction" armor parts (`dlc01/robot/parts/handy/handyconstruction...`, not opened).
- **Brainstorm 2026-12-13 (owner, chat; nothing built, nothing checked in the game files yet):**
  - **Frame:** a second T-51 (Cherry Bomb has the first). Effects are tied to the single piece for now; if one proves too strong, tie it to the full set or add another limit.
  - **Look, neck:** a gorget-style neck guard patterned on the heavy combat armor's neck protector, to read as bomb protection. Source mesh not yet found.
  - **Look, arm (changes the "two arms" idea above):** ONE inverted Mr. Handy arm, swan neck, rising off the **left** back or shoulder. The owner thinks this came up in an earlier session; no record of it was found in past chats, so treat it as the owner's idea. Blade-or-pincer choice still open.
  - **Look, belts and legs:** tools and pouches on the belt and legs like the heavy Operator armor (the notes above name the Operator light-armor legs; the heavy set is not yet checked).
  - **Torso:** explosion damage reduction, dense and/or padded (the owner's words; whether these are real vanilla mods or something we write is unchecked). Either both on the torso, or one on the torso and one on an arm. Working lean: dense on the torso, padded on an arm (not confirmed).
  - **Arms:** the usual unarmed bonus is replaced by a damage bonus for tool-type weapons (the tool list in "Idea" above). Same open mechanism question: matching specific weapons by perk condition. Melee tools are likelier to group cleanly than the nail gun, Railway Rifle and saw blade launcher.
  - **Legs:** a **reduction** (not immunity) in incoming stagger. Another modder's work shows leg-plus-torso stagger effects are buildable, and the vanilla pneumatic torso mod reduces incoming stagger by 1; whether a power armor piece can use that effect is unchecked. Note in `compatibility.md` that stagger mods from others could overlap.
  - **Head:** undecided; the owner wants to read the game files first. Candidates: a visor that boosts hacking and lockpicking (Pack Pouncer already has Detect Life, so this keeps the helmets distinct), or a mine and trap highlight (feasibility unknown).
  - **Numbers:** none chosen (explosion reduction, damage bonus, stagger points).
- Perk idea (open): quiet and tidy; Suit Lockpick fits here.
- Caveat: the Railroad is a faction, though an off-center one. Alternative with no faction: a dockside rigger.
- Motion: see "Animation" in section B (rigid arms; idle motion is a post-1.0 question).
- Also on file: the Nuka-World T-51 ideas (Nuka radiation helmet mod, "Liquid Diet", Mr. Frosty propellers, Nuka boost); see Post-1.0.
- Needs: Automatron (arms), Nuka-World (Operator parts), the grenade CC (nail gun, saw blade launcher).

### Atom Cats / hot rod: now Cherry Bomb on the T-51 (owner, 2026-12-13; the T-60 is free for the sentry suits)
- **Built and played as Cherry Bomb** (`cherrybomb/notes.md`): the owner moved the Atom Cats set to the T-51 for its better shoulders and look. The notes below are the original T-60 plan; whatever Cherry Bomb has not used (a mascot head, more chrome, the rev perk) is still open.
- Why: the game gives only the T-60 an Atom Cats paint (`PA_T60_Material_AtomCat`). The Atom Cats are the greaser hot-rod gang.
- Direction: lean into the hot rod, not just fins: **extra exhausts and coolant vents**, chrome, flames, bottle caps.
- Perk idea: something that suits a loud hot rod (engine rev on sprint, a small speed boost out of combat). Not decided.
- No cat head or mascot head in FO4 as far as we know (the owner remembers one in Fallout 76); a custom one would be our own model.
- Hot Rod paints (`PA_Material_HotRod01` to `03`) work on every frame.
- The robot and Tesla ideas stay on file for later: Tesla shield (block and reflect shock), arcing Assaultron blades, back Tesla array or lobber, Tessa's Fist swap at the station, Suit Intrusion helmet (Automatron).
- Needs: base game for the hot rod look.

- **Balance pass plan, Cherry Bomb (owner, 2026-12-22, planning only; see "Balance pass: the tether rule").** The arm and helmet servos **stay and get tethered to the Cherry Bomb torso, even if the mod is a standard one, because it sits in a non-standard slot** (owner: the non-typical things on the arms and helmet are wanted). So they become conditioned worn effects, not mods in a slot (the OMOD rework, with the probe risk in the rule's section). The legs' Overdrive Servos are native and stay free.
  - **Torso: the Nuka cherry launcher (owner, 2026-12-22; the root, untethered; also the AP source, so the Kinetic Dynamo is dropped).** On the block key (key-driven, not hit-driven; rate is as fast as the player presses it), if the player holds a Nuka Cherry: remove one, fire **both** tubes **forward**, and restore **12.5 HP and 5 AP** (exactly what drinking one gives, `NukaColaCherry` `00048360`: 5 + 7.5 HP, 5 AP over 5 s, 5 rads not given; cold `00178B24` gives 17.5 HP and 7 AP; both items count, spend the room-temperature one first). No cherry, no launcher (a short message). No cooldown, only a half-second debounce against key-mashing. Weight is the limit: the armor has no carry boost.
  - **Projectile (read from `DLCNukaWorld.esm` and `Fallout4.esm`, nothing run):** the sentry's own cluster shell `DLC04SentryShoulderCluster` `010213A7` (arcs; bursts into 5 child missiles `010213A8` in a 30 degree spread via `010213A9`; the children explode as `DLC04SentryShoulderCherryExplosion` `010505EA`, about 20 damage each as decoded, so about 100 per tube and 200 per volley). The scatter is in the shell's explosion, so firing the shell gives the sentry pattern. The weapon records are Automatron dummies; likely build our own weapon and ammo pointing at the shell (the `TorsoVolley.psc` pattern). **First probe: can the player fire this shell, and does it hurt the player or allies?** The real `DLC04_NukaCherryGrenade` `01040CDD` (about 200 damage) has no crafting recipe in the DLC, so it is loot only and not the ammo.
  - Nuka Cherry numbers are decoded from the records, not played.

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
- **Nuka-World sentry: PAUSED 2026-12-21 (owner is thinking; may not work well). Flat-colour mockups only; no model, records or plugin built.** Branch `feature/nuka-sentry` (no commits). Scratch scripts and renders are in git-ignored `work/nukasentry/` and `work/renders/nukasentry/`.
  - **Intent (owner):** capture the saved "combo A" look (see `sentry/notes.md`), keep the sentry pieces whole, change the base armor to fit them, and make it look weirder than Bulwark. Do not mirror, cut or narrow the sentry pieces.
  - **Sources found:** the Nuka-World sentry is the Galactic Zone "spacebot" (`DLCNukaWorld - Main.ba2`, `meshes/actors/dlc04/spacebots/`): `headsentrytype2` (hood shell 384 tris + head parts), `sentrytoparmor` (two pauldron wings 388 tris each, two neck bars 232 each), `sentryleftlegarmor` / `sentryrightlegarmor` (406 each), `legssentrybot`. Torso, arms, rear leg armor and the **front armor (the belly, 816 tris, `actors/robot/parts/sentryfrontarmor.nif`)** are base game, shown with the DLC04 paint materials. The Automatron (DLC01) front-armor variants reuse the same 816-tri plate; no second chest model was found. The owner sees the "space sentry" and the "breaker" with slightly different belly and bib shapes; not found in the files (may be paint).
  - **Tried on the T-60 and judged:** legs fitted Bulwark-style (owner: "look good"); the T-60 shoulder shell (arm part 1) and collar (arm part 4, 170 tris) removed; T-60 chest cut down went hollow (flat plates). Frames: T-51 and Hellfire (Creation Club, would add a CC master, which PAX avoids) were no better; T-45 skipped. Decision direction: **bare T-60 frame, strip the whole torso (all 23 body loose parts), no T-60 helmet**, sentry pieces as the armor.
  - **Best look so far (`work/renders/nukasentry/mix_a.png`):** bare frame, no T-60 helmet, head hood + front armor ("bib" and "belly") at 1.2x and the yoke (pauldrons + neck bars) at 1.0x, all anchored on the head's middle (`work/nukasentry/allscale.py` / `mix.py`; head placed about (0,3,129) in suit space). The head-to-belly V joins as on the bot. The DLC1 `roboarmorsentryhelmet` also fits as a small alternative head.
  - **Why paused:** on the bot the head sits well **forward of the shoulders** and the yoke runs behind it to the arm joints; the T-60 frame has no such forward head, its chest is narrower and further back (the belly hangs with a gap behind it), and its shoulder joints are lower and wider (the yoke floats above them). Also still unsolved: the frame's dark shoulder straps and the two back-pack tubes poke through the yoke, and the back is open frame.
  - **If resumed:** (1) lower the yoke onto the T-60 shoulder joints (about 8 to 10 down) and keep head plus belly as one unit; (2) cut the frame straps and pack tubes; (3) nudge the belly back 2 to 3 units; (4) decide the head (Nuka head or DLC1 helmet); (5) then the real model, records and first-person arms. Or drop the T-60 for this suit and rethink the idea.
- Needs: Nuka-World for the second; the first is base game unless a DLC part is used.
- First step for either: render the sentry bot parts (and the Nuka-World sentry's) flat-colored, as was done for the Pack study, and pick which pieces fit the T-60's shoulders, chest and legs.

- **Balance pass plan, Bulwark (owner, 2026-12-22, planning only).** Taunt **stays on the left arm** (tether it later, with the rest). **The taunt's resist buff is dropped** (was +50 DR / +50 ER for 15 s; owner: the suit already has great defense and HP, so the taunt is just the 14 m pull). Why it was weak anyway: by the notes' formula (`DamageCoeff` goes with DR to the power -0.365) +50 on 1,580 DR is about 1.1% less damage, and a flat 10% would need about +530 DR; energy resistance may not reduce damage at all (notes call it bugged). A 0.9 incoming-damage multiplier was designed and is the fallback if the taunt needs a reward: a worn enchantment adds a perk (the Super shield's pattern, entry point 36) conditioned on a timed marker effect the taunt script casts; untried part: `HasMagicEffect` on a perk entry for our own effect; the Super test's multipliers read much stronger than their numbers, so measure per hit on the SKK dummy.
  - **Build work when done:** remove the Bulwark spell cast from `papyrus/PAX/SentryTaunt.psc` (and its spell records, or leave them unused; ids are never reused); update the left arm's description in `docs/sentry/text.md` and the notes ("14 m pull plus 100 DR / ER" in `sentry/notes.md` is stale already).
  - **Berserker (owner, 2026-12-22):** the melee-kill boost **drops the +100 DR and keeps only the +10% melee damage for 10 s** ("ride or die on melee"). Build work later: `HIDE_DR` to 0 / remove the Fortify Damage Resist effect from `PAXBerserkerHide` in `build/berserker.py`, update the helmet text and `berserker/notes.md`. **Berserker stays at Lining F, same as Bulwark** (owner: both will get a lot of attention); the two T-60 sets differ by their effects, not their numbers.
  - **Bulwark helmet:** VATS Matrix stays (native, free; not objected to). Tethered later: Braced, taunt, Pneumatic, Padded.

### Post-1.0 frames
- Warmonger Assaultron plates (dropped from the first release 12-03).
- Hellfire, Ultracite, Excavator, Nuka-World T-51 (DLC each).
- Second variants on a shared chassis are fine (owner, 2026-12-10: "we can reuse a chassis").
- Overboss, Hellfire, X-02: judged "strong enough already" (11-27).
- Own project: slim skin-tight Assaultron-style frame (needs a new frame model and skeleton).

### Pack Pouncer (was Bear-Owl, then Bear-Boar-Bird; owner, 2026-12-10; built on the X-01 chassis, folded into main PAX 2026-12-13, played; notes in `bearowl/notes.md`)
- Idea: a Nuka-World Pack suit, bright and silly, a bear-and-owl mix (a play on the D&D owlbear). The name "Owlbear" is D&D's, so a published mod should use its own name.
- Layout (owner): **fur** on the forearms, top of the upper arms, back and legs; **feathers** on the chest and hanging off the bottom of the upper arms, "not a small amount"; **claws** on each arm; **bonus to punching damage**.
- **Feather source (read and rendered 2026-12-10):** `DLC04_Armor_Pack_UltraLight_Torso_02` is the feather necklace: a collar of 324 triangles and 16 flat leaf-shaped feather cards of 15 to 16 triangles each (model `DLC04/Armor/Pack/DLC04_ZooGang_UltraLightChest_02_M.nif`). Cheap to copy, scale and re-skin; they share the Pack body atlas, so a bright look needs our own material and texture (untested).
- The other Pack necklace (`..._Torso_MasonsNecklace`, Chest_04) is a ring of chunky bone or tooth spikes, not feathers.
- **Head sources (rendered, flat-colored):** the Pack **bird mask** (`DLC04_ZooGang_Mask02`; a crest of the same feather cards, round eyes and a beak-like nose; probably the "raven helmet", not confirmed); the **bear mascot** helmet (`DN028_Armor_Bear_Mascot`, base game, cartoon bear); the Pack stag mask (`Mask01`), bull horns (`MaskHat02`, `Hat`), jaguar, buffalo and elephant helmets.
- **Fur sources:** the Far Harbor bear hat texture (`dlc03/armor/erikson/bearhat_d`), the mutated wolf textures (grey, tan, white, red; Far Harbor), and the yao guai textures (base game; not opened). The skinned "hide" textures are leather, not fur. All are UV atlases for their own models, so a patch would be cropped into our own texture at build time (not tried).
- **Furry pants:** the Nuka-World Wildman outfit (`DLC04_Unqiue_Clothes_WildmanOutfit`) is the lead, plus the Pack light-armor legs; neither opened.
- Claws: our own claw work (`placeclaw.py`, `writeclaw.py`) and the claw perk pattern.
- Risks: the feather cards on a power armor arm are untested; fur is panels and cowls, not true fur; our own owl face is not needed if the bird mask works.
- Study meshes and renders: `work/pack-study/` (the build now extracts the three Pack meshes it uses itself), `work/renders/pack-study/` (git-ignored).

- **Balance pass decision, Pack Pouncer (owner, 2026-12-22, planning only).** Every mod on the set is a native X-01 mod on its own slot (checked against each mod's target keywords: Hydraulic Bracers `PA_X01_Arm_Misc_Unarmed`, Rusty Knuckles `PA_X01_Arm_Misc_Bleed`, Optimized Bracers `PA_X01_Arm_Misc_Optimized`, Kinetic Dynamo, jetpack, Explosive Vent, Detect Life), so nothing is custom. **Option B: the second mod on each arm in the hidden bundle (Rusty Knuckles on the right, Optimized Bracers on the left) is tethered to the Pouncer torso**, because it is a free second Misc slot beyond what the frame allows. The slot mods (Hydraulic on both arms), the torso (Kinetic Dynamo and the jetpack), legs and helmet stay free. Build work: move those two out of `HIDDEN` in `build/bearowl.py` into a conditioned enchantment (same worn-effect risk as the rule's section).

### To settle
- **Chassis for the two themed sets (owner, 2026-12-13):** Railroad Engineer / Sapper goes on **another T-51** (the Railroad paint is the T-51's own); Bone / Horror / Glowing went to **maybe the T-60** and then back to the **X-01** (owner, 2026-12-15; the X-01 carries Pack Pouncer too). Raider, T-45, T-51 and X-01 each already carry a set, and a second set on a shared chassis is fine (owner, 2026-12-10).
- The X-01 name: Dark Whisperer or Wandering Star.
- T-51: the perk, and whether to avoid the faction (Railroad vs dockside rigger).
- T-60: the hot rod perk; the Tesla ideas wait. The T-60 now carries the two sentry suits (owner, 2026-12-15).
- Sentry names: undecided; the candidate pairs are under "T-60 sentry suits" (2026-12-15).
- Children of Atom is folded into the X-01 (owner, 2026-12-10), so the T-60 does not carry it. The horror set is on the X-01 again (2026-12-15).
- Post-1.0 list: second variants on shared chassis.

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
- **Simpler is better; stay standard (owner, 2026-12-12, from the Pack Pouncer suit).** Prefer the game's own parts over clever locking: put the real vanilla mods in their real slots (installed by default, by replacing the slot's null placeholder mod in the default combination, e.g. `PA_Misc_Null` 0x77D3A for Misc), and keep only what must be unremovable as a worn enchantment on the piece (EITM). Do not strip slots, invent slot keywords or label mods, or bundle mod properties: pre-installing a Misc mod next to the null mod does nothing, and the rest bought complexity and broke compatibility for the sake of locking. If a player removes a mod, that is fine; do not sweat the locking. A piece with a mod pre-installed keeps the full summed recipe cost. Details and the tests behind this: `bearowl/notes.md`.
