# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-pharos`, branch `fix/pharos-round-1`.

- **All six real pieces are in PAX and were played 2026-12-25.** They load, the paint shows, the lantern glows. The owner had five notes on the look (below) and none on the paint. Quick rebuild: `build/pharos-quick.sh`.
- **Round 1 of fixes: built and installed 2026-12-25, not played.** Only models changed, so pieces already crafted get it. Pictures: `work/renders/pharos/real/r1_*.png`.
  - Running lights: a small dome in a copper collar on the middle of each shoulder pad, a quarter as bright (`LAMP_AT`, `LAMP_SIZE` in `models/mockup_pharosfull.py`, `BULB_GLOW` in `models/writepharossuit.py`).
  - The beacon's light and its flare hung out in front as the head moved. The helmet's lamp point is now on the chest, inside the lantern (`LANTERN` in `writepharossuit.py`).
  - Both forearms' sights tilt with the arm, which narrows to the wrist, and stand on copper feet. The long scope is clamped at both ends and sits beside the reflex sight; the recon scope is nearer the gauges.
- **Played earlier as stand-ins, and working:** the flash (enemies stagger, settlers ignore it), Recon Sensors from the arm.
- `Testing` is on in all three scripts.

## Next
1. **Play round 1.** Still open:
   - Do the light and its flare stay in the lantern as the head turns?
   - **A shadow the owner saw with the light on:** our light has none of the three shadow flags every shadow-casting light in the game has (0x400, 0x800, 0x1000), so it should cast none. Not explained; look again now the light has moved, with the light on and then off in the same spot.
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
