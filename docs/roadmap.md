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

- **Later (owner, 2026-12-21): the Nuka-World cherry explosion.** `DLC04SentryShoulderCherryExplosion` `0x010505EA` (`DLCNukaWorld.esm`), found while reading the sentry shoulder launcher for Pharos; the Nuka-World sentry's cluster launcher has a cherry-themed explosion. Idea: look at it as a visual or a mechanic for Cherry Bomb's launcher tubes. Not read yet: what it looks like or does, and which weapon uses it.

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
- **Taunt follow-ups (owner asked 2026-12-18; assistant, 2026-12-21 after finding it was already built):** the Bulwark's block taunt exists and was played (`PAX:SentryTaunt`, `StartCombat(wearer, true)` on hostiles already in combat within 14 m, 30 s cooldown; `sentry/notes.md`, "Block taunt"). Not built, ideas only: (1) a **louder, brighter passive**: our own Muffled and Shadowed peak-value effects (the Whisperer's, AVs `0x183316` / `0x183312`) set negative so enemies notice the wearer first and from farther; (2) **pulling hostiles not yet in combat**, which the current script skips on purpose (neutrals and settlers must not be turned); (3) check whether the engine re-picks targets after the pull (note what was seen in the next test, e.g. how long the ghouls stayed on the wearer). Pharos reuses only the block detection and cooldown pattern for its Flare, not the pull (owner, 2026-12-21: flash and stagger make Pharos different from the taunt and still defensive).
- Needs: Nuka-World for the second; the first is base game unless a DLC part is used.
- First step for either: render the sentry bot parts (and the Nuka-World sentry's) flat-colored, as was done for the Pack study, and pick which pieces fit the T-60's shoulders, chest and legs.

### Pharos (lighthouse suit; assistant's pick, owner agreed 2026-12-18; seed only, nothing built, nothing checked in the game files)
Name: the lighthouse at Alexandria, in the same family as Rhodes (Colossus) and Alexandria. Frame: **T-51** (owner, 2026-12-21: we already know how to mount the sentry launcher on its back from Cherry Bomb; this replaces my T-65 guess; the third T-51 set after Cherry Bomb and the Sapper, which is fine on a shared chassis). The suit is about seeing and keeping people safe, not about hitting harder or hiding better.
- **Look:** oxidised bronze and verdigris, tall and heavy, a statue that was once a harbour light. The helmet is a lamp housing with a slow sweeping beam (copying an animated glow shape whole is proven, `fo4-mixed-parts-and-textures`; the Super T45 did it). Weight and age, not junk. Torso as the lantern room, arms with shutters, legs a plain bronze base.
- **The cost (balance rule):** a lighthouse cannot hide, so the suit gives up stealth (no Muffled or Shadowed, detection worse, not sneak-friendly). Everything below is paid for with that.
- **Idea source (owner, 2026-12-18): Automatron robot auras.** Some robot mods give a healing aura or an aura that boosts nearby allies. Do the same on the suit. *Unchecked:* which robot mod records they are (MGEF, ENCH, SPEL), and whether they hit the player's followers only or anyone friendly. First step: find them with `esmdump` / `esmrec.py` and read their conditions. The concept spec already lists a "Teammate Aura" (`IsPlayerTeammate == 1`, `concept-spec.md`, "Squad Commander Link"); that reaches companions only.
- **Help the common people, not just the companion (owner, 2026-12-18).** Settlers, caravan guards, Diamond City folk and Minutemen are not teammates, so the aura's condition has to be wider: *(inferred, untested)* "friendly to the player" (not hostile, in the player's faction or a workshop settler) instead of `IsPlayerTeammate`. Effects that matter to people who cannot fight:
  - **Heal:** a slow regeneration in the light. Settlers rarely heal on their own.
  - **Courage:** raise the Confidence actor value on nearby non-hostile people, so civilians stand and do not run. Cheap if it works; check how vanilla cowards are set.
  - **Shelter:** a little damage resistance for anyone friendly in the beam, so a settler survives the first hit.
  - **Safe light for a settlement (parked idea):** a placeable beacon for the workshop, same aura at a fixed place. Out of scope for the suit; note it for later.
- **Real pacify (owner, 2026-12-18: "I almost want to put a real pacify thing on something").** The Whisperer's right arm only adds +10 to the *chance* of the vanilla perk (`whisperer/notes.md`). Here, a **real calm effect**: the sweep calms hostile creatures and low-level raiders in the beam so they stand down until attacked. *Unchecked:* the game's Frenzy and Demoralize effects are already used by the Whisperer, so a Calm counterpart probably exists as a magic-effect archetype; confirm. Balance: a level cap (weaker than you), a long cooldown, and it ends when anyone attacks. A lighthouse warns things off; it does not kill them.
- **Target marking for everyone (owner, 2026-12-18: "the target pip marking").** The sweep marks hostiles in range: the red compass pip (and a shader) for the player, and a **Marked** debuff on the enemy (a little extra damage taken from everyone) so settlers, turrets and companions all do better against it, not only the wearer. Care: marking everything every few seconds is a lot of script work; make it one pass per sweep with a cap. *Untested:* whether a spell can show the compass pip on its own, or needs the Detect Life route.
- **Two modes, one trigger (assistant's proposal 2026-12-18; owner: "I like it"; the stagger is the owner's pick).** The suit checks combat state about once a second (the Scrappy volley pattern). **A block fires the sweep** (the Whisperer's block pulse is the proven pattern, `whisperer/notes.md`). The sweep depends on the mode:
  | | Out of combat: **Watch** | In combat: **Flare** (on block) |
  |---|---|---|
  | Beam | slow, gentle | short, bright burst |
  | Hostiles | calm the weak ones (level-capped) | **stagger** (owner: "you aren't attacking, but they aren't either") plus Marked |
  | Friendlies | heal, Confidence, a little resistance | bigger resistance for a few seconds |
  | Cost | wakes things up | long cooldown |
  - **Stagger, care:** an explosion's own Stagger at 0 damage did not affect bystanders in an earlier test; give it a conditional enchantment (`fo4-guns-sound-and-impact`, `fo4-gotchas-records`). It must hit hostiles only: a 0-damage hit from the player can still turn a neutral or a settler hostile. Check with a settler in the beam.
  - **Far Harbor (owner, 2026-12-18):** fits the Fog; the idea is to help people make their way through the dangerous fog, but it is useful everywhere. Possible Fog bonus (range, calm and mark stronger in the Fog). *Unchecked:* how the Fog works in the records.
  - **Other ideas (assistant, 2026-12-18, none chosen):** a dazzle (accuracy debuff, which AV is unchecked); Last Light (a friendly in the beam is knocked down instead of killed; hard, parked); a foghorn call that rallies friendlies and calms animals (needs a sound); a night watch (brighter lamp at night, enemies see you from further, the stealth cost made honest).
  - **Lamp and beacon (owner, 2026-12-18):** tie part of it to the helmet light being on or off, and make it drive a **turning beacon** mounted off the back or top of the helmet. *Unchecked:* whether the helmet lamp toggle can be read by a script (event, magic effect or neither); the fallback is our own switch (a held key or a mode on the workbench). The beacon: a model with a rotating controller (unchecked which vanilla model has one), shown only while the sweep runs, as a hidden extra wearable the script equips and removes (extra wearables on a suit are in `fo4-power-armor`; the back plate bone `Tank_Armor` moves when you enter the suit, the helmet bone does not).
  - **Helmet swap idea (owner, 2026-12-18):** a **rescue diver suit** in Far Harbor as a fun helmet. **Found 2026-12-18 in `DLCCoast.esm` (esmdump, esmrec.py):** `DLC03_Armor_DiverSuit` `0x0104885A`, a full-body outfit whose helmet is the armor addon `DLC03_AAArmorDiverSuit_Helmet` `0x01048859` (models `DLC03\Armor\DivingSuit\MHelmet.nif` and `FHelmet.nif`, 126,689 bytes each, material `divingsuithelmet.bgsm`; ground model `HelmetGO.nif`). The same folder holds the body, gloves and first-person arms. The in-game name is a localized string, not read, so "rescue diver" is the owner's name for it and not confirmed. Also in the DLC: `raiderdiverunderarmor` (a Raider diver under-suit) and the Marine armor set (`DLC03_Armor_Marine_*`, with a "marine wetsuit" load screen model). First step now: extract `MHelmet.nif`, render it flat-coloured, and see whether it fits the T-65 helmet bone and can carry the lamp and the beacon mount. A diver's helmet with a lamp on it suits the lighthouse and the Fog.
- **Not yet decided:** which piece carries which effect (the aura is the torso's; the sweep and the calm are the helmet's, as a first guess); mods on the workbench instead of fixed effects (`fo4-modular-armor-mods`); how it differs from the Sentry (defense) and the Whisperer (ambush): this one is support and sight.
- **First step:** (1) read the Automatron aura records and their conditions; (2) a **helmet-only test mod** with the lamp and the sweep, like the training hat (`PAX Hat Test`), to prove the glow and the marking before any other piece. Then settler tests in Sanctuary: heal, courage and shelter on a settler.
- **Build plan v1 (owner, 2026-12-21; assistant's notes marked).** The beacon and the Flare are one system on the T-51 back:
  - **Back:** the sentry launcher tubes as on Cherry Bomb (torso on the two back canisters; `cherrybomb/notes.md`: `spread`, `rise`, the center post `KEEP = (1, 2)` drops). The **Fog Condenser pole stands between the two tubes, on the same angle**, tall enough that its flame head is well above the helmet (helmet top z 156.8; the pole is about 290 units at full size, so scale about 0.35 puts the head near z 200+; assistant, a guess to render).
  - **On a block:** the beacon **brightens** and the tubes **launch a series of grenades** into an area in front of the wearer: minimal damage, **stagger**, nothing else. Cost: a short cooldown **or** one item used per volley (assistant's pick: both, with a vanilla **flare** (`AmmoFlareGun`, `0x001025AE`) as the item, which suits a lighthouse). Pattern: `PAX:TorsoVolley` (block, one shell used, a fan from invisible points; the points are made beforehand; shots from points give no XP); the Flare's block detection and cooldown are as `PAX:WhispererPulse`.
  - **Arms:** a **green lamp on one arm, red on the other** (running lights), the **T-60 helmet lamp housing** (the Sentry's `lamp.py` used it) reused and recoloured from yellow. Assistant: a glow shape, not a real light, until real lights on arms are proven.
  - **Mod slots (owner: "other mods"):** **rad reducers** and **rad scrubbers**, then **ally helpers** (the aura: heal, courage, shelter). Assistant: the Marine armor lining mods include radiation resistance (`DLC03_miscmod_mod_armor_Marine_Lining_*_ResistanceRadiation`), a start for the reducers; a scrubber may be a copy of a vanilla timed effect carrying a small script, as the Bulwark's taunt copies the Medic Pump effect (untested for rads); mods are alternatives in a workbench slot (`fo4-modular-armor-mods`).
  - **The launcher (found 2026-12-21, `Fallout4.esm`; Nuka-World has copies):** the tubes are the sentry bot's **shoulder cluster grenade launcher** (`models/.../sentry{left,right}shouldercluster` `grenadelauncher.nif`, the same mesh Cherry Bomb uses). Weapons `SentryBotLeftShoulderClusterLauncher` `0x00134271` and `SentryBotRightShoulderClusterLauncher` `0x00134272` (indoor twins `0x0021635F`, `0x00216360`); ammo `AmmoSentryShoulder` `0x0018844F`; projectile `SentryShoulderCluster` `0x00188450` (model `Effects\Cluster01Projectile.nif`; read from raw fields, so only roughly: it arcs, gravity about 2.5, speed about 1700) which splits into children `SentryShoulderClusterChild` `0x001ACAC6` (`ClusterMiniProjectile.nif`, gravity about 2, speed about 1000) with explosion `SentryShoulderClusterExplosionChild` `0x00216362`. Nuka-World: `DLC04SentryShoulderCluster` `0x010213A7`, child `0x010213A8`, and a **cherry** explosion `DLC04SentryShoulderCherryExplosion` `0x010505EA` (a name for Cherry Bomb to look at). So the series of grenades already exists as one projectile that splits; we make our own copies with a low-damage stagger explosion. Not yet checked: whether a script can fire that projectile from a point and have it arc.
  - **Mockup (2026-12-21, `models/mockup_pharos.py`, renders in `work/renders/pharos/pharos_back_<scale>.png`):** the pole stands upright between the tubes (the tubes stand upright in Cherry Bomb's mockup, so "same angle" is upright). At scale 0.35 with the foot at z 112 the flame top is at z 214 (helmet top 156.8), about 57 above the head; 0.30 gives 199, 0.45 gives 242. The pole is thin and reads well from behind; from the side it stands just behind the helmet. Colours in the picture are flat, not the game's.
  - **A suppression device, not a weapon (owner, 2026-12-21: "I don't care that it does a ton of damage"; less damage, more stagger, maybe zero damage with more impact or area).** So the projectiles are our own copies: low or no damage, the stagger carries it. What the notes and files say (assistant, 2026-12-21): the explosion's own Stagger setting did nothing at 0 damage and at 1 damage (in game, `fo4-guns-sound-and-impact`), so the stagger comes from **an enchantment on the explosion** (a copy of the legendary stagger enchantment `0x0023AD16` cut to its one effect `0x001E81A8` worked on an explosion). Vanilla has three sizes to copy for more meat: `mod_Legendary_StaggerSmall / Medium / Large_Explosion` `0x001E81A5` / `A6` / `A7`; also `ExplosionRailwayRifleStaggerSmall` `0x00215E08`, `PainTrainPush` `0x001F6B09` (a push), and `MS09LorenzoStaggerBurstNonHostile` `0x001BD152` (a non-hostile variant exists). The explosion's radius and force are ours to set. Hostile-only: put a condition on the enchantment effect (`IsHostileToActor`, Run On Reference = the player, exists; the earlier test used `GetIsID` to spare the player). Papyrus also has `ObjectReference.KnockAreaEffect` for a push that the script applies itself. **Unchecked:** whether the Medium and Large explosions stagger anything bigger than a raider (heavy enemies, super mutants, robots), and whether a zero-damage hit still wakes a neutral.
  - **Risks (assistant):** (1) grenades from a script's point: arcing projectiles from invisible points are unproven (the Scrappy fires straight pellets); find which weapon and projectile the sentry bot's launcher uses first; (2) **friendly fire**: an explosion hits settlers and companions too, so the stagger must be a conditional enchantment on hostiles only (an explosion's own stagger at 0 damage did not move bystanders; `fo4-gotchas-records`), and the damage must be so low it cannot turn a neutral hostile; (3) the pole's point light and spinner in a worn model are unproven (see the Fog Condenser bullet); (4) "brighten on block" needs its own mechanism: a model swap between a dim and a bright beacon, a second hidden wearable, or a light and flash spell at the pole's tip; (5) a pole this tall may be awkward in third person and behind the head in first.
- **The set: Far Harbor themes and light (owner, 2026-12-21; assistant's draft, nothing chosen, no models looked at except the diver helmet's name).**
  - **Look:** a Far Harbor harbour-works suit lit from inside: oxidised bronze and verdigris, salt-white streaks, rope and chain, rust, barnacle and shell crust on the lower legs; the warm lamp is the only bright colour. Far Harbor DLC is required (1.0 scope already says all DLC required).
  - **Navigation lights (assistant idea):** the left arm shows a red lens and the right a green one, the helmet a white masthead lamp, as a ship's running lights. Cheap to do as small coloured glow shapes if the lamp glow works; real lights from armor are unverified (`fo4-palette-and-glow`).
  - **Pieces (first guess):**
    | Piece | Idea | Function |
    |---|---|---|
    | Helmet | the Far Harbor **diver helmet** (see above) with the lamp and the turning beacon | Watch and Flare sweep, Marked |
    | Torso | the **lantern room**: a glass-and-brass cage with a lit core | the aura (heal, courage, shelter), kept as an ability, not an armor enchantment |
    | Left arm | **shutters** (a lamp's shutter plates) as the block arm | block fires the Flare: a flash and a stagger on hostiles, no pull (the taunt stays the Sentry's); short resistance boost |
    | Right arm | a **signal lamp** (an Aldis-style lamp) | the calm, out of combat only |
    | Legs | **diver's lead boots**: heavy, barnacled, rope-bound | the weight cost: slower, or no sneak bonus; leg frame rate to watch |
  - **Central light = the Fog Condenser (owner, 2026-12-21; found and rendered 2026-12-21).** `meshes/dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif` (in `DLCCoast - Main.ba2`): a pole (z -21 to 172) with hoses, a red wire wrap, and a head (z 172 to 300): purple collar, a twisting yellow vane on its own bone (`BoneSpinner`), an orange drum, a cage and a `BrightFilament` shape with fire and smoke effect shaders. It carries **its own animation**: a point light (`NiPointLight`) with colour and radius controllers, effect shader controllers, a transform controller on the spinner and a visibility controller. So the spin, the flame and the light are already in the model. Plan: cut the head (about z 172 to 300), scale it down (guess 0.3 to 0.4), mount it on the shoulder or the back by the head, keep a short stub of pole and a hose. Same recipe as the proven animated glow shape (copy whole, `fo4-mixed-parts-and-textures`). **Unproven:** a point light inside a worn armor model (headlamps are light records, not model lights), the controllers surviving our model writer, and how many lights the game allows on screen. Also `fogcondensorpart01` to `07`, the power module (`_on` / `_off`) and canister, jug and jug-flora props sit beside it. Render: `work/renders/pharos/fogcondensor01.png` (git-ignored).
  - **Parts to look for (all unchecked):** the diver suit (found), the Marine armor parts and Harbormen gear, a buoy, a ship lantern or lamp prop, the Fog Condenser's lamps, chain and rope, anything from the Atom's Hand and island shacks. Render flat-coloured first (`work/renders/pharos/`).
  - **Light is the theme and the cost:** the louder, brighter passive (Sentry follow-ups above) belongs here more than on the Sentry. It is the honest price of the lamp.
- **Diver pieces and fittings (looked at 2026-12-21; mockup `models/mockup_pharos.py`, flat colours only):**
  - **Helmet:** `MHelmet.nif` is one shape (valve, hose ports and window baked in), skinned to HEAD/Head_skin, human head size. On the T-51 use scale about 1.3 to 1.35. A bronze lamp sits up on the wearer's right as on the T-51 (owner's call); recolour decided in game; keep the valve and hose bits.
  - **Rest of the suit** (`moutfit.nif`, skinned to the human skeleton; the PA skeleton lacks `L_RibHelper`/`R_RibHelper`, so stand them in on `Chest` when posing): forearm cuffs (704 tris each), shoulder caps, chest plate with neck ring, knee pads, boot straps, rivet columns; own materials `divingsuitbody/helmet/gloves.bgsm` (not palette paint). Gloves skipped. **Back tank** (158 tris, with a 96-tri orange pipe to the neck ring): wanted by the owner, mounted **low on the back under the entry wheel** (mockup: x 0, y -20, top at z 95.5, a unit or two under the top of the T-51 body mod's rear hip ("butt") plate at z 97.3) because the launchers sit high.
  - **Left arm (Pip-Boy arm) gauges (owner idea):** two or three dials (`macconpaneldial01-06`, tiny, scale 1) and a valve (`valves/valve01.nif`, scale 0.14) on the back of the forearm, with a short pipe run, facing the wearer. Pipes could also reuse the shapes cut from the Berserker forearm drums (`docs/berserker/notes.md`, hoop pipes; not yet pulled out).
  - **Paint:** the T-51 plates use the shared palette texture, so a bronze and verdigris paint is a palette recolour plus our own materials, as `build/makesentrypaint.py` does for the Sentry hazard orange. The diver pieces keep their own textures.
  - **Other nautical meshes found by name only (nothing extracted):** ship's bell `architecture/ussconstitution/constitutionbell01.nif` and `bldgaddonwallbell01.nif`, Prydwen ship's wheel, base-game lighthouse, Far Harbor buoys `boatingbuoy/`, `fishweightscale/`, fog condenser power module `dlc03/props/dlc03_fogcondenserpowermodule*.nif`, hanging oil lamp, harpoon gun and fish gaff.
- **Right arm and legs (mockups 2026-12-22, `models/mockup_pharos.py`, flat colours, nothing tested in game; owner OK'd each look):**
  - **Right arm, "crazy arm":** the Broadsider's frame (`weapons/broadsider/broadsider.nif`: Receiver, FrontStrutA pistons, FrontStrutB, GuideA/B, RearStrutB) rides round the **right forearm**. Kept: 3 hoops and the long ribs; dropped: the frame's own rear trigger bits and the T-51 forearm's 28-triangle red nub (the "trigger handle", a loose part of `pa_t51_rarm.nif`). Pistons are static meshes (they cannot stretch), so they are swung back to reach the elbow-end hoop and stay on the forearm (`--mount top|low`, default top). The frame is fitted to the forearm shell's own centre line and radius (not the cannon's old axis), scaled radially with the bars kept full thickness, wrist -25 and elbow -1 along the arm, then shifted 2 toward the elbow. Run: `python3 models/mockup_pharos.py --rarm --pistons`. **Unconfirmed idea:** a longer throw for the arm shot (flies farther); not recorded as a decision.
  - **Legs, U-handle pipes:** the Broadsider has **no rope mesh** (frame, barrel and grip rings only). Pipes come from the sentry plate `sentryrightlegwastelandarmor_03.nif` (three loose parts: orange **U handle**, blue L-hook, green straight rod). Only the orange U is a true U, so **one U on each outside calf**, the right an exact mirror of the left, ends touching the calf (z about 29 to 42, bar about 14 units, arms stretched 2.6x, bar kept round at its own 3.4 cross-section before scaling). Gotchas: the shin has a thin flange near z 23 (the pipe must sit above it); a first version stretched the bar flat (3x too thick outward), fixed. The brown colour is a placeholder (the plate colours are orange, green and blue). Run: `python3 models/mockup_pharos.py --legs`. The owner will judge roundness in game.
  - **Rope (owner likes it; not built):** vanilla meshes exist (`meshes/armor/doggear/dogrope01.nif`, `setdressing/habitat/raidercampropeknot{sm,med,lg}.nif`, `treeswing_ropepile01.nif`); with a U on each calf it belongs elsewhere (diver boot or knee pad, or a coil on the hip). Not decided.
- **Lamp toggle: cannot be read; the suit is always the beacon (tested and decided 2026-12-22).** The power armor helmet lamp is the Pip-Boy light with an override light (the game's own text: "Light used instead of the pipboy light if the PipboyLightOverrideKeyword is present. Used for power armor helmet light"). No condition or Papyrus function reads it (forums agree; no vanilla script does). The first-person behavior graph has the animation events `pipboyLightOn` / `pipboyLightOff` (the third-person one has none). **Test (`PAX Lamp Test`: `build/test/lamp.sh`, `papyrus/PAX/LampTest.psc`, console `cgf "PAX:LampTestHelper.Toggle"`): the listener registered and said so, then no message came on toggling the lamp.** `GetLightLevel` polling was not tried (forums say it fails for the helmet light, which does not light the player). **Owner's decision: option 3, "if this set is the beacon, it is the beacon":** while Pharos is worn the beacon, aura and Watch / Flare logic run regardless of the lamp switch (effects ride on the worn pieces, as on the Bulwark); the Flare stays on block. A beacon that follows the lamp needs F4SE (ruled out). Fallbacks if ever wanted: a hotkeyed item that toggles a mode, or a workbench mod.
- **Open:** the frame; the name ("Pharos" is the working name); whether the calm ships in 1.0 or after; whether the sweep damages anything (a beam that burns is tempting, but it breaks the "safe light" feel).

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
