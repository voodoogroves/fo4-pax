# Sapper legs: the stretched U pipe

Written 2026-12-23 from a chat session that could not see the Sapper leg code (not pushed yet). A task note: delete it once the pipe is approved.

## The problem

The U-shaped pipe on the leg is stretched: its long bar is wide and flat instead of round. About eight rounds of changing its scale did not fix it (owner). **Do not build on that code.**

| Shape | What it is |
|---|---|
| **1. Wanted first** | The original pipe as the game made it: short arms, a round bar |
| 2. What we have | Longer arms, with the bar and bends pulled wide and flat |
| **3. Wanted if 1 sits too close to the leg** | Longer arms, everything still round |

**Likely cause (inferred).** Lengthening the arms by moving the mesh's points along one direction makes every round part that crosses that direction oval. The Pharos legs do this: `lay()` in `models/mockup_pharos.py`, branch `feature/pharos-seed`, the `depth` stretch. That code also disagrees with itself about which end is the bar: one line keeps the low end round as the bar, the next treats the low end as the arm tips. Run on a stand-in round pipe with the bar on the outside, it gave a bar 2.5 times wider one way than the other, and the owner says that picture matches what he sees. Not checked: the real mesh, or whether the Sapper legs use the same code.

## The task (best in a fresh session, on Opus)

1. First say, in a few lines, what in the current code makes the pipe flat.
2. **Do shape 1:** the original pipe mesh. Move it, rotate it, and scale it by one number, the same in every direction. Nothing else.
3. **Only if the owner asks for shape 3:** find the pipe's centre line, lengthen only that line, then rebuild a round pipe of the original radius along it. Never stretch the points.
4. **Measure** width / thickness, square to the pipe, at the bar, both bends and both arms. Compare with the original mesh: every number within 5% of it.
5. Show the owner the numbers and a picture looking straight down the bar. Do not install until he says so.

## Afterwards

- Record how many rounds it took and which model did it (the owner is comparing Opus with about eight rounds on Sonnet).
- The Pharos U-handle needs the same fix.
- "Round parts stay round" is a candidate check for `preflight` (Rhodes `scripts/backlog.md`, number 6).
