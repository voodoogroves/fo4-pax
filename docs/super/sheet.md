# Big Brother: build sheet

**Job:** pass for a super mutant: strong, and left alone until you hit someone.
**Frame:** T-45. **State:** new layout built, not played; locked.
**Look:** sickly green, mutant armor and wraps, bearskin cowl. The green is fixed.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Mutant disguise**, only with all six pieces on: one hit on a mutant blows it; it returns after 60 quiet seconds | Our script; played in its old form |
| Torso | Motion-Assist Servos: +2 Strength | Its own slot |
| Left arm | Braced: less melee damage while blocking | A regular-armor mod, vanilla strength; shared with Bulwark's shield arm |
| Right arm | +1 Strength | Worn enchantment |
| Left leg | +1 Strength | Worn enchantment |
| Right leg | +1 Strength | Worn enchantment |

**Numbers:** Lining C, about 740 DR / 550 ER for the set (500 / 310 before). +5 Strength, 16 in the suit (17 before).

**Material:** Lead Plating: +100 radiation resistance a piece, 600 for the set.

Why: super mutants do not care about radiation (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_T45_Material_Rad` `0x002057D9`. Built 2026-12-26 (`build/materials.py`, `0x04000B61`), not played.

No tether: only the disguise needs the rest of the set.

## Details
- **The old block perk is gone** (explosions x0.5, all damage x0.8): it took a grenade to 0. Braced replaces it (owner, 2026-12-24).
- **No +1 Strength on the torso, helmet or left arm** (owner, 2026-12-24).
- **How the disguise is run:** every piece counts itself; the helmet looks at the count once a second and hands out the disguise at six. So it starts up to a second after the last piece goes on.
- **Names** carry no word from the built-in mod ("Big Brother Torso", not "Motion-Assist ..."), as on Bulwark and Berserker (proposed).
- After 1.0, Actuator Overclock needs Motion-Assist Servos and adds up to +4 Strength: check it against this suit.

## Gaps
The layout is **built 2026-12-24 and read back from the plugin.** What is left is proof in game.

1. ~~Settle the 20 seconds.~~ **60 seconds** (owner, 2026-12-31).
2. Turn the "PAX disguise" messages off for the release build (`TestMessages` in `SuperDisguise.psc`).
3. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [ ] Strength reads 16 with the full set in the suit
- [ ] `player.getav ArmorBlockPercent` reads 15 with the left arm on, 0 without
- [ ] The disguise starts with all six on, whichever piece goes on last, and stops when any one comes off
- [ ] Leaving the suit ends it; getting back in starts it again
- [ ] Disguise with a companion's hit; save and reload with all six on
- [ ] The workbench offers nothing to swap, paint included
- [ ] The headlamp still works
- [ ] The material works: +100 radiation resistance a piece, 600 for the set
- [ ] "Done means" list in the production spec

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).

## Later
Two vanilla mutant voice lines, when the disguise starts and when it is blown ([`../sets/notes.md`](../sets/notes.md)).
