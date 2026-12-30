# The scavenger hunt: a quest for the suits

**In 1.0 (owner, 2026-12-29; `../decisions.md`). The quest and the room at Pax's Place are both in PAX, and so is the list of areas on the master tape (all played).** No plot: no people, no dialogue, only finding things. **(owner)** the owner's; **(proposed)** the assistant's.

The working name is "Pax's Scavenger Hunt" (owner).

## How it goes (owner, 2026-12-29)

| Phase | Starts when | The quest says | Ends when |
|---|---|---|---|
| 1 | Any find. It also unlocks its section on the master tape, as today | Go to Pax's Place ([`office.md`](office.md)) | The training tape there is taken |
| 2 | **The training tape, moved to Pax's Place,** is taken. It opens Advanced Training and adds the list of about where the suits are to the master tape | The closest suit still missing | All suits are collected |
| Done | | | |

**Why the training tape is the trigger** (owner's idea; the assistant recommends it over leaving it in the vertibird): everyone who does the hunt gets the training, the first stop has a reward, and the hunt then counts only suits. The list on the master tape goes wherever the player goes, and it uses the pickup and the menu pages we already have, so no terminal is needed (owner: whichever is easier).

The hints for the list already exist, as placeholders, in [`../tapes/text.md`](../tapes/text.md).

## Rules (the edge cases agreed by the owner, 2026-12-29)

- **The words name the area, the marker leads to the tape** (owner, 2026-12-29, after playing it with the area's own map marker: too far off, well out front at Grandchester and Nuka-Town). As the game's own quests do. Replaces "mark the area, not the tape".
- **Tapes count in any order, before or after Pax's Place.** Only the pointing waits for the training tape.
- **Pax's Place found first:** taking the tape starts the hunt at phase 2.
- **Every suit found before going there:** taking the tape finishes the hunt.
- **Move the marker only after a find or when the training tape is taken,** so it does not jump while walking.
- **The two Nuka-World tapes** (Pack Pouncer, Dark Whisperer) come last, unless the player is there: distances between separate maps mean nothing. The same for Pharos in Far Harbor.
- A set unlocked in Spoilers drops off the list and counts as collected.
- A count, such as "3 of 9", taken from the list of suits and not a fixed number.

## How it is built (in PAX since 2026-12-29)

- A quest with a few stages and objectives. The tapes' own flags (`PAX:Tapes.Found`) stay the record of what is found; the quest only reads them.
- **"Nearest" needs our own script.** A Skyrim wiki says the built-in "closest" choice for a quest alias only searches the loaded area. So: keep an outdoor position for each tape, compare with the player's, mark the closest one missing. Sapper's tape is indoors: use its door outside.
- **To find:** how the marker is moved, one alias refilled or one objective per tape.

### The quest (`build/hunt.py`, `papyrus/PAX/Hunt.psc`)

Moved from the test plugin PAX2 on 2026-12-29. The first marker was played there; the checks still open below are for the one in PAX.

- **One objective per suit, each with its own target,** so nothing has to move: the closest one shows, the others stay hidden. It answers "one alias refilled or one objective per tape", if it works.
- **The targets are markers of ours, one at each tape,** at the position in `build/places.py`, so a tape that moves takes its marker along. Between lands it still leads to the game's own markers: the transit center, the Nakanos' house, which is close enough (owner, 2026-12-29).
- `PAX:Tapes` tells the quest about each unlock; a load door or fast travel makes it look whether you are in another land. Nothing runs in between.
- The first load counts whatever was found before, so a save where the vertibird tape was taken starts at the suits.

In the console (`Restart` also locks every suit again, so use a save you don't mind):
`cgf "PAX:Hunt.Restart"`, `cgf "PAX:Tapes.Unlock" 0` (a find, by number, 0 to 8), `cgf "PAX:Tapes.UnlockTraining"` (stands in for the tape at Pax's Place), `cgf "PAX:Hunt.Where"` (what the script thinks, with distances).

- [x] A find starts the quest, and the marker leads to the Back Bay garage (owner, 2026-12-29)
- [x] The marker leads to the tape itself (owner, 2026-12-29, at Grandchester; the others are made the same way)
- [ ] The training switches it to the closest suit
- [ ] Unlocking that suit completes it and moves the marker to the next closest
- [ ] From the Commonwealth, the Nuka-World and Far Harbor ones come last, and the marker leads to the way there: the transit center, the Nakanos' house
- [ ] Arrived in the other land, the marker switches to the area itself (or, with nothing left there, to the way back)
- [ ] It survives a save and reload
- [ ] A save with finds from before the quest: it starts by itself, at the right step
- [x] All nine: the quest completes (owner, 2026-12-29, in the test plugin)
- [x] (owner, 2026-12-29) Completing it gives 200 XP (the game's own small-quest amount) and a closing message (owner's idea, 2026-12-29)

### Found in play (owner, 2026-12-30)

- **Checked by the owner:** the training switches the marker and each find moves it on; a save and reload partway; the way to the DLCs. Not named: an old save with finds from before the quest.
- **In a DLC, the closest suit can be one in the other DLC.** Read in `Hunt.psc`: `Closest()` adds the same penalty for every other land and then compares coordinates of different maps, which mean nothing. So Far Harbor can win over the Commonwealth.
- **Moving every tape to the Commonwealth ends that** ([`tape-plan.md`](tape-plan.md), "Moves planned").
- **But then fix `Way()`:** it learns which land is Nuka-World from Pack Pouncer's marker (`Land(Place(4))`). With that tape in the Commonwealth the answer is 0, and the way back from Nuka-World becomes Far Harbor's. Take it from something that stays in Nuka-World, such as the marker `0x025517` in `DLCNukaWorld.esm`.
- **Nothing tells a new player to start** (proposed): the hunt begins with a find. Name the first spot on the mod page, or put something in the game.
- **For 2.0 (proposed):** tell people that something changed at Pax's Place, since a finished hunt gives no reason to go back; and test early that the new note shows up in a 1.0 save that has seen the room.

## The room

**The test that an interior is doable:** the plainest room possible, no story or decoration.
- Copy a small vanilla interior that already works, with its walls, lights and navmesh, and put a door to it in the world.
- **Passed (owner, 2026-12-28), so an interior is doable:** MO2 mod `PAX2` (now in PAX, `build/paxsplace.py`). A ladder in the Back Bay garage ([`office.md`](office.md), "Scouting") to a copy of `RelayTowerInt06`, and a floor trapdoor back. The room lost its precombined meshes; its navmesh is kept, with the door link moved to the trapdoor. Outdoors, only new references: the garage's own cell is not touched.
- [x] The door works both ways, in power armor
- [x] A companion follows in, walks around and leaves
- [x] Save inside, reload, leave
- [x] The outdoor cell keeps its precombines and frame rate
- Frame rate feels fine in both places. The ceiling hatch was squared to the walls after this and is not seen in game yet.
- **The room was a stand-in.** Our own, from the plan, replaced it on 2026-12-28; played, and done for now ([`office.md`](office.md)).

- **In PAX since 2026-12-29** ([`office.md`](office.md)).

## 2.0: "Pax: War and Peace" (owner, 2026-12-29; working name)

**The story, step by step: [`war-and-peace.md`](war-and-peace.md).**

- Another note is added to Pax's Place and starts it: the Aegis repair, then the hunt for Kaiju.
- It replaces the message after any five finds ([`tape-plan.md`](tape-plan.md), "The ending").
- Aegis: [`../juggernaut/notes.md`](../juggernaut/notes.md), "Aegis as a conversion". Kaiju: [`../kaiju/abilities.md`](../kaiju/abilities.md).
- **A separate quest, and the note is there for everyone** (owner, 2026-12-29), whether or not the hunt is done.

## To do when it is built

- ~~Move the training tape to Pax's Place~~: done 2026-12-29, on the work table's front edge (the owner said go ahead; the exact spot is the assistant's). The vertibird spot is free.
- ~~Add the list to the master tape~~: built 2026-12-29, in its Custom Power Armor folder. The training tape's hint and spot are rewritten, as placeholders ([`../tapes/text.md`](../tapes/text.md)).

