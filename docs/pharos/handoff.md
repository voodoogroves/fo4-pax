# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-pharos`, branch `fix/pharos-beacon-check`.

- **All six real pieces are in PAX and were played 2026-12-25.** They load, the paint shows, the lantern glows. The owner had five notes on the look (below) and none on the paint. Quick rebuild: `build/pharos-quick.sh`.
- **Round 1 of fixes, played 2026-12-25:** the running lights "look good" (owner). The sights on both forearms were not commented on.
- **Round 2, played 2026-12-25:** "light 360 looks good now" (owner). The light had been cut in half by the flashlight's mask (`notes.md`).
- **Round 3, the legs: built 2026-12-25, not played.** Models only, nothing needs crafting again. Pictures: `work/renders/pharos/real/r3_*.png`. All in `models/mockup_pharoslegs.py`.
  - Left: the small pipe moved off a plate seam to the plain plate in front of the big one (`SMALL_PIPE`).
  - Right: anchor and buoy lie against the leg, their lines hooked over the top turn and dropping straight to them (`rest`). The anchor's inner hooks go into the armor on purpose.
- **Played earlier as stand-ins, and working:** the flash (enemies stagger, settlers ignore it), Recon Sensors from the arm.
- **Mechanics played 2026-12-25 and working (owner):** the right arm's Perception, the legs' carry weight, the flash, Medic Pump.
- **The beacon's boost is not confirmed.** The owner saw a friend at 74 before and 74 after; that message could not tell a boost carried over from no boost at all. The message now measures it (`Measure` in `papyrus/PAX/PharosBeacon.psc`, installed): without, lit, next round, on top.
- `Testing` is on in all three scripts.

## Next
1. **Play round 3.** Still open:
   - Do the anchor and buoy look tied on, and hang straight while standing (`PLUMB`)?
   - The scopes on both forearms: not commented on yet.
   - The beacon's four numbers. Good is 50 more, then the same (24, 74, 74). Third back at the first: `DispelSpell` right before `Cast` takes the new one too. All the same: the spell does nothing. Fourth 50 more again: it adds up unless taken off first.
   - Does the anchor clip the foot when walking? What shows through the helmet's grille? First-person arms?
2. Then: a flicker on the flame, whether the beacon's light makes the wearer easier to spot, the owner's pass over the words and the recipes' odd parts, `Testing` off.

Knobs: the top of `build/pharos.py` (flash, light, `BEACON_RESIST`, `EXTRAS`), `Rest` in `PharosFlash.psc`, `Radius` in `PharosBeacon.psc`, `RAMP` in `models/makepharos.py` (paint).

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
