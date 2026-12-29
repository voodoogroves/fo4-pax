# Engineer collection: backstory and the unlock hunt

**Newer (2026-12-27): what the tapes do, where each one goes and the build order are in [`tape-plan.md`](tape-plan.md).**

**Newer (2026-12-28): Pax's backstory and an office in Boston, maybe instead of the abandoned home below: [`office.md`](office.md).**

Brainstormed 2026-11-28 on a phone (claude.ai); nothing built or tested. Shared goal and rules: [`../common.md`](../common.md). Tags: **(owner)** was stated by the owner; **(assistant)** is a suggestion, not agreed; **(unverified)** comes from guide sites or memory and needs checking in xEdit, the Creation Kit or in game.

## Pax's fate (owner, 2026-12-05; name and past changed 2026-12-29)

The engineer is **Pax**, a self-chosen name; the real one is a synth designation, and players only get indirect clues ([`../lore/notes.md`](../lore/notes.md), "Who Pax is"). Until 2026-12-29 the name was Paxton. They have left the Commonwealth, or are in hiding and do not want to be found. Before going they placed things for people to find that improve their ability to protect themselves (the tapes, plans, the training helmet). The player never meets Pax, who never joins a camp. This replaces the death options in "Premise" below ("He dies: in captivity, executed...") and closes open question 1 (the fate scene): no scene, only what he left. The Brotherhood still has his research and his manual.

## Reconciled with the Deck session (2026-11-29)

Where this and the rest of this file differ, this section is newer.

- **Visibility is the requirement** (owner): the pickups must be easy to see. Tool case or bare holotape is a separate, later thought.
- **Testing:** all pickups go in Sanctuary for now and move later (owner).
- **Passed in game** (lore notes, "First discovery test"): a failed global or `GetStageDone` condition hides our recipe; a holotape taken from the world or a container sets a flag and removes itself, and it survives a reload. A global per set needs no quest; quest stages (below) also work as a gate. Not tested: the stage set by a pickup, terminal menu conditions, an immovable case.
- The **master holotape** here is the base PAX holotape in the lore notes.
- **T-60** (owner, 2026-11-29): the robot and Tesla set, its pickup near Fort Hagen.
- Advanced training: the lore notes have a training tape and a training helmet; this file has the Brotherhood's copy of an advanced manual at Cambridge. Whether these are one item is open.
- Sets are now (owner): Scrappy (Raider), **Super T45** (armor), **engineer** (T-51, servo arms, self repair), **utility** (X-01, stealth and jumping). This differs from the T-51 military or Gunner place idea below; open.

## Premise (owner)

- PAX means power armor expansion, and a play on peace through superior firepower.
- An independent, slightly mad engineer travelled the Commonwealth trying to get people excited about improving power armor. They are not tied to any faction; they talk to groups along the way.
- Their notes are scattered. Finding and reading one unlocks crafting ideas, so the unlocks are a scavenger hunt. They also collected training manuals, so some unlocks are about working better with the armor.
- Their abandoned home has a power armor station and their basic training holotape. Other places they visited hold notes they left behind.
- Fate (owner, direction only): he pitched the Brotherhood of Steel, who took his research and the gear he carried. He dies: in captivity, executed, or unable to survive the wasteland without his armor. **Which one, and whose voice tells it (his own or a Brotherhood record), is not decided.**
- The advanced power armor training manual is the Brotherhood's collected copy: an owned item at Cambridge Police Station. The player can steal it or fight for it.

## Cambridge Police Station: where the helmet, tool case or holotape could go (owner, 2026-12-05; read from Fallout4.esm, not yet seen in game)

Inside is preferred (owner). Interior cell `CambridgePD01`; quest `DN130` switches about 1,000 of its 2,172 references with ~20 enable markers (stages 30, 40, 50, 60, 80, 90; the stage meanings are not matched to main-quest events). The plugin files of DLC and Creation Club were not checked for overrides. Only 2 references in the cell have an owner, so taking an item from the spots below should not be theft.

Two spots whose surroundings never change:
- **Garage (first choice):** x 4000, y 2750, z -256 to -130. Toolcase, toolbox, wrenches, hammer, blowtorch, cabinet and shelf; one static door in (3904, 2880, -256). The nearest changing object is 126 to 187 units away. Fits the engineer's bench and the tool case cue.
- **Back workshop:** x 2390, y 2250, z 0. Two desks, a metal shelf, toolbox, chemistry set, wrench. Nearest changing object about 147 units away (a debris pile that goes at stage 60).

To check in game: `coc CambridgePD01`, then `player.getpos x`, `y`, `z` for the exact shelf height. Not checked: the exterior (`CambridgePDExt`, `CambridgePDExt02`).

## How the unlocks work (owner decisions, 2026-11-28)

- Each note is one **recipe set**. Sets can be found in any order and are independent. Example: the raider note unlocks the raider variant whenever it is found; the advanced manual unlocks another set.
- Notes and the manual are all **holotapes**. The manual behaves like any other note; only its location is special.
- A **master holotape** updates as notes are read.
- The **first note found**, whichever it is, unlocks the framework (the master holotape) and that location's content.
- Each note sits in a **custom-skinned tool case or box**, a recurring visual cue. It must not be movable by an explosion.
- Notes are placed where they are easy to see. Owner is leaning toward clustering them in similar, findable places such as junkyards and Red Rockets.

## Phasing (owner, 2026-11-28)

- Focus on the **base game area first**. A Nuka-World T-51 set and a Quantum X-01 set come later, in addition. This is not a clash with the suit themes in `common.md`: the base game T-51 (military and Gunner, Quincy) and the Nuka-World T-51 are separate sets. Far Harbor was not mentioned.

## Mechanics (assistant, unverified)

- Use one **quest stage per note**, checked with `GetStageDone`. Stages are independent flags, not a ladder: setting stage 20 does not set stage 10. Do not use `GetStage` for this, and do not derive a count from stages.
- Recipe conditions check that flag, not the inventory, so dropping or selling a note does not relock its recipes. The same condition style gates recipes through the Constructible Object Conditions tab (checked again whenever a workbench opens).
- Each note's pickup does three things: start the quest if not running, set its own stage, give the master holotape if the player lacks it. A spare master holotape at the engineer's home covers a lost one.
- The master holotape is a terminal-style menu whose entries are conditioned on the same flags, so it updates with no extra script. Whether terminal menu items accept conditions is not yet checked.
- If a "collected N of M" tier is wanted, keep a counter (global or quest variable) incremented once per note.
- For immovable cases: use a fixed object (an Activator, or a reference set not to move) and test with a grenade.
- Every new object is a new record. Do not edit vanilla ones (rule in `common.md`).

## Place ideas

Owner ideas, by theme (some wording is as typed on a phone):
- **Robot-themed T-60**: near Fort Hagen.
- **Scrappy raider set**: near "boomer" (unclear as typed) and Outpost Zimonja.
- **T-51, military or Gunner themed**: near Tessa and Clint (Quincy).
- **X-01**: a place is still needed.
- Engineer's **home**: a new location, easy to find, near the game's starting area, with room for power armor to enter and leave, and not clashing with mods there. Open.

Candidate sites found online (unverified):
- Red Rockets with a power armor station: truck stop (Sanctuary), Big John's Salvage, College Square, Lexington, Nahant, Natick, Quincy, east of Kendall Hospital, northwest of the NH&M Freight Depot. Big John's Salvage is probably the Red Rocket by the Wilson Atomatoys Factory, held by super mutants. Gunners are reported near the garage between the quarries and the factory.
- Junkyards: Big John's Salvage, Robotics Disposal Ground, Hub City Auto Wreckers, Jalbert Brothers Disposal, Rotten Landfill, Scrap Palace, Atom Cats Garage, Nuka-World Junkyard.
- Static X-01: Fort Hagen hangar (level 28, two expert gates), South Boston Military Checkpoint (behind an expert terminal), Fort Strong guard post (about level 31), Bradberton Overpass (Gunner base), Nuka-World Morton Residence. South Boston fits a military note.
- Named power armor users: Clint (near-full T-51) and Tessa (T-51 torso plus Tessa's Fist) at Quincy; unnamed Gunners at Bradberton; the Atom Cats as a group. They look like fixed outfits, not leveled lists (unverified; check the NPC outfit records). Sources disagree on Clint's exact pieces.
- Name check: "Red" is taken. Red Tourette (a gang leader at the Federal ration stockpile) is in Fallout 4 and dislikes the nickname; a different Red is the Big Town doctor in Fallout 3. The engineer is Pax (2026-12-29).
- Cambridge Police Station is the early Brotherhood outpost (it also has a power armor station on the lists). How hostile the Brotherhood is there at different points of the main story is not checked.

## Open questions (all of them, here)

1. ~~Fate scene~~ Resolved 2026-12-05: none; Pax is gone or hiding (see above).
2. Master holotape: list every note including missing ones, or only those found?
3. Home: new location (leaning) or a vanilla one? Which spot works for power armor and avoids overlap with the modded start area (check in xEdit)?
4. Which sets exist and how many notes? X-01: a top tier needing other notes first, or just another theme?
5. Cost: the rules in `common.md` want upgrades on top of the game to cost SPECIAL or a perk. Does finding a note replace that cost, add to it, or stand in for "research"?
6. What "boomer" meant.
7. To check in the tools: terminal menu conditions on a holotape; whether stage and flag behavior is as above; immovable case under explosion; Brotherhood behavior at Cambridge; whether Big John's and the Red Rocket by the factory are the same; the static spawns and named NPC outfits.
