# Juggernaut: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-juggernaut`, branch `feature/juggernaut-round-1`.

- **First real build, played 2026-12-25:** "imposing and awesome" (owner). Right arm great, left arm not so much; the legs too big and clipping when running; the helmet lamp buried.
- **Round 1 (built and installed, not played):** the left arm is the right one mirrored, for now; the leg shells are smaller (1.08 to 1.0) and squeezed on the inside, 4.5 from the middle instead of 0.8 (Berserker's, which run clean, keep 4 to 7); the sentry helmet is 12% bigger; a red T-51 lamp on its forehead with our own light, 2.5 times as strong as vanilla's red.
- **Effects built:** Reactive Plates (right arm), Dense (left leg), stagger reduction (right leg), Lining F and double health on every piece. The torso, helmet and left arm have none yet.
- Quick rebuild: `build/juggernaut-quick.sh`.
- The name is open; Juggernaut is the working title.

## Next
1. Play round 1: running, the lamp (a new helmet has to be crafted for it), the head in the cowl.
2. Fix what clips, then the effects one at a time: ram plate, countermeasures, return fire ([`notes.md`](notes.md), "Test first").
3. Paint: the owner is thinking about the color.

## Know before touching the model
- `models/writejuggernaut.py` runs the mockup (`models/juggernaut_scratch/full.py`) and builds whatever it placed: change a knob in `C9` and the real suit follows. `home()` says which bone each part rides on.
- **The lamp:** `LAMP` in `writejuggernaut.py` says where, `LAMP_POWER` and `LAMP_REACH` in `build/juggernaut.py` how bright. The lamp's frame lines up with the suit's, and the light casts no shadows, so the cowl cannot block it (read from the game file).
- New ids come from Juggernaut's block in `build/MAP.md`.
