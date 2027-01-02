# Scrappy Raider: build sheet

**Job:** an early suit (level 13 to 17 since 2027-01-01, owner; the first suit before), a gun suit since 2026-12-30 (it was a puncher). Weak protection, a lot of health, and two shotgun blasts when you block or bash.
**Frame:** Raider. **State:** second look built and installed 2026-12-30; played, and all its effects work; locked, paint too. **Look:** road signs, toys and kitchen junk welded on.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | BioCommMesh: chems last 50% longer. The headlamp stays | Ordinary raider armor's torso mod, which power armor cannot get |
| Torso | **Two shotguns** fire on a block or a gun bash, 0.15 seconds apart, one shell each. A blast is 9 pellets of 5 damage in a 30 degree fan. With one shell left, one gun fires | Our script |
| Left arm | **Reload 15% faster** | Quick Hands' own effect (that perk gives 35%) |
| Right arm | **Hip-fire spread 15% smaller**, shotguns included, only while not aiming | Steady Aim's own hook (that perk gives 20%, then 40%, and leaves shotguns out) |
| Legs | Calibrated Shocks: carry more | Its own slot; no change |

**Numbers:** welded plate lining. Full set about 1,925 health (worked out), 620 DR, 250 ER. The lowest protection of any set, on purpose.

**Material:** Titanium Plating: +10% armor health a piece.

Why: weak protection and a lot of health is already its job (owner, 2026-12-26). Raider armor has no paint slot in the game, so a mod cannot attach: the 10% is written straight on the pieces' health (torso 440, others 220 before the lining). The recipes pay for the vanilla plating. Built 2026-12-26, not played.

No tether: every piece works without the Scrappy torso.

**What stacks:** the hip fire multiplies with perks (with Steady Aim 1: 0.80 x 0.85 = 0.68 of the spread). Reload should add to Quick Hands (0.35 + 0.15), not checked. The number of guns is one setting, `Guns` in `TorsoVolley.psc`, if 3 or 4 are wanted.

**Name:** in the game it is just **Scrappy** (owner, 2026-12-30); "Scrappy Raider" stays in our notes and file names.

**Look (2026-12-30):** the shotguns in safety orange, the head pair 30% thicker at their old length; a traffic light behind the left shoulder, across from the flamingo, lower than it, leaning 10 degrees forward, its three lenses glowing (they light nothing round them); a toy car on the helmet (no cone, owner); two belts of red shells on the left arm; a steering wheel over a car grille on the right arm; a bowling pin on the left thigh and a kettle on the right. The brick and the blade are off, and stay in `models/writeleg.py` for a later melee suit.

## Details
- **Block or bash (owner, 2026-12-24):** a gun cannot block, so a bash with a gun sets it off too, hit or miss. Shared script: `papyrus/PAX/Defend.psc`.
- **More pellets, not more damage a pellet** (owner, 2026-12-30): a second gun replaced Optimized Bracers, which had joined the torso on 2026-12-24.
- **No recoil reduction:** no perk hook or actor value for it was found without a script extender.
- **Gone (owner, 2026-12-24):** the left arm's punches that ignore 10% armor (now the Crushing Blows training).
- **BioCommMesh replaced the bleed on the helmet** (owner, 2026-12-27). It works on top of the Chemist perk. Pack Pouncer still has the bleed.
- **Names** carry no word from a built-in mod in front, as on the other reshaped suits (proposed). "Bladed" and "Brick" are gone from the arms too (owner, 2026-12-27).
- **Recipes** follow the mods: the helmet now pays for BioCommMesh, the left arm for 18 shotgun shells, the right arm and torso for plain steel. **Perks (owner, 2027-01-01):** Gun Nut 2 and Armorer 1 on the torso and arms (level 13), Armorer 2 on the legs (13; the vanilla mod's Science 2 would ask for Intelligence 6), Science 2 on the helmet (17; vanilla BioCommMesh also asks Armorer 4, level 39).

## Gaps
The second look is **built 2026-12-30 and read back from the plugin.** What is left is proof in game.

1. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [ ] No mod slots on any piece, paint included
- [x] `player.getav ChemDurationMod` reads 50 with the helmet on (2026-12-27)
- [ ] A chem really lasts half again as long with it on
- [x] Two blasts, a split second apart (owner, 2026-12-30)
- [ ] With one shell left, one blast
- [x] Reload is faster with the left arm on (owner, 2026-12-30)
- [x] Hip fire is tighter with the right arm on (owner, 2026-12-30)
- [x] The shell straps go round the last shell (owner, 2026-12-30)
- [x] First person: no shotguns in view; the wheel and the shells stay out of the way (owner, 2026-12-30)
- [x] The three lenses glow, the car grille is chrome, and new pieces say just "Scrappy" (owner, 2026-12-30)
- [ ] The traffic light and the toy car clear the shoulders and head when moving
- [ ] Carry weight goes up with each leg
- [x] The shotguns fire on a block and on a gun bash (2026-12-24)
- [x] Shooting and aiming do not set them off (2026-12-24)
- [ ] Two shells a volley
- [ ] The headlamp works
- [ ] Recipes craft; names and text read well
- [ ] The material works: +10% armor health a piece
- [ ] "Done means" list in the production spec

## Open
- ~~Whether the recipes should ask for perks.~~ They do since 2027-01-01 (owner); see Recipes.

Text: [`text.md`](text.md). Notes: [`../attachments/notes.md`](../attachments/notes.md).
