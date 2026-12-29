# The scavenger hunt: a quest for the suits

**In 1.0 (owner, 2026-12-29; `../decisions.md`). The quest is not built; the room at Pax's Place is, in the test plugin.** No plot: no people, no dialogue, only finding things. **(owner)** the owner's; **(proposed)** the assistant's.

The working name is "Pax's Scavenger Hunt" (owner).

## How it goes (owner, 2026-12-29)

| Phase | Starts when | The quest says | Ends when |
|---|---|---|---|
| 1 | Any find. It also unlocks its section on the master tape, as today | Go to Pax's Place ([`office.md`](office.md)) | The list there is read |
| 2 | A holotape or terminal at Pax's Place, with a list of about where the suits are | The closest suit still missing | All suits are collected |
| Done | | | |

The hints for the list already exist, as placeholders, in [`../tapes/text.md`](../tapes/text.md).

## Rules (proposed)

- **Mark the area, not the tape.** Keeps the 2026-12-05 decision that a pointer names an area, never the object. Exact spots stay in Spoilers.
- **Tapes count in any order, before or after Pax's Place.** Only the pointing waits for the list.
- **Pax's Place found first:** reading the list starts the hunt at phase 2.
- **Every suit found before going there:** reading the list finishes the hunt.
- **Move the marker only after a find or when the list is read again,** so it does not jump while walking.
- **The two Nuka-World tapes** (Pack Pouncer, Dark Whisperer) come last, unless the player is there: distances between separate maps mean nothing.
- A set unlocked in Spoilers drops off the list and counts as collected.
- **The training tape** starts the hunt like any find and is on the list, but the hunt can finish without it.
- A count, such as "3 of 9", taken from the list of suits and not a fixed number.

## How to build it (proposed, untested)

- A quest with a few stages and objectives. The tapes' own flags (`PAX:Tapes.Found`) stay the record of what is found; the quest only reads them.
- **"Nearest" needs our own script.** A Skyrim wiki says the built-in "closest" choice for a quest alias only searches the loaded area. So: keep an outdoor position for each tape, compare with the player's, mark the closest one missing. Sapper's tape is indoors: use its door outside.
- **To find:** how the marker is moved, one alias refilled or one objective per tape.

## The room

**The test that an interior is doable:** the plainest room possible, no story or decoration.
- Copy a small vanilla interior that already works, with its walls, lights and navmesh, and put a door to it in the world.
- **Passed (owner, 2026-12-28), so an interior is doable:** MO2 mod `PAX2` (`build/test/pax2.sh`, `build/test/build_pax2.py`). A ladder in the Back Bay garage ([`office.md`](office.md), "Scouting") to a copy of `RelayTowerInt06`, and a floor trapdoor back. The room lost its precombined meshes; its navmesh is kept, with the door link moved to the trapdoor. Outdoors, only new references: the garage's own cell is not touched.
- [x] The door works both ways, in power armor
- [x] A companion follows in, walks around and leaves
- [x] Save inside, reload, leave
- [x] The outdoor cell keeps its precombines and frame rate
- Frame rate feels fine in both places. The ceiling hatch was squared to the walls after this and is not seen in game yet.
- **The room was a stand-in.** Our own, from the plan, replaced it on 2026-12-28; played, and done for now ([`office.md`](office.md)).

- **Still to do for 1.0:** "Before a release" at the top of [`office.md`](office.md) (out of the test plugin into PAX, the display, the fever blossoms).

## 2.0: "Pax: War and Peace" (owner, 2026-12-29; working name)

- Another note is added to Pax's Place and starts it: the Aegis repair, then the hunt for Kaiju.
- It replaces the message after any five finds ([`tape-plan.md`](tape-plan.md), "The ending").
- Aegis: [`../juggernaut/notes.md`](../juggernaut/notes.md), "Aegis as a conversion". Kaiju: [`../kaiju/abilities.md`](../kaiju/abilities.md).
- A second quest of its own, so a player who finished the hunt in 1.0 can start it after updating (proposed).

## Open

- Holotape or terminal for the list?
- The training tape: does the hunt wait for it?
- 2.0: is the note there for everyone, or only once the hunt is done?
