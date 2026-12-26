# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. Worktree: `work/wt-pharos`, branch `feature/pharos-prototype`, PR #104 (open).

- **All six real pieces are built and installed in PAX, not played.** They are in the normal plugin now (`build/pharos.py`), with real recipes on the PAX tab, Lining E and every agreed effect. Quick rebuild: `build/pharos-quick.sh`. Pictures drawn from the installed files: `work/renders/pharos/real/`.
- **Played 2026-12-25 as stand-ins, and working:** the flash (enemies stagger, settlers ignore it), Recon Sensors from the arm, the beacon's own light.
- **New and never played:** the models and paint, the beacon's shelter for friends, Medic Pump beside the flash, Sensor Array on an arm, the gauges, the running lights.
- **Settled by the owner 2026-12-25:** the short launch tubes, and the hanging hose trimmed off the beacon (its fitting stays as a cap).
- `Testing` is on in all three scripts.

## Next
1. **Play it.** Craft all six new (a stand-in keeps its old lining and mods; the "Torso Short" stand-in is gone). Look for:
   - Does the glow stay in the lantern as the head turns? (never confirmed)
   - Bronze and verdigris: too orange, too green, too shiny?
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
