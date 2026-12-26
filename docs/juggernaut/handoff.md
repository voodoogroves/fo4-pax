# Juggernaut: handoff

Phase: Prototype
Updated: 2026-12-26. Worktree: `work/wt-juggernaut`, PR #112 (look, lamp, paint) merged 2026-12-26; start the next work on a new branch from `main`.

- **First real build, played 2026-12-25:** "imposing and awesome" (owner). Right arm great, left arm not so much; the legs too big and clipping when running; the helmet lamp buried.
- **Round 1 (played):** still no light, a big gap behind the calves, their inner handles touching, the shoulder racks clipping the neck.
- **Round 3 (installed; abilities and lamp still to be tested):** lamp on the chest, helmet back to its first size, gold only on trim, legs and feet included. "It looks really good" (owner, 2026-12-26).
- **Round 2 (played):** the lamp looked weird on the forehead, the bigger helmet cut the cowl when turning, whole gold pieces too much. It was: calves forward and trimmed, racks further out, the game's own T-51 lamp as on Cherry Bomb (warm white, not red).
- What round 1 changed: the left arm is the right one mirrored, for now; the leg shells are smaller (1.08 to 1.0) and squeezed on the inside, 4.5 from the middle instead of 0.8 (Berserker's, which run clean, keep 4 to 7); the sentry helmet is 12% bigger; a red lamp on its forehead.
- **Paint:** aged ivory T-51 and faceplate, dark gray sentry and tank parts, old gold trim, first-person arms too.
- **Effects built:** Reactive Plates (right arm), Dense (left leg), stagger reduction (right leg), Lining F and double health on every piece. The torso, helmet and left arm have none yet.
- Quick rebuild: `build/juggernaut-quick.sh`.
- The name is open; Juggernaut is the working title.

## Next
1. The owner tests the three built abilities (Reactive Plates, Dense, stagger reduction) on 2026-12-26, with the chest lamp and turning the head. Not commented on yet: the calves and the racks beside the neck.
2. Fix what clips, then the effects one at a time: ram plate first (proposed, the simplest), countermeasures, return fire ([`notes.md`](notes.md), "Test first").
3. Paint: judge the trim in game, by day and indoors. `models/makejuggernaut.py`; the colors are in `models/juggernaut_scratch/colors.py`, "ivory".

**Test commands given to the owner:** melee raider `player.placeatme 19562 1`, grenades `player.additem eebed 10`, melee super mutant `player.placeatme edcd6 1`; compare with the leg on and off; pieces may need crafting again.

## Know before touching the model
- `models/writejuggernaut.py` runs the mockup (`models/juggernaut_scratch/full.py`) and builds whatever it placed: change a knob in `C9` and the real suit follows. `home()` says which bone each part rides on.
- **The lamp:** `LAMP` in `writejuggernaut.py` says where; the lamp mod is the game's own (`LAMP_MOD` in `build/juggernaut.py`). Its light casts no shadows, so the cowl cannot block it (read from the game file). Ids `0x02000B15` to `0x02000B17` are retired.
- New ids come from Juggernaut's block in `build/MAP.md`.
