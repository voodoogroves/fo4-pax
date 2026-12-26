# Pharos: handoff

Phase: Prototype
Updated: 2026-12-25. The beacon test (PR #60) and the agreed concept (PR #103) are in `main`. Worktree: `work/wt-pharos`, branch `feature/pharos-prototype`.

- **Built as a test, played 2026-12-23:** the beacon: a wide amber light, and a pole with a lantern housing and flame behind the head. No crash. MO2 mod **"PAX Wide Lamp Test"**; tick only that one. Built by `build/test/widelamp.sh`.
- **Mockups only:** scopes on both forearms (`models/mockup_pharossights.py`); rope, anchor and buoy on the right leg, pipes on the left (`models/mockup_pharoslegs.py`); the whole suit (`models/mockup_pharosfull.py`, picture in `work/renders/pharos/pharos_full2.png`).
- **Flash and Recon Sensors: played 2026-12-25, both work.** Enemies stagger, settlers ignore it, and the version without the electricity "looks good" (owner). Recon Sensors mark enemies from the arm. In PAX itself (`build/test/flash.sh`; `--remove` takes it out, and any normal PAX build drops it). Stand-ins, 1 steel each on the PAX tab: Pharos Torso (flash), Pharos Left Arm (Recon Sensors) and, in round 2, Pharos Helmet. Records in `build/pharos.py`, scripts `PharosFlash` and `PharosFlashHit` (`Testing` is on). Ids `0x02000A20` to `0x02000A2E` and `0x02000A30` to `0x02000A38`.
- **Beacon: round 2 played 2026-12-25.** Our own light works and lights the area, with nothing vanilla overridden. The glow slid out of the lantern as the head turned, and the leaning beacon hung in front of the launchers.
- **Beacon: round 3 built and installed 2026-12-25, not played.** The beacon stands upright. No glow disc on the light (the lantern has its own glow, on the torso), and the light sits above the neck. Two torsos to compare: Pharos Torso (full launch tubes) and Pharos Torso Short (tubes cut to 45%, beacon 8 lower; assistant's pick). Pictures: `work/renders/pharos/beacon/`.
- **No real armor pieces yet.**

## Next
The owner approved the effects, look, Lining E and stealth, and moved Pharos to Prototype on 2026-12-25: [`sheet.md`](sheet.md).

1. **Play round 3's beacon:** does the glow stay in the lantern as the head turns, and which torso, long or short tubes?
2. **Then the six real pieces**, with colors (bronze and verdigris; the pole and lantern still have their own), the rest of the effects, and the real recipes. The losing torso goes: retire its ids.

Flash knobs, if wanted: the constants at the top of `build/pharos.py` (light, white-out, radius, stagger) and `Rest` in `PharosFlash.psc`.

Never answered from the 2026-12-23 beacon test: does the light stay in the housing as the head turns, what shows with the lamp off, and how is first person?

## Know before touching the model
- Unskinned shapes in the headlamp model crash the game.
- A copied `NiAlphaProperty` needs its name index set to -1, or the game crashes.
- The light only appears from the headlamp model, never from the torso.

Details: [`notes.md`](notes.md), "The beacon". New ids come from Pharos's block in `build/MAP.md`.
