# Kaiju: handoff

Phase: Prototype (the look approved, the suit's effects built, the punches, marks, aura and shoulder guns played and working; boss and places are concept)
Updated: 2026-12-27. Not in the first release. Look: [`notes.md`](notes.md), "The suit" to "Fourth play". The player's suit in one page: [`sheet.md`](sheet.md); its words: [`text.md`](text.md). Abilities, fight, story and places: [`abilities.md`](abilities.md), which is newer than the notes for those.

**The look: "wicked looking" (owner, 2026-12-26).** A looks-only test suit, six pieces on the T-45, played and fixed over several rounds the same day.

- **What he is now:** rusted army-green T-45 under Automatron and trapper scrap; brahmin horns and a nose horn; yellow reptile eyes that glow; a pipe gun with its own drum on each shoulder; four Gorgon fins and a trapper tail; the game's own poisoned look on the torso.
- **Leave alone (owner):** the four fins ("look fantastic") and the tail ("totally sells kaiju").
- **Installed:** the eighth build (the sixth's look plus the effects, `abilities.md`, "Built"), in the MO2 mod `PAX Kaiju Test`; `KAIJU TEST` tab at the Chemistry Station, 1 steel each. Its own plugin; `PAX.esp` knows nothing of him.
- **Not reported on yet:** whether the slit in the eyes shows from a few steps away, whether the poisoned look stays on for minutes, the left arm raised (its shell is 1.7 from the shoulder plate), the tail when seated or running.

## Next
1. **Finish playing the effects** (the legs, rebar, Medic Pump, HUD): the checklist in [`abilities.md`](abilities.md), "Built". Craft new pieces; the old ones do not pick the effects up.
2. **The shoulder guns,** auto pipes first (proposed). Played 2026-12-27, 20 shots a gun in about 1.6 s: the owner likes the strength. Left: the guns' open lines in the checklist. `Testing` in `KaijuGuns.psc` shows messages; off before a release. Then the effects on an NPC: [`abilities.md`](abilities.md), "Test first".
3. **Finish the player's suit (owner, 2026-12-27):** locks and texture compression are built, not played. Left: the gaps in [`sheet.md`](sheet.md), of which the move into `PAX.esp` (with the real recipe) and "only one, ever" wait for the owner.

## Know before touching it
- Rebuild and install: `build/test/kaiju.sh`, game closed, about 45 s. The parts it needs are in the git-ignored `work/kaiju/src`.
- `models/mockup_kaiju.py` places everything; change a knob there and the suit follows (`writekaiju.py`). `on("Bone")` says what each part rides. The lower back rides `Pelvis_Armor` and the back plate `Tank_Armor`, or they stay behind when the suit opens.
- Retiring a model: delete it from the MO2 mod by hand. The script copies over it and then fails its own comparison.
