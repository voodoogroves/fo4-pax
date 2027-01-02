# Juggernaut (working title): T-51 in sentry bot and tank armor

The mockups, reasons and numbers behind the suit. Prototype since 2026-12-25 (owner): where it stands is in [`handoff.md`](handoff.md), what it should be in [`sheet.md`](sheet.md). Not in 1.0 (that is nine sets, `../decisions.md`, 2026-12-23).

**Intent (owner, 2026-12-25):** a juggernaut look. The most brutish suit: heavy armor and lots of defensive capability. The pre-war tank is a second inspiration.

**A special case (owner, 2026-12-25):** it may break some of the PAX rules, and it may not be in the default PAX lineup. What goes on which piece is worked out later, after some brainstorming.

It started from "combo A" (`../sentry/notes.md`), the sentry helmet, hood and neck bar set aside when Bulwark was made. That section keeps them for the Nuka-World sentry, which is paused; if both suits are ever made, they need to look different.

- **Name: open.** Juggernaut is the working title. Set aside for now (owner, 2026-12-25). Considered: Dreadnought ("just not hitting quite yet"), Ironclad ("the iron part is losing me"; it feels weaker beside Bulwark and Berserker), Testudo, Cataphract, Bastion, Barbican, Redoubt. Once it is picked, change `word` and the names in `text.md`; folders and ids can keep the old name, as other sets do.

**Changed since C9 (round 1, 2026-12-25, after the first play):** left arm mirrored from the right (`twin=1`; the hatch ram plate stays in the scripts), legs 1.0 and calves 0.62 with the inside squeezed (`inner=4.5`), helmet 1.12 (`helm`), headlamp on the forehead.

**Round 2 (2026-12-25, after the second play):** calf saddles 6 forward and 1.5 up (`ry=-11 rz=44.5`: the gap behind the shin was about 20, now about 13), their inner wire handle gone and the inner box flush with its plate (`trim=1.6`), shoulder racks 2 further out (`rx=27`) and the neck bar shorter (`barw=.75`). **Lamp:** our red copy (own light, light node and model, the way Pharos does it) was never seen lit, cause unproven; the owner chose Cherry Bomb's way instead: the game's own T-51 lamp mod, untouched, with only the helmet's lamp point moved. It is warm white (power 5; the game's red one has 2). **Color ideas:** `models/juggernaut_scratch/colors.py` draws them.

**Round 3 (2026-12-25, after the third play):** the forehead lamp looked weird, so it hangs on the `Chest` bone at (0, 21.7, 121.5), the cowl's flat front; the helmet is back to 1.0 because at 1.12 it cut through the cowl when the head turned; gold only as trim (`GOLD_BANDS` and `PATCHES` in `writejuggernaut.py`), launchers gray, faceplate ivory. Legs (owner: "do a few things on the legs"): the lip around the knee opening, the arch at the back of the calf, and the T-51's own lines as on the shoulders: hip plate lip, kneecap arc, back of the shin, toes and sides of the foot. A gold dot on the kneecap was tried and dropped (owner: "not feeling the circle dot"). Left plain: the back's medallion (the launchers hide it). The shoulder's faces are in the game's model twice, one facing out and one in: move both.

**Round 4 (2026-12-26, after the fourth play):** the gap behind the calves looked worse (owner: moved "up" and not "in"). Measured: round 2 had moved the piece in and up, and 4 were still open behind the shin. Now `ry=-8 rz=42` (further in, lower; past about -6.5 the shin breaks through), `snug=.75` (the outer side of the calf piece and of the front shell come in together: with only the calf piece, the hollow just moves outward), `short=.65` (the U's two sides a third shorter, owner's idea; at .4 the shell's inside shows). The writer finds the arch's gold on the undistorted piece (`plain`), so these knobs can change freely.

**Round 5 (2026-12-26, played, look approved by the owner):** owner: the back drums looked too big for their place, and the lamp sat low. The two ribbed drums, same size, moved up beside the back launchers, behind the shoulders (`vx=26 vy=-25 vz=124`); where they were, the tank's round hexagonal port with a sentry bot's fusion core in it, one each side (`low=2`, picked from three; `1` is small drums, `3` the tank's canisters, the runner-up). The cores keep the game's own material. The lamp is 3 higher, at (0, 21.45, 124.5); the cowl's flat front ends at about 126. To check: a raised arm against the drums. **After the first look (owner, same day):** the ports and cores face out by 30 degrees and down by 15 (their buried ends go in and up; the other way round was a misreading), and 2 deeper into the back (`lin=-30 lup=-15 ly=-21`), then 2 closer to the wheel valve (`lx=12.5`; 2.8 clear of it); the lamp 1.45 deeper into the cowl, at (0, 20.0, 124.5).

The table below is C9 itself; the settings in use are `C9` in `models/writejuggernaut.py`.

## The look so far: mockup C9 (C8 with Liberty Prime's hatch as the ram plate)

Coordinates: X wearer's right, Y forward, Z up. "Middle" is the centre of the part's box.

| Part | Source | Placement |
|---|---|---|
| Helmet | `dlc01/armor/roboarmor/roboarmorsentryhelmet.nif` (`0100864E`) | scale 1.0, (0, -1.5, 140.65); T-51 helmet off |
| Cowl | the big loose part of `headsentrytype1.nif` | scale 1.4, sideways 0.9, pitch -18 (bottom tucked in), (0, 4.5, 129.5) |
| Belly | `sentryfrontarmor.nif` | scale 1.25, sideways 0.8, (0, 4.5, 112); past 11 from the centre the sides are eased in to a half width of 18.5 ("smooth barrel", owner's pick) |
| Neck bar | `sentrytoparmor.nif` plus its mirrored copy | scale 1.4, sideways 0.85, pitch 50, (0, -17, 143); notched round the launcher tubes, ends capped |
| Back launchers | Cherry Bomb's, unchanged (`shoulder_launchers()` in `models/mockup_cherrybomb.py`) | housing and tube only |
| Shoulder launchers | pre-war tank `setdressing/tank/tank.nif`: three racks, their brackets and the blast shield | scale 0.24, three across each shoulder, facing forward, shield behind, tilted 26 degrees with the T-51 shoulder, at X 25, Y -7 |
| Upper arms | parts 1 and 3 of `armleftsentryarmor.nif` / `armrightsentryarmor.nif`: they lock into one dome | scale 1.15, (27, -8, 111) each side |
| Right forearm | Bulwark's cuff (parts 2, 4, 5), and three of the tank's side pods as bolt-on reactive plates | cuff: Bulwark's fit, width 1.1 (Bulwark is 0.9); pods: scale 0.19, side by side along the outside |
| Left forearm (ram plate) | the bot's back leg saddle, and Liberty Prime's hatch with bolts round the rim and dish | saddle: scale 0.62, closed side out, lobes toward the hand; hatch: along the outside, hinges at the elbow, dish out (`ramp=2`) |
| Back vents | the two ribbed drums from the bot's upper back (loose parts 4 and 5, by size, of `torsosentrybot.nif`) | scale 0.74, (16.5, -28, 106) each side, between the launchers and the fuel drums; for the overheat steam |
| Lower legs, front | Bulwark's `sentryleftlegarmor.nif` / `sentryrightlegarmor.nif` | Bulwark's fit, scale 1.08, 2 further out, inside flattened at 0.8 from the centre line |
| Calves | `sentryrearlegarmor.nif`, the bot's back leg: a saddle with a lobe down each side | scale 0.66, (16.5, -17, 43), inside flattened the same way |
| Lower back | the tank's fuel drums | scale 0.24, across, (0, -22.5, 94) |

**Owner's calls:** the belly with its sides pulled in; Bulwark legs and forearms, bulked up; the Cherry Bomb launchers; the bot's back leg on the calf; legs a little smaller than 1.18; launchers on the shoulders, and bigger; clean ankles.

**Tried and dropped:** no belly (waist too slim); the whole belly squeezed narrower (looks like three bulges); the tank's side pods on the thighs (hidden by the arms); tank treads on the shoulders (owner); the whole tank pod on each shoulder (thin from the front).

## Aegis as a conversion (chat, 2026-12-28). After 1.0

Design only, nothing built. **(owner)** the owner said it; **(proposed)** the assistant suggested it and the owner has not objected. Where this and "The system" below disagree, this is newer.

**The idea (owner):** Aegis is a T-51 you convert and build up from Pax's notes, not a finished suit you find. A converted piece gets some of the new look and an Aegis slot; Aegis parts go in the slot. Converting takes a training investment and materials.

- **Which T-51: only Pax's own, so there is one Aegis (owner leaning, 2026-12-29; not final).** Replaces the 2026-12-28 lean toward any T-51. With Mercury and Kaiju, the rule would be: the three story suits are one of a kind, everything else in PAX is for crafting. Bulwark is the one to hand out to settlers.
  - If it stays (proposed): each limb converts once and the recipe is then gone; training buys progress on this one suit, in a few larger steps; no Aegis slot for other frames, as Mercury is the X-01.
  - Guard against losing a piece (proposed): unique pieces cannot be scrapped, or the recipe comes back when a piece is gone.
  - One repair option for all three suits (proposed): it swaps an old piece for the current version after an update, since none can be crafted anew.
- **What you find (owner):** Pax's unfinished suit and the notes, in the container. **Helmet and torso converted, the four limbs plain T-51.** You can wear it home. Proposed: both Aegis slots empty, so the shoulders start bare.
- **Order (proposed):** find the suit and notes; learn the first training and fit a part; convert the limbs one by one; the same on any other T-51.
- **Two slots a piece:** the Aegis slot, and the ordinary T-51 mod slot with its curated list ([`mods.md`](mods.md)).
- **Launchers are a helmet part (owner):** "on" the shoulders, but a head thing. One helmet mod shows both racks and carries what they fire. Helmet off, launchers gone. Recon Sensors can sit in the helmet's other slot.
- **Other frames, later (owner):** X-01 may get the same slot. The laser pods went to a possible Tesla T-60 ([`../tesla/notes.md`](../tesla/notes.md)), which may get the slot too. Not X-02 or Hellfire. Other frames would pick up only a "dot" of PAX geometry at first; no ideas for them yet. Proposed: the abilities carry over, the plating has to be refitted for each frame.

**What is known**
- Converting by recipe works: every PAX recipe already turns a vanilla piece into ours. It uses the piece up, and probably the mods on it, so the notes should say to strip it first.
- Swapping the arm's model at the station did not work: the Raider arm test was never offered, taken to be because that slot has no name ([`../attachments/notes.md`](../attachments/notes.md), "Arm swap spike result").
- An extra slot beside the usual ones exists in the game: the X-02's Tesla slot, on every piece *(from a wiki)*.
- A helmet mod can show elsewhere on the body: the lamp rides the `Chest` bone. Following both `L_Pauldron` and `R_Pauldron` at once is not tried.
- Today the racks are part of the arm models (`home()` in `models/writejuggernaut.py`), so they have to come off.

**Test first**
1. How does the X-02 add its Tesla slot: its own named attach point, and does it touch the station's slot list?
2. One T-51 piece of ours with an empty slot and two parts that look different: offered, shown, swapped back, still there after leaving the suit and after save and reload?
3. The racks as one helmet mod: still when the head turns, moving when the arms rise, right in the empty suit?

**Open**
- Settled (owner, 2026-12-28): Aegis does not wait for Kaiju; beating him unlocks Kaiju and changing Kaiju's mods. Weapons (owner, same day): Aegis has launchers only, suppression by default and 40mm as a fitting; Kaiju has direct-fire guns, and lasers and the Ion Gun go to a possible Tesla T-60 ([`../kaiju/notes.md`](../kaiju/notes.md), "The guns").
- What each training costs in points, and the materials.
- The Aegis helmet with another suit's arms: the racks may cut into other shoulders.
- The finished prototype stays as it is until this is built.

## The system (chat, 2026-12-26)

Design only: none of it is built. **(owner)** the owner said it; **(proposed)** the assistant suggested it and the owner has not objected.

**Its own system (owner):** a different thing from the PAX sets, maybe its own phase. An end-game suit you configure: a baseline of built-in abilities, plus your own choice of mod on each piece. The frame is an ordinary T-51 for now.

**The base suit is a tank chassis (owner).** "Avoid offense" is a rule for the base only. Players choose offense or utility through the mods, power attacks or punching for example. The list: [`mods.md`](mods.md).

**Slots, where it will likely end up (owner, 2026-12-26: "I think in the end"):**
- **Material:** set, the player cannot change it. Which one is open.
- **PAX Aegis slot:** mostly locked, holding the piece's own bonus; some pieces may get options there later.
- **T-51 mod slot:** a curated list for each piece ([`mods.md`](mods.md)).

**Marking and shooting, split in two (owner, 2026-12-26). Not built; today's return fire answers whoever shoots you by itself.**
- **The launchers (owner):** in combat, every X seconds, they fire at marked targets. Nothing marked: "too bad", they stay quiet.
- **What marks is separate (owner):** (a) Recon Sensors; (b) our own version that marks whoever hits you with a ranged attack; (c) a recon scope on your gun. The parts are loosely coupled: any marker works with any launcher.
- **Proposed:** a new helmet comes with (b), so out of the box it plays as it does now; (a) or another helmet mod replaces it, and (c) works beside either. X stays 20 s. Among the marked: hostile, alive, in front, 6 to 85 m, the farthest first.
- **How the game marks** *(read in its script sources, not tried)*: `ReconScopeScript` puts the target in the quest alias collection `ReconTargets` (`AddRef`) and takes it out after `ReconMarkerTime`, 4000 s by default, so a mark outlasts a fight. A `RefCollectionAlias` can be read by any script (`GetCount`, `GetAt`, `Find`), and `AddRef` from ours would be (b). No vanilla record has to change.
- **Code (proposed):** `ReturnFire.psc` splits: its listening half becomes (b), its aiming and firing half the launchers. The later guns ([`../kaiju/notes.md`](../kaiju/notes.md)) would use the same second half.
- **Test first:** (1) read `ReconTargets` after marking with Pharos or a recon scope; (2) `AddRef` from our script: does the marker show, and does it clear on death?

**Seven points, one of each SPECIAL (owner):** one to operate the suit at all, and one per piece. A piece's point turns on its Juggernaut bonus and lets it take a curated mod. The points can be bought back, so the price is about seven level-ups.

| Stat | Unlocks | Perk needed | Whose |
|---|---|---|---|
| Intelligence 6 | **License**, first | Science! 4 | Owner: science; rank and stat proposed |
| Strength 3 | Ram plate, left arm | Armorer 4 | Owner: Armorer at max; the piece proposed |
| Perception 5 | Return fire, helmet | Demolition Expert 2 | Proposed |
| Endurance 4 | Countermeasures, torso | Chem Resistant 1 | Owner offered this or Medic; Medic is on the mod list |
| Charisma 2 | Stagger reduction, right leg | Lady Killer or Black Widow 3 | Owner; rank proposed |
| Agility 6 | Dense, left leg | Moving Target 1 | Proposed |
| Luck 2 | Reactive Plates, right arm | Scrounger 2 | Owner offered this or Better Criticals; rank proposed |

- **Off-path perks on purpose (owner):** not what a power armor player takes anyway. Turned down as too common: Lone Wanderer, Local Leader. Turned down as a poor fit: Mysterious Stranger.
- **Target (owner):** found around level 25, a player who focuses can finish by 50 or close to it, almost whatever they spent before.
- **Estimate (assistant, three made-up characters found at 25, no bobbleheads, points not bought back):** crafter 43, sneaky gunner 48, melee bruiser 55. Never before 41, when Science! 4 opens. Perk levels are from a wiki; check them in game.
- **Two tiers (proposed):** the base suit by about 50; the best mods, with perks like Intimidation and Ricochet that need a stat of 10, are the long tail to 60 and up.
- **Without the license (owner):** many, most or all of the basic systems do not work. Proposed way: the bonuses check for the license perk, and one penalty covers the whole suit (very slow, no sprint, AP barely recovers), because a mod's own stats, such as armor rating, cannot check for a perk.
- **Unlock order (proposed):** the license first, then pieces in any order; the tape shows the whole price when found; three or four pieces should already feel good.
- **Bigger than other suits, maybe (owner):** upscale it if possible. Untested; doorways, first person and the entry animation are the risks.

**Only one, ever? (owner, 2026-12-27: "may", not decided)** Aegis and Kaiju may not be craftable: you get the one, and can change it a bit. What that means: [`../kaiju/sheet.md`](../kaiju/sheet.md), "Gaps".

**Open**
- What is found at 25: the suit itself, too heavy to drive, or only the tape?
- Paying lowers the stat below what its perk asks for. Does the perk stay? (`../perks/notes.md` lists it as unchecked.)
- Lady Killer and Black Widow are separate perks: the requirement has to accept either.
- The five PAX trainings also cost SPECIAL, two of them Agility.
- A perk for each mod.

## The layout for PAX 2 (chat, 2026-12-31; second pass 2027-01-01)

**Not built; newer than "Abilities: the layout" below.** Each piece does one job, and every reaction runs on AP. **The unique thing goes in the suit's own slot, the generic one in the player's (owner).**

| Piece | Built in | The player's slot |
|---|---|---|
| Helmet | **Marks whoever shoots you** (owner's idea of 2026-12-26; on the helmet: proposed) | Empty. Options: Recon Sensors, Sealed Suit ([`../roadmap.md`](../roadmap.md)), Targeting HUD |
| Torso | **Smoke and stagger burst** at low health, costs AP (owner) | Empty. The parts for Medic Pump and for Kinetic Dynamo are found with the suit: more healing or more AP (owner) |
| Left arm | **Launcher:** anti-missile, costs AP (owner) | Empty (owner). Stagger on a block is an option |
| Right arm | **Launcher:** anti-missile, costs AP (owner) | Empty (owner). Stagger on a bash is an option |
| Left leg | **AP comes back faster while standing still** (owner) | Empty (owner) |
| Right leg | Stagger reduction | Empty (owner) |

- **A real T-51 with Pax's system on top (owner):** the only things the player cannot choose are the material and Pax's own slots ("Built in" above). The regular mod slots all start with nothing in them and take T-51 mods and ours; the headlamp color and other options are free too.
  - **Every normal T-51 mod is allowed, Jet Pack and Overdrive Servos included (owner):** a Jet Pack instead of Kinetic Dynamo or Medic Pump is a foolish choice here, but the player's. Plus ours: Sealed Suit, stagger on a block, stagger on a bash. The lining starts at F (proposed).
  - To check: a Jet Pack's model against the back launchers, drums and fusion cores.
  - To check: lamp colors. The lamp sits on the chest, and our red one was never seen lit.
- **The marking answers, it does not scout (owner):** it marks whoever is hurting you. Recon Sensors mark before the fight, so the two do not repeat each other.
- **AP is the shield's power (owner):** it limits the whole suit, so the suit wants more of it: Kinetic Dynamo on the torso, Kinetic Servos on the legs. Sprinting and power attacks eat into it.
- **Countermeasures are taken apart (owner: one job a piece):** the Stimpak goes, as Medic Pump is the player's choice. Proposed: the half damage goes too, since the suit has Lining F and double armor health.
- **Limiters (owner):** an effect either spends something and has a very small cooldown, or spends nothing and has a longer one, but not very long: long cooldowns break over saves. A consumable was considered (canisters, antifreeze, Stimpaks, frags); AP won.
- **Numbers (proposed, to play):** a launcher shell 10 AP, 3 s for each arm; the burst 40 AP, under 30% health, about 5 s. Too little AP: nothing goes off. If Kinetic Dynamo lets the burst repeat without end, raise its cost first.
- **Left leg: Potential Energy** (name: owner, 2027-01-01, "something like"): Kinetic Servos the other way round, AP while standing still. **The same effect as on Mercury's legs (proposed, try first):** it adds 1 AP a second directly, on top of ordinary recovery, which runs here because Aegis spends AP in single shots. That is one 10 AP shell extra in 10 s. If the suit recharges too slowly, raise it or use a faster rate instead. To check: whether turning in place or blocking counts as moving.
- **Dense is gone (owner):** the Blast Drill training and a high armor value are enough; it was for the early T-45 and Raider tests. A frag at 1,580 DR costs about 32, 24 with Blast Drill, 16 with Dense *(calculated)*. Blasts hit the legs hardest, so watch those.
- **Material:** fixed (owner); the Explosive Shielding paint's effect, as understood from the chat.
- **Two stagger options for the arms (owner), general arm mods that other suits may use too:** left arm, a small stagger burst on a **block**; right arm, the same on a **bash**. Both cost AP (about 15, proposed). A gun cannot block, so the left is for melee and fists and the right for guns.
  - The block one is the ram plate, built and played, but free today: it needs the AP cost. The bash one can listen as Scrappy's shotguns do (`papyrus/PAX/Defend.psc`).
  - A bash burst on Aegis was turned down on 2026-12-26 as too strong and offensive; it was free then.
  - **The Shredder minigun is not left out (owner):** if its spinning bashes drain the AP fast, "that's fantastic": you stop because you run out. To check: whether its spin sets the burst off at all.
- **Empty slots (owner):** the suit does not need them for its core job. It also fits the story: Aegis is found with only the helmet and torso converted, so converting each arm switches on a launcher.
- **The arms' look stays (owner):** both forearms with the three tank pods, which "looked good". Braced still waits for a real shield.
- **Reactive Plates are out (owner):** half the damage back is far too strong for a limb.
- **No blast blanket (owner):** auras like that stay with Sapper and Pharos.
- **Marking (proposed way):** return fire's listening half (`OnHit`, from a distance, hostile) and the mark Kaiju's punch puts on (`ReconScopeEffect`), both played apart. To check: the mark given by a script to someone far away, and that it clears when they die.

## Anti-missile launchers (chat, 2026-12-31; on the arms since 2027-01-01)

**Newest (owner, 2027-01-01): one launcher on each arm, two independent systems.** Each sees a threat, fires **one shell** and waits a few seconds (3, proposed). Neither knows of the other. This replaces the three-shell burst from one shoulder, the turns and the helmet in the table below; trigger, real blast and AP stand.

| Chance per shell | One arm | Both arms |
|---|---|---|
| 40% | 40% | 64% |
| 50% (proposed start) | 50% | 75% |

- **The model already fits:** the racks are part of the arm pieces, on the pauldrons (`home()` in `models/writejuggernaut.py`). Making them a helmet part (2026-12-28) was never built and is no longer needed.
- Proposed: each shot leaves from the next of the arm's three tubes.
- **The cooldown against the fuse:** a frag has about 2.5 s, so at 3 s an arm gets one try at it, at 2 s maybe two.
- Both arms usually go for the first missile, so a barrage still gets through.

**Not built.** Replaces return fire on the helmet once it works. **(owner)** the owner said it; **(proposed)** the assistant suggested it and the owner has not agreed or objected.

**Idea (owner):** the shoulder launchers shoot down grenades and missiles in the air, as a player can in VATS. It came from Sapper, and it protects both the wearer and the people around them. Return fire is liked but "doesn't quite feel 100% right".

**Return fire is kept, not deleted (owner):** script, records and settings stay for use elsewhere. The King in Yellow, or another suit that strikes back, is one idea.

| Part | How | Whose |
|---|---|---|
| Trigger | In a fight, a grenade or missile is heading toward the wearer | Heading: proposed. The owner wants enemy fire only, if we can tell |
| Shot | **One shoulder answers each threat:** its three tubes in quick succession, thump thump thump, then it resolves. The next threat gets the other shoulder. Right first | Owner |
| Simpler version | Two shots, one from each shoulder: lower chance, maybe easier to code | Owner |
| Hit | It blows up in the air, where it was. **A real blast:** it hurts whoever is under it | Owner |
| Miss | It goes through and lands where it was going | Owner |
| Reload | A shoulder that has fired needs a while before it can fire again | Owner; each on its own timer: proposed |
| Cost | AP: **it always fires all three, if there is enough AP for them.** Ammo was the other idea | Owner |
| Too little AP | It does not fire at all, rather than one or two | Proposed |

- **Barrages are the weakness (proposed):** with both shoulders empty, the third missile in a row gets through.
- **The chance (proposed):** rolled when the shoulder fires; the shells are for show, since truly hitting a missile in the air would almost never work. One roll for the whole burst does the same as one for each shell. To start:

| Chance per shell | Burst of three | Pair |
|---|---|---|
| 40% | 78% | 64% |
| 50% | 88% | 75% |

- **If 78% plays too strong, drop to two shells (owner):** 64% is still far better than nothing. Proposed: make the number of shells a setting at the top of the script, and keep both from the same shoulder.
- **Three from one side should be no harder to code than one from each (proposed):** `ReturnFire.psc` already has a point at each shoulder, three tube places a side, the aim and the thump. The pair would empty both shoulders at once, so nothing is left for a second threat.
- **Why one quick burst:** a fast missile has to be found only once, not again for every shell.
- **Whose shot it is:** as far as we know a script cannot ask a projectile who fired it without the script extender. So, two looks: getting closer and going to land near counts, going away does not. That leaves out the wearer's own shots and covers friends standing close. An ally's shot passing by could still be taken for a threat.
- **Why AP:** no extra ammo to carry, and it fits the guideline of limiting a strong effect with something the player spends (`../decisions.md`, 2026-12-30). Mercury's cloak showed that AP drained in power armor also drains the fusion core; whether AP taken by a script does too is not tested.

**What we know (Sapper's catch test, played 2026-12-31, [`../second-look.md`](../second-look.md)):** a script finds a thrown frag at once, looks about 7 times a second, and deleting it stops the explosion. Only the player's own frags were tried.

**Test first, in this order**
1. **A raider with a missile launcher:** does the search find a missile in flight, from an enemy, and soon enough? At 2500 units a second (the sentry's hand missile) it covers about 5 m between looks, so about six looks from 30 m *(calculated)*. The launcher's own missile speed has not been read.
2. Does deleting that missile stop its explosion, as with the frag?
3. An enemy's thrown grenade; then what bursts on contact, like a Molotov.
4. What seven looks a second through a whole fight cost in frame rate. `papyrus/PAX/CatchTest.psc` is the place to start.

**Open**
- How near is too near to shoot at?
- What counts: mini nukes, Molotovs, artillery, mines thrown by a script?
- The numbers: chance, AP and reload time, once played.

## Abilities: the layout (chat, 2026-12-25; two sessions compared and merged the same evening)

Planning only: nothing built, no records read for it. **(owner)** the owner said it; **(proposed)** the assistant suggested it and the owner has not objected. All numbers are starting guesses.

**Direction (owner):** defensive first. Avoid straight offense and watch offense by proxy. A porcupine and snapping turtle mix is fine.
**The line (proposed):** the suit only hurts things that come at it or shoot it.

| Piece | Effect | Whose |
|---|---|---|
| Torso | **Countermeasures:** a ring of smoke around the wearer from the back tubes, less damage taken for a while, and a Stimpak | Owner |
| Helmet | **Return fire** from the shoulder launchers | Effect: owner. On the helmet: proposed |
| Left arm | **Ram plate:** a block shoves back what is in front | Owner's shove and the name agreed; the arm proposed |
| Right arm | Reactive Plates | Owner is fine with them; the arm proposed |
| Left leg | Dense (explosions x0.5) | Owner; the leg proposed |
| Right leg | Stagger reduction (its home slot) | Owner |
| Every piece | Lining F (100 DR and 100 ER each) and extra armor health | Owner; how much health is open. Proposed: a plain +100% (Bulwark has +50%) |

- **Which launcher does what** (owner, 2026-12-25, later the same day; swaps the first version): the shoulder launchers face forward, so they do the suppressive fire; the back tubes make the smoke cloud in a ring around the wearer. It also puts the smoke's tubes on the torso, the piece that holds the effect, and the return fire's launchers on the arms while the effect is on the helmet (open: what happens with other arms on).
- **Countermeasures, built and played 2026-12-26:** it goes off, uses the Stimpak, and the steam "does come from the back, which is cool" (owner). `papyrus/PAX/Countermeasures.psc`. The push back is the ram plate's stagger, not a throw, for the same reason. Damage: our copy of Emergency Protocols' perk (its damage-taken entry at 0.75, so 25% less, then 0.5, half, because gunners downed the wearer (owner, 2026-12-26), with the Stimpaks on their own 10 second timer; 60% was "too much", the suit "already has a lot of armor and things multiply", owner; for comparison, Emergency Protocols is half damage and 25% more speed for as long as health is under 20%, and Medic Pump uses a Stimpak under 50%, at most every 5 seconds *(read)*, without its health condition), given and taken by the script. Steam: `SentryBotOverHeatParticles`, then the event `stage3`, as the bot's script does; stopped when the protection ends. Sounds: the burst of steam first, as the cue, and the machinery at the end; it was the other way round at first. Smoke: eight of the game's small smokestack plume (`00036182`), the owner's pick out of four "if a bit dark", so ours is a lighter copy (`models/writesmoke.py`); not picked: steam vent `0010CBE0`, pipe jets `000E37A5`, large smoke `000D5E82`. They stand at 0.6 size, laid again when the wearer moves off. The artillery flare's smoke (`000A133A`, below) is one tall signal column, so it is not used. The lighter smoke, the steam as the cue, the smoke keeping up and 25% are all good (owner, 2026-12-26). Cooldown 20 seconds from the start (10 on, 10 off; proposed): 60 was "huge" beside Medic Pump and Emergency Protocols (owner). Health is looked at four times a second, so fire counts too; only in combat, or an old wound would eat a Stimpak a minute.
- **Countermeasures, the plan** (owner): go off at lower health than Medic Pump (50%) and higher than Emergency Protocols (20%). The owner said 30 to 35% with the Stimpak tied to the same trigger; proposed: 35%. It moves with the wearer (owner). Proposed numbers: 60% less damage, 10 seconds, 60 second cooldown. **No damage boost and no speed boost.** Replaces the "last stand" idea, and settles smoke over grenades.
  - **Shove on the burst** (proposed): when the ring goes off, enemies within about 5 m stagger or get pushed back once. The owner likes the push back; this keeps it all round here, while the ram plate only shoves what is in front.
  - It cannot save the wearer from one hit that goes from above 35% to dead. Leave the stock Medic Pump off: it would heal first, at 50%.
  - Smoke to borrow *(read)*: the artillery smoke grenade, `ArtillerySmokeFlareExplosion` `000A133A`. It must not blind the player or hurt the frame rate.
  - **Overheat steam** (owner, 2026-12-25): the sentry bot's overheat steam plays on the suit when the smoke fires; extra parts can go on the back to carry it if needed. Found *(read, not tried)*: `actors/createabot/characterassets/sentrybotoverheatparticles.nif` (art object `SentryBotOverHeatParticlesO` `000B6EE7`, visual effect `SentryBotOverHeatParticles` `000B6EE8`), with attach points named `Root`, `Spine1`, `LUpperArm` and `RUpperArm`; sounds `NPCRobotSentryBotOverheatEnter` `001C41BF`, loop `001C41C0`, `Exit` `001C5016`. Pack Pouncer plays a `VisualEffect` on the player the same way (`papyrus/PAX/PouncerSputter.psc`).
  - Proposed: steam runs for as long as the damage cut lasts, so it shows when the protection ends.
- **Return fire, third version (played 2026-12-26: "arc looks good"):** lobbed smoke canisters, because the second flew "straight-to the ground in a line" and looked too orange; the owner wants tube launchers and suppression. The gas grenade's model (white trail), the grenade launcher's sound, no fire, light or debris, and a plume of our smoke for 5 s where it lands. The owner picked smoke alone over the ram's sonic burst and smoke.
  - A projectile's speed is fixed in its record, so there are 11 launchers from slow (700) to fast (2832) and the script takes the slowest that reaches. Indoors the fastest, nearly flat.
  - **Projectile gravity, measured:** a missile-type projectile falls at about its record's gravity x 686 units a second squared (9.81 m x 70). Worked out from the owner's exit save: five canisters (gravity 2.0) had landed at one spot, about 1390 against the 1373 aimed with. A save (`.fos`) is not compressed, and holds each script's variables and the positions of placed objects.
  - **`FindAllReferencesOfType` did not find the smoke an explosion had placed:** 20 plumes were still in the save. The smoke now carries its own script (`PAX:SmokePuff`), as the game's own do, and clears (played 2026-12-26).
- **Return fire, second version (played 2026-12-26: "flow is much better"):** three pairs, one from each side, outer launchers to inner (owner's idea), 0.75 s apart, aimed at the **feet** (owner's idea): the first version fired but nearly always missed, because a near miss at chest height flew on and burst far behind. One of a pair goes where the target is, the other where they are heading; the missile is faster (3500) and the blast reaches 300. Straight, not lobbed: an arc needs the game's gravity worked out first.
- **Return fire, first version:** `papyrus/PAX/ReturnFire.psc`. Listens to hits (`OnHit`) for 1 second, picks the farthest shooter between 6 and 85 m and within 90 degrees of straight ahead, then four missiles 1.5 s apart, left and right in turn. The missile is the sentry bot's hand missile (`00216361`: no drop, 2500 units a second), our copy with a blast that does nothing itself; `ReturnFireHit` has the player stagger and hurt (5) whoever hostile it catches, as Pharos's flash does, so no limb damage. Aim: the target is looked at twice, 0.1 s apart, and led by its speed. On 60,000 made-up targets running straight at up to 600 units a second, the worst miss is far inside the 200 unit blast *(calculated, not played)*; one that turns or stops while the missile flies (2.4 seconds at 85 m) can still be missed. It fires from the shoulders whichever arms are worn.
- **Return fire, the plan** (owner): a reaction to being shot. It picks the **farthest** shooter in range and fires a series of **four**, a second or two apart, to lock that one out. Very little damage, and stagger. **No limb damage** (owner, later on 2026-12-25; it was in the first version).
  - Proposed: gather who hit you for about 1 second, then pick; 1.5 s between missiles; about 20 s cooldown counted from the last missile, so a lone enemy or a boss is not locked down for good; small blast, hostile only, the Cherry Bomb way; stop if the target dies, no new target.
  - Why the farthest: Reactive Plates and the shove deal with anyone close.
  - Probably reacts only to shots that hit, not near misses. A runner at long range needs fast or slightly homing missiles. A flat shot from the shoulders should avoid most ceilings. Proposed: only answer shooters in front of the wearer, so missiles never leave backwards and flanking still works.
  - Smoke ring (proposed): start from Cherry Bomb's standing shot, which goes straight up and bursts (`../cherrybomb/notes.md`). Indoors a low ceiling may catch it.
- **Ram plate, now a sonic burst and a big stagger (owner, 2026-12-26; played, works):** the throw below locked down two super mutants even at 5.5, not through its timing but because flying, lying and standing up take so long. The look is the mirelurk king's sonic blast (`EXPL` `000EA8F9`, our copy without push, sound or screen effect), one at the arm on every block: half size and without its particles (`models/writeburst.py`), because full size with one more on each enemy was "too much (and too many)" (owner). "The sound is good" as an audible trigger; maybe a bigger "thunk" (owner). **Only on a successful block (owner, 2026-12-26):** "just hitting block staggers everyone", so it now waits for a melee hit caught on the block (`OnHit`; which signal to trust is shown in the test message). Blocks work (owner, 2026-12-26). **Sound: the behemoth step `000F4917`** (owner's pick), out of six tried; the others were the Captain Cosmos sonic rifle, sledgehammer on metal `002313ED`, cryopod bang `001678FF`, Liberty Prime step `000D2AA0` and vault door shut `001A7FEE`. The stagger is 4.0, as Pharos's flash.
- **Its first version, a throw, built 2026-12-26, played the same day ("wildly amusing", owner; but thrown too far, and never on a bash: it could lock a boss). Now blocks only, no cooldown, force 5.5:** `PushActorAway`, as the game's Pain Train perk does (first at force 8; its is 9), on everyone hostile within 220 units and 60 degrees of straight ahead, found the way Pharos's beacon finds friends. Those with the game's `NoStagger` keyword, behemoths and mirelurk queens get a stagger instead. The first plan was: trigger, proposed: a block or a gun bash (`papyrus/PAX/Defend.psc`), because a gun cannot block. The shove does not need a shield (owner), and the name keeps it out of the "every shield arm is Braced" rule. A clean block already makes a melee attacker recoil (`../sentry/notes.md`), so the shove has to do more, like knocking back everyone in front (proposed).
- **Reactive Plates** throw 50% of melee damage back; the description says nothing of taking less. Berserker's torso has them too since 2026-12-28.
  - **Answered 2026-12-31: gone from Aegis, and no Welded Rebar either;** "The layout for PAX 2" above. **To revisit (owner, 2026-12-28):** Aegis may change to Welded Rebar: too weak for Berserker's torso, but still good on a limb here. Berserker is the melee suit and has to be punishing, so it got the Reactive Plates. Welded Rebar is the Raider torso's mod, so an arm needs our own copy with an arm's target keywords, as Reactive Plates has now (`REACTIVE_ARM` in `build/juggernaut.py`); Berserker's old copy (`0x040009D1`) is made for a T-60 torso. Whether Welded Rebar works from an arm is not tested. **How strong:** both raise the same actor value (`0x35F`), Reactive Plates by 50 and Welded Rebar by 10 (read from the game file, 2026-12-28), so Welded Rebar should send back 10%, a fifth as much. Worn together they may add up to 100% with both Reactive Plates, or 60% with Welded Rebar on Aegis *(not tested)*.
- **Fire resistance is not on this suit:** it stays with the Fire Suppression training (owner).
- **Set aside when the sessions were merged (proposed):** the back tubes as a separate melee-hit blast (the ram plate and the burst cover it), Targeting HUD on the helmet (return fire takes the slot), Asbestos Lining (see fire resistance above). **Titan's:** the owner is unsure because it is a legendary mod; Almost Unbreakable is one too, so plain armor health replaces it. **Kinetic Dynamo:** dropped by the owner.
- **No added cost, and no slowdown** (owner, 2026-12-25): it is slower by absence. Other suits get more AP to sprint, or sprint faster; this one gets nothing for speed or AP. Keep it that way when filling slots.
- **The usual lineup rules, for reference:** special effects on the torso and helmet, ordinary mods on limbs (`../decisions.md`, 2026-12-24); a moved Medic Pump on the right leg (`../balance-pass.md`). This suit may break them. The shoulder launchers are part of the arm models.

### Test first
1. Can a script see who shot the wearer, and fire at that target from the shoulder launchers? **The model does not set the direction, the script does:** Scrappy's shotguns and Cherry Bomb's launchers place a hidden marker, turn it with `SetAngle`, and fire from it (`papyrus/PAX/TorsoVolley.psc`, `CherryLauncher.psc`, *(source)*). New here: turning the marker toward a chosen enemy, up and down included, and leading a moving one.
2. Can a missile stagger with very little health damage, and no extra limb damage?
3. Can a block push back several enemies, and leave settlers alone?
4. Does the overheat steam sit right on power armor? Its attach points are the bot's; the power armor skeleton may name or place them differently. If not, a copy with our own points.
5. ~~Does Reactive Plates work from an arm?~~ Yes (played, 2026-12-26). Dense also cuts grenade damage from the left leg, compared with the leg on and off.

## Arm look: built into C8, ram plate changed in C9 (2026-12-25)

Uneven arms, so each shows what it does: a broad ram plate on the left, bolt-on reactive plates on the right.

- Not a round buckler (Bulwark has the manhole cover) and not the wasteland leg plates (Berserker's forearms).
- Tried: the blast shield as it comes (a thin sheet that floated off the arm), and curved the other way (the saddle broke through it).
- **Ram plate dressing: three tried, the hatch chosen (2026-12-25; the owner left the pick to the assistant).** The owner wants bolts and rivets all over it. `ramp=` in the render command:
  - `1` bolted frame: the C8 slab with a rim, X ribs, hex bolts and a centre boss. Reads best from a distance, but reaches about 7 units further out than the others.
  - `2` Liberty Prime's hatch (`actors/libertyprime/hatch/libertyprimehatch01.nif`): thick rim, hinges at the elbow, ringed dish, bolts round the rim. Sits closest to the arm. **Chosen.** Its round dish is a little like Bulwark's manhole cover; if that bothers, swap the dish for the X ribs of `1`.
  - `3` Brotherhood barricade plate (`architecture/airport/barricade/bosbarricadeplatebend02.nif`): a full grid of rivets. The most rivets, but smaller and tilted off the arm.
  - Rejected: the Yangtze submarine hatch (round, too like Bulwark's).
- Check: hand and elbow clearance; the belly already cuts the arms at rest; whether the ram plate blocks the first-person view.
- Fallback: cuffs on both arms, blast shield on the left only.

## The cowl goes with the helmet (owner, 2027-01-02; not built)

Part of the cowl should belong to the helmet piece, as Cherry Bomb's dome does, so a stock T-51 helmet takes it away. Aegis's pieces should also fit our other T-51 suits. Plan: [`../t51-parts.md`](../t51-parts.md).

## To solve

- **Legs:** the shells are very wide and nearly meet. Expect clipping when walking or sprinting; test in game before polishing.
- **Arms:** the belly's sides cut into the arms at rest (roughly 1 arm point in 20). Trim where the arms hide it.
- **Shoulder launchers:** may hit the cowl when the arms go up.
- **Ankles:** the shared power armor frame stands out past the leg shell. The mockup tucks the T-51 shin in and swells the shell's lower front over the frame; the real model needs a clean version.
- **Belly texture:** its flattened sides may stretch or bunch.
- **Not done:** first-person arms.
- **Paint:** ivory with old gold picked 2026-12-25 out of four; round 1 is `models/makejuggernaut.py`: new T-51 palettes, the other textures recolored inside their compressed blocks, colors in `colors.py` ("ivory").
- **Frame:** the T-51 already carries Cherry Bomb, Sapper and Pharos.

## Files

- Scripts: `models/juggernaut_scratch/`. Run them from there; `build/juggernaut-quick.sh` unpacks the tank and the hatch they need into `work/juggernaut/src/` (the barricade plate of `ramp=3` is not unpacked). The real models: `models/writejuggernaut.py`, which holds the same C9 settings.
- Render C9: `python3 -I full.py jugg_C9 ramp=2 fix=1 leg=1.08 rear=.66 rz=43 arm=1.1 drum=1 rack=2 rk=.24 arms=1 vent=1 flip=1 psink=1 sh=.31 shw=.82 vk=.74 vx=16.5 vy=-28`. `ramp=1` or `3` gives the other two ram plates, and `armview=3` for the left arm alone. C8 is the same without `ramp`; C7 is also without `arms`, `vent` and what follows.
- Pictures, on the Deck only: `work/renders/juggernaut/` (`jugg_A` to `jugg_C8`, `ram_1` to `ram_3` for the arm alone, `jugg_C9` for the whole suit, `jugg_C9_frame` with the bolted frame; `src_*` are the source parts alone).
