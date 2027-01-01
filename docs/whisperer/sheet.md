# Black Goat: build sheet

**Job:** the dedicated puncher: he wades in with his fists, and the crowd tears itself apart around him.
**Frame:** X-01. **State:** second look, 2026-12-30: look done; the puncher layout is played and feels fun and balanced (owner).
**Look:** near-black brown armor, silver-grey dead wood, bleached bone: a stag antler and a ridged goat horn, skulls, an arm of teeth, lit candles, the old purple aura. Done (owner, 2026-12-30).

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Madness on a kill:** enemies within about 4 m of the one who fell attack whoever is near, for 30 seconds, at any level (no cooldown: the kill is the limit) | Was a fear roar; the +10 to pacify is gone |
| Torso | Vanilla's **Emergency Protocols:** under 20% health, half damage and 25% faster. And the purple aura | The madness went to the right leg (owner, 2027-01-01) |
| Left arm (tusk) | **Hydraulic Bracers:** +15 punch damage | The poison is gone |
| Right arm (teeth) | **Hydraulic Bracers:** +15 punch damage | Was Rusty Knuckles (owner, 2027-01-01) |
| Left leg | **Rusty Knuckles,** an arm mod moved: punches bleed, 3 a second for 3 seconds; every punch adds another | Was Hydraulic Bracers (owner, 2027-01-01) |
| Right leg | **Madness when cornered:** dropping under 20% health drives enemies within about 4 m of the wearer mad, as the helmet does (no cooldown) | Was Optimized Bracers (owner, 2027-01-01): power attacks cost full AP again |

**How he fights (owner, 2026-12-30):** the dedicated puncher, done as Cherry Bomb is the sprinter: three limbs are punching mods, one of them off its home slot (four until 2027-01-01). Pain Train and sprinting belong to Cherry Bomb. No other suit is only about fists: Pack Pouncer leaps, Kaiju marks for his guns, Berserker takes any melee weapon.

**Numbers:** Lining D (owner, 2026-12-30; C before). Do not balance him against Kaiju: he is a V2 suit and meant to be stronger (owner). Limbs are vanilla numbers. The reach is a first number (proposed): `MAD_RADIUS` in `build/whisperer.py`. Balance: feels right (owner, 2026-12-30).

**Material:** Nightfall (ours): AP comes back faster at night, on each piece.

Why: Photovoltaic with the clock flipped, the opposite of Pharos (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: a copy of `EnchPA_PhotovotaicCoating` `0x0007C712` with its hours turned round: 18:00 to 6:00 instead of 6:00 to 18:00. Built 2026-12-26 (`build/materials.py`, `0x04000B64`), not played.

No tether: every piece works without the Black Goat torso.

**The layout above is built, not played (2027-01-01).** The same two Hydraulic Bracers and one bleed as before, on other limbs; Optimized Bracers are gone.

**Played 2026-12-30 (owner), the puncher layout of that day:** punch damage on the Pip-Boy 51 without the left arm and leg, 66 with one, 81 with both, so the two Hydraulic Bracers add up and an arm mod works on a leg; power attacks are cheaper with the right leg; the green cloud on a kill is good. **Balance:** level 51 against level 62 ghouls was no cake walk: the punches are strong, but he cannot just stand there, and the first kill's frenzy gives a breather. "This feels fun, and while narrow ... balanced" (owner).

**Played before the puncher layout:** the low-health madness, and a bleed that finishes an enemy counts as a kill (with our own bleed). **Also played (owner):** Emergency Protocols, needed in the fight, and the extra speed is fine; vanilla's bleed seemed to work (not measured). **Not reported yet:** settlers staying calm.

## Details
- **The madness (owner, 2026-12-30):** vanilla's Frenzy effect (HalluciGen Gas Grenade), 30 seconds, no level cap (its strength, 999, is the highest level it works on; the grenades have 50), a small area. No change to the damage they do each other. Reach 300 units, set right since the evening of 2026-12-30; everything played before that had 200, about 3 m (`notes.md`, "An explosion's two radii").
- **The look:** both kinds burst in the green cloud of the Disciples' frenzy grenade (owner, 2026-12-30); the kill's keeps the dark cloud on the body too.
- **Who it skips:** you, companions, children, robots, synths and turrets (vanilla's own list), and everyone who is not hostile to you, so settlers are safe (ours).
- **The mad may still attack you:** they go for whoever is near.
- **The kill madness goes off as the enemy begins to die** (`OnDying` on a list of enemies within 30 m, as Pack Pouncer's fear), not on the late `OnKill`, which is only the spare. Played and works (owner, 2026-12-30).
- **Cornered** fires once each time the health falls under 20%; it has to rise over it again first. No cooldown beyond that, as Emergency Protocols has none (owner, 2026-12-30).
- **Three limbs are vanilla mods.** Our own bleed and poison, and what they taught us, are kept in [`notes.md`](notes.md), "Our own punch effects".
- **Punches only:** the limbs' effects need fists, not a weapon, and either fist sets off the bleed. Robots shrug off the madness.
- **The left leg's mod** is a copy of the X-01 arm mod that fits a leg (`CLONES`).
- **The aura** comes from the torso's script now, not the left arm's. It lasts 5 minutes, and each fall under 20% health renews it, with or without the right leg (`GoatAura.psc`, its own script since 2027-01-01).
- **Recipes, 2026-12-30:** each piece asks the price of the mod it carries and of Lining D; the right leg, like the helmet, pays two Fever Blossoms for its madness. **Perks (owner, 2027-01-01): Blacksmith 3 on the arms and left leg (level 29), Science 3 on the torso, helmet and right leg (28).** Before that most pieces asked only Science 1, by mistake: the other perks went when the mods changed.

## Gaps
The layout of 2026-12-24 with the madness of 2026-12-30 is **built and read back from the plugin.** What is left is proof in game.

1. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [x] A kill: enemies beside the one who fell turn on each other, about 30 seconds; the next kill does it again
- [ ] New layout: punches bleed with only the left leg on; the Pip-Boy's unarmed damage goes up with each arm
- [ ] New layout: under 20% health the right leg's madness goes off, also with another torso on; the torso alone gives Emergency Protocols and renews the aura
- [x] On the torso: dropping under 20% health: the same round you, with the green cloud; a block or bash does nothing
- [x] A kill bursts in a small green cloud on the one who fell (owner: good)
- [ ] It works on enemies over level 50; settlers and companions stay calm
- [ ] The aura shows with the torso on, goes when it comes off, and is there after fast travel
- [x] Under 20% health in combat: Emergency Protocols kicks in and the speed is fine (owner; the halved damage not measured)
- [ ] `getglobalvalue 00249AD9` reads 40, helmet on or off (the old bonus is gone)
- [ ] Both kinds of madness work after a save, quitting the game and a relaunch
- [ ] An enemy that dies of the bleed (vanilla's now; ours did) counts as a kill and sets off the helmet
- [x] Punches bleed (owner: seemed to work; stacking not measured)
- [x] The Pip-Boy's unarmed damage goes up with the left arm and again with the left leg: 51, 66, 81
- [x] A power punch costs less AP with the right leg on
- [ ] Recipes craft; leg frame rate; text reads well
- [ ] The material works: AP comes back faster at night, on each piece
- [ ] "Done means" list in the production spec

## Open, none urgent
- Tune the reach (300).
- Test messages: `Testing` in `GoatBreath.psc`, off.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
