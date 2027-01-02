# Zaku: what the pieces do (plan)

From a chat, 2027-01-01. Nothing here is built or tested. "Owner" marks the owner's own words; the rest is the assistant's proposal. The look and the open fitting questions: [`handoff.md`](handoff.md).

**The idea:** the helmet marks targets, the torso's gun fires at them by itself, and an arm makes it fire more often.

| Piece | Job | Status |
|---|---|---|
| Torso | The gun: fires at the **furthest** marked target when off cooldown | Owner |
| Helmet | The target designator: Recon Sensors | Owner |
| One arm | Shortens the gun's cooldown | Owner: "it could change the cooldown, sure" |
| Other arm | Less hip-fire sway | Owner's idea, a "maybe" |
| Legs | Open | |

Which arm gets which job is open. The shield is on the left arm.

## The torso

- **When (owner):** off cooldown, a target is marked, and for the missile launcher, you carry a missile.
- **Safe zone (owner):** explosive guns do not shoot anything within about 5 m. First check how wide the missile's blast is: if it is wider than 5 m, a target at 6 m still hurts the wearer.
- **Accuracy (owner):** not very accurate; it depends on the wearer's Perception and on the gun. Proposed: the missile loosest, since the blast covers a miss; railway and gauss tightest.
- **Cost:** the missile itself. The owner is fine with burning AP or core too, but is not sure it is needed on top of ammo. Proposed: ammo only, because of the 2027-01-01 rule (spend something, short cooldown) and because Aegis is the suit that runs on AP.
- **Proposed:** hold fire while sneaking, as Kaiju's guns do, and when a friend stands near the target.

## What exists already

- **Kaiju's shoulder guns,** `papyrus/PAX/KaijuGuns.psc`, built and played: they read the game's list of marked enemies (`ReconTargets` of `ReconScopeQuest`), fire from 5 to 50 m, only at hostile targets in view, aim better with Perception, and stay quiet while sneaking. They pick the **closest** target, so that part changes. See [`../kaiju/abilities.md`](../kaiju/abilities.md).
- **Recon Sensors** on a suit piece: played on Pharos's arm. They fill the same list.
- **Missiles fired by a script:** `papyrus/PAX/ReturnFire.psc` (an early Aegis version) picks the farthest shooter and fires missiles at them.
- **Hip fire and reload on an arm:** Scrappy has them ([`../scrappy/sheet.md`](../scrappy/sheet.md)); tighter hip fire is played.

## To settle

1. The cooldown and damage for each gun, and how much the arm takes off.
2. **Do Recon Sensors mark when firing from the hip?** Our notes say they mark what you aim at. If they need aiming, a hip-fire arm works against the helmet, and steadier aim while sighted may fit better.
3. Both legs, and whether the jump assist goes on one.
4. Taking a missile from the inventory by script, and the wearer getting XP for the gun's kills: not tested. Kaiju's notes have an open question on XP.
