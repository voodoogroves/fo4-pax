# Pax's office: the backstory and a hideout in Boston

From a chat on the phone, 2026-12-28. **An idea: nothing built, no spot checked in the game files.** **(owner)** the owner said it or agreed to it; **(proposed)** the assistant's suggestion, not confirmed; *(web)* read on a wiki or guide.

**The room and the roof, piece by piece: [`office-layout.md`](office-layout.md) (2026-12-28). Newer than "Inside" below.**

## The backstory
- **Pax found the Boston office of a pre-war tool and arms company** and learned the trade from what was left there (owner). Pax never worked for it: the bombs fell about 200 years earlier.
- The company is invented, and the Boston office too (owner). The model is R.F. Sedgley of Philadelphia, a real maker of guns and socket sets that built the Navy's punch-fired glove gun in World War II *(web: [Rock Island Auction](https://www.rockislandauction.com/riac-blog/sedgley-glove-gun))*.
- **Name (proposed):** Tiburon Tool & Arms, with a shark logo: the glove gun was invented in Tiburon, California. Or Haight & Sons, after its inventor. Not the real name. Head office in Philadelphia.
- **Voice (proposed):** Pax quotes office memos as wisdom and speaks of the company as a first job. "I never met my employers. Lovely people. Excellent paperwork."

## The office
- It gives Pax a place on the map in Boston, which we do not have (owner).
- **It replaces the abandoned home (proposed),** which never got a spot ([`notes.md`](notes.md)). The player still never meets Pax.
- A reward for exploring, not a required stop, and not one of the five finds (proposed).
- **Inside (proposed):** a power armor station and drafting tables; a spare master tape; Pax's notes pinned over the company's drawings, with sketches of the suits; an empty spot where Aegis stood, as a hint toward Lynn.
- **How (proposed):** one door on an existing building, and our own one-room interior behind it. Wide enough for power armor. A smaller first interior than Kaiju's lair.

## Where: two places the owner is considering

| | For | Against |
|---|---|---|
| **Charlestown, between Bunker Hill and the USS Constitution** | The real Charlestown Navy Yard was here, so a Navy supplier fits; players pass through | Crowded city streets; two quests with fighting nearby (the Battle of Bunker Hill, Last Voyage) |
| **East Boston, across the water, north of the Mechanist's lair** (which is north of the airport *(web)*) | On the way to Lynn; probably more open | Less reason to go there; the lair's entrance is Automatron's |

Charlestown first, East Boston as the backup (proposed).

**To check on the Deck:** a blank wall with room for a door and for power armor; which quests and enemies use the street; whether other common mods edit those cells; frame rate.

## Scouting (2026-12-28): the garage in Back Bay is the front runner

Current thinking, not a decision. The owner picked and photographed five spots; each was read in the game files and against 207 plugin files on the owner's machine, plus Beantown Interiors 9.3.2, Stumble Upon Interiors 4.2 and Plenty 'o' Exploration 1.8.2.

| # | Spot (`player.getpos`) | For | Against |
|---|---|---|---|
| 1 | **Back Bay garage with a power armor station**, cell `0000E4A7` (-7582, -17043, 1109) | A real power armor station and tools already there; no quest, no placed enemy within about 36 m, no plugin read touches the cell | A player home mod might want it |
| 2 | Back Bay garage by Atomatoys, cell `0000E117` (4620, -31946, 1366) | Open garage, no quest uses it | Raiders above, a super mutant about 34 m away |
| 3 | East Boston corner garage, cell `0000DBF9` (43719, 4434, 705) | Looks like a workshop | The shutter is part of the building (needs our own copy); Mechanist's Lair door about 28 m away |
| 4 | East Boston alley doorway (40859, 12115, 520) | Hidden | Four cells meet there; Liberty Prime's bridge cell; Stumble Upon adds a door about 40 m away |
| 5 | East Boston porch (44797, 15917, 834) | Best door frame | Beside East Boston Prep; Stumble Upon edits the cell |

Not read: East Boston Interiors (Nexus 99424), player home mods.

**Ways in at spot 1 (owner's ideas):**
- **A ladder inside**, on the brick wall between the cabinet and the back corner, to a ceiling hatch. Being tested (PAX2). Floor 1108, ceiling 1600; two `LadderMetalTall01` (256 each) reach it.
- **A door on the roof**, reached from inside, by jump, or by a fire escape: the game has a full kit (`FireEscapeKit_*`). The test room has a stair to a roof hatch, so the way out to the roof could come from there (proposed).
- One of the doorways beside the garage.
- **Over the roofs (owner, 2026-12-28; the garage lot itself stays untouched but for the ladder):** a stair up the low building across the street, a plank to the lower roof beside the garage building, seats there, and a door into the office. Measured: that lower roof is level with the floor above the garage (512 over the garage floor); about 85 units of wall are free for the door; the plank from the owner's spot (-8946, -16569, 1444, facing 138) is about 650 long at 15 degrees, and `ShackBridgeFree02` is 611. Companions will not walk the stair or plank (no outdoor navmesh); they should catch up at the door *(inferred)*. **First part built two ways, to compare, neither played:** the fire escape by the parking meters; and at the roof's other end, by the Red Rocket wall (owner's second spot, near their plank spot), a catwalk over the sign with a wide quarry stair right of it (126 wide against 86). It can't come down at the sign itself: the parked car leaves 74 to 93 beside the wall. Both in PAX2; the loser goes.

## The punch gun
It belongs to the weapon pack, which must work without PAX. So its tape is not in here: a crate with the company's name on the street outside, placed by that mod (proposed). Rhodes `scratch/weapon-pack/held-weapons.md`.

## Open
- Which place? Spot 1 above is ahead of the two areas in the table (2026-12-28).
- The company's name. Not needed for the room: a logo is enough (proposed).
- In 1.0 or after? Nothing else in 1.0 needs it (proposed: after, unless the interior turns out easy).
