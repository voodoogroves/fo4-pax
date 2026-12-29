Phase: Prototype

# Handoff: Pax's Place

Updated 2026-12-29. The room above the Back Bay garage, the first stop of the scavenger hunt. What it is and why every piece is where it is: [`../collection/office.md`](../collection/office.md). The hunt and its marker test: [`../collection/hunt.md`](../collection/hunt.md); that session writes its own handoff, read both.

## Where it stands

- **The room is done for now** (owner, 2026-12-29). Played and passed in the test plugin PAX2: ladder, trapdoor, roof door, companion, bed, terminal, couch, lights, rugs.
- **Moved into PAX itself the same day, and played there (owner):** all doors work, saving and loading inside works.
- **The hatch over the garage ladder is smaller** (owner: it covered part of the ceiling light): 0.65, was 0.85. Installed, not seen in game.
- **Installed:** PAX and PAX2, from this branch. PAX2 now holds only the hunt's marker test. In MO2 both are ticked, which is right for these tests; the main handoff's "never both" is about the other test mods.
- **Branch:** `feature/paxs-place`, PR #175, on top of `feature/hunt-marker-test`, PR #173. Neither is merged. Worktree: `work/wt-office`.

## Watch out

- **Installing PAX from a branch without #175 takes the room out of the game.** Installing the old PAX2 beside this PAX puts it in twice.
- **Merge order:** #173 first, then point #175 at `main` and merge it. Only when the owner says so.
- **Numbers are fixed.** Room things are `03000E00` to `03000E6C`, the next free one is `03000E6D`, reserved to `03000EFF`. Add at the end of `office()` in `build/paxsplace.py`; a thing taken out leaves its number unused.
- **The cabinets** are not trusted for long-term storage (owner); keeping their contents is untested.

## Next

1. **Left from testing the move:**
   - [x] Doors, saving and loading inside (owner, 2026-12-29, new save)
   - [ ] The smaller hatch: clear of the light, still over the ladder
   - [ ] Not reported: stove, chemistry station, cabinets and stand still look wiped down; a companion follows
2. **Test the hunt markers:** the list is in `hunt.md`, "The marker test". Its `Restart` locks every suit again, so use a save you don't mind.
3. **Merge both,** if they pass and the owner agrees.
4. **Move the training tape here** from the vertibird (owner, 2026-12-29; not started). It is `TRAINING_TAPE`, `03000C6D`, in `build/places.py`. The work table is proposed, not agreed. Its hint and spot in [`../tapes/text.md`](../tapes/text.md) change too.
5. **Then the real quest,** from the marker test. Check a save where the vertibird tape was already taken.

Not started and not asked for: chess pieces, Pax's notes, power for the fuse box. The walkway over the roofs is paused.

## Tools

- `build/paxsplace.py` builds the room, `build/paxsplace-clean.sh` its cleaner textures; `build/build.sh` runs both. `build/test/pax2.sh` builds and installs the marker test.
- In the main checkout's `work/scripts/` (not in git): `check_place.py NEW OLD PAX2` compares two builds, `check_room.py` checks the room, `lookroom.py` draws it.
