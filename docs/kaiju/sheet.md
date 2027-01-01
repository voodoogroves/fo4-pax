# Kaiju: build sheet, the player's suit

**Job:** get in close and poison them; the shoulders shoot whoever you marked. (Proposed.)
**Frame:** T-45. **State:** prototype, in the main plugin since 2026-12-27, not in 1.0. Look approved (owner, 2026-12-26); punches, marks, aura and guns played and working (owner, 2026-12-27).
**Numbers:** Lining F on every piece; 10 poison and 3 bleed a second on punches; shoulder guns 20 shots each at 10 damage, 6 s rest.

Effects and why: [`abilities.md`](abilities.md), "Built". Words: [`text.md`](text.md). The boss is separate and still a concept.
**Material:** Military: +1 Strength, needs all six pieces on.

Why: there are fewer paint effects than suits, and Pack Pouncer and Cherry Bomb already have Agility (owner, 2026-12-27). Berserker has Military too. Source: `PA_T45_Material_Military` `0x001979A0`, effect only.

## The next layout (owner, 2027-01-01), not built

| Piece | Locked | Regular slot, what he starts with |
|---|---|---|
| Helmet | **Whoever you punch is marked** (moved here: proposed) | Targeting HUD |
| Torso | **Poison aura** | Welded Rebar |
| Left arm | **Shoulder gun** | Hydraulic Bracers |
| Right arm | **Shoulder gun** | Hydraulic Bracers |
| Left leg | **Spines:** whoever hits him in melee from behind bleeds (owner) | Explosive Vent |
| Right leg | Stagger reduction | Calibrated Shocks |

- **Keep away from him on every side:** poison around, guns in front, spines behind. Aegis marks whoever hits it, Kaiju marks whoever he hits.
- **The guns go to the arms (owner),** one each, independent, as on Aegis. They already ride the arm pieces' pauldrons; only the effect sits on the helmet (`papyrus/PAX/KaijuGuns.psc`).
- **No venom on the punches (owner):** the torso already poisons. The bleed moves to the spines. The 10% armor penetration goes too (proposed), so each piece does one thing.
- **Spines, numbers (proposed):** the old punch's bleed, 3 a second for 5 s; a new hit restarts it. Direction as in `ReturnFire.psc` (`GetHeadingAngle`). They are the tail and the back fins.
- **Dense is gone (owner),** as on Aegis.
- **Regular slots take Raider mods (owner), whatever a Raider suit can take.** From the game files ([`../perks/notes.md`](../perks/notes.md)): no Stealth Boy, Jet Pack, Tesla Bracers, VATS Matrix Overlay or Recon Sensors. The same mod may sit on both arms or both legs.
- **Reactive Plates are allowed (owner):** he starts with Welded Rebar, and whoever finds out it can be swapped gets the benefit. Watch it beside the aura: it sends back 50%, the rebar 10%.
- **No locked effect repeats a Raider mod (owner).** To test: Tesla Coils beside the poison aura, as the aura is a copy of their records: do both run?
- **To do:** he is built on a T-45, so his slots have to offer the Raider set instead of the T-45's.
- **To test on the boss himself:** the aura, the guns, the spines and the rebar; so far only the player has worn them.

## Built today

| Piece | His own | The mod |
|---|---|---|
| Torso | Poison aura, 5 a hit | Welded Rebar |
| Left arm | Punches ignore 10% of armor and mark | Hydraulic Bracers |
| Right arm | Punches do 10 poison and 3 bleed a second, 5 s, no stacking | Hydraulic Bracers |
| Left leg | Dense | Explosive Vent |
| Right leg | Stagger reduction (Berserker's) | Calibrated Shocks (owner, 2026-12-31; **still built with the Medic Pump**) |
| Helmet | Shoulder guns: 20 shots a gun, 10 damage, 6 s rest | Targeting HUD |

**Two mods a piece** is the owner's rule for him; the 1.0 suits have one thing a piece. **Since 2026-12-31 the second one is a preload the player can swap,** so those slots have to reopen; since 2027-01-01 to anything a Raider suit takes.

- **No Medic Pump (owner, 2026-12-31):** doubling is fine for utility, but a bit much on some pieces. Whoever wears the suit uses their own Stimpaks, and so does he.
- **Welded Rebar stays beside the aura (owner):** it sends back only 10% of melee damage. Reactive Plates send back 50%: allowed as a swap since 2027-01-01, not what he starts with.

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
