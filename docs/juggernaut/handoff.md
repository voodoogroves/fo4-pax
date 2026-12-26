# Juggernaut: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-juggernaut`, branch `feature/juggernaut-prototype`.

- **First real build (2026-12-25):** all six pieces are in PAX as mockup C9, with their game textures and no paint. Nothing is played.
- **Effects built:** Reactive Plates (right arm), Dense (left leg), stagger reduction (right leg), Lining F and double health on every piece. The torso, helmet and left arm have none yet.
- Quick rebuild: `build/juggernaut-quick.sh`.
- The name is open; Juggernaut is the working title.

## Next
1. Play the look and fit: the checklist in [`sheet.md`](sheet.md). The legs first.
2. Fix what clips, then the effects one at a time: ram plate, countermeasures, return fire ([`notes.md`](notes.md), "Test first").
3. Paint.

## Know before touching the model
- `models/writejuggernaut.py` runs the mockup (`models/juggernaut_scratch/full.py`) and builds whatever it placed: change a knob in `C9` and the real suit follows. `home()` says which bone each part rides on.
- New ids come from Juggernaut's block in `build/MAP.md`.
