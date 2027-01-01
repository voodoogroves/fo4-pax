Phase: Prototype

# The King in Yellow: handoff

Updated 2027-01-01. PAX episode 3 (owner). Branch `feature/king-suit`, worktree `work/wt-king-cloth`. One session works on the King now; the crown and lookup sessions are wrapped up and merged (PRs #213 to #216).

**Where it stands:** the owner saw the first rough suit in the game on 2027-01-01: it loads, nothing is missing. Three things came back, and **round two is built and installed in `PAX3`, not seen in the game yet.** Looks only: no abilities, no words.

| The owner said | Round two |
|---|---|
| The head is comically big; hood and crown down to 75 | Hood, face and crown at 75% (`fit=.75` in `models/mockup_kingcrown.py`), the top at the T-60 helmet's own height |
| The yellow is hard to see on the default paint; at least a gray until there is stone | The whole T-60 is a plain gray, legs too (`gray` in `models/writeking.py`: the game's palette without its color). Fixed: T-60 paint does not show |
| The lower back piece is tied to the top and does not rise when the back moves | The whole back, the belt's rear half too, rides the hatch. In our crouch picture it flares a little, like a coat tail |

**Round three (owner's second look, 2027-01-01), built and installed in `PAX3`, not seen in the game yet:**

| The owner said | Round three |
|---|---|
| Fabric clips into the torso in places, or has hard edges | The chest cloth lies on the plate and the handles stick out through it; its top edge is torn and sags; the left back strip starts clear of the pipe; loose sheets behind the neck are gone |
| The back piece sticks out; it could just hang down | It falls in toward the legs below the belt (`HANG` in `models/mockup_kingcloth.py`), about 5 units closer at the hem (measured). Still on the hatch |

**Picked in the game (owner, 2027-01-01):** the pale stone, Chapel ("great"; the dark one "loses all detail in bright light and kinda fades in dark light"), the cleaner yellow, and the **Dirty Chrome** face ("the way it reacts to environmental lighting is good"). Grave and the other two faces are out of the test mod; their code stays (`LOOKS` in `models/kingstone.py`, `models/kingface.py`). The stone has cracks cut into the relief, no mirror and little shine.

**Light in the cracks, seen in the game (owner, 2027-01-01): gold is "amazing - that's the one"; crawling is the lean over breathing, "but both are awesome".** So violet is out and every Gold Cracks piece now crawls upward (6 s from one stretch to the next): that round is built, not seen in the game yet. The plain stone suit stays beside it. Always on, no script. How: `lights` in `models/writeking.py`, see-through copies of the armor .12 above it, their strength run by the loop proved on Pharos and Mercury; three copies, each lit in its own stretch, brightening in turn. `BREATHES` there brings breathing back for a piece. **The cracks stay gold to start (owner, 2027-01-01).** The mechanics are in [`notes.md`](notes.md), "The mechanics": the changing aura is out, so the cracks have no next color to show. Still open: the owner likes breathing and crawling both (proposed: breathe when calm, crawl in a fight; needs a script, untried); maybe a brief flash of another color when that color is triggered (owner's idea).

| Read | For |
|---|---|
| [`notes.md`](notes.md) | The idea, the abilities, the places |
| [`cloth.md`](cloth.md) | The robe: what the owner said, bones, what is untested |
| [`crown.md`](crown.md) | The hood, face and two crowns: the same |
| [`lookups.md`](lookups.md) | What the game files say: darts, Dunwich, voice lines, Maxson's cape |

## The rough suit
- **Torso and both arms:** the T-60 with the robe, and the wrap on the left forearm. **Helmet:** the hood, plated face and iron crown, in place of the T-60's. **Legs:** the game's own shape, in stone.
- Build: `build/test/king.sh` (about 50 seconds; `--build-only`, `--install-only`). Models `models/writeking.py`, from the two mockups; records `build/test/build_king.py`, ids `0x01000800` to `0x0100082A`.
- 26,000 triangles of cloth (58,000 in the last pictures) and 4,800 for the head. Every point reads back within 0.02 units of the mockups.
- The hood now has the robe's yellow. The armor is stone.
- **No headlamp:** the T-60's would stand on the hood.
- First person: the left arm has the wrap, made smaller for the shorter first-person arm. No first-person torso, as on the other suits.
- The hood and parts of the crown need Nuka-World and Automatron for their textures.

## To look at in the game
In third person, daylight, on a save that can be thrown away:
1. Does it load, and is any part missing, purple or black?
2. **Neck (new size):** is the head right now? Turn it and look up and down. Does the hood cut into the collar? Does it meet the robe?
3. Walk, sprint, crouch, jump: do the legs come through the front? Does it bunch up at the belt in a crouch (it does in the pictures)?
4. Get out and in, watched from behind: does the whole back rise with the hatch, without stretching; is there an ugly gap in the belt at the sides; does the hand reach the wheel?
5. Crown: doorways, and does it block the third-person camera?
6. First person: the wrap and its loose end with a weapon up; anything floating in view?
7. The yellow against the gray, and the pale face, in game light. The crawling light on the whole suit, in the sun and in the dark?
8. Frame rate on the Deck.

If it crashes on loading, suspect the three bones added to the torso first (`SPINE1` and both thighs).

## Settled
The robe's and crown's own pages list what the owner said. The assistant's picks, which the owner let stand (2026-12-31) and can change:
- One yellow for hood and robe, set by the robe.
- The bone crown stays, its low antler tine turned up (not done yet). It is the one on the throne.
- Codsworth says only "Mister King" or "Miss King", never Queen.
- King tests go in `PAX3`; `PAX2` keeps Mercury's look.

## Next
1. The owner's look at round three, then fixes.
2. The stone and the yellow: the owner picks one of the two suits above, then the other goes. Mixing is fine (either stone, either yellow).
   - The cracks are also kept as a map of their own, for the glow: a slow crawl in one color on the torso first, then changing its color in a fight.
3. The mechanics tests, in `PAX3`, no suit needed: Pacify on a block, Mind Cloud on a group, Hold Court starting and stopping ([`notes.md`](notes.md), "The mechanics"). They replace the five-pulse aura test: the random aura is out (owner, 2027-01-01).

## Open for the owner
- Is Hancock's "So long, your Majesty" the whisper from nowhere? Listen first: `work/audio/king/`.

## Not in git
All in this worktree's `work/`: pictures (`renders/king-cloth/`: `11_suit.png` is the finished suit, `13_close.png`, `14_helmet_onesided.png`; `renders/king-crown/`, `renders/king-lookups/`), voice clips (`audio/king/`), scripts, and the unpacked game files both mockups and the writer need (`king-crown/src/`, `king-cloth/src/`). Everything from the other two King worktrees was copied here and compared; `wt-king` and `wt-king-crown` stay until the suit is tested.
