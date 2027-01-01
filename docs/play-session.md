# The one big check session

Owner, 2026-12-24: launching the game is slow and painful, so **everything already built is reshaped first, then crafted and checked in one session**, not suit by suit.

## Which way to work

| Work | How it is checked |
|---|---|
| Reshaping a built suit: moving effects, new layout, words, recipes, taking out the tether | **No launch.** Build it, read the plugin back, add what to check to the list below, go on to the next suit |
| Fitting and modeling: Sapper, Pharos, Cherry Bomb's launcher | Small rounds in game, one object at a time, as before |
| An open question a layout depends on | Put all open questions in **one** test launch before building on them (proposed) |

**For assistants:** do not ask the owner to close the game, launch it or craft something for a reshape. If you think a launch cannot wait, say why in one line and let the owner decide. A reshaped suit is "built, not played" until the session; never write "played" for it.

**Before a suit goes on the list,** without the game: it builds, and the plugin read back shows the right effect on each piece, the right recipe and the right words.

## The session

**Five suits wait (2026-12-30):** Scrappy Raider, Pharos, Dark Whisperer, Pack Pouncer and Sapper may change in the [second look](second-look.md). Leave them out, also of the "All" lines below, until each one is settled. Bulwark, Berserker, Cherry Bomb, Big Brother, the tapes and the training can be checked now.

1. One clean save, one build with everything in it, test messages on.
2. Unlock the suits first: `cgf "PAX:Tapes.FindAll"`. Craft all six pieces of every suit being checked in one go. That covers their recipes.
3. Wear one suit at a time and go down its list. Write down what fails and keep going; do not stop to fix.
4. Fix everything found in one batch, then one short second session for only what failed.
5. Turn the test messages off for the release build.

## To check

Each suit's session adds its lines here. Its sheet's own play checklist counts too.

| Suit | Check | Result |
|---|---|---|
| All | Every recipe crafts; names and descriptions read well; first-person arms; frame rate | |
| All | Names read `<Set> <Piece>` at the station and in the inventory: no frame, no mod word such as "Kinetic" in front | |
| All | Repairing a damaged piece costs the same as its base model (the records match, 2026-12-27; look at one per frame) | |
| Tapes | `cgf "PAX:Tapes.Drop" 0` drops one at your feet (0 to 8). It can be taken but not played. After taking it: a message pointing to PAX Field Notes, the suit's six recipes, its section on that tape, and the item is gone | 2026-12-27, first version, a real holotape: Bulwark's recipes were added. It offered Play and Advanced Training was open too, so both were changed the same day. **The new version works, played the same day (owner)** |
| Tapes | Debug / Diagnostics / Cheats (was Spoilers): hint, exact spot, "Unlock this set". Still unlocked after save and reload. For the suit checks: `cgf "PAX:Tapes.FindAll"` | |
| Training tape | `cgf "PAX:Tapes.DropTraining"`. Before: no Advanced Training on PAX Field Notes. After taking it: a message, the entry is there, the tape is gone | The same unlock worked from a helmet, 2026-12-27 (owner), then became a tape. The tape itself is not played |
| Places | Big Brother at Weston Water Treatment, the rooftop control room: the tape on the desk, four super mutant pieces around it (helmet, cage helmet, chains, heavy armor); the game's own gauntlets and bladed helmet elsewhere at the plant, nothing floating or sunk, all free to take. The scenery and frame rate are normal | All ten good (owner, 2026-12-28) |
| Places | The second lap: all ten tapes lie flat on their surface, not floating, sunk or missing, and can be taken without stealing. Overpass trailer, Fort Hagen camp, Big John's Red Rocket, Grandchester mansion's back porch, the crate on the Far Harbor pier, Cherry Bomb billboard, the work table in Pax's Place (training), Ticonderoga lobby, Nuka-World market street, Weston roof | |
| Places | A tape stays put when a grenade goes off beside it, and can still be taken afterwards | |
| Pax's Place | Now in PAX (it passed in the test plugin). `coc PAXPlace` or the ladder in the Back Bay garage: everything where it was, only one ladder; out by the roof door and back; down the trapdoor; a companion follows; save inside and reload; the stove, chemistry station, cabinets and stand still look wiped down; the PAX tab is on its chemistry station | |
| Recipes | The new ingredients show at the chemistry station: 3 Nuka-Cherry on Cherry Bomb's torso, Fury on Berserker's, 3 frag grenades on Sapper's. No teddy bear, pot or hubcap recipes on the PAX tab | |
| Training | Setup: `cgf "PAX:Tapes.DropTraining"` and take it (it gives PAX Field Notes and opens the training), then `cgf "PAX:Training.GiveNeeds"` for the six perks. Out of power armor. **Peace Dividends:** Invest takes one from the stat you pick and the count goes up; a stat that is exactly what one of your perks needs shows "is holding up a perk" and its page names it; Refund takes one dividend and gives one perk point; the count stays after a save and load. Each page: Confirm takes one dividend, the perk shows in the Pip-Boy; with none it says so; without the needed perk, no Confirm and the page says why | Peace Dividends played and working (owner, 2026-12-28): invest, blocked in power armor, blocked on a point that holds up a perk, off the list at 1, refund, buying once, no Confirm without the needed perk, count and training kept after save and load. Not reported: whether the "holding up a perk" page names the right perk. All five learned at the old price, 2026-12-27. Not reported: the wording of the pages |
| Training | Blast Drill (replaced Guard Stance): learn it, then the same grenade at your feet costs about a quarter less health in power armor than before. With Sapper's Dense arm, less again | |
| Training | At Ease and Fine Manipulation, now in PAX (untick PAX Training Test): refused before learning, work after; out in first person; the armor bench (now welding), Nuka mixer and robot workbench; a settler in power armor still cannot | Bought, and stations and beds work, 2026-12-31 (owner). The robot workbench works and lets you out, same day. Not reported: the Nuka mixer, first person on the way out in this build, settlers |
| Training | Force Entry: `cgf "PAX:ForceEntry.Safe" 50` makes a locked safe (75 Expert, 100 Master). In power armor the prompt shows only with the Basher rank and without the Locksmith rank; the punch with fists, a melee weapon and a gun (never a shot); AP goes down, and does the core; too little AP says so; the safe opens; a door too. In someone's home: do they hear it, and is it a crime? An unowned lock must not be one | Works on safes up to Master, all three moves, the core goes down, nobody minds an unowned lock, 2026-12-31 (owner). Too little AP says so. Owned doors and Novice locks work; Myrna turned hostile over hers. Done |
| Training | Looming Presence costs two dividends: with one, no Confirm and the page says you have only 1; with two, Confirm takes both | |
| Training | Looming Presence: the page and perk are there. Save before a speech check and try it about ten times in power armor, before and after learning: it should work more often after. Clearest with Heavy Gunner 3 (+15). **First with the +100 test** (`build/test/looming.sh`, MO2 mod "PAX Training Test" above PAX): hard checks should always work in the suit. Vault 81's door ("Help a Vault dweller?") is one hard check with none before it, but you talk to an intercom, not a person: it had no effect there on 2026-12-27, before the fix that also covers those. Judge by a person first: Abbot in Diamond City (Painting the Town) goes easy, medium, hard | **Works on a person, 2026-12-27:** the +100 test, Charisma 1, in power armor: Abbot said yes to easy, medium and hard, three times over. Not reported: Abbot on foot. **Works on Vault 81's intercom with the fix**, twice out of two, same day |
| Training | Fire Suppression: standing in fire and burning after a molotov do no damage in power armor, and do on foot. Do the flames still show? | "Seems to work" (owner, 2026-12-27). Not reported: whether flames still show |
| Training | Stability Compensators: fewer or smaller staggers from a live enemy. Crushing Blows (10%) and Servo Control (4%) are too small to judge by eye: only check that nothing breaks | |
| Aegis, Kaiju | Not on the PAX tab in a normal game; there after `set PAXShowSingleSets to 1` | |
| All | Effects work without the set's torso (except Big Brother's disguise) | |
| All nine | The material's effect (each [sheet](suits.md)'s Material line), and no paint offered at the workbench | |
| Bulwark | The play checklist in its [sheet](sentry/sheet.md); four pieces changed 2026-12-31, craft them anew | |
| Berserker | The play checklist in its [sheet](berserker/sheet.md); both legs changed 2026-12-31, craft them anew | |
| Big Brother | The play checklist in its [sheet](super/sheet.md) | |
| Pack Pouncer | **Waits for the [second look](second-look.md)** (2026-12-30). The play checklist in its [sheet](bearowl/sheet.md); the leap and the sputter are done | |
| Dark Whisperer | **Waits for the [second look](second-look.md)** (2026-12-30). The play checklist in its [sheet](whisperer/sheet.md); the cooldowns after a relaunch | |
| Cherry Bomb | The play checklist in its [sheet](cherrybomb/sheet.md) | |
| Scrappy Raider | **Waits for the [second look](second-look.md)** (2026-12-30). The play checklist in its [sheet](scrappy/sheet.md) | |
| Kaiju (not in 1.0) | The play checklists in his [sheet](kaiju/sheet.md) and [abilities](kaiju/abilities.md) | |
