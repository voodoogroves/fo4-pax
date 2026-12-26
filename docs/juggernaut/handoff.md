# Juggernaut: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-juggernaut`, branch `feature/juggernaut-round-1`.

- **First real build, played 2026-12-25:** "imposing and awesome" (owner). Right arm great, left arm not so much; the legs too big and clipping when running; the helmet lamp buried.
- **Round 1 (played):** still no light, a big gap behind the calves, their inner handles touching, the shoulder racks clipping the neck.
- **Round 2 (built and installed, not played):** calves forward and trimmed, racks further out, the game's own T-51 lamp as on Cherry Bomb (warm white, not red).
- What round 1 changed: the left arm is the right one mirrored, for now; the leg shells are smaller (1.08 to 1.0) and squeezed on the inside, 4.5 from the middle instead of 0.8 (Berserker's, which run clean, keep 4 to 7); the sentry helmet is 12% bigger; a red lamp on its forehead.
- **Paint round 1 (built and installed, not seen in game):** aged ivory T-51, dark gray sentry and tank parts, old gold launchers and helmet, first-person arms too.
- **Effects built:** Reactive Plates (right arm), Dense (left leg), stagger reduction (right leg), Lining F and double health on every piece. The torso, helmet and left arm have none yet.
- Quick rebuild: `build/juggernaut-quick.sh`.
- The name is open; Juggernaut is the working title.

## Next
1. Play round 2: the calves, the racks beside the neck, the lamp (a new helmet has to be crafted for it).
2. Fix what clips, then the effects one at a time: ram plate, countermeasures, return fire ([`notes.md`](notes.md), "Test first").
3. Paint: judge round 1 in game, by day and indoors: too bright, too clean, enough gold? `models/makejuggernaut.py`; the colors are in `models/juggernaut_scratch/colors.py`, "ivory".

## Know before touching the model
- `models/writejuggernaut.py` runs the mockup (`models/juggernaut_scratch/full.py`) and builds whatever it placed: change a knob in `C9` and the real suit follows. `home()` says which bone each part rides on.
- **The lamp:** `LAMP` in `writejuggernaut.py` says where; the lamp mod is the game's own (`LAMP_MOD` in `build/juggernaut.py`). Its light casts no shadows, so the cowl cannot block it (read from the game file). Ids `0x02000B15` to `0x02000B17` are retired.
- New ids come from Juggernaut's block in `build/MAP.md`.
