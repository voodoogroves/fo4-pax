# PAX lore, recipe discovery and the training hat

How recipes and lore are found, and the Advanced Training hat. Updated 2026-11-29 (evening).

State, next steps and open questions are in [`../handoff.md`](../handoff.md). Design only, apart from the throwaway discovery test below: no release records, scripts or game models are built for this area.

## Title and tag lines (owner, 2026-12-05)

- **Title:** PAX - Power Armor Expansion
- **Sub line:** Because an arm(or)ed society is a polite society. (A play on Heinlein's "An armed society is a polite society", *Beyond This Horizon*, 1942; source not checked.) PAX is also Latin for peace.
- **Tag lines:** "Peace is a feature. Armor is how you get it." / "A peaceful life starts with protection."
- Spares, not chosen: "Peace through superior plating."; "Every suit has a story. Somebody left the notes lying around."; "Start with a wreck. Finish with a deterrent."

## Who Pax is (owner, 2026-12-28 and 2026-12-29)

**This is the one home for Pax's identity; other notes point here.**

- **Indeterminate, always "they".** Gender is not important for Pax. Older notes that say "he" are out of date.
- If the player ever sees Pax, it is in power armor, with a heavily modulated voice.
- **The secret truth: Pax is a genderless synth or something similar,** slim, between male and female. The mod hints and never confirms it.
- **The name is just Pax, and Pax picked it (2026-12-29).** The real one is a synth designation. Paxton, the name until then, is retired; only the handoff log and the retired decision keep it.
- **What Pax worked on (2026-12-29):** Mercury, the overclock X-01, and its logo may be the clue ([`../x01/notes.md`](../x01/notes.md)). Pax knew, stole or worked out what is Institute about it, and the mod never says which. For us: Pax stole Mercury to stop what it was for and to escape, then shared their ideas with the Commonwealth (owner, 2026-12-29; [`../collection/war-and-peace.md`](../collection/war-and-peace.md), "The arc").
- No spoiler handling in this repo: anyone who digs through it could take the mod apart too. The same goes for the cheat terminal; we do not build around it.

Proposed, not confirmed:
- An older synth rather than a Gen 3: the Gen 2 body is already slim and genderless. Close to Nick Valentine, so keep it a hint.
- Never out of the armor, so no body to build.
- Clues in the office ([`../collection/office-layout.md`](../collection/office-layout.md)): a Railroad sign by the roof door, a place setting never used, a synth drawing with notes a bit too personal, a stripped Institute laser. Sapper's tape already lies in the Railroad's safehouse.
- A line for the X-01: "It runs cooler this way. Don't ask where I learned that. I'm not completely sure myself."
- Designation **P4-10**: 4 reads as A and 10 is the Roman X, so P4-X is PAX. The pattern is from memory (K1-98, X6-88), as is that it belongs to Gen 3s; neither that nor whether P4-10 is taken was checked in the game files. It pulls against the older synth above, and the clues may disagree on purpose.
- Pax worked on the Institute's power problem, hence efficiency and overclock.
- No tape ever says "synth".

To revisit since the name and past changed:
- The Brotherhood holds Pax's research ([`../collection/notes.md`](../collection/notes.md)) and hunts synths. Do they know whose work they have? (Proposed: no.)
- "Slightly mad" and "not tied to any faction" in the same file: still true, but with a reason now.
- The tapes ([`../tapes/text.md`](../tapes/text.md)) are all placeholders, so the voice can carry the clues from the first draft.

## Holotapes and recipes (owner, 2026-11-29)

- One PAX holotape that gathers sections. An engineer has been leaving tapes around.
- Picking up **any** tape gives the Introduction plus that tape's section. Order does not matter.
- Recipes are **hidden** until unlocked.
- Unlock trigger: whichever is easier to code and runs without errors. So: **on pickup** (one script event).

| Section | Contents |
|---|---|
| Introduction | PAX, and what the engineer leaving the tapes is doing |
| Advanced Training | The training options (SPECIAL cost) |
| Scrappy Raider Armor | Teaches the Raider plans |
| Super T45 | A separate tape; armor not designed |

First release (owner, 2026-11-29): the training options include a recipe to craft the training helmet if it is lost, and an already crafted helmet is found in the world.

### How it would work (assistant proposal)

- What lies in the world only looks like a holotape. Its script runs on pickup (`OnContainerChanged`, new container is the player): sets the section's unlock flag, gives the PAX holotape if the player has none, shows a message, removes itself.
- The PAX holotape is a terminal holotape: one menu, each section shown when its flag is set.
- Recipes test the same flag.
- No quest needed. One with no objectives could hold the state if a "find the engineer" thread comes later.
- Parked: recipes appearing only when a menu entry ("Load schematics") is selected.

### Known and untested

- Read: vanilla `RR201HolotapeTrackingScript` extends `ObjectReference` and uses `OnContainerChanged` on a holotape.
- Tested in game: a failed `HasPerk` condition greys a recipe, so a perk cannot hide it. A failed `GetItemCount` condition hides one.
- Tested in game (2026-11-29): a failed `GetGlobalValue` or `GetStageDone` condition hides our recipe; a tape removes itself on pickup, from the world or from a container.
- Untested: terminal menu entries with conditions.

### First discovery test (passed in game, 2026-11-29)

`PAXDiscovery.esp`, MO2 mod "PAX Discovery Test" (deleted 2026-12-13, test passed; `build/test/discovery.sh` rebuilds it if needed). Chemistry station, Utility, one steel each:

| Recipe | Condition | Console (`cgf "PAX:DiscoveryTest.<name>"`) |
|---|---|---|
| PAX Test A Control | none | |
| PAX Test B Global | global is 1 | unlocked by picking up the tape (`Tape` at the feet, `Box` in a container) |
| PAX Test C Stage | quest stage 10 done | `Stage` |
| PAX Test D Item | holds a token | `Token` |

`Status` shows the values; `Reset` locks everything again. The tape removes itself and its message says how. Not covered: terminal menu entries with conditions, giving the base PAX tape.

Results (owner, in game):

- With nothing unlocked, only A was listed: the global, stage and item conditions all **hide** our recipe.
- Picking the tape up from the world unlocked B; the tape removed itself (first method, none still held).
- Taking it out of a container also set the global and removed the tape.
- The unlocked recipe was still listed after saving and reloading.
- Not run: unlocking C and D.
- A tape lying in the world also offers **Play**, which does not pick it up.

## Master holotape and training menu (owner, 2026-12-03; design only, nothing built or tested)

Scope: two sets ship (Scrappy Raider, Super T45). Terminal facts are from the offline CK wiki (`Terminal.html`); none tested in game.

**Master tape, in the engineer's voice.** Entries appear as found:

| Entry | Visible | Voice |
|---|---|---|
| Introduction | Always, once the tape is held | Engineer: who they are, what PAX means, that they left notes (hints at the three: raider rig, green rig, training; no greyed "missing" entries) |
| Scrappy Raider | After its tape | Engineer; what it unlocks, where crafted, what it consumes |
| Super T45 | After its tape | Same |
| Advanced Training | After its tape | A menu, see below |
| About this mod | Always | Out of character: where the tapes are, the SPECIAL cost, that the disguise breaks when you attack, the crafting warning. Short (terminal screens are probably small, unchecked). The download page carries install, requirements and the long version |

- The first tape picked up gives the master tape with the Introduction plus that tape's section.
- The engineer's fate stays out of release one (their voice, whose telling, are open in `collection/notes.md`); a "Last Entry" can come later. Their tone beyond "slightly mad" is not set.

**Training menu.** Each option has a **page** (a submenu terminal). Menu items and body texts take conditions; a failed condition hides the item or line; **Force Redraw** keeps the player on the menu and rechecks conditions.

| Page piece | Shows when |
|---|---|
| Description: what it does, cost, prerequisites | Not learned |
| "Learned. See Perks in your Pip-Boy." | Learned |
| "Requires <rank 1> first." | Rank 2 and rank 1 missing |
| "Remove your power armor first." | In power armor |
| "Put on the training helmet first." | Helmet not worn |
| "Not enough <stat> to train this." | The stat is at 1 |
| Confirm training (-1 stat) | Not learned and every requirement above met |
| Return | Always |

- The perk is the record of the purchase; Confirm's script lowers the named base stat by 1 per rank and adds the perk, then redraws. No other state. If the perk is lost, the option returns.
- The description is in two places (the page and the perk record) by the owner's choice, because the perk cannot be seen in the Pip-Boy before it is owned. **Consistency sensor:** each training is one row in the build script (name, description, stat, effect values); the build writes the page text and the perk description from that row, takes the effect values from the same row, and fails if a page and its perk disagree.
- Optional polish (assistant, not decided): two list entries with opposite conditions so an owned option reads "[learned]" before opening.
- **Played on the test tape (owner, 2026-12-27):** item and text conditions work, `HasPerk` included; Confirm lowers the stat and adds the perk; the page redraws by itself; the perk shows in the Pip-Boy. **A page shows only one text:** at Agility 1 the description showed and "Not enough" did not. So "Not enough" must be a full text of its own, with conditions no other text shares (fixed and played, 2026-12-27).
- **"Remove your power armor first" works** (played 2026-12-27): `WornHasKeyword` `ArmorTypePower`, run on the player by reference.
- **Untested:** the hat-worn condition; the same function with the hat's keyword should do it (inferred).

## Advanced Training (owner, 2026-11-29)

**No helmet is needed to train (owner, 2026-12-27);** a training tape opens the menu, and the helmet is not in PAX. The lines below about wearing the hat are old. Built that day in `build/training.py`.

- Done **outside power armor**, wearing the hat.
- Tone: "we're going to sacrifice a SPECIAL stat and your Pip-Boy is going to train you on something real fast."
- Start: a menu entry on the PAX holotape checks that the hat is equipped, then lets the player select the training. It also checks for no power armor. Needs a menu script, unlike the pickup unlock. Untested.
- Cost (already in [`../common.md`](../common.md)): lower a named base SPECIAL stat by 1 per rank, which the player can rebuy with a perk point. Method in [`../perks/notes.md`](../perks/notes.md), "Perk cost mechanism".
- Assistant suggestion, not answered: ask to confirm before taking the cost.

## The training hat

**Design F2** (owner picked F, then agreed the changes; the redraw is not yet judged):

- The Protectron head's shell shrunk to a full hood over the wearer's head, base game only.
- See-through glass, so the face shows.
- The Protectron's insides on top, toward the back of the dome.
- A coil on each side, two vacuum tubes, loose wires.
- One light on a short stalk; steady first, blinking was the owner's early idea.
- The owner allows shaving the hood's sides for the shoulders.

Assistant reservation: the light stalk may look thin and tall; if so, shorten it and enlarge the bulb.

Pictures in `~/Repos/fo4-pax/work/renders/training-hat/`: `hat_f2_chosen.png` (current), `hat_compare.png` and `hat_a`–`hat_f` (earlier options: A–C mining helmet, D plain hood, E open hood, F the pick). Part colors only separate parts.

### Mockup script

`fo4-pax` `models/mockup_hat.py`; function `chosen` is F2. Its header lists the meshes to extract with `baunpack` (all from `Fallout4 - Meshes.ba2`) into a scratch folder.

```
python3 -I models/mockup_hat.py --pick MESHES ~/Repos/fo4-pax/work/renders/training-hat
```

`--pick` draws F2 only (about a minute or two); without it, all options.

### Facts for the model build (read or measured offline)

| Item | Detail |
|---|---|
| Shell and glass | Shape `ProtectronHead` in `actors/protectron/protectron.nif`, upright. Loose parts, largest first: shell, glass, neck block (left out), trim |
| Insides | `actors/robot/parts/headprotectron.nif`, in bone space (X up, Y forward). Stand up with (x, y, z) → (−z, y, x). Drop `LightPlane` and groups of 4 triangles or fewer (flat effect cards) |
| Spinning parts | Weighted to `SpinBone01`/`002`/`003`; whether they can spin on a hat is untested |
| Size and place | Shell scale 0.56, middle at (0, 2.5, 2) on `basemalehead.nif`; no face vertex pokes through |
| Shoulders | `malebody.nif` shares the head's coordinates. Neutral pose needs no real cut |
| Other parts | `props/ms11powerrelaycoil.nif`, `props/vacuumtube01.nif` |

**Not checked:** head turns and animation, female body, hair, glass transparency in game (faked in the preview), the light, how the hat blocks other head gear.

### Current hat model: the T-45 helmet (installed 2026-11-29, not run in game)

- Owner tried the Creation Club tribal T-45 helmet: "fits great", with a nice collar shadow piece (copy that if needed). Chosen over the Protectron.
- That helmet is the base T-45 helmet moved onto a human head (same size; most matched points within rounding; the same for both sexes). We move the base one the same way, so nothing new is required.
- `models/writehat.py`: base `pa_t45_helmet.nif`, shifted (0, 3.67, -139.25) into head coordinates, weighted to `Head_skin`, textures unchanged, with its own black neck insert. Records: slots `0x000F0003`; lying in the world it is `GO_T45_Helmet.nif`. Name "PAX Training Helmet (test)".
- Their neck shadow piece is Creation Club geometry: if a collar is needed, make our own.
- In game (owner, 2026-11-29): looks good and drops fine; bare head visible from underneath, so it needs a collar.
- Added (not run): our own neck cover in place of the base neck insert: the base head and head-rear meshes pushed out 0.4, black flat material, original bone weights. Male and female models (`TrainingHelmet.nif`, `TrainingHelmetF.nif`).
- Seen in game (owner, 2026-11-29): the cover draws but looked pale grey: the neck insert's material file (`Materials\Shared\Black Flat.BGSM`) shines under the sky. Now the material name is dropped and smoothness and specular are 0, keeping the black textures (not run).
- Owner: this is a gimmick item, unlikely to be worn in combat; do not spend effort on how it moves.
- The dull version still showed no dark collar (owner, 2026-11-29); parked as less important. Cause not found; an unlit effect material is untried.
- Round 1 in game (owner, 2026-11-29): coil and capacitor load with their textures; owner: keep going. Round 2 (not run): the tubes, glass kept (vertex colours dropped), capacitor 25% larger.
- Round 2 in game (owner, 2026-11-29): tubes and glass look good. Round 3 (not run): the Protectron insides, no longer spinning (weighted to the head).
- Round 3 in game (owner, 2026-11-29): the lean looked off; the insides now stand upright on the centre line, the rest stays asymmetric.
- Owner asked for a sign bolted to the back (2026-11-29), from the Vault 88 construction signs 10, 3 or 9 (`dlc06vaultsignconstruct<NN>.nif`, "DLCworkshop03"). Pictures: `~/Repos/fo4-pax/work/renders/training-hat/v88_signs.png`, placement `helmet_sign_09.png` (`mockup_hat.py --helmet --sign N`). Using one makes Vault-Tec Workshop a requirement. The owner meant "Caution: Hazardous Material", which is base game (`SetDressing\Signage\SignBiohazard02`, texture `SingHazardMat01`): built as round 4, bent to the back with two bolt heads. Seen in game (owner, 2026-11-29): good, with a slight gap. The edges' rear now reaches back to the helmet (up to about 1 unit), face unchanged (not seen).
- The sign passed in game (owner, 2026-11-29).
- Round 5 passed in game (owner, 2026-11-29: "looks good"; screenshot shows the bulb glowing with a halo). The model is done.
- Round 5 (installed, not run; owner left the choices to the assistant): the light on its stalk, an unlit red effect shader for the bulb (it casts no light), and the wires in the hose's rubber, all dark.
- Owner picked the **full** set with a little asymmetry (2026-11-29); redrawn as `helmet_bolts_lopsided.png` (`mockup_hat.py --helmet --lopsided`), not yet judged. First drawn layouts: coil over each ear, two tubes and a light on the crown, loose wires; "full" adds the Protectron insides behind the light, "light" does not.

### Protectron hat test (bin-sized, seen in game 2026-11-29, replaced)

Owner's choice (2026-11-29), replacing F2's see-through hood:

- **A face that shows needs hair that shows**; a covered face may hide the hair. Not seeing the face is fine.
- The full Protectron head, opaque, scaled up so it looks a bit like a trash can on the head.

Built: scale 0.75 (was 0.56), middle at (0, 2.5, 5); shell, dome, neck block and trim in the Protectron's own textures; hair and face slots hidden (`0x000E0003`). Name "PAX Training Hat (test)". Preview: `~/Repos/fo4-pax/work/renders/training-hat/hat_bin_075.png`.

In game (owner, 2026-11-29): still a little small and rides high; bare head visible from far underneath (a collar could block it); the texture looks like a Fallout 3 Protectron.

**Idea under consideration (owner):** the Creation Club tribal power armor helmets. Installed on the Deck (`ccbgsfo4124-poweramorskin(tribalhelmets).esl`, in MO2 `overwrite`). Read offline: four wearable human helmets (T-45, T-51, T-60, X-01), male and female models, with neck and inside shadow shapes; shape `:1` of each appears to be the hanging decorations. Previews: `~/Repos/fo4-pax/work/renders/training-hat/tribal_*.png`. Using their files would make that content a requirement.

### First hood test (see-through dome, seen in game 2026-11-29, replaced)

- `fo4-pax` `models/writehat.py` writes it; `build/test/hat.sh` builds and installs MO2 mod "PAX Hat Test" (`PAXHatTest.esp`). Chemistry station, Utility, one steel: "PAX Training Hood (test)".
- Base: the flight helmet's model and records. Shell: Protectron textures, faced inside and out. Window: the flight helmet's glass material (`Materials\Armor\FlightHelmet\glass.BGEM`).
- Slots as the flight helmet's addon (hair, eyes, beard, mouth). In the world it still looks like the flight helmet.
- Offline render matches the F2 hood.
- In game (owner, 2026-11-29): loads, glass see-through, face shows; "doesn't look great", with the hair hidden. Slots then changed to 54 only.
- Other bases drawn with hair (`mockup_hat.py --bases`, `~/Repos/fo4-pax/work/renders/training-hat/hat_base_*.png`): hood, two flight helmets, hazmat helmet. Offline: hair pokes through the flight helmets and the back of the hood; the hazmat helmet holds it in but its visor is drawn solid.

## Recipe section at the bench

The owner asked for PAX recipes to sit in a `PAX` tab instead of Utility. **Built into `build/build_plugin.py` (2026-12-05, branch `feature/pax-recipe-tab`): keyword `PAXRecipeCategory`, ID `0x010008EF`, every PAX recipe uses it. Output checked (15 recipes, no duplicate IDs); not yet seen in game.** The station's menu is flat (no nesting found in the vanilla data); several tabs are the substitute if one grows. Open tests: does the tab show at all, and does it vanish while every recipe in it is hidden. Later (owner, 2026-12-05): with five or six full suits, a station of our own becomes worth considering (a copy of the chem station record with its own workbench keyword; settlement build menus are the hard part).

- `~/Repos/fo4-pax/work/backups/PAX-category.patch` targets the archived test builder. Make the change in `fo4-pax` `build/build_plugin.py` instead (it still uses `RECIPE_UTILITY`).
- Change: add a `KYWD` record with `EDID` `PAXRecipeCategory`, `CNAM` `0x00FFFFFF`, `TNAM` 9, `FULL` "PAX" (layout of vanilla `RecipeUtility` `0006980C`), and use it as each recipe's `FNAM`. The test used ID `0x010008F0`; check it is free, and that the header's next object ID is above every used ID.
