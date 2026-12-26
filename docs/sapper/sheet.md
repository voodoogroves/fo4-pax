# Sapper: build sheet

**Job:** see what will blow up, set it off from far away, and shrug off the blast.
**Frame:** T-51. **State:** all six pieces built, only the torso's arm played.
**Look:** the game's black Railroad paint, fixed (the models name it, so no other paint changes it). Tidy, strapped-on tools, not junk. One Mr. Handy arm over the left shoulder. A bomb-suit neck guard. Tools on a limb lie along its bone (owner, 2026-12-26).

| Piece | Effect | Look |
|---|---|---|
| Torso | **Handy:** tools hit harder, throws go farther | Mr. Handy arm, heavy combat armor's neck protector, two pouches on the chest, two small fire extinguishers strapped across the lower back |
| Helmet | **Hazard sight:** things that explode light up | The Railway Rifle's reflex sight over the right eye |
| Left arm | Dense: explosions hurt less | Screwdriver and wire cutters (the smithing tongs, made small; the game has no cutters), strapped down |
| Right arm | Optimized Bracers: power attacks cost fewer Action Points | Wrench, strapped down |
| Left leg | Calibrated Shocks: carry more | Operator sledgehammer between the front and side of the thigh, pouch on the calf |
| Right leg | Stagger reduction (Berserker's, a right leg too) | Operator wrench between the front and side of the thigh, pouch on the calf |

**Numbers:** all starting guesses. Lining C on every piece. Tools +25% damage. Throw speed 1.4 times. Sight 2000 units (about 28 m), at most 40 things lit, looks again every 2 s.
**Tools:** Pipe Wrench, Tire Iron, Lead Pipe, Sledgehammer, Anchor Hammer, Railway Rifle; the Creation Club Nailgun and Saw Blade Launcher if that pack is installed (it is not required).
**Lit up:** armed mines, trap bombs, gas, oxygen and fuel tanks, cars: 99 records from the base game and Nuka-World.
**Recipes:** the T-51 piece, Lining C and the mods' vanilla recipes, and the tools the piece wears. The torso also asks for 3 connecting rods.

**Material:** Railroad: +1 Perception, needs all six pieces on.

Why: the T-51 was picked because only it has this paint. Explosive Shielding was the other choice; the planned Dense arm already covers blasts (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_T51_Material_Railroad` `0x0023AB91`. Built 2026-12-26 (`build/materials.py`, `0x02000B67`), not played.

## Gaps
1. The effects are unplayed, but the sight lights up; the test card is in [`handoff.md`](handoff.md).
2. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [ ] The material works: +1 Perception, needs all six pieces on
- [ ] The workbench offers nothing to swap, paint included

## Open
- **Handy's longer throws (played 2026-12-26; the owner is thinking, they stay for now).** They work, but Demolition Expert 2's aiming arc still shows a normal throw. At 1.4 times the speed the grenade should land about twice as far as shown. Options:
  - A, proposed: 25% bigger blasts instead (Demolition Expert 3's effect, entry point 100); the arc is right again. To check: does it stack with that perk, and does it cover mines?
  - B: a smaller boost, 1.15 times the speed, about a third farther; the arc is a bit short.
  - C: keep it as it is.
- Should cars light up? A street has many.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
