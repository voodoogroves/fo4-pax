# PAX production spec

How any PAX suit is built. What is special about one suit is in its sheet (`docs/<folder>/sheet.md`). Lines are marked **proven** (played or read back) or **to prove**.

## Rules and guidelines

Owner, 2026-12-30. The test: what happens if we ignore it?

- **A rule:** something breaks (the game, a save, crafted pieces, another mod, someone's work). If an idea needs to break one, stop and talk about it.
- **A guideline:** the suit only plays, looks or feels different. **The owner's newest word wins:** go with it, say in one line what it replaces, and update the pages it touches. It is not a conflict.
- **Not sure which, or confused:** talk about it with the owner.
- **A warning says how sure it is:** "breaks" (seen in game or read in the files), "might" (a guess), or "differs from before" (only a note).

**The rules:**

1. Everything under "Records" below: ids, id blocks, no vanilla overrides, no F4SE, content we use is listed as a requirement.
2. The words in `text.md` are the owner's. Do not rewrite them unasked.
3. Workspace rules (Rhodes `CLAUDE.md` and `docs/decisions.md`), such as never committing to `main`.

**Everything else here is a guideline,** and so are the [balance pass](balance-pass.md) (home slots, one thing per piece, what stacks, repeating a training), the sheets and the lines in [`decisions.md`](decisions.md), unless one says that something breaks. A "locked" suit is a guideline too. What is written about how the game behaves is neither: it is a finding, and only a new test changes it.

## The sets

| Set | Frame | Folder and script | Editor ids |
|---|---|---|---|
| Scrappy Raider | Raider | `scrappy`, `build_plugin.py` | `PAXScrap*` and others |
| Big Brother | T-45 | `super`, `supert45.py` | `PAXSuper*` |
| Cherry Bomb | T-51 | `cherrybomb` | `PAXCherryBomb*` |
| Pack Pouncer | X-01 | `bearowl` | `PAXBearOwl*` |
| Black Goat (was Dark Whisperer) | X-01 | `whisperer` | `PAXWhisp*` |
| Bulwark | T-60 | `sentry` | `PAXSentry*` |
| Berserker | T-60 | `berserker` | `PAXBerserker*` |
| Sapper | T-45 | `sapper` | `PAXSapper*` |
| Pharos | T-51 | `pharos` | `PAXPharos*` |

Folders and ids keep their old names on purpose. Several sets may share a frame.

## What a suit is

1. **Six pieces**, each a copy of the vanilla frame's piece with our own model. The recipe uses up the vanilla piece. *Proven.*
2. **One clear job**, said in one line at the top of its sheet. If two suits have the same line, one of them changes.
3. **Every suit is locked.** Its mods, lining and material are fixed, and the workbench offers nothing to swap, paint included (owner, 2026-12-26). Every `ma_` keyword is stripped, Material too. *Mods and lining proven on Cherry Bomb and others; the material and the closed paint slot are built, not played.*
   - **The material is an effect, not a look:** our own copy of a vanilla paint's effect, with no material swap and no name word, in place of `PA_Material_Null`. `build/materials.py` does it for every suit at the end of the build. Raider armor has no paint slot, so Scrappy's is written on its health. Each suit has its own; which one is in its sheet. Six-piece paints need the full set, as in vanilla.
4. **Each suit chooses whether its look is fixed**, and its sheet says so. To fix it, the model names our own materials, so a vanilla paint finds nothing to change. *Proven on Cherry Bomb.*
5. **An effect sits on the piece where it makes sense** (a block effect on the blocking arm, a kill effect on the helmet). What makes a suit special goes on its torso and helmet; limbs hold ordinary mods. One thing per piece, and a thing can be several tools that serve one idea ([`balance-pass.md`](balance-pass.md)).

## No tether

**Dropped for every suit (owner, 2026-12-24).** Effects work without the set's torso. Only Big Brother's disguise needs all six pieces: each piece counts itself in a global (**proven**), and the helmet's script adds the ability at six (**to prove**; so is save and reload with all six on). It is out of Bulwark and Berserker. The old rule and how it was built: [`handoff-log.md`](handoff-log.md), 2026-12-24.

## Records of worn effects

- An armor piece has one worn enchantment, so all its effects share it. A mod's own properties cannot carry a condition.
- Vanilla's Braced holds two numbers: 25 in its enchantment and 15 written straight on the mod. Worn on Bulwark's arm with both, the stat reads 15 (`ArmorBlockPercent`, 2026-12-24).
- Copied vanilla effects have read 0 in game before. Read the value in game, not only the record.

## Numbers

- **Balance is one call per suit**, recorded in its sheet. Role guides the lining but does not decide it.
- Per piece, a lining adds the same to damage and energy resistance: B +20, C +40, D +60, F +100.
- Baseline for comparison: Hydraulic Hands gives 50 / 50 alone (`fo4-survival-dr-er-benchmarks`).
- Power on top of what the game offers has a cost: a slot given up, or something rare in the recipe.
- A flat resistance boost on a front-line suit does almost nothing. By the damage formula, +50 on Bulwark's 1,580 is about 1% less damage.

## Recipes

- On the PAX tab at the chemistry station.
- **Aegis and Kaiju are single sets: players never craft them** (owner, 2026-12-27). Their recipes stay for testing, hidden unless the console sets `PAXShowSingleSets` to 1. *Built, not played.*
- **Repairs cost what the base piece costs** (a T-51 suit repairs like a T-51). Every piece has a copy of its vanilla piece's repair recipe (`repairs` in `build/build_plugin.py`). *Read back for all 66 pieces, 2026-12-27.*
- Cost: the vanilla piece, plus the vanilla recipes of its lining and mods, plus something that fits the theme.
- At most two perk checks; the screen shows only two.

## Text

- Every set has `docs/<folder>/text.md`: names, descriptions, recipe text and a plain `abilities` line per piece. **The owner edits it.** The build reads it (`build/settext.py`) and stops on a missing or misspelled line. *Proven: the plugin came out the same after the move.*
- **Every piece is named `<Set> <Piece>`** (owner asked for one style, 2026-12-27): "Bulwark Torso", "Cherry Bomb Left Arm". Capitals on each word, no frame, no adjective from a built-in mod (`mod_words=False` in `naming()`).
- `abilities` lines do not show in the game. When the owner changes one, the next session on that set updates the sheet and the code to match, and says which guideline it changes. It asks first only if the change breaks a rule.
- `build/text-quick.sh` rebuilds only the words and installs them.
- No effect says "Needs the `<set>` torso" any more; take that line out with the tether.

## Records

- Suits go straight into the main PAX plugin, one id block each, reserved in `build/MAP.md` before work starts.
- Ids are never reused or renumbered, even when an effect is dropped.
- No vanilla record is overridden, and F4SE is not required.
- Base game, all DLC, and Creation Club content where a suit uses it (owner, 2026-12-24). A pack we use is a requirement: list it in [`compatibility.md`](compatibility.md).

## Done means

- [ ] Built by `build/build.sh`, and the build checks pass
- [ ] Played on a clean save with newly crafted pieces, in the one check session ([`play-session.md`](play-session.md))
- [ ] Every recipe crafted once in game, in that same session
- [ ] The old torso tether is gone: every effect works without the set's torso (except Big Brother's disguise)
- [ ] The material's effect works, and the workbench offers no paint
- [ ] First-person arms looked at
- [ ] Frame rate acceptable on the Deck
- [ ] On-screen test messages off
- [ ] Text reads well in game and says what the piece does
- [ ] Sheet matches what was built

## Build checks

- Fail on a duplicate id, or an id outside its set's block (a rule). **Built 2026-12-31** (`build/ids.py`), and seen to fail on all three kinds.
- Not built: list, without failing, a special effect on a limb or a moved mod off its home slot (guidelines).

## Models

- Mock up first; the owner adjusts the picture; then one object per in-game round.
- **Round parts stay round.** Move, rotate and scale by one number. To make a pipe longer, rebuild it along a longer center line; never stretch its points.
- After two failed tries at the same thing, change the method.
- **A helmet you can see into shows the wearer's own head, hair and all** (Cherry Bomb's bowl, Pharos's grille; `HELMET_SLOTS` in `build/cherrybomb.py`; both played). If hair pokes through somewhere and we do not want it, a hat or cowl like the Brotherhood's could go under the helmet. Later, and only if needed: the owner would rather not (2026-12-25).

## Decided against

- A separate test mod for a new suit.
- Leaving mod slots open on a suit.
- Matching linings between two suits that share a frame.
- A flat resistance boost as the reward for a taunt or a kill (Bulwark, Berserker).
- Repairing armor health from a script: it needs F4SE.
- A helmet lamp that switches effects on and off: the game gives no way to read it.
- Stealth Boy, longer pacify range and a Charisma bonus on the Whisperer.
