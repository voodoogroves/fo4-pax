# Pharos: handoff

Phase: Prototype
Updated: 2027-01-01. Branch `feature/balance-pass`: **the Medic Pump on the torso, the flash on the helmet at 30%, Hold Steady (was the beacon) on the right leg; built, not played.** Craft a new torso, helmet and right leg.

**Second look, in two steps (owner, 2026-12-30): the look first, then the abilities.** Plan: [`../second-look.md`](../second-look.md), "Pharos".
- **The look is built and played (owner, 2026-12-30):** the light reaches all around, the chest lamps' brightness is right, and the pole stays clear of the helmet, arm, camera and entry valve. The bottom chest lamps sit 2.5 higher, the helmet's right-hand valve and hose are gone (they clipped the shoulder), and a smaller copy stands on the outside of the right forearm, its hose plugging into the arm. The helmet where the valve stood is closed with the dome's own points and with the smear in the game's texture painted over (played, looks good; `without_valve` in `models/mockup_pharosfull.py`, `models/healhelmet.py`).
- **The abilities before the 2027-01-01 split were played and working (owner, 2026-12-30)** ([`sheet.md`](sheet.md)): the flash from the torso at 40% health with a Stimpak, reload on the left arm (25% when played, 15% since 2026-12-31, owner), Recon Sensors on the right. Perception, the Medic Pump and the flashbangs are gone; so are Orange Mentats from the recipe. Adjustments come as the owner plays.
- Knobs: `Low`, `Reach` in `PharosFlash.psc`; `RELOAD`, `SCREEN_WHITE` in `build/pharos.py`.
- Models from before: `work/backups/pharos-2026-12-30/`.
- **The material works, and the workbench offers nothing to swap** (owner, 2026-12-30).
- Quick rebuild: `build/pharos-quick.sh`. `Testing` is on in `PharosFlash.psc` and `PharosBeacon.psc`.
- Before the second look: [`handoff-log.md`](../handoff-log.md), 2026-12-30 and 2026-12-25.

## Next
1. The owner's pass over the words ([`text.md`](text.md)) and the recipes' odd parts.
2. Tune what the owner finds in play.
3. `Testing` off, for the release.
4. Not looked at: first-person arms; whether the anchor cuts into the foot when walking.

Knobs: the top of `build/pharos.py` (flash, light, `BEACON_RESIST`, `EXTRAS`), `Radius` in `PharosBeacon.psc`, `RAMP` in `models/makepharos.py` (paint).

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
