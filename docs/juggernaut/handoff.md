# Aegis (was Juggernaut): handoff

Phase: Prototype
Updated: 2026-12-31 (plan only, from a phone chat). Last build 2026-12-26. Worktree: `work/wt-juggernaut`, PR #112 (look, lamp, paint) merged 2026-12-26; PR #113 (ram plate, calves) merged 2026-12-26; PR #114 (countermeasures) merged the same day; PR #116 (return fire, stronger countermeasures) merged the same day. All three special effects are done.

- **First real build, played 2026-12-25:** "imposing and awesome" (owner). Right arm great, left arm not so much; the legs too big and clipping when running; the helmet lamp buried.
- **Round 1 (played):** still no light, a big gap behind the calves, their inner handles touching, the shoulder racks clipping the neck.
- **Round 3 (played: abilities and lamp work, the calf gap looked worse):** lamp on the chest, helmet back to its first size, gold only on trim, legs and feet included. "It looks really good" (owner, 2026-12-26).
- **Round 4 (installed, played):** the ram plate works: a melee hit caught on a block lets off one small sonic burst with a behemoth's step for a sound, and everyone close in front staggers; a gun bash does nothing. How it got there: [`notes.md`](notes.md). The calves are tighter; no more work on them. Lamp and head turning are good (all owner, 2026-12-26).
- **Round 2 (played):** the lamp looked weird on the forehead, the bigger helmet cut the cowl when turning, whole gold pieces too much. It was: calves forward and trimmed, racks further out, the game's own T-51 lamp as on Cherry Bomb (warm white, not red).
- What round 1 changed: the left arm is the right one mirrored (it stays so: owner, 2026-12-26); the leg shells are smaller (1.08 to 1.0) and squeezed on the inside, 4.5 from the middle instead of 0.8 (Berserker's, which run clean, keep 4 to 7); the sentry helmet is 12% bigger; a red lamp on its forehead.
- **Paint:** aged ivory T-51 and faceplate, dark gray sentry and tank parts, old gold trim, first-person arms too.
- **Effects built, all confirmed in play (owner, 2026-12-26):** Reactive Plates (right arm), Dense (left leg: damage greatly reduced with the leg on), stagger reduction (right leg: fewer and smaller staggers with the leg on), double health on every piece. Lining F is on every piece too. The left arm's ram plate works (`papyrus/PAX/RamPlate.psc`; its settings are at the top, the stagger's strength is `STAGGER_POWER` in `build/juggernaut.py`). The torso's countermeasures work, played and liked (`papyrus/PAX/Countermeasures.psc`, settings at the top). The helmet's return fire works: lobbed smoke canisters, smoke alone where they land (owner, 2026-12-26) (`papyrus/PAX/ReturnFire.psc`, settings at the top; `RETURN_DAMAGE` in `build/juggernaut.py`).
- Quick rebuild: `build/juggernaut-quick.sh`.
- **Name: Aegis** (owner, 2026-12-26). Files, scripts and records keep `juggernaut`, as Bulwark's keep `sentry`.

- **Round 5 (played, "looks good", owner, 2026-12-26; PRs #125 and #126):** back drums up beside the launchers, a tank port with a fusion core each side below, facing out and down, lamp higher and deeper in the cowl; the return fire's pairs fire 0.1 s apart (`Beat`; "sounds good"); raised arms clear the drums. [`notes.md`](notes.md), "Round 5".

## Next
1. Not sure yet: a settler right beside the enemies when the ram plate goes off (settlers nearby were fine). The racks beside the neck look good (owner, 2026-12-26).
2. The return fire's smoke clears by itself (owner, 2026-12-26). Half damage on the countermeasures seems right (owner, 2026-12-26, standing still under fire). Energy resistance is a quirk of the game, not of PAX: nothing to do (owner, 2026-12-26).
3. The gold trim looks good in game (owner, 2026-12-26). Paint: `models/makejuggernaut.py`; the colors are in `models/juggernaut_scratch/colors.py`, "ivory".
4. **Newest plan (owner, 2026-12-28), after 1.0, not built:** Aegis is converted from a T-51 with Pax's notes, helmet and torso already done when found: [`notes.md`](notes.md), "Aegis as a conversion".
5. **Design in progress, no build until the owner says so:** the seven-point unlock system ([`notes.md`](notes.md), "The system") and the mod list the owner edits ([`mods.md`](mods.md)).
6. **The new layout, two things a piece (owner, 2026-12-31), not built:** the right arm marks whoever shoots you instead of Reactive Plates, the helmet and torso have a preload, and the arms and legs an empty slot: [`notes.md`](notes.md), "The layout for PAX 2".

7. **New plan for the helmet (owner, 2026-12-31), not built:** the shoulder launchers shoot down grenades and missiles. Return fire's script and records are kept for another use. Test that a script can find an enemy's missile in flight before building anything: [`notes.md`](notes.md), "Anti-missile launchers".

**Test commands given to the owner:** melee raider `player.placeatme 19562 1`, grenades `player.additem eebed 10`, melee super mutant `player.placeatme edcd6 1`; compare with the leg on and off; pieces may need crafting again.

## Know before touching the model
- `models/writejuggernaut.py` runs the mockup (`models/juggernaut_scratch/full.py`) and builds whatever it placed: change a knob in `C9` and the real suit follows. `home()` says which bone each part rides on.
- **The lamp:** `LAMP` in `writejuggernaut.py` says where; the lamp mod is the game's own (`LAMP_MOD` in `build/juggernaut.py`). Its light casts no shadows, so the cowl cannot block it (read from the game file). Ids `0x03000B15` to `0x03000B17` are retired.
- New ids come from Juggernaut's block in `build/MAP.md`.
