# Scrappy Raider: build sheet

**Job:** the first suit, a puncher. Weak protection, a lot of health, and a shotgun blast when you block or bash.
**Frame:** Raider. **State:** new layout built, the shotguns played; locked, paint too. **Look:** road signs, toys and kitchen junk welded on.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | BioCommMesh: chems last 50% longer. The headlamp stays | Ordinary raider armor's torso mod, which power armor cannot get |
| Torso | **The brawler's core:** shotguns fire on a block or a gun bash, one shell each time, and power attacks cost less (Optimized Bracers) | Optimized Bracers moved from the helmet |
| Left arm (Brick) | Hydraulic Bracers | Its own slot; no change |
| Right arm (Bladed) | Hydraulic Bracers | Its own slot; no change |
| Legs | Calibrated Shocks: carry more | Its own slot; no change |

**Numbers:** welded plate lining. Full set about 1,925 health (worked out), 620 DR, 250 ER. The lowest protection of any set, on purpose.

**Material:** Titanium Plating: +10% armor health a piece.

Why: weak protection and a lot of health is already its job (owner, 2026-12-26). Raider armor has no paint slot in the game, so a mod cannot attach: the 10% is written straight on the pieces' health (torso 440, others 220 before the lining). The recipes pay for the vanilla plating. Built 2026-12-26, not played.

No tether: every piece works without the Scrappy torso.

**Draft, 2026-12-30:** a gun suit instead of a puncher, with new arms. Not settled, do not build: [`../second-look.md`](../second-look.md).

## Details
- **Block or bash (owner, 2026-12-24):** a gun cannot block, so a bash with a gun sets it off too, hit or miss. Shared script: `papyrus/PAX/Defend.psc`.
- **Optimized Bracers join the shotguns** (owner, 2026-12-24): the guns are fun but not strong enough to fill a torso alone. It is off the mod's home slot (left leg) on purpose.
- **Gone (owner, 2026-12-24):** the left arm's punches that ignore 10% armor (now the Crushing Blows training).
- **BioCommMesh replaced the bleed on the helmet** (owner, 2026-12-27). It works on top of the Chemist perk. Pack Pouncer still has the bleed.
- **Names** carry no word from a built-in mod in front, as on the other reshaped suits (proposed). "Bladed" and "Brick" are gone from the arms too (owner, 2026-12-27).
- **Recipes** follow the mods: the helmet now pays for BioCommMesh, the torso for Optimized Bracers, the right arm for one mod instead of two.

## Gaps
The layout is **built 2026-12-24 and read back from the plugin.** What is left is proof in game.

1. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [ ] No mod slots on any piece, paint included
- [x] `player.getav ChemDurationMod` reads 50 with the helmet on (2026-12-27)
- [ ] A chem really lasts half again as long with it on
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
