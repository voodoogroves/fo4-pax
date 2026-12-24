# Pharos: build sheet

> **Older plan.** [`../balance-pass.md`](../balance-pass.md) wins on effects, and the tether is dropped. Remove this line once the new layout is in this sheet.

**Job:** a walking lighthouse: see far, protect the people near you, stagger what comes at them.
**Frame:** T-51. **State:** the beacon works as a test; no real armor pieces yet.
**Look:** bronze and verdigris, diver helmet, a lit beacon behind the head, diver tank low on the back, red and green shoulder lamps.

Effects are a plan, not yet built:

| Piece | Effect | Tether |
|---|---|---|
| Torso | Aura for anyone friendly: slow healing, courage, a little protection | Root |
| | On block, a volley that staggers and barely hurts | Root |
| Helmet | The beacon, always lit while worn; marks enemies | **Tethered** |
| Right arm | Calms weak enemies outside combat | **Tethered** |
| Left arm, legs | Undecided | **Tethered** |

**The cost:** a lighthouse cannot hide. No stealth, and enemies notice you sooner.
**Numbers:** none set.

## Gaps
1. The real helmet and torso as their own pieces; the test overrides vanilla records, which PAX never does.
2. Color, and a flicker on the flame.
3. The U-handle pipes on the legs come out flat because the mockup stretches the mesh (`lay()` in `models/mockup_pharos.py`). Use the original pipe scaled by one number, or rebuild it round along a longer center line. If two tries fail, drop them.
4. Every effect above.

## Open
- The wide light needs the vanilla headlamp lights overridden in the test. A way that overrides nothing is needed.
- Whether the volley can tell settlers from enemies.
- Whether the calm belongs in the first version.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md), first ideas only.
