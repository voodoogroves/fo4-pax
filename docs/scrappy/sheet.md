# Scrappy Raider: build sheet

**Job:** the first suit, a puncher. Weak protection, a lot of health, and a shotgun blast when you block or bash.
**Frame:** Raider. **State:** new layout built, the shotguns played; locked, paint too. **Look:** road signs, toys and kitchen junk welded on.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | Rusty Knuckles: punches bleed. The headlamp stays | Moved from the right arm to its home slot |
| Torso | **The brawler's core:** shotguns fire on a block or a gun bash, one shell each time, and power attacks cost less (Optimized Bracers) | Optimized Bracers moved from the helmet |
| Left arm (Brick) | Hydraulic Bracers | Its own slot; no change |
| Right arm (Bladed) | Hydraulic Bracers | Its own slot; no change |
| Legs | Calibrated Shocks: carry more | Its own slot; no change |

**Numbers:** welded plate lining. Full set about 1,750 health, 620 DR, 250 ER. The lowest protection of any set, on purpose.

**Material:** Titanium Plating: +10% armor health a piece.

Why: weak protection and a lot of health is already its job (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_Raider_Material_Titanium` `0x001E2154`. Not built.

No tether: every piece works without the Scrappy torso.

## Details
- **Block or bash (owner, 2026-12-24):** a gun cannot block, so a bash with a gun sets it off too, hit or miss. Shared script: `papyrus/PAX/Defend.psc`.
- **Optimized Bracers join the shotguns** (owner, 2026-12-24): the guns are fun but not strong enough to fill a torso alone. It is off the mod's home slot (left leg) on purpose.
- **Gone (owner, 2026-12-24):** the left arm's punches that ignore 10% armor (now the Crushing Blows training).
- **The bleed is on the helmet**, as on Pack Pouncer, so nobody can wear two.
- **Names** carry no word from a built-in mod in front, as on the other reshaped suits (proposed). "Bladed" and "Brick" stay: they are what the arms look like.
- **Recipes** follow the mods: the helmet now pays for Rusty Knuckles, the torso for Optimized Bracers, the right arm for one mod instead of two.

## Gaps
The layout is **built 2026-12-24 and read back from the plugin.** What is left is the material and proof in game.

1. The material: build it, and close the paint slot.

## Play checklist
- [ ] No mod slots on any piece, paint included
- [ ] Punches bleed with the helmet on and not without
- [ ] Power attacks cost less with the torso on and not without
- [ ] Hydraulic Bracers felt on both arms; carry weight goes up with each leg
- [x] The shotguns fire on a block and on a gun bash (2026-12-24)
- [x] Shooting and aiming do not set them off (2026-12-24)
- [ ] One shell each time
- [ ] The headlamp works
- [ ] Recipes craft; names and text read well
- [ ] The material works: +10% armor health a piece
- [ ] "Done means" list in the production spec

## Open
- Whether the recipes should ask for perks. None do today (proposed: leave it so, this is the first suit).

Text: [`text.md`](text.md). Notes: [`../attachments/notes.md`](../attachments/notes.md).
