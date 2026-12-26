# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-pharos`, branch `fix/pharos-round-1`.

- **All six real pieces are in PAX and were played 2026-12-25.** They load, the paint shows, the lantern glows. The owner had five notes on the look (below) and none on the paint. Quick rebuild: `build/pharos-quick.sh`.
- **Round 1 of fixes, played 2026-12-25:** the running lights "look good" (owner). The sights on both forearms were not commented on.
- **Round 2: built and installed 2026-12-25, not played.** Nothing needs crafting again. Pictures: `work/renders/pharos/real/r1_*.png`.
  - The light was cut in half by a hard edge (the "shadow"): it still wore the flashlight's mask, made for a spotlight. Mask removed, and the light points straight down, so if a cut remains it is level with the lantern.
  - The rope's ends cross over the turns, are bound together and tucked in behind (`lashed` in `models/mockup_pharoslegs.py`); the anchor's and buoy's lines are tucked over the top turn.
  - Anchor and buoy swung 9 degrees, to hang straight while standing (`PLUMB`, same file).
- **Played earlier as stand-ins, and working:** the flash (enemies stagger, settlers ignore it), Recon Sensors from the arm.
- `Testing` is on in all three scripts.

## Next
1. **Play round 2.** Still open:
   - Does the light shine all round, with no hard edge, from every side? Does it stay in the lantern as the head turns?
   - Do the anchor and buoy hang straight? Too far or not far enough: `PLUMB`.
   - "Beacon: N friends in the light", with a resistance number that goes up by 50 and does not keep climbing.
   - Does the anchor clip the foot when walking? What shows through the helmet's grille? First-person arms?
   - Perception +2 from the right arm, carry weight +50 a leg, a Stimpak used when low.
2. Then: a flicker on the flame, whether the beacon's light makes the wearer easier to spot, the owner's pass over the words and the recipes' odd parts, `Testing` off.

Knobs: the top of `build/pharos.py` (flash, light, `BEACON_RESIST`, `EXTRAS`), `Rest` in `PharosFlash.psc`, `Radius` in `PharosBeacon.psc`, `RAMP` in `models/makepharos.py` (paint).

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
