# Bulwark: build sheet

**Job:** stand in front. Block, and everyone turns on you while your friends heal.
**Frame:** T-60. **State:** new layout planned, not built; the old one is built, played and locked. **Look:** sentry bot armor, hazard orange plates, a manhole cover for a shield. Fixed.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Block taunt:** every block turns enemies already fighting within 14 m on you. No cooldown | Moved from the left arm; built and played there |
| Torso | **Guardian:** every block in combat heals everyone nearby who is not hostile, 5% of their full health | New, needs a script |
| Left arm | **Shield:** less damage while blocking | The effect shared with Super T-45's shield arm |
| Right arm | Optimized Bracers | Its own slot; no change |
| Left leg | Kinetic Dynamo | A torso mod, moved to its home slot |
| Right leg | Medic Pump | A torso mod, moved to its home slot |

**Numbers:** Lining F, health +50%. The defense is the armor itself; the taunt gives no resistance.

No tether: every piece works without the Bulwark torso.

## Details

Starting guesses. **(owner)** was said by the owner; **(proposed)** has not been confirmed.

- **Guardian heals** companions, settlers, faction members and bystanders (owner). It does not heal the wearer; Medic Pump does that (proposed).
- **Guardian goes off** on every block, only while you are in combat, and heals 5% of each person's full health (owner, 2026-12-24). No cooldown: blocking is slow enough by itself. It uses the block detection the taunt already has. This replaces "when you are hit" in the first plan.
- **Guardian's reach** is 14 m, like the taunt (proposed).
- **The shield** takes off 15% while blocking, as a starting number to measure in the test launch (owner, 2026-12-24). The same amount on both shield arms, as a direct cut to damage with no extra cut for explosions (proposed).

## Gaps
What the build has to change. The code still holds the old layout.

1. Helmet: move the taunt here from the left arm. VATS Matrix Overlay and Padded go.
2. Torso: build Guardian. Medic Pump and Dense go. **Waits for test 5.**
3. Left arm: the shared shield effect. The taunt and Braced go. **Waits for test 3.**
4. Left leg: Kinetic Dynamo. Pneumatic goes. **Waits for test 4.**
5. Right leg: Medic Pump, with its healing. Pneumatic goes. **Waits for test 4.**
6. Take out the tether: the torso's marker keyword, the conditions, and the taunt script's check for the torso. Retired ids are never reused.
7. Recipes: follow the new mods, and drop the light metal armor mods the old linings borrowed. The Blood Pack and Intimidation 1 move from the left arm to the helmet with the taunt (owner, 2026-12-24).
8. Put the words in [`text.md`](text.md) in the game with the new layout. They are the assistant's drafts; the owner is fine starting with them (2026-12-24).

Test numbers are from [`../balance-pass.md`](../balance-pass.md), "To test before building on it": 3, how much Braced really blocks; 4, whether Kinetic Dynamo and Medic Pump work from a leg; 5, whether a script can heal allies nearby, settlers included (Guardian no longer needs the part about reacting to a hit).

## Play checklist
- [ ] The taunt works from the helmet in a real fight, and how long enemies stay on you
- [ ] Damage resistance does not change on a block (the old buff was taken out 2026-12-23, never confirmed in play)
- [ ] Guardian heals a companion and a settler, does not heal enemies, and does not turn anyone hostile
- [ ] Guardian does nothing out of combat
- [ ] Guardian and the taunt both go off on the same block, and 5% a block feels right
- [ ] Blocking with the shield takes off about the planned amount
- [ ] Kinetic Dynamo gives AP when you are hit; Medic Pump uses a Stimpak when you are badly hurt
- [ ] The helmet cap's rust-orange slivers are gone
- [ ] "Done means" list in the production spec

## Open
- If the taunt needs a reward: 10% less damage taken for a while, not resistance. Unproven.
- "Bulwark T60" here, "Berserker T-60" there: pick one style.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
