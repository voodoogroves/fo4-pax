# Tape plan: what the tapes do and where they are

From a chat on the phone, 2026-12-27. **Step 1 of the build order is built (2026-12-27, played): tapes, unlocks, Spoilers with the bypass, training; the text is a placeholder. All ten tapes are placed (`build/places.py`) and every spot is checked in game (owner, 2026-12-28).** Where this and [`notes.md`](notes.md) or [`../lore/notes.md`](../lore/notes.md) differ, this is newer.

**(owner)** the owner said it or agreed to it. **(proposed)** the assistant suggested it and the owner has not agreed or objected. *(web)* read in a guide or wiki.

## What the tapes do
- **The master tape's first page (owner, 2026-12-29):** Read This First, Advanced Training (once found), Custom Power Armor (the suits found, by name; with the training tape also the missing ones, each with its area and a page with the hint) and Debug / Diagnostics / Cheats (what this file calls Spoilers). Played, good (owner, 2026-12-29).
- **1.0 has the tapes:** they are what unlocks the suits (owner).
- **The first tape found, whichever it is,** gives the common part: a "read this first" intro and a **Spoilers** section (owner). Spoilers replaces "About this mod" in the lore notes (proposed).
- **Each tape adds its suit's section** (owner): a story, what the pieces should do, and the special materials needed, brought out in the story.
- **A tenth tape opens the Advanced Training submenu** (owner, 2026-12-27; it was the training helmet, which on the ground is only a plain T-45 helmet). Found first, it also gives the common part.

**Spoilers (owner):** can tell you where the tapes are, possibly with a bypass for the routine sets, and the bypass menu can also trigger Pax's Aegis message.

Proposed details:
- Three steps for each set: a hint, the exact spot, then "unlock this set".
- "Unlock this set" and "play Pax's Aegis message" are separate entries, so each can be tested alone.
- A bypassed set does not count as a find. The owner could go either way, so build whichever is simpler.
- No bypass for getting Aegis or Kaiju themselves.
- Pax's own words still name only an area (`../decisions.md`, 2026-12-05). Exact spots are only in Spoilers, out of character.

## Where they are

**Moves planned (2026-12-30, from the phone; none is made, the table below is what is in the game).** All nine suit tapes in the Commonwealth: the player finds the tape at home, and it sends them to the DLC for the special material. This would replace the rule just below; log it in `../decisions.md` when the moves are made.

| Set | New spot | Who |
|---|---|---|
| Pharos | The Nakanos' dock | owner |
| Pack Pouncer | Outside the Nuka-World transit center, clear of its Gunners if they are there | owner; "clear of" is proposed |
| Dark Whisperer | The transit center too (owner), or back to the Museum of Witchcraft (proposed) | open |
| Big Brother | Weston, off the roof, a stable spot inside the plant's grounds | owner |
| Big Brother's four mutant pieces | Stay on the roof, as the goal the tape sends you to | proposed |
| Sapper | The Tucker Memorial Bridge, rigged to blow *(web)*, or Cambridge | owner; the bridge's north end, before the tripwire, is proposed |

- **Early finds:** Scrappy, Sapper, Big Brother, Bulwark. From Sanctuary, whose position is an estimate: Scrappy about 950 m; Weston and Fort Hagen about 1,300 m.
- A tape that changes maps needs a new id (`build/places.py`).
- **Fix `Hunt.psc` in the same change:** see [`hunt.md`](hunt.md), "Found in play".

**The rule (owner, 2026-12-29):** a suit whose material comes from a DLC lies in that DLC: Pack Pouncer and Dark Whisperer in Nuka-World, Pharos in Far Harbor.

| Set | Spot | Who | To check |
|---|---|---|---|
| Scrappy Raider | The overpass near Outpost Zimonja: in the green truck trailer, on the lone crate | owner | **Good (owner, 2026-12-28)**, after a move: at first the crate's collision covered it, so it was moved about 18 units  |
| Bulwark | Fort Hagen, the camp beside the tank, with a cooking fire (not a power armor station): on the cart with the lantern | owner | **Good (owner, 2026-12-28).** |
| Big Brother | Weston Water Treatment, the control room on the roof, with four of the six super mutant pieces | owner | **Good (owner, 2026-12-28).** The other two (bladed helmet, heavy gauntlets) already lie at Weston in the base game (owner: place only the four) |
| Sapper | Ticonderoga, the Railroad's safehouse: the street-level lobby, on the floor beside the suitcase | owner, 2026-12-27; not near the Old North Church | **Good (owner, 2026-12-28).** Nothing in the lobby changes with quests except the elevator door |
| Berserker | The Red Rocket near Big John's Salvage, with the sentry bot: in the garage, the metal rack's lowest shelf | owner | **Good (owner, 2026-12-28).** |
| Cherry Bomb | Right outside the Atom Cats' garage: the walkway under the Cherry Bomb car billboard | owner | **Good (owner, 2026-12-28)**, after a move: at first the walkway's collision covered it, so it was moved about 16 units  |
| Dark Whisperer | Grandchester Mystery Mansion, Nuka-World, outside: the back porch, in the corner left of the door | owner | **Good (owner, 2026-12-28).** Moved from the Museum of Witchcraft. Why: its Fever Blossoms grow only in Nuka-World, nine of them within 150 m of the mansion |
| Pharos | Far Harbor, the pier where the boat arrives: on the crate beside the netted barrels | owner, 2026-12-29 (photo). Before: the barge by Kingsport Lighthouse | **Seen in game (owner, 2026-12-29: "good move").** Taking it was not reported. The lid is flat and its collision level with it; no quest switches the crate. It stands in the open end, clear of the net |
| Pack Pouncer | Nuka-World, outside the market near the Pack: the table with the baskets, between the tray and the basket | owner | **Placed right (owner, 2026-12-28).** The table stays with every quest; the scaffold and tent beside it can go. The Pack may be hostile |
| Training tape | **Pax's Place, on the work table (owner, 2026-12-29: good).** Before: the crashed vertibird near USAF Satellite Station Olivia and the Robotics Disposal Ground: inside, on the seat | owner, 2026-12-28 | **Good (owner, 2026-12-28).** Moved from the Cambridge Police Station garage, which changes a lot with quests. Armed people may be there: the wreck has guard and patrol markers |

- **Spread:** six of the nine suit tapes and the training tape are in the Commonwealth, so nobody needs a DLC area to reach five. The first four in the table are north, west and center; the southeast has two; the northeast has only the way to Far Harbor and the ending.
- Each spot that changes a cell goes in [`../compatibility.md`](../compatibility.md) before it ships.

**The construction worker is out of PAX** (owner, 2026-12-27): it is Settlement PAL, its own mod, so it has no tape here. That leaves the Concord spot free.

## The ending
- **Moved to 2.0 (owner, 2026-12-29): a new note at Pax's Place starts it, not the fifth find** ([`hunt.md`](hunt.md), "2.0"). Where the rest of this file says five finds or Pax's message, this is newer.
- ~~Any five finds trigger Pax's message about Aegis~~ (owner, until 2026-12-29). The suit tapes and the training tape (the helmet, when this was agreed) all count (owner).
- It leads to the Lynn Pier area: Aegis, then Kaiju (owner). Story and places: [`../kaiju/abilities.md`](../kaiju/abilities.md).
- **Aegis is after 1.0** (owner, 2026-12-28; 1.0 has the scavenger hunt and the first training). Kaiju is 2.0 too (owner, 2026-12-29).
- **The barge already has power armor:** a guide lists a locked container on the Nahant barge with a suit inside *(web: Twinfinite)*. Add our own container and leave that one alone (proposed).
- Five finds can come early, so Kaiju should look clearly dangerous to a low-level player (proposed).

## Build order (proposed)
The owner has not built a new area or a quest yet, so the parts that need neither come first. It can stop after any step from 2 on and still ship.

1. **Tapes and master menu:** unlocks, Spoilers, bypass, training.
2. **Place the suit tapes and the helmet** in existing spots. No new area or quest.
3. **The scavenger hunt and Pax's Place** ([`hunt.md`](hunt.md)). 1.0 ends here.
4. **Aegis (2.0):** started by the new note at Pax's Place.
5. **Kaiju (2.0):** the fight. Try it on the flooded floor of Lynn Pier Parking first; build a separate lair only if that falls short.

**Tested (owner, 2026-12-27): menu entries on a holotape do show and hide by condition,** and the page redraws by itself after a choice. A page shows one text only, the first that fits, so give each state its own full text. `build/test/training.sh` builds the test tape.

## Open
- The stories and special materials for each suit: the next thing to write.
- **Tape colors** (owner, 2026-12-28): the ten tapes wear Bulwark's hazard orange with bone, so they stand out and read as PAX's own. **Built 2026-12-28, not played** (`models/maketape.py`, `build/tape-paint.sh`): our own copy of the vanilla holotape's model and color texture; vanilla holotapes are untouched.
- **A small pulsing light on the tapes** (owner, 2026-12-28: a slow flash, more like a pulse): an orange bulb with a soft halo in the middle of the grey disc, on all ten (`models/tapeled.py`, run by `build/tape-paint.sh`). **Look picked in game 2026-12-28** over a bulb without the halo; an earlier green one read as blue. The strengths, color and timing are the constants at the top of the script.
