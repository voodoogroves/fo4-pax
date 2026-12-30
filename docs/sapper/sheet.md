# Sapper: build sheet

**Job:** see what will blow up, set it off from far away, and shrug off the blast.
**Frame:** T-51. **State:** all six pieces built; Handy, the sight, the first fit and the material played and good (2026-12-26); the pouches and the lamp on the shoulder played and good (2026-12-27); the satchel's new place and the lamp sunk deeper are not played.
**Look:** the game's black Railroad paint, fixed (the models name it, so no other paint changes it). Tidy, strapped-on tools, not junk. One Mr. Handy arm over the left shoulder. A bomb-suit neck guard. Tools on a limb lie along its bone (owner, 2026-12-26).

| Piece | Effect | Look |
|---|---|---|
| Torso | **Handy:** tools hit harder | Mr. Handy arm, heavy combat armor's neck protector, two pouches at the bottom of the chest plate on the wearer's right, the Railroad's logo in sight (owner, 2026-12-27); a leather belt with a flat ammo bag, a medium and a small pouch; a satchel on end, strapped to the wearer's right back tank (never over the round valve in the middle of the back: it turns when you get in; owner, 2026-12-27); two small fire extinguishers strapped across the lower back |
| Helmet | **Hazard sight:** things that explode light up | The Railway Rifle's reflex sight over the right eye; the headlamp sits sunk into the front of the right shoulder (owner: off the helmet, 2026-12-27) |
| Left arm | Dense: explosions hurt less | Screwdriver and wire cutters (the smithing tongs, made small; the game has no cutters), strapped down |
| Right arm | Optimized Bracers: power attacks cost fewer Action Points | Wrench, strapped down |
| Left leg | Calibrated Shocks: carry more | Operator sledgehammer between the front and side of the thigh, pouch on the calf |
| Right leg | Stagger reduction (Berserker's, a right leg too) | Operator wrench between the front and side of the thigh, pouch on the calf |

**Numbers:** all starting guesses. Lining C on every piece. Tools +25% damage. Sight 7000 units (about 100 m; 2000 was too short in play), at most 40 things lit, nearest 21 m first, looks again every 2 s.
**Tools:** Pipe Wrench, Tire Iron, Lead Pipe, Sledgehammer (the Pack's too), Anchor Hammer, Railway Rifle; the Creation Club Nail Gun and Saw Blade Launcher if that pack is installed (it is not required).
**Lit up:** armed mines, trap bombs, gas, oxygen and fuel tanks, cars: 99 records from the base game and Nuka-World.
**Recipes:** the T-51 piece, Lining C and the mods' vanilla recipes, and materials for the tools the piece wears. The torso also asks for 3 fragmentation grenades.

**Material:** Railroad: +1 Perception, needs all six pieces on.

Why: the T-51 was picked because only it has this paint. Explosive Shielding was the other choice; the planned Dense arm already covers blasts (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_T51_Material_Railroad` `0x0023AB91`. Built 2026-12-26 (`build/materials.py`, `0x03000B67`), played and working the same day.

**Note, 2026-12-30:** maybe a larger rebuild; nothing decided: [`../second-look.md`](../second-look.md).

## Gaps
1. Not everything is played; what is left is in [`handoff.md`](handoff.md).
2. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [x] The material works: +1 Perception, needs all six pieces on
- [x] The lamp on the right shoulder works
- [x] The pouches look good
- [ ] The lamp, sunk 2 deeper, no longer sticks out and still lights ahead
- [ ] The satchel is clear of the valve, the hand and the Handy arm when getting in and out
- [ ] The workbench offers nothing to swap, paint included

## Open
- Should cars light up? A street has many.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
