# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. The beacon test (PR #60) and the agreed concept (PR #103) are in `main`. Worktree: `work/wt-pharos`, branch `feature/pharos-prototype`.

- **Built as a test, played 2026-12-23:** the beacon: a wide amber light, and a pole with a lantern housing and flame behind the head. No crash. MO2 mod **"PAX Wide Lamp Test"**; tick only that one. Built by `build/test/widelamp.sh`.
- **Mockups only:** scopes on both forearms (`models/mockup_pharossights.py`); rope, anchor and buoy on the right leg, pipes on the left (`models/mockup_pharoslegs.py`); the whole suit (`models/mockup_pharosfull.py`, picture in `work/renders/pharos/pharos_full2.png`).
- **Flash and sensors test: built and installed 2026-12-25, not played.** In PAX itself (`build/test/flash.sh`; `--remove` takes it out, and any normal PAX build drops it). Two stand-ins with the plain T-51 look, 1 steel each on the PAX tab: Pharos Torso (flash) and Pharos Left Arm (Recon Sensors). Records in `build/pharos.py`, scripts `PharosFlash` and `PharosFlashHit` (`Testing` is on). Ids `0x02000A20` to `0x02000A29` and `0x02000A30` to `0x02000A34`.
- **No real armor pieces yet.**

## Next
The owner approved the effects, look, Lining E and stealth, and moved Pharos to Prototype on 2026-12-25: [`sheet.md`](sheet.md).

Try the riskiest first (order proposed):

1. **Play the flash:** does it fire on a block and on a bash, burst ahead left and right, look bright enough, and stagger enemies but no settlers? Knobs: the constants at the top of `build/pharos.py` (light, white-out, radius, stagger) and `Rest` in `PharosFlash.psc`.
2. **Play Recon Sensors on the arm**, in the same launch.
3. **The wide light without overriding vanilla**, with the lower, leaning beacon: does it hit the launcher tubes as the head turns?
4. Then the six real pieces.

Never answered from the 2026-12-23 beacon test: does the light stay in the housing as the head turns, what shows with the lamp off, and how is first person?

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
