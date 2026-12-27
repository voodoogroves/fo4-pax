# Kaiju: abilities, the fight, the story and where it happens

**Future idea, after the first release. Nothing here is built or tested.** From a chat on the phone, 2026-12-26 evening. Where this and [`notes.md`](notes.md) differ, this is newer. **The look is not covered here:** the Deck session has it.

**(owner)** the owner said it or agreed to it. **(proposed)** the assistant suggested it and the owner has not agreed or objected. *(web)* read in a guide or wiki, not checked in the game files.

**Pax is not decided as he or she (owner, 2026-12-26).** This file says "Pax". Do not take "he" in older notes as settled.

## Who he is
- The capstone boss (owner). A too-clever sadist who found Pax's Aegis plans and did his own thing with them (owner).
- T-45 frame at the top F level, kitted out by the Deck session (owner).
- About 1,100 DR and 900 ER for the set, worked out from the other suits' numbers, not read.

## The suit: two slots a piece (owner)

| Piece | Slot 1: his own | Slot 2: the mod |
|---|---|---|
| Helmet | Shoulder guns (owner) | Targeting HUD: living things glow (owner) |
| Torso | Poison aura: a Tesla coil, but poison (owner) | Welded Rebar (owner) |
| Left arm | Armor penetration, and marks who you hit (owner; which arm is proposed) | Hydraulic Bracers (owner) |
| Right arm | Poison (owner; which arm is proposed) | Hydraulic Bracers (owner) |
| Left leg | Dense (owner; which leg follows Aegis) | Explosive Vent (owner) |
| Right leg | Stagger reduction (owner; which leg follows Aegis) | Medic Pump (owner) |

- **Already built once:** Scrappy's old bladed and brick arms had poison (3 for 10 s) and armor penetration (10%) on punches, and both worked in play. They count on every unarmed attack, not per hand. See [`../attachments/notes.md`](../attachments/notes.md).
- **Changed late on 2026-12-26 (owner):** the aura took a torso slot, so Medic Pump moved to the right leg, its home slot in [`../balance-pass.md`](../balance-pass.md); it works from there on Bulwark (played 2026-12-24). Explosive Vent moved to the left leg, and Kinetic Dynamo is out.
- **The aura:** only its look is built ([`notes.md`](notes.md)). Proposed: keep it weak, since the right arm's punch is poison too. How it works, its reach and its damage are open.
- Welded Rebar fits only Raider torsos in the game; Berserker has our copy for a T-60.

## How the guns fire
- **Him (owner):** at whoever he is fighting, then a cooldown, then again. No marks: as far as we know marking is player-only.
- **You (owner):** only at marked targets.
- **Marking with the left arm (owner):** the armor penetration mod marks your melee target, because you cannot aim down sights with fists. A recon scope still marks at range.
- Proposed: any melee hit marks, not only punches; farthest marked target first; a minimum range for the 40mm.
- **How:** the old poison arm's perk put a spell on whoever was punched. The same, with a script that adds them to `ReconTargets`. Aegis needs the same test: [`../juggernaut/notes.md`](../juggernaut/notes.md), "Marking and shooting".

## The fight
- **Breaking a piece stops its effects (owner).** Helmet: the guns. Torso: the aura and the rebar. Right leg: the healing. Right arm: the poison punch.
- **Ten Stimpaks (owner)** for the Medic Pump. You loot what he did not use.
- He has to fight bare-handed, or the arms do nothing.
- Getting close hurts: the aura and the rebar both punish melee.
- **Robots are his weak spot (proposed):** they should be immune to poison (check), and his highlight shows only living things.
- Proposed:
  - About 10 s between Stimpaks, so damage can beat the healing. May need our own copy of the pump.
  - A last phase when they run out: a roar, no more healing, faster guns.
  - Cover that breaks, and water he walks out of.
  - About level 50, since his tape upgrades Aegis.

## The story
1. Finding some number of the tapes unlocks a message from Pax: Aegis was stored and hidden after someone found the plans (owner). Five of nine is proposed. The message names the area, not the spot (the rule in `../decisions.md`).
2. Aegis is in a shipping container, with a hint toward Kaiju (owner). A warning note is the proposed form.
3. Kaiju is not placed until you have Aegis (owner). Proposed: his door is there but sealed until then.
4. Beat him: take the suit off his body, and his tape teaches the guns and the Aegis refit (owner; [`notes.md`](notes.md)).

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
- The aura: reach, damage, and whether it runs all the time or only in a fight.
- The SPECIAL cost, and whether his guns fit Aegis ([`notes.md`](notes.md)).
- Pax: he or she?
