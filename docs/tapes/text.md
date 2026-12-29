# Tapes, the master tape and the scavenger hunt: all their words

Edit the words after each colon. Keep every text on one line. To see a change: close the game, then run `build/text-quick.sh`.

- **All of this is placeholder text by the assistant, 2026-12-27 to 12-29.** The stories are still to write.
- **Words in capitals are filled in by the build:** SUIT, AREA, HINT, COUNT and TOTAL. Keep them where they are used; they may move within the line.
- No percent signs in `suit unlocked`, `training unlocked` and `hunt count`.

**Under "general", in four groups:**

1. **The master tape.** `intro menu` is the first entry and `read this first` its page. `first page` is the line over the entries. `suits menu` names the folder of suits; over its list stands `no suits` (nothing found yet), `suits page` (the found ones) or `suits missing` (the training tape is found and suits are missing). `missing page` is what a missing suit opens; `missing found` shows there if you find it with the page open.
2. **The cheats.** `cheats menu` names the folder, `spoilers` is its page. A suit's page there shows `hint page`, or `found page` once found, with the three buttons.
3. **The corner messages** when something is unlocked.
4. **The hunt.** `hunt name` is the quest's. Its objectives are `hunt first stop`, then `hunt search` for each suit. In the Pip-Boy, under the quest: `hunt start`, then `hunt going` once the training tape is found, then `hunt end`. `hunt count` is the corner message after a find, `hunt done` the box after the last one.

**For each suit:** `name` is the tape's name in the world. `description` is the suit's section on the master tape. `area` is where to look, by name. `hint` and `spot` are the first two steps in the cheats. `advanced training` is the tape that opens the training.

The spots come from `../collection/tape-plan.md`; where the tapes really lie is in `build/places.py`, the training tape's in `build/paxsplace.py`.

## general
word: Suit tapes

intro menu: Read This First
read this first: PLACEHOLDER. Somebody left tapes like this one all over. Each one holds the plans for a suit of power armor. Find one, and its suit shows up on the PAX tab at any chemistry station.
first page: Choose an entry.
suits menu: Custom Power Armor
suits page: PLACEHOLDER. The suits you have found.
suits missing: PLACEHOLDER. The suits you have found, and about where to look for the rest.
no suits: PLACEHOLDER. No suits yet. Find a tape and its suit shows up here.
missing page: Not found yet. Search near AREA. HINT
missing found: Found. Its section is in Custom Power Armor now.

cheats menu: Debug / Diagnostics / Cheats
spoilers: Out of character: where every tape is, one step at a time. A hint first, then the exact place, then a way to skip the search.
hint page: Hint: HINT
found page: Found. Its recipes are on the PAX tab.
button spot: Show me the exact spot
button unlock suit: Unlock this set
button unlock training: Unlock the training

suit unlocked: SUIT unlocked. Play the PAX Field Notes holotape.
training unlocked: Advanced Training unlocked. Play the PAX Field Notes holotape.

hunt name: Pax's Scavenger Hunt
hunt first stop: Find Pax's Place
hunt search: Search near AREA
hunt start: Something of Pax's turned up. There may be more at Pax's Place, in Back Bay.
hunt going: The rest of the suits are out there somewhere.
hunt end: Every suit is found.
hunt count: COUNT of TOTAL suits found.
hunt done: PLACEHOLDER. That is every suit. Whoever Pax was keeping them for, it seems to have been you. Look after them, and they will look after you.

## bulwark
name: PAX Tape - Bulwark
description: PLACEHOLDER. The Bulwark plans. Craft the suit on the PAX tab at a chemistry station.
area: Fort Hagen
hint: Up north-west, where the army parked something with treads.
spot: Fort Hagen: the small camp beside the tank, with a cooking fire. It is on the cart with the lantern.

## berserker
name: PAX Tape - Berserker
description: PLACEHOLDER. The Berserker plans. Craft the suit on the PAX tab at a chemistry station.
area: Big John's Salvage
hint: Fill up at a rocket, but mind what guards the junk.
spot: The Red Rocket near Big John's Salvage, with the sentry bot. It is in the garage, on the lowest shelf of the metal rack.

## big brother
name: PAX Tape - Big Brother
description: PLACEHOLDER. The Big Brother plans. Craft the suit on the PAX tab at a chemistry station.
area: Weston Water Treatment Plant
hint: Something green moved into the waterworks.
spot: Weston Water Treatment Plant: up through the hatch onto the roof, then the small control room. It is on a desk, with four pieces of the mutant gear the suit needs. The other two, the heavy gauntlets and the bladed helmet, lie elsewhere around the plant.

## cherry bomb
name: PAX Tape - Cherry Bomb
description: PLACEHOLDER. The Cherry Bomb plans. Craft the suit on the PAX tab at a chemistry station.
area: Atom Cats Garage
hint: Some cool cats park beside a very fast car. Look up, then look down.
spot: The big Cherry Bomb car billboard right outside the Atom Cats' garage. It is on the walkway under the sign.

## pack pouncer
name: PAX Tape - Pack Pouncer
description: PLACEHOLDER. The Pack Pouncer plans. Craft the suit on the PAX tab at a chemistry station.
area: Nuka-Town USA
hint: Take the train to the park and look by the shops.
spot: Nuka-World, in the street outside the market, near the Pack: on a table with big lidded baskets, beside the scaffold.

## dark whisperer
name: PAX Tape - Dark Whisperer
description: PLACEHOLDER. The Dark Whisperer plans. Craft the suit on the PAX tab at a chemistry station.
area: Grandchester Mystery Mansion
hint: A house in the park where the tour never quite ended. Go round the back.
spot: Grandchester Mystery Mansion, Nuka-World, outside: on the back porch, in the corner left of the door.

## scrappy raider
name: PAX Tape - Scrappy Raider
description: PLACEHOLDER. The Scrappy Raider plans. Craft the suit on the PAX tab at a chemistry station.
area: Outpost Zimonja
hint: Look up. Somebody built on the highway in the north.
spot: The overpass near Outpost Zimonja: up on the road, in the green truck trailer, on the first crate.

## sapper
name: PAX Tape - Sapper
description: PLACEHOLDER. The Sapper plans. Craft the suit on the PAX tab at a chemistry station.
area: Ticonderoga
hint: The Railroad keeps its friends upstairs. Look before you call the elevator.
spot: Ticonderoga, the street-level lobby: on the floor beside the suitcase, by the wall. No need to go up the elevator.

## pharos
name: PAX Tape - Pharos
description: PLACEHOLDER. The Pharos plans. Craft the suit on the PAX tab at a chemistry station.
area: Far Harbor
hint: Take the boat to where the fog never lifts. No need to go far.
spot: Far Harbor, the pier where the boat lets you off: on the wooden crate at the edge, beside the barrels under a net.

## advanced training
name: PAX Tape - Advanced Training
description: Found. Advanced Training is open on the first page of this tape.
hint: Pax had a place in Back Bay, over a garage with a power armor station. Look for the ladder.
spot: Pax's Place: the garage in Back Bay with the power armor station, up the ladder on its brick wall. It is on the work table, at the front.
