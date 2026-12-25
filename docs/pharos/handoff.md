# Pharos: handoff

Phase: Concept
Updated: 2026-12-25. The beacon test is in `main` (PR #60). Worktree: `work/wt-pharos`, branch `feature/pharos-seed`.

- **Built as a test, played 2026-12-23:** the beacon: a wide amber light, and a pole with a lantern housing and flame behind the head. No crash. MO2 mod **"PAX Wide Lamp Test"**; tick only that one. Built by `build/test/widelamp.sh`.
- **Mockups only:** scopes on both forearms (`models/mockup_pharossights.py`); rope, anchor and buoy on the right leg, pipes on the left (`models/mockup_pharoslegs.py`); the whole suit (`models/mockup_pharosfull.py`, picture in `work/renders/pharos/pharos_full2.png`).
- **No real armor pieces, records or effects.**

## Next
The owner put Pharos back in Concept on 2026-12-25. **Sketch and compare; no build.** The effects are agreed: [`sheet.md`](sheet.md).

1. The look is drawn as a full suit and waits for the owner's word. Lining (E) and stealth (no penalty of ours) were settled 2026-12-25; what is left on the sheet's "Open" list needs a build.
2. When the owner moves it to Prototype, try the riskiest first: the wide light without overriding vanilla, Recon Sensors on an arm, the stagger with no damage.

Never answered from the 2026-12-23 beacon test: does the light stay in the housing as the head turns, what shows with the lamp off, and how is first person?

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
