# Sapper: build sheet

**Job:** carry the explosives, stand in the blast, and keep the people around him out of it.
**Frame:** T-45, so it can be an early suit (owner's idea). **State:** all six pieces built 2026-12-31. Played: the torso, the right arm and the Endurance.
**Look:** bomb disposal. Olive body (the green of the T-45's Military paint), khaki quilted pads strapped over the armor, thick on the arms and legs too (owner). Fixed: the models name our own materials, so no paint changes it.

| Piece | Effect | Look |
|---|---|---|
| Torso | **Dead drop:** a hit that finds the wearer under 40% health uses a Stimpak, and one of their own frag grenades goes off at their feet 1.5 s later. Each is checked by itself: with only one of the two, only that one happens (owner, 2026-12-31) | A quilted pad over the chest, a rolled one under the chin, the heavy combat armor's neck guard as a blast collar. Nothing on the back, and nothing on the belt: a charge and a wire spool there cut into the legs, groin and pads (owner, played 2026-12-31) |
| Helmet | **Hazard sight:** things that explode light up | The Railway Rifle's reflex sight over the left eye; the T-45's own lamp on the right |
| Left arm | Faster reload, 15% | Pads on the upper arm and forearm |
| Right arm | **Blast blanket:** friends within 14 m take half damage from explosions. Not the wearer | Pads on the upper arm and forearm |
| Left leg | Dense: explosions hurt less | Pads on the thigh and shin |
| Right leg | Calibrated Shocks: carry more | Pads on the thigh and shin |

**Material:** Bomb Squad Finish: +1 Endurance, needs all six pieces on (owner, 2026-12-31). The game has no Endurance paint, but has the effect and the counter for one, both unused: ours is the Strength paint with those two put in (`endurance` in `build/sapper.py`, `SWAP` in `build/materials.py`).
**Numbers:** all starting guesses. Lining C, and E on the legs, since most damage to power armor, blasts above all, lands there (owner, 2026-12-31): 820 damage and 630 energy resistance in all. Low health 40%, looks again 5 s after a Stimpak (as Pharos). Blanket every 5 s, lasts 8 s. Sight 7000 units (about 100 m), at most 40 things lit, nearest 21 m first, looks again every 2 s.
**The fuse is 1.5 s (proposed):** the blast hurts the wearer too, and the Stimpak needs a head start. A bare frag cost 150 of 295 health in a vault suit and about 50 in power armor (both played); Dense halves it.
**Lit up:** armed mines, trap bombs, gas, oxygen and fuel tanks, cars: 99 records from the base game and Nuka-World.
**Recipes:** the T-45 piece, its lining and the mods' vanilla recipes, cloth and leather for the pads (proposed), springs for the reload, and 3 fragmentation grenades for the torso. The torso asks for Armorer 1 and Medic 2 (level 18; Medic 1 or 2 was the owner's call, 2026-12-31), not the Medic Pump's Science! 4. The whole suit needs level 25, for the Armorer 3 of the right arm and both legs.

## Gaps
1. Not everything is played yet; the list below.

## Play checklist
- [ ] The look: olive, khaki pads, nothing floating or cutting through when walking, sprinting, crouching, and when the suit stands empty
- [ ] First person: the arms are olive
- [x] The torso: Stimpak, then the frag (owner, 2026-12-31)
- [x] The right arm covers a real companion: the message shows and a thrown frag hurt Codsworth less (owner, 2026-12-31)
- [ ] Reload is faster on a launcher (missile launcher, Fat Man)
- [ ] The sight still lights things up; the lamp works
- [x] The torso uses up a frag; with no frag only the Stimpak, with no Stimpak only the frag (owner, 2026-12-31)
- [x] The frag going off next to a settler: they stay friendly (owner, 2026-12-31)
- [x] The suit still works after saving and loading (owner, 2026-12-31)
- [x] +1 Endurance with all six on (owner, 2026-12-31)
- [ ] The workbench offers nothing to swap, paint included

## Open
- ~~Should cars light up? A street has many.~~ **Yes, the ones that explode** (owner, 2026-12-31). That is what is built: only cars that blow up when destroyed are in the list, and a wreck that has already blown up is not lit.
- Scorch marks on the paint were an idea; not built.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md). The T-51 suit he was before: [`../handoff-log.md`](../handoff-log.md), 2026-12-31.
