# Kaiju: build sheet, the player's suit

**Job:** get in close and poison them; the shoulders shoot whoever you marked. (Proposed.)
**Frame:** T-45. **State:** prototype, in the main plugin since 2026-12-27, not in 1.0. Look approved (owner, 2026-12-26); punches, marks, aura and guns played and working (owner, 2026-12-27).
**Numbers:** Lining F on every piece; 10 poison and 3 bleed a second on punches; shoulder guns 20 shots each at 10 damage, 6 s rest.

Effects and why: [`abilities.md`](abilities.md), "Built". Words: [`text.md`](text.md). The boss is separate and still a concept.
**Material:** Military: +1 Strength, needs all six pieces on.

Why: there are fewer paint effects than suits, and Pack Pouncer and Cherry Bomb already have Agility (owner, 2026-12-27). Berserker has Military too. Source: `PA_T45_Material_Military` `0x001979A0`, effect only.

| Piece | His own | The mod |
|---|---|---|
| Torso | Poison aura, 5 a hit | Welded Rebar |
| Left arm | Punches ignore 10% of armor and mark | Hydraulic Bracers |
| Right arm | Punches do 10 poison and 3 bleed a second, 5 s, no stacking | Hydraulic Bracers |
| Left leg | Dense | Explosive Vent |
| Right leg | Stagger reduction (Berserker's) | Calibrated Shocks (owner, 2026-12-31; **still built with the Medic Pump**) |
| Helmet | Shoulder guns: 20 shots a gun, 10 damage, 6 s rest | Targeting HUD |

**Two mods a piece** is the owner's rule for him; the 1.0 suits have one thing a piece. **Since 2026-12-31 the second one is a preload the player can swap,** from a curated list for each piece (not written yet), so those slots have to reopen.

- **No Medic Pump (owner, 2026-12-31):** doubling is fine for utility, but a bit much on some pieces. Whoever wears the suit uses their own Stimpaks, and so does he.
- **Welded Rebar stays beside the aura (owner):** it sends back only 10% of melee damage. Reactive Plates send back 50%, so they stay off the torso's list.

## Built 2026-12-27, not played
- Moved into `PAX.esp`: `build/kaiju.py`, ids `0x04000B80` to `0x04000BFF`, the real recipes, the material. Test messages off.
- Slots locked, paint too, as on every suit ([`../production-spec.md`](../production-spec.md)).
- Painted textures compressed: 38 MB down to 5 MB. The colors differ by about 3 in 255 *(measured)*.
- His parts need Automatron and Far Harbor. The production spec allows all DLC.

## Gaps
1. **Only one, ever (owner, 2026-12-28):** you take his suit and can modify it, not craft another. (Aegis went the other way: it is converted from a T-51.) So his recipes go away again, and:
   - *(proposed)* "change it a bit" is a curated choice in the mod slot, as planned for Aegis ([`../juggernaut/notes.md`](../juggernaut/notes.md), "The system"), so that slot would reopen;
   - a piece keeps the effects it was made with, so a mod update could not be picked up by crafting a new one: it needs another way, decided before release.
2. **Not in 1.0, but in the plugin,** as Aegis is. Both sets' recipes are hidden from players since 2026-12-27 (`PAXShowSingleSets`).
3. First-person arms are the plain T-45's in his paint, as Aegis's are.

## Play checklist
The effects' list is in [`abilities.md`](abilities.md), "Play checklist". Besides that:
- [ ] Material: +1 Strength with all six on, none with five
- [ ] After `set PAXShowSingleSets to 1` in the console, all six recipes craft on the PAX tab; they need Armorer 4 and, by piece, Blacksmith 3 or Science up to 4
- [ ] The workbench offers nothing to swap, paint included
- [ ] The paint looks as it did before compression
- [ ] First-person arms looked at
- [ ] Frame rate
