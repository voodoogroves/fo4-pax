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

1. One clean save, one build with everything in it, test messages on.
2. Craft all six pieces of every suit in one go. That covers every recipe.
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
| Aegis, Kaiju | Not on the PAX tab in a normal game; there after `set PAXShowSingleSets to 1` | |
| All | Effects work without the set's torso (except Super T-45's disguise) | |
| All nine | The material's effect (each [sheet](suits.md)'s Material line), and no paint offered at the workbench | |
| Bulwark | The play checklist in its [sheet](sentry/sheet.md) | |
| Berserker | The play checklist in its [sheet](berserker/sheet.md) | |
| Super T-45 | The play checklist in its [sheet](super/sheet.md) | |
| Pack Pouncer | The play checklist in its [sheet](bearowl/sheet.md); the leap and the sputter are done | |
| Dark Whisperer | The play checklist in its [sheet](whisperer/sheet.md); the cooldowns after a relaunch | |
| Cherry Bomb | The play checklist in its [sheet](cherrybomb/sheet.md) | |
| Scrappy Raider | The play checklist in its [sheet](scrappy/sheet.md) | |
| Kaiju (not in 1.0) | The play checklists in his [sheet](kaiju/sheet.md) and [abilities](kaiju/abilities.md) | |
