# The scavenger hunt: a quest for the tapes

From a chat on the phone, 2026-12-28. **An idea: nothing built or tested. When is not decided (owner): it depends on how hard an interior cell turns out to be.** **(owner)** the owner's idea; **(proposed)** the assistant's.

The tapes work without it today. If it is built, it replaces "release 1 has no quest" (`../decisions.md`, 2026-12-05).

## How it goes

1. **The first tape found, whichever it is, starts the hunt** and points to the workshop (owner). The workshop is Pax's Place in Boston, [`office.md`](office.md) (owner).
2. **In the workshop, a note gives hints to the places** (owner). The nine suit hints and the training one already exist in [`../tapes/text.md`](../tapes/text.md).
3. **The quest then points to the nearest tape still missing** (owner), with a count such as "3 of 10" (proposed). **The count is of everything there is to find when it is built** (owner), so take the total from the list of finds, not a fixed number.
4. Each find moves the marker to the next one (proposed).

## Rules (proposed)

- **Mark the area, not the tape.** Keeps the 2026-12-05 decision that a pointer names an area, never the object. Exact spots stay in Spoilers.
- **The workshop is never required.** Tapes found on your own count, in any order, before or after it.
- **Move the marker only after a find or when the note is read again,** so it does not jump while walking.
- **The two Nuka-World tapes** (Pack Pouncer, Dark Whisperer) come last, unless the player is there: distances between separate maps mean nothing.
- A set unlocked in Spoilers drops off the list.

## How to build it (proposed, untested)

- A quest with a few stages and objectives. The tapes' own flags (`PAX:Tapes.Found`) stay the record of what is found; the quest only reads them.
- **"Nearest" needs our own script.** A Skyrim wiki says the built-in "closest" choice for a quest alias only searches the loaded area. So: keep an outdoor position for each tape, compare with the player's, mark the closest one missing. Sapper's tape is indoors: use its door outside.
- **To find:** how the marker is moved, one alias refilled or one objective per tape.

## The workshop is the only part that needs an interior

Without it, the first tape gives the hints itself and the quest goes straight to step 3. So the hunt can ship first and gain the workshop later.

**The test that decides:** the plainest room possible, no story or decoration.
- Copy a small vanilla interior that already works, with its walls, lights and navmesh, and put a door to it in the world.
- **Passed (owner, 2026-12-28), so an interior is doable:** MO2 mod `PAX2` (`build/test/pax2.sh`, `build/test/build_pax2.py`). A ladder in the Back Bay garage ([`office.md`](office.md), "Scouting") to a copy of `RelayTowerInt06`, and a floor trapdoor back. The room lost its precombined meshes; its navmesh is kept, with the door link moved to the trapdoor. Outdoors, only new references: the garage's own cell is not touched.
- [x] The door works both ways, in power armor
- [x] A companion follows in, walks around and leaves
- [x] Save inside, reload, leave
- [x] The outdoor cell keeps its precombines and frame rate
- Frame rate feels fine in both places. The ceiling hatch was squared to the walls after this and is not seen in game yet.
- **The room was a stand-in.** Our own, from the plan, replaced it on 2026-12-28; played, and done for now ([`office.md`](office.md)).

If it goes well, the workshop could make 1.0. If not, the hunt goes without it.

## Open

- In 1.0 or after?
