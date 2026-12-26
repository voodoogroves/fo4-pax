# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-pharos`, branch `fix/pharos-beacon-check`.

- **All six real pieces are in PAX and were played 2026-12-25.** They load, the paint shows, the lantern glows. The owner had five notes on the look (below) and none on the paint. Quick rebuild: `build/pharos-quick.sh`.
- **Round 1 of fixes, played 2026-12-25:** the running lights "look good" (owner).
- **Round 2, played 2026-12-25:** "light 360 looks good now" (owner). The light had been cut in half by the flashlight's mask (`notes.md`).
- **Round 3, the legs, and the arms' scopes: played 2026-12-25,** "leg and arm look good" (owner). Pictures: `work/renders/pharos/real/r3_*.png`. All in `models/mockup_pharoslegs.py`.
  - Left: the small pipe moved off a plate seam to the plain plate in front of the big one (`SMALL_PIPE`).
  - Right: anchor and buoy lie against the leg, their lines hooked over the top turn and dropping straight to them (`rest`). The anchor's inner hooks go into the armor on purpose.
- **Played earlier as stand-ins, and working:** the flash (enemies stagger, settlers ignore it), Recon Sensors from the arm.
- **Mechanics played 2026-12-25 and working (owner):** the right arm's Perception, the legs' carry weight, the flash, Medic Pump.
- **The beacon's boost works (played 2026-12-25):** a friend read 1 damage resistance without it, 51 lit and 51 after the next round.
- **No head in the helmet (owner's screenshot): fixed in the build 2026-12-25, not played.** The helmet has its own addon now (`HELMET_SLOTS` in `build/pharos.py`) that leaves the face and beard free and hides the hair, as the diving suit's own helmet does. Nothing needs crafting again.
- **Sneaking (owner, played 2026-12-25):** "you can crouch but there is no hiding - they find you near instantly". The light is the suit's cost, as planned; no penalty of our own needed.
- **Flicker: built and installed 2026-12-25, not played.** The lantern's flame and halo (`flicker` in `models/writepharos.py`: `FLICKER_LOW`, `FLICKER_TIME`) and the light it casts (`FLICKER` in `build/pharos.py`). Each runs on its own, so they do not dip together.
- `Testing` is on in all three scripts.

## Next
1. **Play the helmet:** a face behind the grille, nothing poking through? If the old look sticks, take the helmet off and put it back on. Also open: first-person arms.
   Then the flicker: does the flame move, does the ground light, is it too much? No crash putting the torso on?
2. Then: the owner's pass over the words and the recipes' odd parts, `Testing` off.

Knobs: the top of `build/pharos.py` (flash, light, `BEACON_RESIST`, `EXTRAS`), `Rest` in `PharosFlash.psc`, `Radius` in `PharosBeacon.psc`, `RAMP` in `models/makepharos.py` (paint).

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
