# Always armored: convenience training options

From a chat on the phone, 2026-12-28. **Options, not decisions: only a test of the first two is built, nothing is played, and the owner has not picked when.** **(owner)** the owner's idea; **(proposed)** the assistant's.

**First (owner, 2026-12-31): three separate trainings, for beds, chairs and crafting.** Beds (At Ease) work. Crafting (Fine Manipulation) works, its animations are being picked; the power armor station is left out. Chairs wait for a sitting animation; that training has no name yet.

**The idea (owner):** trainings that save hassle instead of multiplying damage. They let you stay in the suit, and stop you losing it.

| Training | What it does | Needs | Points | From |
|---|---|---|---|---|
| **At Ease** | Sleep in beds without leaving your power armor, with the same benefit | Strong Back 1 | 1 | owner |
| **Chairs** (no name yet) | Sit in chairs, on couches and benches in power armor | open | 1, proposed | owner; waits for an animation |
| **Fine Manipulation** | Use crafting benches in power armor | Armorer 1 | 1 | owner |
| **Keyed Ignition** | When you step out, nobody else can take the suit, even with a core in it | open | 1 | proposed |
| **Core Return** | The fusion core goes back to your inventory when you step out | open | 1 | proposed; mostly the same job as Keyed Ignition |
| **Quick Release** | Get in and out much faster | open | 1 | proposed |
| **Flat Pack** | Pick up your parked suit, carry it, set it down where you want it | open | 2 | proposed |
| ~~Homing Signal~~ | Call your parked suit to you | | | Off the list (2026-12-29): only Mercury can be summoned ([`../collection/war-and-peace.md`](../collection/war-and-peace.md)). A recall mod for other suits may come later (owner) |

Names other than the first two, and all requirements and points, are proposed. The owner wants the first six (all but Flat Pack) kept as options; Flat Pack was suggested right after.

**Suggested order:** Keyed Ignition, At Ease, Fine Manipulation, Quick Release, Flat Pack. Homing Signal only if Flat Pack fails, Core Return only if Keyed Ignition fails.

## At Ease and Fine Manipulation

**Why the game refuses:** power armor is its own race, and a race can use a piece of furniture only if its Subgraph Data has an entry with that furniture's keyword. `PowerArmorRace` (`0001D31E`) has none for beds, chairs or benches.

**Prior art, source read:** [fo4-use-furniture-in-power-armor](https://github.com/KCisSICKnasty/fo4-use-furniture-in-power-armor) copies the human entries (`HumanRaceSubGraphData` `00166729`) over to the power armor race. One plugin, `Fallout4.esm` its only master, code in the public domain. Its notes say it works on 1.10.163, 1.10.984 and 1.11.x, and on power armor and furniture from mods.

- **Beds need no animation.** By its notes the game never lays the player down: using a bed opens the sleep menu at once. The entries only stop the refusal. Keywords: `AnimFurnBedAnims`, `AnimFurnFloorBedAnims`.
- **No extra option on the bed is needed.** The owner pictured one; the normal prompt should just work.
- **Benches need one.** Human clips look wrong on the power armor skeleton. Power Armor Workbench Animations (Nexus 74859) reuses vanilla power armor hammering, and the repair set for cooking. Its page says it leaves you in third person after crafting.
- **The power armor station stays as it is:** it works on a parked suit, so your own still means stepping out.

**Making it a training (untested, both depend on it):** those mods are always on. Subgraph entries can ask for a keyword on the actor (`SAKD`), so our copies would ask for one that learning the training gives you. That should also keep settlers in power armor away from beds and benches.

**It edits the power armor race,** where only one mod's edit wins. It is in PAX itself and not a plugin beside it (owner, 2026-12-31).

## Keyed Ignition and Core Return

- **Prior art:** Lock Your Power Armor (Nexus 107285) sets the player as the frame's owner, by its description; NPCs then leave it alone, core or not. How it is built and whether it needs F4SE: page not readable.
- **Idea:** a script marks the frame as the player's when they step out.
- **To find:** what tells a plain script that the player left the suit, and which frame it was.
- Core Return prior art: Take Your Cores, Power Armor Handling Improvements (Nexus 46450).

## Quick Release

- The fast animations are already in the game, for combat only. Power Armor Animation Changes (Nexus 4408) makes them the default with a plugin.
- **Use the quick version, never the instant one:** its author says instant tends to break the frame.
- **To find:** whether it can depend on a perk (proposed: the idle's own conditions).

## Flat Pack

- **Prior art:** Pick Up Your Power Armor (Nexus 35844) puts the frame in your inventory; equip or drop it to set it down in front of you. It has an Xbox version, and Xbox cannot run F4SE, so a plain script is enough. Others: Nexus 36290, 70180, 73756.
- **It covers three things at once:** theft, lost suits and the walk back.
- **The risk is losing a suit.** The Chinese page of 36290 warns that packed suits are gone for good if the mod is removed before they are unpacked. Users of others report trouble too.
- **To find:** how the frame is stored with its pieces, their mods, damage and core intact, PAX's own pieces included.

## Homing Signal

- **Prior art needs F4SE:** Power Armor Recall System (Nexus 108813) lists it as a requirement. It takes 3 to 25% of the parked suit's core, more from farther away, with a 3 minute cooldown. So ours would have to find its own way, or be dropped.
- **To find:** remembering the last frame, moving it with its pieces and core intact from a place that is not loaded, and draining part of a core (Kaiju's notes ask that too).

**Built into PAX and played, 2026-12-31 (owner): bought with Peace Dividends, and then stations and beds work in the suit.** The robot workbench works and lets you out, same day. Not reported: the Nuka mixer, and first person on the way out in this build. At Ease and Fine Manipulation (`build/furniture.py`), with the Nuka mixer and the robot workbench (owner). The test plugin they came from is gone from the repo (its history has it).

## The first test: played 2026-12-31, it works

`build/test/atease.sh` makes `PAXAtEase.esp` in the MO2 mod "PAX Training Test": the human entries copied to the power armor race, third person only. Beds, chairs, stools and couches ask for one keyword, crafting benches for another; `cgf "PAX:AtEaseTest.Learn"` gives both, `Forget` takes them back. In the first two rounds floor beds (sleeping bag, mattress) asked for nothing, as the control; now they are locked too.

**Played (owner, 2026-12-31):** a floor mattress, a bunk bed, the first workshop bed and a sleeping bag all work, and so do chairs, benches to sit on, couches and crafting. Sitting and crafting look wrong: the shoulders fly away. **The lock works both ways, on a new save:** bed, bunk bed, couch, bench and chair refuse after `Forget` and work after `Learn`.

- **Crafting, second round (played): refused,** chemistry and armor. The human entry with only its folder changed to a power armor one does not work. Probably (not proven) because the game has a prebuilt index (`AnimTextData`) only for the behavior and folder pairs it uses itself.
- **Crafting, third round (partly played):** the weapons bench works; its Craft prompt stays grey all the same (owner's screenshot). a power armor folder with the behavior the game pairs it with. Weapons hammering, chemistry the wall terminal, ground pot welding, spit (the tall A-frame) a wrench, stove and wood fire the suit repair (the owner swapped the spit and the stove: the turning fits the spit). The armor bench has the human entry again, as the control. To see: does the crafting menu open without the crafting behavior? The list is `BENCHES` in `build/test/build_atease.py`.
- **The camera (first version played: still left in third person; second one built, not played):** a bench leaves you in third person, which goes wrong under low ceilings and in rooms (the weapon bench in Sanctuary's carport). So a script always puts you in first person when you are out (owner, 2026-12-31). No F4SE.
- **The grey prompt (owner, 2026-12-31):** only on crafting benches, where Craft is shaded as it is in combat but works, and Transfer is normal. Beds and chairs show their normal prompt, and a message stops you when it is not allowed. Whether a plugin can change the shading is not known.
- **The animations look good enough, all of them, and sleep gives the rest bonus** (owner, 2026-12-31).
- **Chairs:** the base game's animation archive has no sitting clip for power armor, so they need a clip of our own. Played again 2026-12-31: on chairs, couches and benches to sit on, arm pieces fly off and circle you. Beds are fine.

## Test first

1. The keyword gate: a bed in power armor refuses without the keyword and opens the sleep menu with it. Does it switch without a reload?
2. Sleeping that way gives the normal rest bonus, healing, and a save in Survival.
3. Keyed Ignition: a settler attack with a parked suit, core in.
