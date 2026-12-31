# Black Goat: build sheet

**Job:** a quiet ambusher that spreads dread, with a way out when it goes wrong.
**Frame:** X-01. **State:** second look built and played, 2026-12-30; mechanics being rethought.
**Look:** near-black brown armor, silver-grey dead wood, bleached bone: a stag antler and a ridged goat horn, skulls, an arm of teeth, lit candles, the old purple aura. Done (owner, 2026-12-30).

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Gets into heads:** a kill makes enemies nearby flee (20 s cooldown), and +10 to the chance to pacify | The pacify bonus moved from the right arm |
| Torso | **The way out when cornered:** a block, or a gun bash, sends a frenzy pulse (30 s cooldown); under 20% health, half damage and slowed time | The pulse moved from the left arm; the +25% speed is gone |
| Arms | Stealth only | Their effects moved away |
| Legs | Sleek: 5% faster a leg while sneaking | No change |
| Every piece | Shadowed and Muffled | No change |

**Numbers:** Lining C. Shadowed and Muffled 5 a piece.

**Material:** Nightfall (ours): AP comes back faster at night, on each piece.

Why: Photovoltaic with the clock flipped, the opposite of Pharos (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: a copy of `EnchPA_PhotovotaicCoating` `0x0007C712` with its hours turned round: 18:00 to 6:00 instead of 6:00 to 18:00. Built 2026-12-26 (`build/materials.py`, `0x03000B64`), not played.

No tether: every piece works without the Black Goat torso.

**Draft, 2026-12-30:** new effects and a look rebuilt from scratch by Opus. Not settled, do not build; the look brief is ready for rough mockups: [`../second-look.md`](../second-look.md).

## Details
- **Block or bash (owner, 2026-12-24):** a gun cannot block, so a bash with a gun sets it off too, hit or miss. Shared script: `papyrus/PAX/Defend.psc`.
- **Owner, 2026-12-24:** the frenzy pulse on the torso; the getaway stays on the torso (a leg was planned); the pacify bonus on the helmet; Sleek stays on both legs; 20% health and half damage, as played before.
- **The slowed time** is the vanilla legendary effect: in combat only, 15 seconds, no cooldown. It starts again each time your health drops under 20%.
- **The aura** comes from the torso's script now, not the left arm's. It lasts 5 minutes and each pulse renews it.
- **The pacify bonus** still needs a rank of Intimidation or Wasteland Whisperer.
- **Cooldowns** are timers now, so a relaunch should not leave them stuck.
- **Recipes** did not change.

## Gaps
The layout is **built 2026-12-24 and read back from the plugin.** What is left is proof in game.

1. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [ ] A block sends the pulse with only the torso on; a second block within 30 seconds does not
- [ ] A gun bash sends the pulse, hit or miss, in first and third person; shooting and aiming do not
- [ ] The aura shows with the torso on, goes when it comes off, and is there after fast travel
- [ ] Under 20% health in combat: time slows and hits do about half; you are not faster. Test without another Martyr's piece on
- [ ] A kill makes enemies nearby flee, at most every 20 seconds
- [ ] `getglobalvalue 00249AD9` reads 50 with the helmet on and 40 with it off
- [ ] Pulse and roar both work after a save, quitting the game and a relaunch
- [ ] The arms do nothing but stealth
- [ ] Recipes craft; leg frame rate; text reads well
- [ ] The material works: AP comes back faster at night, on each piece
- [ ] "Done means" list in the production spec

## Open, none urgent
- Tune the pulse (radius about 200) against the roar (600).

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
