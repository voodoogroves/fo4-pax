# Kaiju: handoff

Phase: Prototype (the look approved, the suit's effects built, the punches, marks, aura and shoulder guns played and working; boss and places are concept)
Updated: 2026-12-27. Not in the first release. Look: [`notes.md`](notes.md), "The suit" to "Fourth play". The player's suit in one page: [`sheet.md`](sheet.md); its words: [`text.md`](text.md). Abilities, fight, story and places: [`abilities.md`](abilities.md), which is newer than the notes for those.

**The look: "wicked looking" (owner, 2026-12-26).** A looks-only test suit, six pieces on the T-45, played and fixed over several rounds the same day.

- **What he is now:** rusted army-green T-45 under Automatron and trapper scrap; brahmin horns and a nose horn; yellow reptile eyes that glow; a pipe gun with its own drum on each shoulder; four Gorgon fins and a trapper tail; the game's own poisoned look on the torso.
- **Leave alone (owner):** the four fins ("look fantastic") and the tail ("totally sells kaiju").
- **Installed:** in the main plugin since 2026-12-27: MO2 mod `PAX`, `PAX` tab at the Chemistry Station, real recipes, test messages off. Not played there yet. The old mod `PAX Kaiju Test` is retired: leave it unticked.
- **Not reported on yet:** whether the slit in the eyes shows from a few steps away, whether the poisoned look stays on for minutes, the left arm raised (its shell is 1.7 from the shoulder plate), the tail when seated or running.

## Next
**The layout changed (owner, 2027-01-01), not built:** [`sheet.md`](sheet.md), "The next layout". Read it before the points below; it replaces the venom, the gun effect on the helmet, Dense and the Medic Pump, so do not finish playing those.

0. **Swap the right leg's Medic Pump for Calibrated Shocks (owner, 2026-12-31), not built:** recipe, name and words too ([`text.md`](text.md) still has the pump). Why: [`sheet.md`](sheet.md). Skip the pump when playing the effects.
1. **Finish playing the effects** (the legs, rebar, Medic Pump, HUD): the checklist in [`abilities.md`](abilities.md), "Built". Craft new pieces on the `PAX` tab, after `set PAXShowSingleSets to 1` in the console (his recipes are hidden from players since 2026-12-27); the test mod's do not carry over.
2. **The shoulder guns:** 20 shots a gun in about 1.6 s, the owner likes the strength. Left: the guns' open lines in the checklist. `Testing` in `KaijuGuns.psc` shows messages. Then the effects on an NPC: [`abilities.md`](abilities.md), "Test first".
3. **Finish the player's suit (owner, 2026-12-27):** built; what is left is the gaps in [`sheet.md`](sheet.md), mainly "only one, ever".
4. **Check that both arms' punches land with both arms on** (noted 2026-12-30, from Black Goat; not tested on Kaiju). His arms are built as Black Goat's first ones were, a perk and a spell for each (`limbs()` in `build/kaiju.py`), and there only one arm's spell landed on a hit. The venom and the mark were each played and working, so it may be fine.
   - **Check:** both arms on, punch one enemy: does it get the mark and also take the venom?
   - **If only one lands:** one spell for both arms, each effect asking which arm is worn, as `punches()` in `build/whisperer.py` did at commit `6b3b512` (Black Goat has since gone vanilla). `PAX:BleedReadout` shows an enemy's losses each second.

## Know before touching it
- Rebuild and install, game closed: `build/kaiju-quick.sh`, under a minute; `--records` for the plugin and script only. His sources are unpacked into the git-ignored `work/kaiju/src`.
- `models/mockup_kaiju.py` places everything; change a knob there and the suit follows (`writekaiju.py`). `on("Bone")` says what each part rides. The lower back rides `Pelvis_Armor` and the back plate `Tank_Armor`, or they stay behind when the suit opens.
- Retiring a model: delete it from the build folder and the MO2 mod by hand. The installer copies over the mod and then fails its own comparison.
