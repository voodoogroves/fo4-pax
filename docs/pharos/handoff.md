# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-pharos`, branch `fix/pharos-beacon-check`.

- **Done enough as a prototype (owner, 2026-12-25).** All six pieces are in PAX; the look and every effect were played and work: beacon light, flicker and +50 for friends, flash, Medic Pump, Recon Sensors, Perception, carry weight, the head and hair in the helmet. The light gives you away when you sneak, which is the suit's cost.
- What was fixed on the way, round by round: [`handoff-log.md`](../handoff-log.md), 2026-12-25.
- Quick rebuild: `build/pharos-quick.sh`.
- `Testing` is on in all three scripts.

## Next
1. The owner's pass over the words ([`text.md`](text.md)) and the recipes' odd parts.
2. Numbers still first guesses: the beacon's +50 / +50 and 14 m, 10 seconds between flashes.
3. `Testing` off, for the release.
4. Not looked at: first-person arms; whether the anchor cuts into the foot when walking.

Knobs: the top of `build/pharos.py` (flash, light, `BEACON_RESIST`, `EXTRAS`), `Rest` in `PharosFlash.psc`, `Radius` in `PharosBeacon.psc`, `RAMP` in `models/makepharos.py` (paint).

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
