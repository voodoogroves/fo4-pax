Phase: Prototype

# The King in Yellow: handoff

Updated 2026-12-31. PAX episode 3 (owner). Branch `feature/king-suit`, worktree `work/wt-king-cloth`. One session works on the King now; the crown and lookup sessions are wrapped up and merged (PRs #213 to #216).

**Where it stands:** a first rough suit is built (`~/Games/pax-build/PAX3`) but **not installed yet**: the game was running. With the game closed: `build/test/king.sh --install-only`, then tick `PAX3` in MO2. **Nobody has seen it in the game.** Looks only: no abilities, no words.

| Read | For |
|---|---|
| [`notes.md`](notes.md) | The idea, the abilities, the places |
| [`cloth.md`](cloth.md) | The robe: what the owner said, bones, what is untested |
| [`crown.md`](crown.md) | The hood, face and two crowns: the same |
| [`lookups.md`](lookups.md) | What the game files say: darts, Dunwich, voice lines, Maxson's cape |

## The rough suit
- **Torso and both arms:** the T-60 with the robe, and the wrap on the left forearm. **Helmet:** the hood, plated face and iron crown, in place of the T-60's. **Legs:** the game's own.
- Build: `build/test/king.sh` (about 30 seconds; `--build-only`, `--install-only`). Models `models/writeking.py`, from the two mockups; records `build/test/build_king.py`, ids `0x01000800` to `0x01000812`.
- 26,000 triangles of cloth (58,000 in the last pictures) and 4,800 for the head. Every point reads back within 0.02 units of the mockups.
- The hood now has the robe's yellow. The armor is plain T-60, not stone yet; T-60 paint can be put on at a power armor station.
- **No headlamp:** the T-60's would stand on the hood.
- First person: the left arm has the wrap, made smaller for the shorter first-person arm. No first-person torso, as on the other suits.
- The hood and parts of the crown need Nuka-World and Automatron for their textures.

## To look at in the game
In third person, daylight, on a save that can be thrown away:
1. Does it load, and is any part missing, purple or black?
2. **Neck:** turn the head and look up and down. Does the hood cut into the collar? Does it meet the robe?
3. Walk, sprint, crouch, jump: do the legs come through the front? Does it bunch up at the belt in a crouch (it does in the pictures)?
4. Get out and in, watched from behind: does the back stretch as the hatch opens, does the hand reach the wheel?
5. Crown: doorways, and does it block the third-person camera?
6. First person: the wrap and its loose end with a weapon up; anything floating in view?
7. The yellow and the pale face in game light. The face may be too bright.
8. Frame rate on the Deck.

If it crashes on loading, suspect the three bones added to the torso first (`SPINE1` and both thighs).

## Settled
The robe's and crown's own pages list what the owner said. The assistant's picks, which the owner let stand (2026-12-31) and can change:
- One yellow for hood and robe, set by the robe.
- The bone crown stays, its low antler tine turned up (not done yet). It is the one on the throne.
- Codsworth says only "Mister King" or "Miss King", never Queen.
- King tests go in `PAX3`; `PAX2` keeps Mercury's look.

## Next
1. The owner's look in the game, then fixes.
2. The stone look for the armor.
3. The aura test: five pulses on a timer, no suit needed ([`lookups.md`](lookups.md), 1).

## Open for the owner
- Is Hancock's "So long, your Majesty" the whisper from nowhere? Listen first: `work/audio/king/`.

## Not in git
All in this worktree's `work/`: pictures (`renders/king-cloth/`: `11_suit.png` is the finished suit, `13_close.png`, `14_helmet_onesided.png`; `renders/king-crown/`, `renders/king-lookups/`), voice clips (`audio/king/`), scripts, and the unpacked game files both mockups and the writer need (`king-crown/src/`, `king-cloth/src/`). Everything from the other two King worktrees was copied here and compared; `wt-king` and `wt-king-crown` stay until the suit is tested.
