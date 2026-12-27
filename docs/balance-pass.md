# Balance pass: what each suit is for

Owner and assistant, in chat, 2026-12-24. **Planning only: nothing here is built or played.** Earlier effects were prototypes; this pass is the production lineup.

**Where this page and a suit's `sheet.md` or `text.md` disagree, this page is the newer plan.** The sheets, `text.md`, [`suits.md`](suits.md) and the code still hold the old one. Each suit's own session moves its part into its sheet, then deletes that suit's section here. **Bulwark's, Berserker's, Super T-45's, Pack Pouncer's, Dark Whisperer's, Scrappy Raider's, Cherry Bomb's, Pharos's and Sapper's have moved** (2026-12-24, Pharos 2026-12-25, Sapper 2026-12-26): [`sentry/sheet.md`](sentry/sheet.md), [`berserker/sheet.md`](berserker/sheet.md), [`super/sheet.md`](super/sheet.md), [`bearowl/sheet.md`](bearowl/sheet.md), [`whisperer/sheet.md`](whisperer/sheet.md), [`scrappy/sheet.md`](scrappy/sheet.md), [`cherrybomb/sheet.md`](cherrybomb/sheet.md), [`pharos/sheet.md`](pharos/sheet.md) and [`sapper/sheet.md`](sapper/sheet.md) are right for them. Built effects keep working until then.

Tags: **(owner)** the owner said it. **(proposed)** the assistant suggested it and the owner has not objected, or it is the assistant's reading of a short answer. Numbers are all starting guesses unless they say otherwise.

## Why

Bulwark and Berserker had been filled with ordinary armor mods (Dense, Braced, Padded, Pneumatic). That made them alike, and it used up what the training should offer. (owner)

## Rules

1. **Torso and helmet hold what makes the suit special. Limbs hold ordinary mods.** (owner) A vanilla mod the suit could not normally have also counts as special, like Welded Rebar on a T-60. (proposed)
2. **One thing per piece.** (owner) A thing is one idea, and it can be a collection of tools: Dark Whisperer's helmet makes enemies flee and raises the chance to pacify, and both get into people's heads. The test: can you say what the piece is for in a few words? A piece may be left plain (proposed). Dark Whisperer's stealth runs through every piece.
3. **Ordinary mods may repeat across suits; special effects may not.** (proposed)
4. **Every shield arm is Braced, at vanilla strength** (owner, 2026-12-24): less melee damage while blocking. It replaces our own 15% cut, which showed no benefit in play ([`sentry/notes.md`](sentry/notes.md), "Shield tests"). The shield arms are Bulwark's and Super T-45's left arms.
5. **A moved mod always goes to the same slot** (owner, for Medic Pump and Kinetic Dynamo; proposed for the rest). Two moved copies can then never be worn together.
6. **Training always matters.** It is general, works only in power armor, and stacks with a similar effect on a suit. (owner)
7. **Stacking is not a big worry.** (owner, 2026-12-24) Two of the same mod across suits may add up. Fix it only if play shows a real problem.

| Moved effect | Home slot |
|---|---|
| Kinetic Dynamo | Left leg |
| Medic Pump | Right leg |
| Stacking stagger reduction | Right leg |
| Rusty Knuckles (bleed) | Helmet |
| Optimized Bracers | Left leg |
| Recon Sensors | Left arm |
| Sensor Array | Right arm |

A mod on the slot the game made it for needs no home slot (Optimized Bracers on an arm).

**Limbs and helmets that do not fit rules 1 and 5:**

| Piece | What happens |
|---|---|
| Super T-45's three +1 Strength limbs | Allowed, not tethered |
| Cherry Bomb's Kinetic Servos (arms) and Optimized Servos (helmet) | Allowed, not tethered: odd placement is what makes it itself |
| Scrappy Raider's Optimized Bracers (torso) | Allowed: the shotguns are not strong enough alone (owner) |
| Dark Whisperer's stealth on every piece | Allowed, the exception in rule 2 |

### The tether goes

**Dropped by the owner for every suit, 2026-12-24.** First on condition that the rules above hold, then outright, for all of them. It reverses the 2026-12-22 and 2026-12-23 decisions. Nobody can wear more than two special things (one torso, one helmet). The rest are ordinary mods, or one of the exceptions listed above. Super T-45's disguise still needs all six pieces.

- **A suit keeps its tether until its new layout is built.** Take it out in the same change.
- The build could enforce this (proposed): fail when a special effect is on a limb, or a moved mod is off its home slot, and it is not in the exceptions. It would replace the planned "no tether" check.

## The nine suits

| Suit | Helmet | Torso | Left arm | Right arm | Left leg | Right leg |
|---|---|---|---|---|---|---|
| **Bulwark** | Block taunt | Guardian: a block in combat heals allies nearby a little | Braced | Optimized Bracers | Kinetic Dynamo | Medic Pump |
| **Berserker** | War cry, +10% melee damage for 10 s | Welded Rebar | Optimized Bracers | Optimized Bracers | Kinetic Dynamo | Stacking stagger reduction |
| **Super T-45** | Disguise (needs all six) | Motion-Assist Servos (+2 Strength) | Braced | +1 Strength | +1 Strength | +1 Strength |
| **Cherry Bomb** | Optimized Servos | Nuka Cherry launcher | Kinetic Servos | Kinetic Servos | Overdrive Servos | Overdrive Servos |
| **Pack Pouncer** | Bite: punches bleed | Leap: 3x jump height | Hydraulic Bracers | Hydraulic Bracers | Explosive Vent | Explosive Vent |
| **Dark Whisperer** (stealth on every piece) | Gets into heads: a kill makes enemies nearby flee, +10 to the chance to pacify | The way out: frenzy pulse on a block or gun bash; under 20% health, time slows and you take half damage | Stealth only | Stealth only | Sleek | Sleek |
| **Scrappy Raider** | Rusty Knuckles (punches bleed), headlamp | Shotguns on a block or gun bash, Optimized Bracers | Hydraulic Bracers | Hydraulic Bracers | Calibrated Shocks | Calibrated Shocks |
| **Sapper** | Hazard sight: things that explode are highlighted | **Handy**: more damage with tool-like weapons | Dense | Optimized Bracers | Calibrated Shocks | Stacking stagger reduction |
| **Pharos** | Beacon: allies nearby get more damage and energy resistance | Flash: a block or gun bash fires two flashbangs that stagger enemies, Medic Pump | Recon Sensors | Sensor Array (Perception) | Calibrated Shocks | Calibrated Shocks |

Linings and looks are not changed by this pass. Each suit also has a fixed material (owner, 2026-12-26): see the Material column in [`suits.md`](suits.md).

Every suit's section has moved to its sheet.

## Advanced training for 1.0

**One rank each** (owner). Every training is our own perk with a "wearing power armor" condition, no script and no F4SE. Being our own copy is what lets it add to a suit's version: the vanilla Pneumatic is a one-rank perk, so a second one should add nothing.

| Training | Copy of | Effect | Costs 1 | Needs |
|---|---|---|---|---|
| Stability Compensators | Pneumatic | Incoming stagger one step down | Agility | Adamantium Skeleton 1 |
| Crushing Blows | Weighted | Melee and punches ignore 10% armor | Perception | Basher 1 |
| Guard Stance | Braced | Less damage while blocking | Endurance | Moving Target 1 |
| Servo Control | Stabilized | 4% steadier scope | Agility | Sniper 1 |
| Fire Suppression | Asbestos Lined, in spirit | Less or no burning | Luck | Refractor 1 |

**Built and partly played 2026-12-27** (`build/training.py`): all five can be learned from the tape, Guard Stance reads 15 in power armor, and Fire Suppression "seems to work" (owner). Stagger, armor and scope are not checked. Guard Stance is +15, as Braced. Fire Suppression stops burning and fire on the ground; a flamer's direct hit still hurts, and the scripted rocket exhausts still kill. Fire that only Far Harbor or Automatron adds is covered only where it uses the game's fire keyword.

The owner agreed the list. Guard Stance's stat and Fire Suppression's requirement were first proposed there.

- **Guard Stance and Fire Suppression move up** from after 1.0.
- **Armor wear reduction is out:** the owner says it needs the script extender.
- **Left out:** Dense and Dark Whisperer's stealth (owner). Padded was a maybe (owner); left out so blast protection stays Sapper's (proposed).
- **Stagger tops out at two steps:** one from training, one from Berserker's or Sapper's right leg.
- Fire Suppression copies the vanilla immunity perks (`perks/notes.md`, "Fire Suppression Protocols"), not the lining, which checks for something worn.

## Overlap pass, 2026-12-27

Read from the built plugin, not the sheets. The owner would rather have no overlap, but a good one may stay; the stagger reduction is meant to stack. **"Looks like" is the assistant's view; nothing is decided or changed.**

| Overlap | Where | Looks like |
|---|---|---|
| +15 blocking, twice | Guard Stance, and the Braced left arms of Bulwark and Super T-45 (30 in total) | Keep on Bulwark, whose job is blocking. Change Super T-45's to +1 Strength, like its other limbs |
| Punches bleed, and Hydraulic Bracers on both arms | Pack Pouncer and Scrappy Raider: three of six pieces the same | Change Scrappy's helmet, for example to Rad Scrubbers (cleaner food and drink) |
| 10% armor ignored | Crushing Blows, and Kaiju's left arm | Change Kaiju's when he is finished; not in 1.0 |
| A taunt on the helmet | Bulwark on a block, Berserker on a melee kill | Keep: different trigger and reward |
| Kinetic Dynamo, left leg | Bulwark and Berserker | Keep: the owner's call, 2026-12-24 |
| Medic Pump | Bulwark and Pharos (and Kaiju) | Keep: ordinary mod |
| Optimized Bracers | Bulwark, Berserker, Sapper, Scrappy Raider | Keep: ordinary mod |
| Calibrated Shocks | Scrappy Raider, Sapper, Pharos | Keep: ordinary mod |
| +1 Agility material | Cherry Bomb and Pack Pouncer | Keep: small |
| Faster AP from light | Pharos by day, Dark Whisperer at night | Keep: a good mirror |
| Dense | Sapper, Aegis and Kaiju | Keep: one of them is in 1.0 |

Servo Control and Fire Suppression overlap with nothing.

## To test before building on it

| # | Question | Who needs it |
|---|---|---|
| 1 | **A perk that works only in power armor: yes, played 2026-12-27,** in a bare frame and a full T-60, and off again outside. `WornHasKeyword` `ArmorTypePower`, on a perk entry (x3 damage) and on an ability (+5 Luck); example in `build/test/build_training.py` | All training |
| 2 | **The training menu tape works: yes, played 2026-12-27.** Confirm takes the stat, the perk shows in the Pip-Boy, the page changes by itself | All training |
| 3 | How much does Braced really block? A clean block makes the attacker recoil and costs nothing, so it only matters for hits that push through (Bulwark, 2026-12-24) | Shield arms, Guard Stance |
| 4 | **Kinetic Dynamo and Medic Pump: yes, both, played on Bulwark 2026-12-24.** | Bulwark, Berserker, Sapper |
| 5 | Can a script react to being hit, and can an effect reach allies nearby, settlers included? Bulwark now needs only the second half: Guardian goes off on a block | Bulwark, Pharos |
| 6 | Does two of the same stack (Dynamo on a leg plus Cherry Bomb's on the torso; Optimized Bracers three times)? | All: it can now happen |
| 7 | **The jump bonus works in power armor: yes, played on Pack Pouncer 2026-12-24** (`JumpHeightMult` at 3) | Pack Pouncer |
| 8 | Do landing blasts (about 100 with two vents) beat punching, or hurt settlers and turn them hostile? If so, one vent | Pack Pouncer |
| 9a | Longer throws: worked, but the aiming arc did not follow; dropped 2026-12-26 | Sapper |
| 9b | Can a script find and highlight mines and explosive tanks nearby without costing frame rate? | Sapper |
| 9c | **`IsInList` matches a list of chosen weapons: yes, played 2026-12-26**, also when a script fills the list | Sapper |
| 10 | Does the flash stagger without turning settlers hostile? | Pharos |
| 10a | Do Recon Sensors mark enemies from an arm? | Pharos |
| 11 | Bulwark's helmet with Pharos's or Dark Whisperer's torso: one block does both | All: it can now happen |

Cooldowns must not use `Utility.GetCurrentRealTime()`: it restarts at each launch, which broke the old ones.

## Settled by the owner, 2026-12-24

1. Sapper: tool damage on the torso, Dense on the left arm. Extended the same day: the torso's ability is **Handy** (tool damage; its longer throws were dropped 2026-12-26).
2. Scrappy: Optimized Bracers on the torso beside the shotguns (changed from the left leg the same day), the bleed on the helmet.
3. PR #84: its legs change before it merges. Done: merged 2026-12-24 with Berserker's whole new layout.
4. Kinetic Dynamo stays on the left leg of Bulwark, Berserker and Sapper. Kinetic Servos was considered instead and turned down. **Sapper changed 2026-12-26 (owner): Calibrated Shocks there, Optimized Bracers on the right arm.**
