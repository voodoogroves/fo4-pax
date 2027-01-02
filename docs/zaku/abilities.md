# Zaku: what the pieces do (plan)

From two chats, 2027-01-01; this is the second, and it replaces the first layout. Nothing here is built or tested. "Owner" marks the owner's own words; "proposed" is the assistant's. The look and the open fitting questions: [`handoff.md`](handoff.md).

**How it plays (owner):** you move in with a rifle and the big gun supports you, slowly, by itself. If things get dicey you go hull down: put the weapon away, block, and the gun fires.

| Piece | Job | Status |
|---|---|---|
| Helmet | **The pulse:** marks one more visible enemy every few seconds, the closest first, then outward | Owner |
| Torso | **The big gun:** in combat it fires slowly by itself, at the **farthest** mark | Owner |
| Left arm | **The shield is the trigger:** an unarmed block starts the gun's firing routine, even out of combat | Owner |
| Right arm | Tighter hip fire for the gun in your hands | Owner's "maybe" |
| One leg | Faster reload for the gun in your hands | Owner |
| Other leg | Stagger reduction, copied from Aegis | Owner |

Which leg gets which job is open. These are the suit's own slots; the regular slots stay the player's, without a Jet Pack for now ([`../decisions.md`](../decisions.md), 2027-01-01).

## The pulse

- **Why (owner):** the gun can fire out of combat, so there has to be a way to mark first. Like a radar or IFF.
- **Limit (owner):** a cooldown, one mark a pulse. Proposed: 3 seconds.
- **In sight (owner):** the wearer has to see a target, both to mark it and to shoot it.
- **You can mark everyone and nothing happens (owner)** until combat starts or you block.
- Proposed: enemies only, never friends or neutrals; out to 50 m, as Kaiju's guns shoot.
- It replaces Recon Sensors, so nobody has to aim down sights to mark, and hip fire suits the suit.

## The gun

- **By itself (owner):** slow, only in combat.
- **Tied to the unarmed block animation (owner):** fists up starts the gun. A block with a melee weapon does not, and a gun bash does not.
- **On that block (owner):** one block starts one routine, whatever fits the gun: one shot, a few, or a burst. It is a 2 to 3 second thing already. The reason in the story: with no weapon in hand, blocking really helps the reload.
- Proposed: a routine runs to its end before the next can start, so tapping block does not add shots. No mark in sight: nothing fires and nothing is spent.
- **Safe zone (owner):** explosive guns do not shoot anything within about 5 m. First check how wide the missile's blast is: if it is wider than 5 m, a target at 6 m still hurts the wearer.
- **Accuracy (owner):** not very accurate; it depends on the wearer's Perception and on the gun.
- Proposed: by itself it holds fire while you sneak, as Kaiju's guns do, and when a friend stands near the target. A block while sneaking still fires.

## The guns and what they cost

**The rule (owner):** tie this suit's guns to rarer, expensive ammo. Weight counts as a cost too: most of it is heavy, and in Survival the weight of railway spikes is a big drawback.

| Gun | One block (owner) | Ammo for it (proposed) | What makes it expensive |
|---|---|---|---|
| Missile launcher | 1 shot | 1 missile | Price; weight in Survival |
| Gauss rifle | 1 shot | 2 to 3 rounds, overcharged | Price |
| Ion or solar cannon | 1 shot (proposed) | 1/8 of a fusion core | Cores |
| Cryolator | 2 to 3 shots | 1 cell a shot | Rarity |
| Railway rifle | 3 to 5 slower shots | 1 spike a shot | Weight in Survival |
| *Maybe:* assault rifle | A longer burst | about 12 rounds | Only how many it uses |

- **Proposed: a block costs about one missile, 25 caps,** where price is the limit. Base prices *(web)*: fusion core 200, missile 25, 2mm and cryo cell 10, fusion cell 3, 5.56 2, spike 1.
- **Ion or solar (owner):** they make more sense to look at than the laser, which was only there to check the size. The owner is not sold on fusion cells. The Ion Gun burns cores anyway *(web, [`../kaiju/notes.md`](../kaiju/notes.md))*; the solar cannon uses cells, but our script takes the ammo, so it can take a core. Either model needs its Creation Club pack.
- **Cryolator (owner):** the only one that freezes. The normal one is a short spray, wrong for a gun that shoots far. Proposed: the crystallizing barrel, which should fire ice shots further *(not checked)*.
- The assault rifle as a maybe is the assistant's sorting: its ammo is cheap. The owner named it as the one with the longer burst.
- **The incinerator went to Aegis as a possibility (owner, 2027-01-01):** [`../juggernaut/mods.md`](../juggernaut/mods.md), "Ideas".

## What exists already

- **Firing at marks:** Kaiju's shoulder guns, `papyrus/PAX/KaijuGuns.psc`, built and played. They read the game's list of marked enemies (`ReconTargets` of `ReconScopeQuest`), fire from 5 to 50 m at hostile targets in view, aim better with Perception and stay quiet while sneaking. To change: farthest instead of closest, and only in combat or on a block. They fire out of combat today.
- **Seeing a block:** `papyrus/PAX/Defend.psc`, played. It also answers a gun bash, which this suit should ignore. It can tell bare fists from a melee weapon (`GetEquippedItemType`, 0 is bare fists), which is the check for the unarmed block.
- **Missiles fired by a script:** `papyrus/PAX/ReturnFire.psc`, an early Aegis version, also picks the farthest shooter.
- **Reload and hip fire:** both on Scrappy, 15% each, played ([`../scrappy/sheet.md`](../scrappy/sheet.md)). Reload sits on an arm there.
- **Stagger reduction:** Aegis's right leg, played.

## To settle

1. Which leg gets which job, and whether the jump assist goes in a regular slot.
2. Numbers: the gun's own pace in combat, damage for each gun, the pulse's seconds.

## To check on the Deck

1. **Putting a gun away:** is holstering enough to block with the fists, or does it have to be unequipped? And does a Power Fist give the same unarmed block, and count as bare fists in the script?
2. Can a script add an enemy to the marked list on a timer, and does the mark show?
3. Taking ammo from the inventory by script, a part of a core included, and holding fire at none.
4. XP for the gun's kills. Kaiju's notes have the same open question.
5. Ammo weights, in Survival and out of it.
6. The cryolator's barrel: its range, its look and its size on the back mount. The same for the ion and the solar cannon.
7. The missile's blast radius.
