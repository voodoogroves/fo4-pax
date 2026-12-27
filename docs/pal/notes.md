# PAL: notes

Phase: the worker is a prototype ([`handoff.md`](handoff.md)); the rest is concept. Brainstorm, owner and assistant, 2026-12-27.

**Name (owner, 2026-12-27): PAL**, a friendly mid-century word, from "Power Assist Laborers" (exact wording of the acronym open; suggested: Power-Assisted Labor, or a parts-catalog "Power Assist, Labor / Medical / Security"). "Buddy", below, was the working name; the worker is the **Construction PAL**, and the guard and medic below would be Security PAL and Medic PAL (Security is a proposal). PALs are low in capability but cheap to build and repair. The story ties into PAX later.

**Direction (owner, 2026-12-27):** it drifted away from "the ultimate companion armor", and that is fine. Buddy is now Protectron parts on a power armor frame: a cheap suit made by and for settlements and settlers. Once this one works, a series of about three by reskin and small tweaks: **worker** (this one), **guard**, and maybe a **specialist** (medical?). The sections on companions below still hold for settlers, but the layout was drawn up for the companion idea and needs another look.

**The series is already painted in the game** (file names read, heads drawn): police, medic and fireman Protectrons each have a head (`actors/robot/parts/headarmorprotectron{police,medic,fireman}.nif`) and paint for armor, arms and hands (`materials/actors/createabot/protectron{armor,arms,hands}{police,medic,fireman}.bgsm`). Those heads are closed at the front, so to show a face they need the plain head's glass. The medic's hands are defibrillators (`handleftprotectrondefib.nif`).

**How the three differ (owner, 2026-12-27):** mostly the same suit, with some differences. Most settlements wear the worker; the others are rare. The **guard**: no lift-assist, fewer lights, maybe a bit more armor bulk, the police Protectron's light blue with a little white. The worker is built first.

**Job (first idea, for the companion suit):** your scout: they walk ahead, and you see who is friend and who is not.

**Why:** no PAX suit is good on a companion (owner). They are tuned for the player, and an AI never uses much of what they do.

**Rule:** the player could wear it too (owner), so it is a fair suit on the player and a better one on a companion (proposed).

## What a companion gets from a suit

Read from `Fallout4.esm` and our scripts, 2026-12-27; not tested in game.

- **Every PAX worn-effect script stops unless the wearer is the player** (`akTarget != Game.GetPlayer()`). Today a companion gets only the effects that need no script. Aegis looks best as it is: Reactive Plates, Dense, stagger reduction, double armor health.
- **The hidden 5% less damage per piece is player only:** `PADamageMult` is applied by an entry in `PowerArmorPerk` with the condition `GetIsID` Player.
- **Armor wear:** `fPowerArmorNPCArmorDamageMultiplier` is 3.0; the player's is 1.0. `PowerArmorPreventArmorDamageKeyword` `001EDF43`, which vanilla puts on Danse, stops it.
- **Explosive Vent** spares only the player, so settlers near a landing companion get hit.
- **Likely wasted on an AI** (inferred): block and bash triggers, AP mods, jetpack, Recon Sensors.
- **SPECIAL:** the workshop scripts read only the player's Charisma (population cap), no settler stat. On companions only Strength might matter (settings: +10% melee, +10 carry weight a point); whether they use it is unconfirmed. So no SPECIAL on this suit (proposed).

## Layout (proposed)

| Piece | Does |
|---|---|
| Helmet | **Spotter:** living things nearby glow, red if hostile to the player, another color if not |
| Torso | Emergency Protocols: under 20% health, half damage and 25% faster. No player check in its records |
| Left arm | Dense |
| Right arm | Reactive Plates |
| Legs | Calibrated Shocks |
| Every piece, companion only | The 5% damage cut the player already gets |

**The armor wears** (owner, 2026-12-27): no wear immunity. So it should be cheap to repair.

## Repair cost by frame

Vanilla recipes and base piece health, read from `Fallout4.esm`, 2026-12-27. Six pieces, no lining. PAX pieces copy their frame's repair recipe (`repairs()` in `build/build_plugin.py`).

| Frame | Repair all six | Health, all six |
|---|---|---|
| Raider | 20 steel | 350 |
| T-45 | 27 steel, 1 circuitry | 450 |
| T-51 | 33 steel, 1 aluminum, 1 circuitry | 720 |
| T-60 | 40 steel, 8 aluminum, 8 plastic, 1 circuitry | 990 |
| X-01 | 45 steel, 16 aluminum, 5 copper, 2 circuitry | 1260 |

Proposed: the Raider frame, with more armor health to make up for the 3x wear on NPCs.

## Spotter

- **Known to work (owner):** a companion wearing the vanilla Targeting HUD shows the glow to the player.
- **Two colors** (owner: "THAT would be unique and fun"). **Hostiles are red**, and sharing it with Sapper's hazards is fine: "all dangerous" (owner). Everyone else blue (proposed): easier than green for color-blind players and against foliage.
- **How vanilla does it:** `EnchPA_TargetingHUD` `00084286`, a cloak effect, casts `DetectLifeCloakSpell` `0022517A` on those nearby. Its effect skips the player and the dead and shows a shader for 1 second.
- **Hostile-only version, already in the game:** `DetectLifeCloakHostileSpell` `0022517F`, effect `0022517D`, shader `DetectLifeHostileFXS` `0022517E` (Sapper's red). Its extra condition is function 719 on `PlayerRef`, above 0, so it appears to judge by the player, not the wearer.
- **Plan:** our own cloak spell with two effects: the hostile one as it is, and one with the opposite condition and a recolored copy of the shader. No script expected.
- **Later idea:** amber for hostile but not yet aware of you. Conditions unchecked.

## Look (ideas)

- **Direction (owner, 2026-12-27):** settler and buddy, **not raider**, though the Raider frame is the base. A bit kit-bashed together, but it is the common man's best protection; the other suits are vanity suits.
- **Proposed reading:** made by a settlement, for whoever stands watch. Scrappy is welded from junk to scare people; this one is built with care: patched, bolted square, painted by hand. No spikes, skulls, cages or bare rust.
- **Proposed parts** (meshes in the game's archive, not opened): refrigerator door chest (`setdressing/building/refrigeratorbroken01`-`03`), tractor parts (`setdressing/vehicles/tractor/tractor01`), a tool box on the hip (`setdressing/toolbox/toolbox`), diamond cloth or red tarp (`diamondcity/shackrv_ext/`), sandbags on the shoulders (`setdressing/construction/sandbagsingle01`), a lantern (`setdressing/lightfixtures/lantern01`).
- **Use the armor sets too (owner, 2026-12-27):** robot, leather and metal armor. An eyebot helmet; robot parts (Protectron and the like) on the arms and legs; vehicle cowlings. This now leads; the household parts above are extras.
- **Found in the archives, not opened:** Automatron's wearable eyebot helmet (`dlc01/armor/roboarmor/roboarmoreyebothelmet.nif`) and the robot itself (`actors/eyebot/characterassets/`); Protectron arm, hand and chest armor, plain, rusty and construction (`actors/robot/parts/`); Mr. Handy construction armor (`actors/dlc01/robot/parts/handy/`); leather armor limbs, light to heavy (`armor/leather/`); metal armor (`armor/metal/`); vehicles (`setdressing/vehicles/`).
- **Robot paint:** 18 robot colors are material swaps in `DLCRobot.esm` (Alexandria `fo4-parts-index`).
- **Proposed mix:** eyebot head, vehicle cowling chest and shoulders, Protectron forearms and shins, leather for straps, padding and joints. Metal armor only as small patches: too close to raider.
- **Not road signs, toys or kitchen junk:** those are Scrappy's.
- **Paint:** the construction robot parts are yellow, and that is fine (owner, 2026-12-27). Proposed: worn work yellow as the suit's one main color, cowling included, with brown leather. It replaces the earlier farm colors idea.
- **How the parts are colored** (read): the construction Protectron has its own painted textures (`ProtectronArmorConstruct_d` and so on), so its color is fixed. The plain one takes its color from a palette (`ProtectronArmor_Lgrad`), so it can be tinted to match.
- Two orange running lights on the backs of the shoulder fenders, as farm equipment has (owner, 2026-12-27). Proposed: they turn red when the wearer is badly hurt, since you mostly see a companion from behind.
- Frame open. Raider proposed (see "Repair cost by frame"); only Scrappy uses it.

## Mockup (2026-12-27, not yet judged by the owner)

`python3 -I models/mockup_pal.py NAME [head=1]` draws it with the game's textures; the script's header says what to unpack. Picture: `work/renders/buddy/buddy_compare.png`. The script moves parts about; nothing is fitted or checked for clearance.

- **Maintained, not rusty; bare metal is fine** (owner). The raider's rust is redrawn as clean steel.
- **Chest:** the construction Protectron's front shell, with its work lights. **Shoulders:** the tractor's rear fenders.
- **Tires round both shins** (owner: tried and dropped on Kaiju's left leg, may suit this one; and we can be more symmetric).
- **Head, two versions:** the eyebot helmet, or a **hollowed-out Protectron dome with the wearer's own head behind the glass** (owner's idea). The dome and the chest shell are parts of the same robot and share coordinates, so they fit as made. The construction robot's own hood is a closed cone: use the plain one from `actors/protectron/protectron.nif`.
- Also drawn: Protectron shin guards as gauntlets, hubcaps on the knees, leather brown thigh plates. Lights (second mockup): the tractor's own headlamps, two on the shoulders and two on the chest; a green one on the back replaced the lantern, then moved (fourth mockup) (the owner was unsure of the lantern and wanted more lights, 2026-12-27).
- Third mockup (owner, 2026-12-27: shoulders lower, no hubcaps, yellow on the legs, small tires on the forearms): the fenders sit 8 units lower; the plain Protectron's upper leg guard (`legleftarmorprotectronupper.nif`) in work yellow makes the knee caps and toe caps; two Fusion Flea tires (cut out of `fusionflea01.nif`, hub removed) go round each forearm in place of the gauntlets; the raider's left leg is mirrored so both legs match.
- Fourth mockup (owner, 2026-12-27): nothing goes on the middle of the back, the frame's entry valve is there (x +-7, z 102 to 116, `PAFrame01`) and shows through the shell. The green lamp moved off it. The construction shell's two roll bars (332 triangles each, hips to shoulders) are out: they would cross the way in. Open: the shell's back half covers the frame's hatch, so it has to be cut from the front and move with the hatch.
- Lifter claws, turned down (owner, 2026-12-27: "I don't want to cover the people hands"): the Protectron's claw hand (`handleftprotectronclaw.nif`), drawn in place of the hands (`claw=1`) and beside them (`claw=2`).
- **Lift-assist** (owner's idea, 2026-12-27; drawn, `claw=3`, now the default): the construction Protectron's vice grip (`DLC01Bot_Hand_Protectron_Melee_Construction_Left`/`_Right`, `dlc01handleftprotectronconstruct.nif`; its weapon is `DLC01BotMeleeViceLeft`). It sits on the back of the wrist with a blade either side of the wearer's own hand, which stays bare and free. Unchecked: guns and two-handed holds against the blades, and the wrist bending (the grip should follow the forearm, not the hand).
- **To solve:** the raider's legs differ, so the left hubcap sinks into the knee; shoulders and shell need arm clearance; head turning inside the dome; hair and hats behind the glass (Cherry Bomb's bowl shows the wearer's head in game).

## Set aside

- **Second wind** (lifts a downed wearer) and **Got your back** (goes after whoever hits you): owner, because the player could wear the suit.
- Pharos's beacon or Bulwark's taunt on a companion: they repeat another suit's special.
- Names floated: Castor, Lynceus.

## To test

1. Do both colors show at once, and does the glow change when someone turns hostile?
2. Is a full settlement too much glow, and what does it cost in frame rate?
3. Does our damage cut work on an NPC, and how fast do the pieces wear out on a companion?
4. Do Calibrated Shocks raise what a companion can carry?
5. Do Emergency Protocols work on a companion?
