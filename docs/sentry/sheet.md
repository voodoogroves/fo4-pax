# Bulwark: build sheet

**Job:** stand in front. Block, and everyone turns on you while your friends heal.
**Frame:** T-60. **State:** pieces moved round 2026-12-31 (owner), built, that part not played; locked. **Look:** sentry bot armor, hazard orange plates, a manhole cover for a shield. Fixed.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Block taunt:** every block turns enemies already fighting within 14 m on you. No cooldown | Moved from the left arm; built and played there |
| Torso | Medic Pump | The T-60 torso's own vanilla mod; was on the right leg |
| Left arm | **Guardian:** every block in combat heals everyone nearby who is not hostile, 10% of their full health | Our script; was on the torso. Braced is gone |
| Right arm | Optimized Bracers | Its own slot; no change |
| Left leg | Kinetic Dynamo and Dense (half damage from explosions) | A torso mod, moved; Dense is in the lining, as on Sapper's left leg |
| Right leg | Pneumatic: one step less stagger, and it adds to the training | Our own copy, the same record as Aegis's right leg |

**Numbers:** Lining F, health +50%. The defense is the armor itself; the taunt gives no resistance.

**Material:** Minuteman: +1 Charisma, needs all six pieces on.

Why: it protects the people. A small bonus on purpose: this is the toughest suit (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_T45_Material_Minuteman` `0x0023AB90`. Built 2026-12-26 (`build/materials.py`, `0x03000B65`), not played.

No tether: every piece works without the Bulwark torso.

## Details

Starting guesses. **(owner)** was said by the owner; **(proposed)** has not been confirmed.

- **Guardian heals** companions, settlers, faction members and bystanders (owner). It does not heal the wearer; Medic Pump does that (proposed).
- **Guardian goes off** on every block, only while you are in combat, and heals 10% of each person's full health (owner, 2026-12-24; raised from 5% after the first test). No cooldown: blocking is slow enough by itself. It uses the block detection the taunt already has. This replaces "when you are hit" in the first plan.
- **Guardian's reach** is 14 m, like the taunt (proposed).
- **Guardian is on the shield arm since 2026-12-31 (owner),** so another suit's torso can be worn with it. Whether Kinetic Dynamo stays beside Dense is the assistant's reading of "add dense to left leg".
- **Before that, the shield arm was Braced, at vanilla strength** (owner, 2026-12-24). It replaces our own 15% cut, which showed no benefit in the tests ([`notes.md`](notes.md), "Shield tests"). It helps with melee hits that push through a block; a clean block already makes the attacker recoil and costs nothing. It is not for bullets.

## Gaps
The new layout is **built 2026-12-24 and read back from the plugin.** What is left is proof in game.

1. ~~Guardian: does the heal work on friends nearby? (test 5)~~ **Played 2026-12-24** with Codsworth, settlers and ghouls: the script runs from the torso, and a test version that healed 100% filled them up. The 10% is not played yet.
2. ~~Left leg and right leg: do Kinetic Dynamo and Medic Pump work from a leg? (test 4)~~ **Both work, played 2026-12-24.** They are copies of the T-60 torso mods.
3. ~~Braced: does our arm carry it?~~ **Yes, played 2026-12-24:** `player.getav ArmorBlockPercent` reads 15 with the arm on and 0 without. The enchantment's 25 does not show in the stat. An ordinary Braced arm was not read beside it. How much damage 15 stops is not measured (test 3).
4. Turn Guardian's test message off for the release build (`TestMessages` in `SentryGuardian.psc`).

Test numbers are from [`../balance-pass.md`](../balance-pass.md), "To test before building on it": 3, how much Braced really blocks; 4, whether Kinetic Dynamo and Medic Pump work from a leg; 5, whether a script can heal allies nearby, settlers included (Guardian no longer needs the part about reacting to a hit).
5. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [x] The taunt works from the helmet in a real fight (2026-12-24)
- [ ] How long enemies stay on you
- [ ] Damage resistance does not change on a block (the old buff was taken out 2026-12-23, never confirmed in play)
- [ ] Moved 2026-12-31, craft all but the helmet and right arm anew: Guardian works from the left arm, with another torso on too
- [ ] Medic Pump works from the torso
- [ ] Dense: an explosion hurts about half as much with the left leg on; `player.hasperk 00245B04` reads 1
- [ ] The right leg makes you harder to stagger
- [ ] Guardian heals a companion and a settler, does not heal enemies, and does not turn anyone hostile
- [ ] Guardian does nothing out of combat
- [ ] Guardian and the taunt both go off on the same block, and 10% a block feels right
- [x] Kinetic Dynamo gives AP when you are hit (2026-12-24)
- [ ] The helmet cap's rust-orange slivers are gone
- [ ] The material works: +1 Charisma, needs all six pieces on
- [ ] "Done means" list in the production spec

## Open
- Guardian's arm costs only the T-60 arm, Lining F and 10 steel. Does it want a themed ingredient, as the helmet has its Blood Pack?
- If the taunt needs a reward: 10% less damage taken for a while, not resistance. Unproven.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
