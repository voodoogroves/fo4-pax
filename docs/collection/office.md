# Pax's Place: the backstory and a hideout in Boston

**The name in the game is "Pax's Place"** (owner, 2026-12-29), no longer "Pax's Office". The console name is still `PAX2Office`. "The office" below is the old company's.

**Where it stands (2026-12-29): the test room is done for now** (owner). Mod `PAX2`, built by `build/test/pax2.sh`: the garage ladder, the room, the door to the roof and the things out there. Played and passed: both ways in and out, companions following, bed, terminal, couch (with room to pass in power armor), light, rugs. Not tested: whether the cabinets and footlocker keep their contents. The owner doesn't trust them for long-term storage if the cell resets, and expects not to keep them as storage.

**Before a release:** move it from the test plugin into PAX; replace or require the Contraptions display and the Nuka-World fever blossoms; decide what the room is for in the hunt. Ideas not started: chess pieces from the robot models, Pax's notes and other papers, power for the fuse box. The walkway over the roofs is paused.

First written from a chat on the phone, 2026-12-28. **(owner)** the owner said it or agreed to it; **(proposed)** the assistant's suggestion, not confirmed; *(web)* read on a wiki or guide.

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
- **Over the roofs (owner, 2026-12-28; the garage lot itself stays untouched but for the ladder):** a stair up the low building across the street, a plank to the lower roof beside the garage building, seats there, and a door into the office. Measured: that lower roof is level with the floor above the garage (512 over the garage floor); about 85 units of wall are free for the door; the plank from the owner's spot (-8946, -16569, 1444, facing 138) is about 650 long at 15 degrees, and `ShackBridgeFree02` is 611. Companions will not walk the stair or plank (no outdoor navmesh); they should catch up at the door *(inferred)*. **The way up is picked (owner, seen in game):** by the Red Rocket wall, a catwalk over the sign and a wide quarry stair right of it; the fire escape by the parking meters is out, it would crowd the walkway. **The walkway is paused (owner, 2026-12-28); the stairs stay.** Two tries, neither liked: `ShackBridgeFree02` straight from roof to roof (it worked, but met both edges at an angle), and square to the far roof from a wooden deck jutting out of the low one. Both are in PR #162's history.

## The room, second build (2026-12-28; seen in game, "looking better!")
In PAX2, from the phone's plan (`office-layout.md`, PR #163), shell and big furniture only. What play and the game files changed or settled:
- **2.5 by 1.5 tiles** (owner: cheat, it won't show from outside): 608 by 352 of floor, 224 high. The first build was 2 by 1 and tight. The game's own brick room kit, wood floor and ceiling.
- **Windows near the ends, as outside** (owner), 228 from the middle. **The whole glass glows** (owner), off at night. The first build had it back to front: this glass glows on its front only and is black behind, so it takes the same turn as its wall.
- **Light:** our own warm background light (the first build took it from a template that has none), two lit ceiling lamps, a soft fill at each window. Turned down twice, to about a quarter of the first (owner: too bright), so two things stand out: the desk lamp, now the game's switched-on one (`DeskLamp01On`) with its light at the shade, and the power armor display, lit at its two front lamps and its top. The display's lights are ours, because in a workshop it needs power for its own; at the add-on's place and strength they did not show, so they are closer and stronger.
- **Never give a number to a different thing in a later build.** A save remembers what it was: a wall came back as the window glass, a big white sheet. `LAYOUT` in `build_pax2.py` moves the room to fresh numbers.
- **Bed: the clean vault bed with two shelves over it** (owner), head on the south wall, side along the west wall. Vault-Tec Workshop's bed uses a base game model, so ours is the base game's `NpcBedVaultLay02` 0004329F and needs no add-on. The loft bed over a desk was tried and didn't work.
- **Terminal** at the east end of the work table, turned 30 degrees (owner), its base about 7 from the front edge. A terminal leaves the player 61 in front of it: at the back of the table that was on the table (played). The table is two big metal ones in a row on the south wall (owner likes it), with a toolbox, tools and a T-60 helmet on it.
- **Chemistry station:** L-shaped, 185 by 112. Only one way round fits the northeast corner: long leg under the east window, short leg down the east wall.
- **Stove against the chemistry station,** no gap (owner).
- **A power armor display between bed and work table** (owner's idea). Contraptions Workshop's stand is 128 by 167 and the gap 145, so it just fits; seen in game, the owner likes it. In the test it is looks only, with a bare frame in it. For a release, choose: need that add-on, or build a stand from base game parts. The small station (`WorkbenchPowerArmorSmall` 0013BD08) is 148 wide and does not fit.
- **Fuse box** over the trapdoor (owner), for looks: the room will have powered things.
- **Walls** (owner: plans and posters, power armor, robots, tech, most on the back wall). Back wall: `PAMDiagram01` (a robot's blueprint), `PosterArmy01` and `PosterArmy03` (power armor recruiting), `PosterAbraxo` (Mister Handy), `AdvertsPoster05` (Mass Fusion). East wall: a chalkboard over the chemistry station, `AdvertsPoster06` (robot surgeon) over the trapdoor. The Vault Boy perk signs were tried and taken down (owner).
- **Institute hints** (owner: subtle): an eye examiner on the top shelf over the bed, a cauterizer and a synth component on the lower one, a spanner among the tools on the work table. They took the place of the rocket and the toy car.
- **Storage** (owner): a tall garage cabinet at the end of the chemistry station (from 00049DA0, a tenth smaller to keep the way to the trapdoor), a wall cabinet over the round table (from 00049D9C), a footlocker at the foot of the bed. They are our own empty copies that never restock, because the game's do and can wipe what the player put in. Their numbers stay outside `LAYOUT`, or a new layout would empty them.
- **Cleaner, not clean** (owner: old, with wear and tear, but somebody has been wiping it down): the stove, the chemistry station, both cabinets and the power armor stand. The game has no cleaner version of them, so `models/makeclean.py` turns the rust in their textures back towards the metal or paint, and a material swap puts that on the office's own pieces only. The rest of the game stays rusty. These are extra files, so a PlayStation version would keep the rusty look.
- **Shelf and table things are scenery of our own** (`SCENERY` in `build_pax2.py`), made from the game's item models: nothing to pick up (owner). Workshop supplies in the tall cabinet, food and dishes in the wall cabinet. How to fill a shelf (owner): boxes first, then one or two loose things; nothing in a row; jugs go in lengthwise, handle out; crates and boxes on top; toys stay on the bed's shelves.
- **Trapdoor turned,** 92 along the south wall and 76 deep, over the ladder.
- **White round table, two chairs that don't match** (owner: no diamond plate, so `MetalTableRound01` and `MetalShelf01` are out; now `HighTechRoundTable01_Dirty` 0004CD67, a kitchen chair, a wooden swivel chair), by the stove: one chair back to the wall, the other turned to the table (owner). For the chess game. Pieces (owner's idea): the small robot models, `BotModelHandy` 0022CB6B, `BotModelProtectron` 0022CB6A, `BotModelEyebot` 001F59B5, about 15 tall, on `Chessboard` 00059AB4. No playing cards found by name.
- **The roof door works** (owner: one way up is fine, so no walkway needed for it). The blue door leads to a matching one in the wall above the roof beside the building, at the owner's spot (-7815, -17484, 1621), facing 255. That wall has no opening, so a brick doorway from the small-town kit (`Bld01AddDoorFrame01`) stands against it with the door set back in it (owner). Both doors are `IndMetalDoorLoad01`: it opens a crack; the plain `IndMetalDoor01` swings wide open on nothing (played). From the street only the ladder leads up; from the roof you can jump down.
- **Outside** (owner): a couch by the brick wall, away from the door where the roof above steps down (owner), facing the street; on the two roofs above it a water barrel and two of Graygarden's tray planters on their tables (owner; the street planter tried first is open at the back), with fever blossoms (the Dark Whisperer's plant) and thistle. The fever blossoms are Nuka-World's models, looks only: like the display, a release must need that add-on or pick another plant.
- **Two rugs** (owner: not too tattered, not too bright): a worn brown WELCOME mat inside the roof door (`WelcomeMat003`), and an oval braided one in dusty brown (`PlayerHouse_Rug05`, the pre-war version, a fifth smaller) in the aisle between the work table and the stove and chemistry station.
- **Left out:** documents, plants, clutter.
- Navmesh written by us, for companions.

## The punch gun
It belongs to the weapon pack, which must work without PAX. So its tape is not in here: a crate with the company's name on the street outside, placed by that mod (proposed). Rhodes `scratch/weapon-pack/held-weapons.md`.

## Open
- Which place? Spot 1 above is ahead of the two areas in the table (2026-12-28).
- The company's name.
- In 1.0 or after? Nothing else in 1.0 needs it (proposed: after, unless the interior turns out easy).
