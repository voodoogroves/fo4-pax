# Black Goat: build sheet

**Job:** a ram that charges into the middle of them and leaves them fighting each other.
**Frame:** X-01. **State:** second look, 2026-12-30: look done; what each piece does is built and its main effects are played.
**Look:** near-black brown armor, silver-grey dead wood, bleached bone: a stag antler and a ridged goat horn, skulls, an arm of teeth, lit candles, the old purple aura. Done (owner, 2026-12-30).

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Madness on a kill:** enemies within about 4 m of the one who fell attack whoever is near, for 30 seconds, at any level (no cooldown: the kill is the limit) | Was a fear roar; the +10 to pacify is gone |
| Torso | **Madness when cornered:** dropping under 20% health does the same round the wearer (no cooldown), with half damage and slowed time | A block or bash no longer sets it off |
| Right arm (teeth) | **Punches bleed,** 4 a second for 3 seconds, twice that on the mad; every punch adds another | Stealth is gone |
| Left arm (tusk) | **Punches poison,** 5 a second for 5 seconds; a new punch restarts it | Stealth is gone |
| Legs | Optimized Servos, the vanilla mod: sprinting costs 20% less AP a leg | Sleek is gone |

**How he fights (owner, 2026-12-30):** a melee ram. Sprint in (Pain Train, if you have the perk), punch, move on; a kill sends those round it mad. Not hit much, so no Kinetic Dynamo.

**Numbers:** Lining C. Bleed, poison and reach are first numbers (proposed): `BLEED_SECOND`, `POISON_SECOND`, `MAD_RADIUS` in `build/whisperer.py`.

**Material:** Nightfall (ours): AP comes back faster at night, on each piece.

Why: Photovoltaic with the clock flipped, the opposite of Pharos (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: a copy of `EnchPA_PhotovotaicCoating` `0x0007C712` with its hours turned round: 18:00 to 6:00 instead of 6:00 to 18:00. Built 2026-12-26 (`build/materials.py`, `0x03000B64`), not played.

No tether: every piece works without the Black Goat torso.

**Built and played 2026-12-30 (owner):** the kill madness, also when a bleed finishes the enemy; the low-health madness with slowed time; the bleed, about 4 a second and 8 on the mad (readout, Normal); the poison lands, about 1 a second on ferals, which resist it. Not checked: the poison on others, the half damage, the servos, levels over 50, settlers.

## Details
- **The madness (owner, 2026-12-30):** vanilla's Frenzy effect (HalluciGen Gas Grenade), 30 seconds, no level cap (its strength, 999, is the highest level it works on; the grenades have 50), a small area. No change to the damage they do each other. Reach 300 units.
- **Who it skips:** you, companions, children, robots, synths and turrets (vanilla's own list), and everyone who is not hostile to you, so settlers are safe (ours).
- **The mad may still attack you:** they go for whoever is near.
- **The kill madness goes off as the enemy begins to die** (`OnDying` on a list of enemies within 30 m, as Pack Pouncer's fear), not on the late `OnKill`, which is only the spare. Played and works (owner, 2026-12-30).
- **Cornered** fires once each time the health falls under 20%; it has to rise over it again first. No cooldown beyond that, as Emergency Protocols and the slowed time have none (owner, 2026-12-30).
- **Both arms share one punch spell** (`punches()`), as vanilla's X-01 arms do. With one spell an arm, only the poison landed: a level 32 ghoul on Very Hard lost 17, then 1 a second, mad or not (owner's readout, 2026-12-30). Very Hard halves the bleed, and ferals resist poison well (200).
- **Punches only:** the arms' effects need fists, not a weapon, and either fist sets off both. Robots shrug off the madness and the poison.
- **The slowed time** is vanilla's SlowTime spell, 15 seconds, cast by the torso's script together with the madness. The legendary effect that casts it did nothing in play (owner, 2026-12-30).
- **The aura** comes from the torso's script now, not the left arm's. It lasts 5 minutes and each madness of the torso renews it.
- **Recipes, 2026-12-30:** the arms ask for Rusty Knuckles' price and the legs for Optimized Servos', in place of the stealth mods.

## Gaps
The layout of 2026-12-24 with the madness of 2026-12-30 is **built and read back from the plugin.** What is left is proof in game.

1. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [x] A kill: enemies beside the one who fell turn on each other, about 30 seconds; the next kill does it again
- [x] Dropping under 20% health: the same round you, with the green cloud; a block or bash does nothing
- [ ] It works on enemies over level 50; settlers and companions stay calm
- [ ] The aura shows with the torso on, goes when it comes off, and is there after fast travel
- [ ] Under 20% health in combat: time slows and hits do about half; you are not faster. Test without another Martyr's piece on
- [ ] `getglobalvalue 00249AD9` reads 40, helmet on or off (the old bonus is gone)
- [ ] Both kinds of madness work after a save, quitting the game and a relaunch
- [x] **First:** an enemy that dies of the bleed or the poison counts as a kill and sets off the helmet
- [x] Punches bleed (more on the mad) and poison
- [ ] Sprinting costs clearly less AP with both legs on (newly made legs)
- [ ] Recipes craft; leg frame rate; text reads well
- [ ] The material works: AP comes back faster at night, on each piece
- [ ] "Done means" list in the production spec

## Open, none urgent
- Tune the reach (300), the bleed and the poison.
- Test messages: `READOUT` in `build/whisperer.py` (the right arm; it also needs `PAX:BleedReadout` compiled) and `Testing` in `GoatBreath.psc`, both off.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
