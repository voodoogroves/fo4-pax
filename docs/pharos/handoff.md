# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. The beacon test (PR #60) and the agreed concept (PR #103) are in `main`. Worktree: `work/wt-pharos`, branch `feature/pharos-prototype`.

- **Built as a test, played 2026-12-23:** the beacon: a wide amber light, and a pole with a lantern housing and flame behind the head. No crash. MO2 mod **"PAX Wide Lamp Test"**; tick only that one. Built by `build/test/widelamp.sh`.
- **Mockups only:** scopes on both forearms (`models/mockup_pharossights.py`); rope, anchor and buoy on the right leg, pipes on the left (`models/mockup_pharoslegs.py`); the whole suit (`models/mockup_pharosfull.py`, picture in `work/renders/pharos/pharos_full2.png`).
- **No real armor pieces, records or effects.**

## Next
The owner approved the effects, look, Lining E and stealth, and moved Pharos to Prototype on 2026-12-25: [`sheet.md`](sheet.md).

Try the riskiest first (order proposed):

1. **The flash:** two blasts with no damage that stagger enemies and leave settlers alone. Start from Cherry Bomb's blast (`build/cherrybomb.py`, `friendly_blast`) and the block trigger (`papyrus/PAX/Defend.psc`).
2. **Recon Sensors on an arm**, in the same test launch.
3. **The wide light without overriding vanilla**, with the lower, leaning beacon: does it hit the launcher tubes as the head turns?
4. Then the six real pieces.

Never answered from the 2026-12-23 beacon test: does the light stay in the housing as the head turns, what shows with the lamp off, and how is first person?

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
