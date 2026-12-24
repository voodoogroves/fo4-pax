# Pharos: handoff

Phase: Prototype
Updated: 2026-12-23. Everything is in `main` (PR #60 merged). Worktree: `work/wt-pharos`, branch `feature/pharos-seed`.

- **Built as a test, played 2026-12-23:** the beacon: a wide amber light, and a pole with a lantern housing and flame behind the head. No crash. MO2 mod **"PAX Wide Lamp Test"**; tick only that one. Built by `build/test/widelamp.sh`.
- **Mockups only:** right forearm frame, leg U-handles, diver tank, lamps (`models/mockup_pharos.py`).
- **No real armor pieces, records or effects.**

## Next
The effects are in [`../balance-pass.md`](../balance-pass.md), "Pharos"; the sheet still has older ones.

1. Ask what the last test showed: does the light stay in the housing as the head turns, what shows with the lamp off, and how is first person?
2. Color: bronze and verdigris. Then the flicker.
3. The real helmet and torso as their own pieces.

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
