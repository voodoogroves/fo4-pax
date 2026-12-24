# PAX production spec

How any PAX suit is built. What is special about one suit is in its sheet (`docs/<folder>/sheet.md`). Each rule is marked **proven** (played or read back) or **to prove**.

## The sets

| Set | Frame | Folder and script | Editor ids |
|---|---|---|---|
| Scrappy Raider | Raider | `scrappy`, `build_plugin.py` | `PAXScrap*` and others |
| Super T-45 | T-45 | `super`, `build_plugin.py` | `PAXSuper*` |
| Cherry Bomb | T-51 | `cherrybomb` | `PAXCherryBomb*` |
| Pack Pouncer | X-01 | `bearowl` | `PAXBearOwl*` |
| Dark Whisperer | X-01 | `whisperer` | `PAXWhisp*` |
| Bulwark | T-60 | `sentry` | `PAXSentry*` |
| Berserker | T-60 | `berserker` | `PAXBerserker*` |
| Sapper | T-51 | `sapper` | `PAXSapper*` |
| Pharos | T-51 | `pharos`, no script yet | none yet |

Folders and ids keep their old names on purpose. Several sets may share a frame.

## What a suit is

1. **Six pieces**, each a copy of the vanilla frame's piece with our own model. The recipe uses up the vanilla piece. *Proven.*
2. **One clear job**, said in one line at the top of its sheet. If two suits have the same line, one of them changes.
3. **Every suit is locked.** Its mods and lining are fixed, and the workbench offers nothing to swap but paint. Every `ma_` keyword is stripped except the frame's and Material. *Proven on Cherry Bomb and others; Super T-45 is not locked yet. Scrappy also gives up paint.*
4. **Each suit chooses whether its look is fixed**, and its sheet says so. To fix it, the model names our own materials, so a vanilla paint finds nothing to change. *Proven on Cherry Bomb.*
5. **An effect sits on the piece where it makes sense** (a block effect on the blocking arm, a kill effect on the helmet). What makes a suit special goes on its torso and helmet; limbs hold ordinary mods. One thing per piece, and a thing can be several tools that serve one idea ([`balance-pass.md`](balance-pass.md)).

## The tether rule

> **Being retired for every suit (owner, 2026-12-24).** Do not add it to any suit. Only Super T-45's disguise still needs all six pieces. A suit that has it keeps it until its new layout is built, and loses it in that same change: [`balance-pass.md`](balance-pass.md).

A set's torso is its root.

| Effect | Works |
|---|---|
| Anything on the torso | Always |
| A vanilla power armor mod on its own frame and its own slot | Always, so mixing these across sets is fine |
| Everything else on a limb or helmet: moved or copied mods, regular-armor effects, our own perks and scripts | Only while that set's torso is worn |
| The very best effect of a set (Super T-45's disguise) | May need all six pieces |

Why: mixing is fun, but wearing the best arm of one set, the best leg of another and the best helmet of a third would leave no set with an identity.

### How to build it

**The concept is proven:** Super T-45 checks its whole set in play. Checking only for the torso is **proven** on Bulwark (played 2026-12-23): each torso gets a marker keyword, on the armor record itself. Copy `build/sentry.py` (`TORSO_MARKER`, `TETHERED`).

| Kind of effect | Method | State |
|---|---|---|
| Runs a script (taunt, pulse, roar, war cry) | The script checks for the torso's marker when it is triggered | **Proven** on Bulwark's taunt, counted by a test message: 6 of the 6 enemies fighting someone else switched to the wearer, and with the torso off nothing was pulled |
| Changes something for as long as it is worn (pacify chance) | The script must also notice the torso going on or off, not only its own piece | First built on the Whisperer's right arm |
| No script (Braced, Dense, Padded, Pneumatic, Strength, servos) | An effect on the piece's worn enchantment with a `WornHasKeyword` condition | **Proven** on Bulwark's Braced, Pneumatic and Padded: on, off and on again with the torso |
| Needs all six pieces | Super T-45's method: each piece counts itself in a global, and a script adds the ability at six | **Proven** in play. Save and reload with all six on is not checked |

- **Fallback** if the condition fails: use Super T-45's method with the torso, a script that adds and removes the effect.
- A mod's own properties cannot carry a condition. The linings that hold Dense, Braced, Padded or Pneumatic today have to give that part up to the worn enchantment, and keep only the name keyword. Braced also writes 15 straight onto the mod besides the 25 in its enchantment; move both, as one effect of 40.
- An armor piece has one worn enchantment, so all its effects share it.
- Copied vanilla effects have read 0 in game before. Read the value in game, not only the record.

## Numbers

- **Balance is one call per suit**, recorded in its sheet. Role guides the lining but does not decide it.
- Per piece, a lining adds the same to damage and energy resistance: B +20, C +40, D +60, F +100.
- Baseline for comparison: Hydraulic Hands gives 50 / 50 alone (`fo4-survival-dr-er-benchmarks`).
- Power on top of what the game offers has a cost: a slot given up, or something rare in the recipe.
- A flat resistance boost on a front-line suit does almost nothing. By the damage formula, +50 on Bulwark's 1,580 is about 1% less damage.

## Recipes

- On the PAX tab at the chemistry station.
- Cost: the vanilla piece, plus the vanilla recipes of its lining and mods, plus something that fits the theme.
- At most two perk checks; the screen shows only two.

## Text

- Every set has `docs/<folder>/text.md`: names, descriptions, recipe text and a plain `abilities` line per piece. **The owner edits it.** The build reads it (`build/settext.py`) and stops on a missing or misspelled line. *Proven: the plugin came out the same after the move.*
- `abilities` lines do not show in the game. When the owner changes one, the next session on that set updates the sheet and the code to match, and asks if the change breaks a rule here.
- `build/text-quick.sh` rebuilds only the words and installs them.
- No effect says "Needs the `<set>` torso" any more; take that line out with the tether.

## Records

- Suits go straight into the main PAX plugin, one id block each, reserved in `build/MAP.md` before work starts.
- Ids are never reused or renumbered, even when an effect is dropped.
- No vanilla record is overridden, and F4SE is not required.
- Base game, all DLC, no Creation Club master.

## Done means

- [ ] Built by `build/build.sh`, and the build checks pass
- [ ] Played on a clean save with newly crafted pieces, in the one check session ([`play-session.md`](play-session.md))
- [ ] Every recipe crafted once in game, in that same session
- [ ] The old torso tether is gone: every effect works without the set's torso (except Super T-45's disguise)
- [ ] If the look is fixed, a vanilla paint does not change it
- [ ] First-person arms looked at
- [ ] Frame rate acceptable on the Deck
- [ ] On-screen test messages off
- [ ] Text reads well in game and says what the piece does
- [ ] Sheet matches what was built

## Build checks

Neither exists yet:

- Fail when a special effect is on a limb, or a moved mod is off its home slot, and it is not a listed exception.
- Fail on a duplicate id, or an id outside its set's block.

## Models

- Mock up first; the owner adjusts the picture; then one object per in-game round.
- **Round parts stay round.** Move, rotate and scale by one number. To make a pipe longer, rebuild it along a longer center line; never stretch its points.
- After two failed tries at the same thing, change the method.

## Decided against

- A separate test mod for a new suit.
- Leaving mod slots open on a suit.
- Matching linings between two suits that share a frame.
- A flat resistance boost as the reward for a taunt or a kill (Bulwark, Berserker).
- Repairing armor health from a script: it needs F4SE.
- A helmet lamp that switches effects on and off: the game gives no way to read it.
- Stealth Boy, longer pacify range and a Charisma bonus on the Whisperer.
