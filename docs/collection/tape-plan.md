# Tape plan: what the tapes do and where they are

From a chat on the phone, 2026-12-27. **Nothing here is built or placed, and no spot has been checked in the game files.** Where this and [`notes.md`](notes.md) or [`../lore/notes.md`](../lore/notes.md) differ, this is newer.

**(owner)** the owner said it or agreed to it. **(proposed)** the assistant suggested it and the owner has not agreed or objected. *(web)* read in a guide or wiki.

## What the tapes do
- **1.0 has the tapes:** they are what unlocks the suits (owner).
- **The first tape found, whichever it is,** gives the common part: a "read this first" intro and a **Spoilers** section (owner). Spoilers replaces "About this mod" in the lore notes (proposed).
- **Each tape adds its suit's section** (owner): a story, what the pieces should do, and the special materials needed, brought out in the story.
- **Finding the training helmet opens the Advanced Training submenu** (owner). So no separate training tape or manual is needed (proposed). A helmet found first also gives the common part (proposed).

**Spoilers (owner):** can tell you where the tapes are, possibly with a bypass for the routine sets, and the bypass menu can also trigger Pax's Aegis message.

Proposed details:
- Three steps for each set: a hint, the exact spot, then "unlock this set".
- "Unlock this set" and "play Pax's Aegis message" are separate entries, so each can be tested alone.
- A bypassed set does not count as a find. The owner could go either way, so build whichever is simpler.
- No bypass for getting Aegis or Kaiju themselves.
- Pax's own words still name only an area (`../decisions.md`, 2026-12-05). Exact spots are only in Spoilers, out of character.

## Where they are

| Set | Spot | Who | To check |
|---|---|---|---|
| Construction worker (no name yet) | Concord | owner | Exact spot. Edge of town, on the way in from Sanctuary, away from the Museum of Freedom fight (proposed) |
| Scrappy Raider | The overpass near Outpost Zimonja | owner | How you get up there |
| Bulwark | Fort Hagen, the power armor station with the tank | owner | Which cell |
| Super T-45 | Weston Water Treatment | owner | Exact spot |
| Sapper | Near the Railroad | owner | Exact spot |
| Berserker | The Red Rocket near Big John's Salvage, with the sentry bot | owner | The sentry bot |
| Cherry Bomb | Near the Atom Cats' garage | owner | Exact spot; keep it free to take, not theft |
| Dark Whisperer | Museum of Witchcraft | owner | Inside or outside |
| Pharos | Brooke's Head Lighthouse, Far Harbor | owner | Its shed has a power armor station and an empty frame *(web)* |
| Pack Pouncer | Nuka-World, outside the market | owner | Read as the Nuka-Town market. Reachable if the raiders turn hostile? |
| Training helmet | Cambridge Police Station, the garage (proposed) | earlier notes | Coordinates in [`notes.md`](notes.md) |

- **Pharos backups (proposed):** Quincy Lighthouse (unmarked, little written about it), then Kingsport (a settlement that other mods change).
- **Spread:** eight of the ten tapes and the helmet are in the Commonwealth, so nobody needs a DLC area to reach five. The first five in the table are north, west and center; the southeast has two and the northeast has one plus the ending.
- Each spot that changes a cell goes in [`../compatibility.md`](../compatibility.md) before it ships.

**The construction worker** is a low-end set based on the construction Protectron, for helping settlers more than fighting (owner). It is on a local Deck branch. **Maybe in 1.0, leaning yes** (owner); it would be the tenth set.

## The ending
- **Any five finds trigger Pax's message** about Aegis (owner). The suit tapes and the training helmet all count (owner).
- It leads to the Lynn Pier area: Aegis, then Kaiju (owner). Story and places: [`../kaiju/abilities.md`](../kaiju/abilities.md).
- **Aegis and Kaiju may be in 1.0, not confirmed** (owner). If Aegis is not in, leave the message out (proposed).
- **The barge already has power armor:** a guide lists a locked container on the Nahant barge with a suit inside *(web: Twinfinite)*. Add our own container and leave that one alone (proposed).
- Five finds can come early, so Kaiju should look clearly dangerous to a low-level player (proposed).

## Build order (proposed)
The owner has not built a new area or a quest yet, so the parts that need neither come first. It can stop after any step from 2 on and still ship.

1. **Tapes and master menu:** unlocks, Spoilers, bypass, training.
2. **Place the suit tapes and the helmet** in existing spots. No new area or quest.
3. **Aegis:** the fifth find triggers the message, the suit is in its container. No new area.
4. **Kaiju:** the fight. Try it on the flooded floor of Lynn Pier Parking first; build a separate lair only if that falls short.

**Test first:** do entries on a holotape menu show and hide by condition? The whole master tape rests on it. The training test tape from 2026-12-03 was built to try this kind of menu, but has no result on record, and the owner does not remember playing it. **Play it on the Deck before building any tapes** (owner: "we will"). `build/test/training.sh` builds it.

## Open
- The construction worker: its name, and a final yes for 1.0.
- Aegis and Kaiju: in 1.0 or after?
- Is the training helmet still needed after training?
- The stories and special materials for each suit: the next thing to write.
- Pax: he or she?
