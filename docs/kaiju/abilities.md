# Kaiju: abilities, the fight, the story and where it happens

**After the first release. The suit's effects are built for the player, the first shoulder guns included, and partly played ("Built", below). The boss, the fight and the places are ideas.** From a chat on the phone, 2026-12-26 evening. Where this and [`notes.md`](notes.md) differ, this is newer. **The look is not covered here:** the Deck session has it.

**(owner)** the owner said it or agreed to it. **(proposed)** the assistant suggested it and the owner has not agreed or objected. *(web)* read in a guide or wiki, not checked in the game files.

**Pax is "they" (owner, 2026-12-28), and stays indeterminate:** [`../lore/notes.md`](../lore/notes.md), "Who Pax is". Older notes that say "he" are out of date.

## Who he is
- **He is Argus, once Pax's friend and fellow engineer** (owner, 2026-12-29). The story is in [`../collection/war-and-peace.md`](../collection/war-and-peace.md); where "The story" below differs, that is newer.
- The capstone boss (owner). A too-clever sadist who found Pax's Aegis plans and did his own thing with them (owner).
- T-45 frame at the top F level, kitted out by the Deck session (owner).
- About 1,100 DR and 900 ER for the set, worked out from the other suits' numbers, not read.

## The suit: two slots a piece (owner)

**Newer: [`sheet.md`](sheet.md), "The next layout" (owner, 2027-01-01).** The guns go to the arms, the punches mark and no longer poison, and the spines make attackers from behind bleed. The table here is what was built.

| Piece | Slot 1: his own | Slot 2: the mod |
|---|---|---|
| Helmet | Shoulder guns (owner) | Targeting HUD: living things glow (owner) |
| Torso | Poison aura: a Tesla coil, but poison (owner) | Welded Rebar (owner) |
| Left arm | Armor penetration, and marks who you hit (owner; which arm is proposed) | Hydraulic Bracers (owner) |
| Right arm | Poison (owner; which arm is proposed) | Hydraulic Bracers (owner) |
| Left leg | Dense (owner; which leg follows Aegis) | Explosive Vent (owner) |
| Right leg | Stagger reduction (owner; which leg follows Aegis) | Calibrated Shocks (owner, 2026-12-31; was Medic Pump) |

- **Already built once:** Scrappy's old bladed and brick arms had poison (3 for 10 s) and armor penetration (10%) on punches, and both worked in play. They count on every unarmed attack, not per hand. See [`../attachments/notes.md`](../attachments/notes.md).
- **Changed late on 2026-12-26 (owner):** the aura took a torso slot, so Medic Pump moved to the right leg, its home slot in [`../balance-pass.md`](../balance-pass.md); it works from there on Bulwark (played 2026-12-24). Explosive Vent moved to the left leg, and Kinetic Dynamo is out.
- **The aura:** only its look is built ([`notes.md`](notes.md)). Proposed: keep it weak, since the right arm's punch is poison too. How it works, its reach and its damage are open.
- Welded Rebar fits only Raider torsos in the game; Berserker has our copy for a T-60.

## Built, 2026-12-27 (partly played the same day in a test mod, then moved into `PAX.esp`)
All in `build/kaiju.py`; only the guns need a script of ours. Lining F on every piece. After a change here: `build/kaiju-quick.sh --records`.

| Effect | How | Numbers |
|---|---|---|
| Aura | The Tesla Coils' records copied, energy swapped for poison. Their conditions stay: hostile, in combat | 5 a hit (owner); size 10 as vanilla. How often it hits was not found in the records |
| Venom punch, right arm | On-hit spell, any unarmed attack, either hand | 10 poison and 3 bleed a second (owner), for 5 s (proposed) |
| Marking punch, left arm | On-hit spell with the game's own `ReconScopeEffect`, delivered by touch | Marks as a recon scope does; ignores 10% of armor |
| Shoulder guns, helmet | `papyrus/PAX/KaijuGuns.psc` reads the game's list of marked enemies and fires a copy of the machine gun turret's gun | See "The guns", below |
| Legs, rebar, HUD | Dense in the lining, Explosive Vent; Berserker's stagger reduction, Medic Pump; Welded Rebar; Targeting HUD | Vanilla |

- **Why poison and bleed (owner):** a threat, and one poison resist legendary (25) blunts the poison, so the bleed is the fallback. 10 because the bigger poison creatures do that, "and we're a bigger poison creature"; 3 was the first number, never played.
- **Poison resistance** follows a curve like armor's: the game has `fPoisonDamageFactor` 0.15 and `fPoisonArmorDmgReductionExp` 0.365 *(read)*, and the owner looked it up too. By that, 25 leaves about 3.6 of the punch's 10 and 1.4 of the aura's 5 *(calculated)*.
- **Immune or nearly, by race record:** Protectrons 999, Assaultrons and some turrets 488. Deathclaws, mirelurk kings and queens 250.

**The guns (built and played 2026-12-27; the 20-shot burst is right)**
- **Who (owner):** both shoulders at once; the right gun takes the closest marked enemy, the left the second closest, or both the same one. Proposed: from 5 m (closer is for the fists) to 50 m, in front, in view, still hostile; quiet while sneaking.
- **What:** auto pipe rifles (owner). 10 a bullet: a pipe gun's 13 less the rapid automatic receiver's 25% *(read)*. 20 bullets a gun in about 1.6 s (12.5 a second), then 6 s rest (proposed numbers). First 8 a gun, played: "a bit slow and brief". The owner wants more bullets in the same time, not longer fire: something you run from and can take cover from. The game's automatic pipe sounds run at 420 to 900 rounds a minute *(read)*.
- **Accuracy scales with the player's Perception (owner),** between two raider combat styles: auto raider 0.40 at 1, good raider 0.74 at 10 *(read)*. How the game turns that into a cone is not known, so ours: 4 degrees (a pipe gun's own) at 1, 2.2 at 10, opening 0.15 a shot (a turret's 0.4 would end too wide with 20 shots; the last shot's cone is what it was with 8), and up to 1 degree off for the whole burst.
- **Bullets that should meet a standing human** *(simulated)*:

| Perception | 5 m | 10 m | 20 m | 40 m |
|---|---|---|---|---|
| 1 | 65% | 30% | 9% | 2% |
| 5 | 83% | 45% | 15% | 4% |
| 10 | 96% | 60% | 26% | 7% |

- **Strength, played on a generic raider (owner):** about 3 or 4 double bursts to kill after one punch; dangerous to stand in front of, not the only threat. The owner is fine with 10 a bullet because armor cuts it: about 6.4 gets through 5 armor, 5.0 through 10, 3.4 through 30, 2.2 through 100 *(calculated, the game's usual curve)*.
- **XP:** the owner saw XP for a gun kill on enemies already punched. Shots from a script's invisible points gave none on Scrappy, so a target marked by recon scope and never hit is open.

**Play checklist**
- [x] Guns: fire at marked enemies, track them, and the bullets seem to come from the guns (owner)
- [x] Guns: the 20-shot burst: "it wasn't overwhelming but it was meaningful" (owner)
- [ ] Guns: stop when they die; quiet with nobody marked, and while sneaking
- [ ] Guns: two marked enemies get one gun each
- [x] Guns: XP for a kill on a punched enemy (owner)
- [x] Guns: nobody friendly is shot at (owner, the same Sanctuary test)
- [ ] Guns: XP for a kill on one only marked by scope
- [x] Aura: hurts enemies close by in a fight
- [x] Aura: settlers and companions untouched (owner: tested in Sanctuary with Codsworth and 3 settlers, "it was fine")
- [x] Right arm: a punched human keeps losing health (owner; poison and bleed could not be told apart)
- [x] Right arm: more punches do not stack, the drain feels the same (owner)
- [x] Left arm: a punched enemy gets the recon marker, with no script of ours
- [ ] Left arm: the marker clears when they die
- [ ] Legs, rebar, Medic Pump and the HUD work
- [ ] The poisoned look still shows on the torso

## How the guns fire
- **Him (owner):** at whoever he is fighting, then a cooldown, then again. No marks: as far as we know marking is player-only.
- **You (owner):** only at marked targets.
- **Marking with the left arm (owner):** the armor penetration mod marks your melee target, because you cannot aim down sights with fists. A recon scope still marks at range.
- Proposed: any melee hit marks, not only punches; farthest marked target first; a minimum range for the 40mm.
- **How:** the old poison arm's perk put a spell on whoever was punched. The same, with a script that adds them to `ReconTargets`. Aegis needs the same test: [`../juggernaut/notes.md`](../juggernaut/notes.md), "Marking and shooting".

## The fight
- **Breaking a piece stops its effects (owner).** Helmet: the guns. Torso: the aura and the rebar. Right leg: the stagger reduction (the healing, until 2026-12-31). Right arm: the poison punch.
- **Ten Stimpaks (owner).** You loot what he did not use. **He uses them himself since 2026-12-31 (owner), no Medic Pump:** so breaking the right leg no longer stops his healing. To test: whether the game has an enemy use that many, and how often.
- He has to fight bare-handed, or the arms do nothing.
- Getting close hurts: the aura and the rebar both punish melee.
- **Robots are his weak spot (proposed):** they should be immune to poison (check), and his highlight shows only living things.
- Proposed:
  - About 10 s between Stimpaks, so damage can beat the healing. May need our own copy of the pump.
  - A last phase when they run out: a roar, no more healing, faster guns.
  - Cover that breaks, and water he walks out of.
  - About level 50, as a late reward. (The first reason, that his tape upgrades Aegis, is gone since 2026-12-28.)

## The story
1. Finding some number of the tapes unlocks a message from Pax: Aegis was stored and hidden after someone found the plans (owner). Five of nine is proposed. The message names the area, not the spot (the rule in `../decisions.md`).
2. Aegis is in a shipping container, with a hint toward Kaiju (owner). A warning note is the proposed form.
3. Kaiju is not placed until you have Aegis (owner). Proposed: his door is there but sealed until then.
4. Beat him: take the suit off his body, and his tape lets you change its mods (owner, 2026-12-28; no longer the Aegis refit; [`notes.md`](notes.md)). It also gets you the hint to where Mercury is (owner, 2026-12-29).

Proposed: he has been hunting for Aegis and is camped nearly on top of it.

## Where (owner: "sounds ok"; check on the Deck)
- **Aegis: the military barge off Nahant**, by the causeway south of Lynn Pier Parking: army vehicles and a shipping crate *(web: gamerguides, "Exploring Nahant")*. A guide's "cargo crates, two APCs, and some mechanical guards" is probably the same place *(web: Prima, zone 4)*.
- **Kaiju: under Lynn Pier Parking.** Deserted, three levels, the lowest flooded, a walkway to the beach *(web: Fallout Wiki)*. The lair is our own interior behind a new door.
- **Backup lair:** Old Gullet Sinkhole, a flooded cave joined to a house basement *(web)*. A side quest already goes there (Brent Savoldi).
- **Not Coastal Cottage:** a settlement, and many mods change its hole.

## Test first
1. Does a broken piece lose its effect by itself, on an NPC?
2. Do punch poison, armor penetration and the Medic Pump work on a plain raider wearing them? We have only run them on the player.
3. Does `AddRef` to `ReconTargets` from our script mark someone?
4. The barge and the garage: what is really there, any quest or mod use, who guards them, room for a door and for power armor.

## Open
- How many tapes unlock the message?
- The aura's reach, once played (damage 5, only in a fight).
- The SPECIAL cost ([`notes.md`](notes.md)).
