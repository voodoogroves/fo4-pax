# Handoff log: pax

History, newest first. **Not the current state**: read [`handoff.md`](handoff.md) for that. When a handoff is rewritten, the entries it no longer needs move here, dated, at the top. Nothing here is deleted; git history has the rest.

## 2026-12-31: second-look moves, the punch list and the release checks

- **Moves (owner), built and installed, not played:** PR #222 and #227. What each piece does now is in the sheets.
- Another session's build from `main` took the moves out of the game for an evening, because they were not merged yet. Merge before another session installs.
- **Desk checks (PR #228):** the id check on every build, `build/needs.py`, and a full `build.sh` run that matches the installed mod.
- `.pex` files from two compiles of the same source differ in bytes (time, path, order), so comparing them byte for byte proves nothing.
- Scrappy's two right-hand guns are Creation Club models inside our file. The owner keeps them and requires the pack. Not found: Nexus's rule on that; check before uploading.

## 2026-12-31: the old "Next" list

Moved out of `handoff.md` when the punch list took over.

**What is left for 1.0, besides words and pictures: [`punch-list.md`](punch-list.md)** (2026-12-31). It wins over the list below.

1. **Bulwark:** the test launch on its new layout ([handoff](sentry/handoff.md)). The cold read is still owed.
2. **One test launch for the open questions** (proposed), all together: Kinetic Dynamo and Medic Pump from a leg, healing allies nearby, and whatever else in the [balance pass](balance-pass.md) test list the built suits need.
3. **The second look, one suit a session** ([`second-look.md`](second-look.md)): Scrappy Raider, Pharos, Dark Whisperer, Pack Pouncer, Sapper. The first reshaping of all nine is built and in `main`.
4. **Materials:** built 2026-12-26 for all nine suits (`build/materials.py`), not played; their checks are in the check session.
5. Sapper: rebuilt on a T-45, to be played ([handoff](sapper/handoff.md)). Pharos: only the words are left ([handoff](pharos/handoff.md)).
6. **Tapes and training** are in `main` and played (owner, 2026-12-28): ten tapes in the world, every spot checked ([tape plan](collection/tape-plan.md)), in hazard orange and bone; **nine trainings, the list for release** (owner, 2026-12-31; [`roadmap.md`](roadmap.md)), paid with Peace Dividends ([points](perks/points.md)). Not played: Blast Drill, Stability Compensators, Looming Presence's price of two, and the Nuka mixer. Left: the words, in a session of their own ([tapes](tapes/text.md), [training](training/text.md)).
7. **The one check session:** [`play-session.md`](play-session.md). All nine suits can be checked.
8. **The scavenger hunt:** in PAX with Pax's Place, played ([handoff](hunt/handoff.md)). PAX2 is no longer free for tests.

## 2026-12-31: three trainings in a day

At Ease, Fine Manipulation and Force Entry, from test to played (PRs #223 to #225), and Looming Presence went to two dividends. What was tried on the way:

- Human animations at the benches: they work, but the shoulders fly off. Power armor folders under the crafting behavior: refused. Power armor folders with their own behavior: good.
- Remembering whether you came in in first person: dropped for always leaving in first, because of low ceilings. The first version left the player in third person, perhaps an old ability kept by the save; waiting for the player to stand and forcing it twice works.
- Force Entry first cost 40, 55 and 70 AP, half with Basher 4, and left Novice locks out. Now a flat 40 (the ranks are already the price) and Novice is in.

## 2026-12-31: Sapper as a T-51, before he became a T-45

Replaced by the bomb disposal suit ([`sapper/sheet.md`](sapper/sheet.md)). The T-51 models are still written by `models/writesapper.py` and `models/writesappersuit.py` (other suits borrow from both); its records are in git, `build/sapper.py` before this date. What his handoff and sheet said until then, whole:

**The handoff**

**2026-12-30: a rebuild on a T-45 is being drafted ([`../second-look.md`](second-look.md), "Sapper"). Do not polish today's suit until the owner settles it. First step: the grenade test there.**

**2026-12-31: that test is played and passed,** but Catch is set aside: the right arm now protects friends from explosions (results and plan in the second look). That works on a living settler (`build/test/blanket.sh`; still in the installed PAX, `--remove` takes it out). The T-45 layout is settled. Look: olive body, khaki quilted pads strapped over the armor; mockup `models/mockup_sapper45.py`, pictures `work/renders/sapper/t45_c_views.png` and `t45_c.png`, waiting for the owner's yes. Material: Titanium Plating proposed (Explosive Shielding turned down). Branch `feature/sapper-second-look`, worktree `work/wt-sapper`; `build/test/catch.sh`, script `papyrus/PAX/CatchTest.psc`. Console: `cgf "PAX:CatchTest.Go"` (three thrown frags) and `cgf "PAX:CatchTest.Blast"` (a frag at the feet).

Phase: Prototype
Updated: 2026-12-27. Branch `feature/sapper-dressing`, worktree `work/wt-sapper`; models installed; round 1 played, round 2 not. Everything before it is in `main` (PRs #120 to #123, #131).

- **New (owner's three tweaks):** chest pouches back at the bottom right with the logo in sight (the holotape will be near the Railroad, so it is no surprise); the lamp off the helmet and on the front of the right shoulder; a belt with three bags. Forearms and legs unchanged. Played and good (owner, 2026-12-27).
- **Round 2, not played:** the lamp sunk 2 deeper; the satchel moved from the round valve on the back, which turns when you get in, to the right back tank.
- **How the lamp moves:** the helmet's `p-Headlamp` point hangs on `R_Pauldron` (`shoulder_lamp`, `LAMP`), as Aegis's hangs on the chest. The helmet's model never had that bone, so it is added, and a leather band uses it. **Works in game** (owner, 2026-12-27).
- The lamp belongs to the helmet: no helmet, no lamp.

- **Played and good (owner):** Handy, +25% damage on every tool tried; the sight's glow (look 2), and cars light up; the sight at 100 m (cars, a tank and a trap bomb in Sanctuary all light up); the whole fit (before this round); the Railroad material's +1 Perception.
- Longer throws are dropped ([`notes.md`](sapper/notes.md) says why).
- Quick rebuild: `build/sapper-quick.sh`. Records: `build/sapper.py`. Models: `models/writesappersuit.py`; every strapped part is one line in `kit`.
- Pictures: `work/renders/sapper/suit_10.png` (whole suit, before the pouches moved), `suit_11_chest.png` (pouches over the logo), `suit_14.png` and `suit_14_close.png` (now).

### Left to check
Round 2 above, in the [sheet](sapper/sheet.md)'s checklist. Look only if something seems off: Dense, Optimized Bracers, Calibrated Shocks and stagger (the same as on other suits).

### Open for the owner
- Should cars light up? A street has many.
- The words in [`text.md`](sapper/text.md) are a first draft.

Pieces made before 2026-12-26 keep, or lose, their old effect: craft new ones. New ids: next free in Sapper's block is `0x03000A00`.

**The sheet**

**Job:** see what will blow up, set it off from far away, and shrug off the blast.
**Frame:** T-51. **State:** all six pieces built; Handy, the sight, the first fit and the material played and good (2026-12-26); the pouches and the lamp on the shoulder played and good (2026-12-27); the satchel's new place and the lamp sunk deeper are not played.
**Look:** the game's black Railroad paint, fixed (the models name it, so no other paint changes it). Tidy, strapped-on tools, not junk. One Mr. Handy arm over the left shoulder. A bomb-suit neck guard. Tools on a limb lie along its bone (owner, 2026-12-26).

| Piece | Effect | Look |
|---|---|---|
| Torso | **Handy:** tools hit harder | Mr. Handy arm, heavy combat armor's neck protector, two pouches at the bottom of the chest plate on the wearer's right, the Railroad's logo in sight (owner, 2026-12-27); a leather belt with a flat ammo bag, a medium and a small pouch; a satchel on end, strapped to the wearer's right back tank (never over the round valve in the middle of the back: it turns when you get in; owner, 2026-12-27); two small fire extinguishers strapped across the lower back |
| Helmet | **Hazard sight:** things that explode light up | The Railway Rifle's reflex sight over the right eye; the headlamp sits sunk into the front of the right shoulder (owner: off the helmet, 2026-12-27) |
| Left arm | Dense: explosions hurt less | Screwdriver and wire cutters (the smithing tongs, made small; the game has no cutters), strapped down |
| Right arm | Optimized Bracers: power attacks cost fewer Action Points | Wrench, strapped down |
| Left leg | Calibrated Shocks: carry more | Operator sledgehammer between the front and side of the thigh, pouch on the calf |
| Right leg | Stagger reduction (Berserker's, a right leg too) | Operator wrench between the front and side of the thigh, pouch on the calf |

**Numbers:** all starting guesses. Lining C on every piece. Tools +25% damage. Sight 7000 units (about 100 m; 2000 was too short in play), at most 40 things lit, nearest 21 m first, looks again every 2 s.
**Tools:** Pipe Wrench, Tire Iron, Lead Pipe, Sledgehammer (the Pack's too), Anchor Hammer, Railway Rifle; the Creation Club Nail Gun and Saw Blade Launcher if that pack is installed (it is not required).
**Lit up:** armed mines, trap bombs, gas, oxygen and fuel tanks, cars: 99 records from the base game and Nuka-World.
**Recipes:** the T-51 piece, Lining C and the mods' vanilla recipes, and materials for the tools the piece wears. The torso also asks for 3 fragmentation grenades.

**Material:** Railroad: +1 Perception, needs all six pieces on.

Why: the T-51 was picked because only it has this paint. Explosive Shielding was the other choice; the planned Dense arm already covers blasts (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_T51_Material_Railroad` `0x0023AB91`. Built 2026-12-26 (`build/materials.py`, `0x03000B67`), played and working the same day.

**Note, 2026-12-30:** maybe a larger rebuild; nothing decided: [`../second-look.md`](second-look.md).

### Gaps
1. Not everything is played; what is left is in [`handoff.md`](sapper/handoff.md).
2. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

### Play checklist
- [x] The material works: +1 Perception, needs all six pieces on
- [x] The lamp on the right shoulder works
- [x] The pouches look good
- [ ] The lamp, sunk 2 deeper, no longer sticks out and still lights ahead
- [ ] The satchel is clear of the valve, the hand and the Handy arm when getting in and out
- [ ] The workbench offers nothing to swap, paint included

### Open
- Should cars light up? A street has many.

Notes: [`notes.md`](sapper/notes.md). Text: [`text.md`](sapper/text.md).

## 2026-12-30: Pharos before his second look

Replaced the same day by a lamp beside the canister, chest lamps, a Stimpak flash, a reload arm and a marking arm ([`pharos/sheet.md`](pharos/sheet.md)). Until then:

- **Done enough as a prototype (owner, 2026-12-25).** All six pieces are in PAX; the look and every effect were played and work: beacon light, flicker and +50 for friends, flash, Medic Pump, Recon Sensors, Perception, carry weight, the head and hair in the helmet. The light gives you away when you sneak, which is the suit's cost.

## 2026-12-30: Scrappy Raider, what the handoff said before the second look

- **State:** the new layout in [`sheet.md`](scrappy/sheet.md) is built and installed. **Played and working (2026-12-24):** the shotguns on a block and on a gun bash. The rest is not played. Models and look did not change.
- **Files:** `build/build_plugin.py` (`SLOT`, `HIDDEN`, `BUNDLE`), `models/writeleg.py`, `papyrus/PAX/TorsoVolley.psc` (on `Defend.psc`)
- **What it should be:** [`sheet.md`](scrappy/sheet.md).

**Next, then:**
**No launch per change:** the checks are on the list in [`../play-session.md`](play-session.md).

1. The sheet's play checklist, in the one check session.
2. The descriptions in [`text.md`](scrappy/text.md) are drafts for the owner.
3. Ask the owner about recipe perks (sheet, "Open").

**Know first, then:**
- **Take the old pieces off before loading this build, then craft new ones on a clean save.**
- Backup from before: `work/backups/PAX-before-scrappy-new-layout.esp`.

## 2026-12-26: Sapper, Handy settled, pouches moved, longer sight (PR #131)
Played by the owner. The longer throws worked but the aiming arc did not follow, so they are out. Tool damage works on the Pipe Wrench, both Sledgehammers (the Pack's is a record of its own and was added), the Saw Blade Launcher (97 to 121) and the Nail Gun (11 to 13), which proves `IsInList` with a list a script fills. The chest pouches moved from the wearer's right to the middle, over the logo: approved. Cars light up; the sight went from 28 m to 100 m, near things first: fine in play. The rest of the fit and the material's +1 Perception: good.

## 2026-12-26: Sapper, look round 3
From the first play: pouches were upside down and floating, tools not flat and not held by anything, thigh tools too far round, the blowtorch strange, the sight's look 2 best. `put` in `models/writesappersuit.py` now tilts a part to the armor's slope, and `strap` makes leather bands.

## 2026-12-26: Sapper, two abilities changed (owner)
Right arm: Optimized Bracers (was plain). Left leg: Calibrated Shocks instead of Kinetic Dynamo. Not played.

## 2026-12-26: Sapper, look round 2
From the owner's look at `suit_3.png`: tools follow the bones, thigh tools moved from the front to the outside, a small fire extinguisher, chest pouches, wire cutters. PR #120 (the first build) merged first.

## 2026-12-26: Sapper, the first whole build
The older sheet (tethered ideas from 2026-12-13) was replaced by the balance pass's layout. Five new pieces, the neck guard, Handy and the hazard sight built and installed in one go; not played.

## 2026-12-25: Pharos, played and done enough as a prototype

What its handoff said through the rounds of fixes. The hair in the helmet was played after this was written: "hair looks good" (owner).

- **All six real pieces are in PAX and were played 2026-12-25.** They load, the paint shows, the lantern glows. The owner had five notes on the look (below) and none on the paint. Quick rebuild: `build/pharos-quick.sh`.
- **Round 1 of fixes, played 2026-12-25:** the running lights "look good" (owner).
- **Round 2, played 2026-12-25:** "light 360 looks good now" (owner). The light had been cut in half by the flashlight's mask (`notes.md`).
- **Round 3, the legs, and the arms' scopes: played 2026-12-25,** "leg and arm look good" (owner). Pictures: `work/renders/pharos/real/r3_*.png`. All in `models/mockup_pharoslegs.py`.
  - Left: the small pipe moved off a plate seam to the plain plate in front of the big one (`SMALL_PIPE`).
  - Right: anchor and buoy lie against the leg, their lines hooked over the top turn and dropping straight to them (`rest`). The anchor's inner hooks go into the armor on purpose.
- **Played earlier as stand-ins, and working:** the flash (enemies stagger, settlers ignore it), Recon Sensors from the arm.
- **Mechanics played 2026-12-25 and working (owner):** the right arm's Perception, the legs' carry weight, the flash, Medic Pump.
- **The beacon's boost works (played 2026-12-25):** a friend read 1 damage resistance without it, 51 lit and 51 after the next round.
- **The head in the helmet:** the T-51's slots hid it; the helmet has its own addon now (`HELMET_SLOTS` in `build/pharos.py`). Played 2026-12-25: the face shows, but bald, because the hair was still hidden. Now the same slots as Cherry Bomb's bowl, hair free: installed, not played.
- **Sneaking (owner, played 2026-12-25):** "you can crouch but there is no hiding - they find you near instantly". The light is the suit's cost, as planned; no penalty of our own needed.
- **Flicker: played 2026-12-25,** "light looks good" (owner). The lantern's flame and halo (`flicker` in `models/writepharos.py`: `FLICKER_LOW`, `FLICKER_TIME`) and the light it casts (`FLICKER` in `build/pharos.py`). Each runs on its own, so they do not dip together.
- `Testing` is on in all three scripts.

## 2026-12-25: Pharos, from stand-ins to real pieces

What its handoff said before the six real pieces were built. `build/test/flash.sh` and `build_flash.py`, named here, are gone; ids `0x02000A2E`, `0x02000A37` and `0x02000A38` (the second torso length) are retired.

- **Built as a test, played 2026-12-23:** the beacon: a wide amber light, and a pole with a lantern housing and flame behind the head. No crash. MO2 mod **"PAX Wide Lamp Test"**; tick only that one. Built by `build/test/widelamp.sh`.
- **Mockups only:** scopes on both forearms (`models/mockup_pharossights.py`); rope, anchor and buoy on the right leg, pipes on the left (`models/mockup_pharoslegs.py`); the whole suit (`models/mockup_pharosfull.py`, picture in `work/renders/pharos/pharos_full2.png`).
- **Flash and Recon Sensors: played 2026-12-25, both work.** Enemies stagger, settlers ignore it, and the version without the electricity "looks good" (owner). Recon Sensors mark enemies from the arm. In PAX itself (`build/test/flash.sh`; `--remove` takes it out, and any normal PAX build drops it). Stand-ins, 1 steel each on the PAX tab: Pharos Torso (flash), Pharos Left Arm (Recon Sensors) and, in round 2, Pharos Helmet. Records in `build/pharos.py`, scripts `PharosFlash` and `PharosFlashHit` (`Testing` is on). Ids `0x02000A20` to `0x02000A2E` and `0x02000A30` to `0x02000A38`.
- **Beacon: round 2 played 2026-12-25.** Our own light works and lights the area, with nothing vanilla overridden. The glow slid out of the lantern as the head turned, and the leaning beacon hung in front of the launchers.
- **Beacon: round 3 built and installed 2026-12-25, not played.** The beacon stands upright. No glow disc on the light (the lantern has its own glow, on the torso), and the light sits above the neck. Two torsos to compare: Pharos Torso (full launch tubes) and Pharos Torso Short (tubes cut to 45%, beacon 8 lower; assistant's pick). Pictures: `work/renders/pharos/beacon/`.
- **No real armor pieces yet.**

## 2026-12-25: Pharos goes back to Concept

The owner said it is still a concept, and its effects were agreed again ([`pharos/sheet.md`](pharos/sheet.md)). Its handoff said Prototype, with these next steps: ask what the beacon test showed; color (bronze and verdigris), then the flicker; the real helmet and torso as their own pieces. Dropped from the sheet: slow healing, courage and a little protection from the torso, a volley on block, a helmet that marks enemies, a right arm that calms weak enemies, and the tether. Dropped from the balance pass: plain arms and left leg, Medic Pump on the right leg.

## 2026-12-24: Scrappy Raider's old form, replaced

Built and played until the new layout: Rusty Knuckles as a second mod on the right arm, a hidden perk on the left arm (punches ignore 10% armor, `brick_effects` in `build_plugin.py`), Optimized Bracers on the helmet. Retired ids: `0x020008C1`, `0x02000894` to `0x02000896`, `0x02000951` to `0x02000954`.

## 2026-12-24: Dark Whisperer's old form, replaced

Built and played until the new layout: the frenzy pulse and the aura on the left arm, +10 to the chance to pacify on the right arm, Emergency Protocols whole (with +25 speed) and slowed time on the torso, the fear roar on the helmet. The owner signed it off on 2026-12-17. Both cooldowns compared clock times and could stick after a relaunch. Retired ids: `0x02000982`, `0x02000984`, `0x02000988`, `0x02000989`.

## 2026-12-24: Pack Pouncer's old form, replaced

Built and played until the new layout: Kinetic Dynamo and a jetpack on the torso, Hydraulic Bracers on both arms with a hidden second mod (Rusty Knuckles right, Optimized Bracers left), Explosive Vent on both legs, Detect Life on the helmet. The jetpack flew, flamed and smoked from a worn enchantment (`locked_enchantment` with mod `0x18357C`). Retired ids: `0x0200093F`, `0x02000940`, `0x02000942`, `0x02000943`, `0x02000950`.

## 2026-12-24: Super T-45's old form, replaced

Built and played until the new layout: +1 Strength on all six pieces (17 in the suit), Lining A with open mod slots, and a shield perk on the left arm (while blocking, explosions x0.5 and all damage x0.8). The perk took a grenade to 0. Every piece's script could add and remove the disguise; now only the helmet's does. The records were in `build_plugin.py` (`SUPER_PIECES`), now `supert45.py`. Retired ids: `0x020008D3`, `0x020008D4`.

## 2026-12-24: the tether rule, retired

Moved word for word from `production-spec.md`. **No longer a rule**; kept because the method is proven.

### The tether rule

> **Being retired for every suit (owner, 2026-12-24).** Do not add it to any suit. Only Super T-45's disguise still needs all six pieces. A suit that has it keeps it until its new layout is built, and loses it in that same change: [`balance-pass.md`](balance-pass.md).

A set's torso is its root.

| Effect | Works |
|---|---|
| Anything on the torso | Always |
| A vanilla power armor mod on its own frame and its own slot | Always, so mixing these across sets is fine |
| Everything else on a limb or helmet: moved or copied mods, regular-armor effects, our own perks and scripts | Only while that set's torso is worn |
| The very best effect of a set (Super T-45's disguise) | May need all six pieces |

Why: mixing is fun, but wearing the best arm of one set, the best leg of another and the best helmet of a third would leave no set with an identity.

#### How to build it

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

## 2026-12-24: Berserker finished and merged

Played: war cry pulled 2 of 2 enemies fighting someone else; torso off and gun kills do nothing; a second kill keeps the boost. The first +10% (vanilla `FortifyMeleeDamage`) did nothing, so it became a timed perk, which shows in the Pip-Boy. The legs' tether was proven with Dense and Padded, then the owner moved Dense to the torso and put Pneumatic on both legs, as Bulwark: both suits pull enemies, and a melee one must not be staggered. Dense's perk stuck in the test save after the change; on a clean save it reads 1 with the torso and 0 without. Names lost the built-in mods' words. `docs/suits.md` added. PR #83.

## 2026-12-23: Berserker tethered to its torso

Built, installed and read back from the plugin; not played. The +100 DR and the on-screen test messages are gone. The war cry checks for the torso at each melee kill, and Dense and Padded moved from the leg linings to worn enchantments with a torso condition. The war cry's 3 s cooldown went too, under the 2026-12-23 decision that taunts pulling enemies onto the wearer have none; it had the same relaunch bug as Bulwark's. Also fixed: all six pieces declared more keywords than they held.

## 2026-12-23: the taunt proven, cooldown removed

The test message showed the cooldown was broken across game launches ("cooling down 800 seconds"), which is why the earlier tests were unclear. The cooldown was removed (the owner's call). First block after that: 11 in range, 6 on others, 6 switched to the wearer; torso off: "no torso". The message is out again.

## 2026-12-23: the taunt is not proven after all

Correction to the entry below. The owner tested again and could not say whether the taunt pulled the enemies or they turned because Codsworth got hurt. The taunt's script check goes back to "to prove" and a temporary message was added. Braced, Pneumatic and Padded stand: they were read as numbers.

## 2026-12-23: Bulwark tethered to its torso

The +50 / +50 on the block taunt is gone (spell `0x020009B1` retired). The torso carries a marker keyword; the taunt's script checks for it at each block, and Braced, both Pneumatic legs and Padded moved from the lining mods to worn enchantments with a `WornHasKeyword` condition. Played by the owner the same day: the taunt pulls with the torso on and pulls nobody with it off, and all three effects follow the torso. Not reported: whether resistance stays flat on a block. PR #80.

## 2026-12-23: a text file for every set

Scrappy, Super T-45, Cherry Bomb and Sapper had their words in the code; now all nine sets have a `text.md` with an `abilities` line per piece, read by `build/settext.py`. The plugin before and after was compared: the same, except five hidden Super T-45 effect names that had used the wrong word. Built and installed 2026-12-23; not looked at in game.

## 2026-12-23: the reset

The handoff and roadmap were rewritten, and the production spec and a sheet per set were written fresh. Set detail from the roadmap went to each set's `notes.md`. The unverified concept spec and five replaced decisions went to Alexandria `historical/pax/`. Sapper's stretched leg pipe was scrapped, so its task note `sapper/pipe-fix.md` was deleted. Links below may point at files that are gone.

Below, as they stood: the whole old handoff, then the rest of the old roadmap.

### Old handoff

### Handoff: pax

Current state only. History is in [`handoff-log.md`](handoff-log.md): when you rewrite this file, move anything no longer current there (dated, at the top) rather than deleting it. Keep this file under about 60 lines.

Updated: 2026-12-23 (Pharos beacon built and played as a test).

#### Start here

**Do first (2026-12-23):** [`split-handoffs.md`](split-handoffs.md), then [`sapper/pipe-fix.md`](sapper/pipe-fix.md) in a fresh session.

1. Context prep: `python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-pax`, read the "Read now" docs.
2. This file, then the area notes for the task (table below).
3. **Before reading code, read [`build/MAP.md`](../build/MAP.md)**: which script makes what, where the records are, the next free id.

#### State

- **In `main`, built by `build/build.sh`, played:** the Scrappy Raider set (six pieces) and the Super T45 set (six pieces, the shield, +1 Strength each, the full-set disguise). Recipes sit on their own **PAX** tab at the chemistry station (keyword `0x010008EF`).
- **Proven in test mods, not in PAX yet:** the discovery mechanism (a picked-up tape sets a global that unlocks recipes; passed 2026-11-29) and the training helmet's model (`PAX Hat Test`, passed 2026-11-29).
- **Scrappy lock pass, Sapper torso, Pack Pouncer, Cherry Bomb, Dark Whisperer:** all built, played and in main PAX (Sapper torso only; its other five pieces not built). Full text of each entry: [`handoff-log.md`](handoff-log.md), 2026-12-18. Notes: `cherrybomb/`, `bearowl/`, `whisperer/`, `sets/`. Unchecked from the Scrappy lock pass: no slots on any piece, Hydraulic and Calibrated felt, Rusty Knuckles bleed, helmet AP cost, recipes craft. Whisperer to check: recipes craft, leg frame rate, text reads well. Sapper to do: arms, legs, helmet, neck guard, effects, final recipe.
- **Bulwark T60 (the Sentry: T-60 in sentry bot armor; in main PAX, built, installed, played 2026-12-19):** six pieces named "Bulwark T60 ..." (editor ids `PAXSentry*`), recipes on the PAX tab (Lining F, Misc mod, light-metal lining mod, steel and a Blood Pack on the shield arm; two perk checks each, the left arm Armorer 4 and Intimidation 1), Bulwark block taunt on the left arm (14 m pull plus 100 DR / ER for 15 s; numbers untuned), fixed hazard-orange paint on the plate bands, bright T-60 headlamp. Notes: `sentry/notes.md`.
  - **Next, Bulwark:** tune the Bulwark numbers in a real fight; first-person pieces; check the cap-sliver fix; more chest detail; the other two T-60 sets (next Sentry-style piece: aggro pull on a melee kill plus armor-HP recovery); arm blades as fist weapons (roadmap).
- **Berserker T-60 (second PAX sentry, Wasteland plates and spikes on the T-60; in game, built, installed, played 2026-12-20; branch `feature/berserker-legs`):** six pieces (`PAXBerserker*`), default null paint, locked mods (Welded Rebar chest, Optimized Servos both arms, Dense and Padded legs, red lamp helmet), melee-kill war cry plus a 10 s spell (+100 DR, +10% melee damage; `papyrus/PAX/BerserkerRoar.psc`), helmet perks Armorer + Intimidation, recipes (Lining F, mods, sentry plate costs, a Psycho in the helmet). Bulwark block dropped to 50/50. Notes: [`berserker/notes.md`](berserker/notes.md). **Open:** `Test = true` on-screen messages still on in the roar script (turn off for release); numbers are first guesses; own paint; first-person arms plain T-60; recipes not crafted in game; real armor-HP repair needs F4SE (ruled out).
- **Pharos (T-51 lighthouse and diver support suit): the beacon is built and played as a test, no real armor yet; branch `feature/pharos-seed`, PR #60 open, not merged.** Test mod **"PAX Wide Lamp Test"** (tick only this; `build/test/widelamp.sh`; overrides the vanilla T-51 helmet, headlamp, chest, and every headlamp light): a wide amber area light from the helmet lamp, moved up to a Fog Condenser pole with a lighthouse lantern-room housing and a flame, all skinned to the helmet's HEAD bone behind the head; the torso has the sentry tubes. **Played 2026-12-23: no crash, pole and housing behind the head.** Not yet reported: whether the light stays in the housing as the head turns, the lamp-off glow, first person. Findings and crashes to avoid (no unskinned shapes in the headlamp model; alpha string index): `roadmap.md`, "Pharos", "The beacon". Other decided looks: red and green T-60 lamps on the shoulders, diver helmet (about 1.35x) with a bronze lamp, diver tank low on the back, Pip-Boy forearm gauges, right forearm in the Broadsider frame, a U-handle pipe on each outside calf, bronze and verdigris by recolour. Lamp toggle cannot be read, so the suit is always the beacon. **Next:** check the unreported items; colour (bronze, verdigris); flicker; the real Pharos helmet and torso as their own pieces; then the rope or boot idea, U roundness, grenade stagger. Scripts: `models/mockup_pharos.py`, `writepharos.py`, `writebeacon.py`.
- **Nuka-World sentry (third T-60 sentry): PAUSED 2026-12-21, mockups only, nothing built.** Owner is thinking and it may not work on the T-60 (the bot's head sits well forward of its shoulders; the frame has no such head). Best look so far: bare T-60 frame, Nuka head and front armor at 1.2x, yoke at 1.0x. Findings, sources and the resume list: `roadmap.md`, "T-60 sentry suits". Scratch is in git-ignored `work/nukasentry/`.
- **Planned, nothing built:** the Super T45 disguise voice lines (`docs/sets/notes.md`, "Disguise voice lines": the two line ids, the open playback and filter questions, the done-when list).

#### Balance pass (owner, 2026-12-22): planned, nothing built (all in `roadmap.md`)

Where: [`roadmap.md`](roadmap.md), "Balance pass: the tether rule" (rule, how it is built, audit table, settled items) and each set's "Balance pass" bullet. The rule is logged in `decisions.md`. **Where this section and the Bulwark / Berserker lines above disagree, this section wins** (the dropped buffs below; those lines are not yet edited).
- **Tether rule:** a set's torso is its root; everything that is not a native vanilla power armor mod on its own frame and slot works only while that torso is worn (conditioned worn-enchantment effects). **Untried: a condition on our own worn effects. First job: probe one piece.** Then a build check that fails on an untethered moved effect.
- **Per set:** Super T45 lock all six, Lining C, Braced left arm, shield perk and +1 STR on the torso (limb and helmet STR tethered), disguise on the helmet (counter on all six), back off the blocking after measuring Braced. Bulwark: taunt stays on the left arm, **resist buff dropped**. Berserker: **+100 DR dropped**, +10% melee kept. Both T-60 sets stay Lining F; Whisperer unchanged (C); Scrappy and Whisperer only get the rule; Pouncer: second arm mods tethered, may need a boost (D). Cherry Bomb: servos tethered, **Nuka cherry launcher** on the torso (one cherry per block, both tubes forward, 12.5 HP and 5 AP, replaces the Kinetic Dynamo; first probe: can the player fire the cluster shell `010213A7`, and friendly fire).
- **Text:** externalize all of it (`docs/<set>/text.md`, the build reads it); Super T45 has none yet.
- **Branches and PRs:** these notes were merged by docs-only PRs. Pharos work is on `feature/pharos-seed` (PR #60), and it also edits this file and the log: **merge order is whoever is second rebases; this section sits apart from its edits on purpose.**

#### 1.0 scope (owner, 2026-12-09, logged 2026-12-11)

Frames and options, the advanced training and the tapes, **all DLC required**. Later frames and the future ideas come after 1.0. Builds in between (0.x) are internal. The frames, themes, sources and a pick-up guide with a first step per item are in [`roadmap.md`](roadmap.md); pick any item from it.

Still to build from the older list (unchanged): the master PAX holotape, the training options (design in `docs/perks/notes.md`; the wear method is untested), the training helmet in PAX, and the set tapes on the proven pickup mechanism (all in Sanctuary for testing). Release trims: the "PAX disguise: ..." test messages (owner's call).

#### Next (owner, 2026-12-13; the order is the owner's pick, see `roadmap.md`, "1.0 in five parts")

1. Two themed sets: **Railroad Engineer / Sapper** (torso done; the other five pieces next; **the likely next session**, owner 2026-12-21) and **Bone / Horror / Glowing** (Railroad on a second T-51; Bone / Horror maybe on the T-60).
2. Holotapes and the master tape, to learn the recipes (the 12-03 training tape's result first).
3. The training concept: Stability Compensators, then Crushing Blows and Servo Control, then armor wear after its own test perk; the hat into PAX.
4. Tweaks on the Super T45: the disguise voice lines and the test messages.

#### Open (owner's calls)

- Servo Control rank 2's prerequisite; the wear option's name, stat and prerequisite.
- Final places for the tapes and the found helmet; whether the hat is still needed after training.
- Not yet checked in game: companion hits on the disguise, save and reload with all six Super T45 pieces, and the Raider list in the log ("Open", "Raider set").

#### Areas

| Area | Notes |
|---|---|
| Cherry Bomb frame | [`cherrybomb/notes.md`](cherrybomb/notes.md) |
| Dark Whisperer (test build, visuals done) | [`whisperer/notes.md`](whisperer/notes.md) |
| Berserker (T-60, Wasteland plates) | [`berserker/notes.md`](berserker/notes.md) |
| Sentry (T-60 in sentry bot armor) | [`sentry/notes.md`](sentry/notes.md) |
| **Sapper legs: fix the stretched U pipe** | [`sapper/pipe-fix.md`](sapper/pipe-fix.md) |
| Sets (built and later) | [`sets/notes.md`](sets/notes.md) |
| Lore, holotapes, discovery, training hat | [`lore/notes.md`](lore/notes.md) |
| Perks and training | [`perks/notes.md`](perks/notes.md), [`perks/power-armor-durability.md`](perks/power-armor-durability.md) |
| Engineer (Paxton), note hunt, places | [`collection/notes.md`](collection/notes.md) |
| Attachments (a dated log) | [`attachments/notes.md`](attachments/notes.md) |
| Later: overclocks, secondary weapons, repair bot, future | [`overclocks/`](overclocks/notes.md), [`secondary-weapons/`](secondary-weapons/notes.md), [`repair-bot/`](repair-bot/notes.md), [`future/`](future/notes.md) |
| What PAX touches in the game | [`compatibility.md`](compatibility.md) |

#### Rules that bite

- Record ids are never reused; check `build/MAP.md` for the next free one. Game assets and audio are never committed (`work/` is git-ignored).
- Close the browser before testing (SteamOS's low-memory guard kills the game). Keep Addictol and the test mods unticked with PAX.
- One change per round; say what was played and what was not. Typed branch, PR, merge when the owner asks.

### Old roadmap (what did not go to a set's notes)

### PAX roadmap (draft, updated 2026-12-15)

**Draft sort, not decisions.** Built from every note in `docs/`; the owner's calls are in [`decisions.md`](decisions.md). Current state is in [`handoff.md`](handoff.md).

#### Targets (owner, 2026-12-09, conversation; not yet logged)

- **1.0:** some number of frames and options, the training and the tapes, **with all DLC required**. Room for grace on the exact count.
- The base-game frames are Raider, T-45, T-51, T-60 and X-01 (read from `Fallout4.esm`, 2026-12-09).
- **Post-1.0:** other frames and the future ideas.
- Builds in between are **internal** (0.x), never published.

#### 1.0 in five parts (owner, 2026-12-13; no set order, the owner picks)

Start a session by naming one part. Details are in the sections below and the area notes.

1. **Built and played sets (done):** Scrappy Raider (Raider), Super T45 (T-45), **Cherry Bomb (T-51; the Atom Cats / hot rod set, moved off the T-60 because the T-51's shoulders and look suit it better)** and **Pack Pouncer (X-01; Nuka-World Pack)**.
2. **Two themed sets still to build:**
   - **Railroad Engineer / Sapper** (the old T-51 tool-rig idea): strapped tools like the Operator legs, swan-neck crane or Mr. Handy arms, the Railroad paint. First step: pick the chassis (see "To settle"), then render the Mr. Handy hand pieces (`mrhandy.nif`, `Arms:0` and `Arms:1`) for a blade and a pincer. The tool bonus waits for spike 1.
   - **Two T-60 sentry suits** (owner, 2026-12-15): **the Berserker T-60 (Wasteland plates and spikes, melee-kill war cry and resistance) is built, installed and played 2026-12-20 (`berserker/notes.md`)**; **Sentry is built and played, in game as "Bulwark T60" (2026-12-19; recipes, locked mods, Bulwark block taunt, fixed hazard-orange paint, bright headlamp; `sentry/notes.md`)**. The second suit: **Sentry** (defense-first, sentry bot armor layered on the T-60, a sewer cover shield) and **Star Sentry / Vault Sentry / Cavalier** (the same idea from the Nuka-World sentry). See "T-60 sentry suits" in section A.
  - **Before release:** set `Test = false` in `papyrus/PAX/BerserkerRoar.psc` (the on-screen test messages), then rebuild.
   - **Bone / Horror / Glowing** (the old X-01 horror theme: bone, glowing cracks, vines, Children of Atom; chassis: the X-01 again, pivoted back from the T-60 on 2026-12-15; the test build `Dark Whisperer` is in progress, see the handoff): first step: one Far Harbor whale tusk fitted to a shoulder with a bone material, then one glowing crack (spike 4).
3. **Holotapes and the master tape, to learn the recipes:** the master PAX tape (design in `lore/notes.md`), the discovery mechanism (proven in a test mod) and one tape per set. The training menu tape from 12-03 has no recorded result: ask whether it was played.
4. **The training concept:** the advanced training and its helmet (Stability Compensators x2, Crushing Blows, Servo Control x2, armor wear x2; design in `perks/notes.md`; the wear method is untested; the helmet model is done and not in PAX).
5. **Tweaks on the Super T45:** the disguise voice lines (plan in `sets/notes.md`), the "PAX disguise" test messages to trim, and the unchecked items on the handoff's Open list.

**Spikes (cheap tests, each settles one risk):**
1. Tool-only perk matching: check the offline Creation Kit wiki, then a throwaway perk with a weapon-tab condition. Blocks the Railroad tool bonus.
2. ~~Feather cards on a power armor mesh~~ done (Pack Pouncer).
3. A looping animation inside a model running on armor (a spinning fan or bobbing arm). Informs the crane arms.
4. A glow map giving cracks on a suit. Blocks the Bone / Horror look. (Cherry Bomb's lights glow but cast no light; cracks are untried.)
5. Vines skinned to a suit: check one vine model for skinning. Blocks the vines.

#### Balance pass: the tether rule (owner, 2026-12-22; planning only, nothing built; logged in `decisions.md`)

**Rule.** Every set's torso is its root. An effect is **native** if it is a vanilla power armor mod on a frame and slot it can already go on. Native effects run free, so mixing them across sets is allowed and fun. Everything else is **tethered**: it works only while its own set's torso is worn. That covers a mod cloned or moved onto another slot, a non-power-armor effect on armor (Shadowed, Muffled, Sleek, Braced, Dense, Padded, Pneumatic, Emergency Protocols off its torso), a mod from another frame, and every custom effect (scripts, perks, our own enchantments), on a limb or the helmet. What the torso itself hosts is never tethered. Optional on top: the very best effect of a set (the Super T45 disguise) can also need all six pieces.

**Why (owner's reasoning).** Moving and stacking abilities is part of the fun, and weird combinations are welcome. What we avoid is the Frankenstein build: crafting every set and wearing the best leg, the best right arm, the best left arm, the best helmet of each, so that no set's identity means anything. Tying non-native effects to the set's torso means a borrowed or custom effect is useful in its own set and dead weight in another, with no per-piece rules to remember. Signature effects sit on the torso and helmet for the same reason, and the helmet's depends on its torso, so a "torso A plus helmet B" pair gets only A's signature.

**How it is built (to prove, not yet tried).**
- Each set's torso gets a marker keyword. A tethered effect carries one condition: `WornHasKeyword` for that marker (the condition is verified in game on perk entries, `fo4-perks-and-damage`; on enchantment effects the notes say it works, `fo4-armor-and-clothing`; we have not used it on a worn effect of ours).
- A mod's own properties cannot carry a condition, so a tethered effect has to be an effect on a worn enchantment, not a property of a mod in a slot. Pouncer's hidden bundle (`locked_enchantment` in `build/bearowl.py`) is the pattern. Risk: copied effects read 0 in game before (Cherry Bomb round 1, the Whisperer's shared effects, 2026-12-17), so probe one piece first.
- The build finds "moved" by comparing a mod's target keywords (`MNAM`) with the piece it sits on. Sensor: the build prints every moved or custom effect with its condition and fails when one has none.
- A dead effect should say why: add "Needs the <set> torso." to the descriptions.
- Saves keep old effects on pieces already crafted; test on a clean save.

**Per-set audit (from the build scripts, 2026-12-22; "check" means I did not confirm which frame a vanilla mod belongs to).**

| Set | Tethered under the rule | Free |
|---|---|---|
| Super T45 | left arm Braced; +1 STR on the five non-torso pieces (decide: tether or exception); disguise on the helmet (also needs all six) | torso shield perk (root) |
| Scrappy | Brick Ram (armor ignore on punches); helmet Optimized Bracers | torso volley (root); Hydraulic and Rusty Knuckles on Raider arms, Calibrated Shocks on Raider legs, headlamp (native; check) |
| Cherry Bomb | arm Kinetic Servos and helmet Optimized Servos (non-standard slots; tethered even as standard mods); an OMOD rework | Overdrive Servos on legs; the new torso launcher (root); Kinetic Dynamo if kept |
| Pack Pouncer (owner 2026-12-22, option B) | the second arm mods in the hidden bundle (Rusty Knuckles right, Optimized Bracers left) | Hydraulic Bracers, Kinetic Dynamo, jetpack, Explosive Vent, Detect Life (all native X-01) |
| Dark Whisperer (unchanged, owner 2026-12-22) | Shadowed and Muffled on the five non-torso pieces; Sleek on the legs; pulse (left arm); pacify (right arm); roar (helmet) | Emergency Protocols, slow time, aura (torso, root) |
| Bulwark | Braced (left arm), Pneumatic (legs), Padded (helmet); taunt (helmet) | Medic Pump, Dense (torso); Optimized Bracers on the T-60 arm (native) |
| Berserker | Dense and Padded (legs); war cry (helmet) | Welded Rebar (torso); Optimized Servos on T-60 arms (native); red lamp |
| Sapper, Pharos, Nuka sentry | not built: design every limb and helmet effect under the rule from the start | |

Open: lining tiers on shared frames still let a player pick the best lining (X-01: Pouncer D against Whisperer C; T-60: Bulwark and Berserker are both F). A vanilla lining cannot be tethered; either match the tier per frame or leave it.

##### Balance pass: open items settled (owner, 2026-12-22, planning only)
- **Super T45 +1 STR on the arms, legs and helmet: tethered** to the Super torso (it is a custom effect on a limb). The torso's own +1 STR is free.
- **Lining tiers on shared frames: differ by role, not matched.** Both T-60 sets are strong combat sets and stay at Lining F. The Dark Whisperer stays at C (fine as a utility set). **The Pack Pouncer may need a boost** (it is on D); to look at when we tune numbers.
- **Scrappy:** Brick Ram and the helmet Optimized Bracers are tethered to the Scrappy torso. Its numbers: about 1750 HP (torso 500, helmet 250, four limbs 250, all seen in game; health is 4x vanilla, an ablative layer of scrap) but only 620 DR and 250 ER (vanilla Raider). That is the lowest protection of any set, and the owner expects it: it is still raider armor and the weakest set. No change.
- **Super T45 blocking:** measure Braced first, then back off the shield perk. The set's identity is the +1 STR (a super mutant analog), so the blocking can be weaker.
- **Disguise test values** (20 s quiet, on-screen messages): settle before release.
- **Cherry Bomb launcher probe:** needs testing; the shells can hurt the player, so the player will have to be careful (friendly fire stays).
- **Tether proof and the build check:** agreed (probe a condition on a worn enchantment effect, then the sensor that fails on an untethered moved effect).
- **Text: externalize all of it.** Every set's names and descriptions live in `docs/<set>/text.md` and the build reads them; Super T45 has none yet, so it needs one. Tethered effects say "Needs the <set> torso."

#### A. Frames and frame-specific ideas

A DLC or CC plugin named under "Needs" becomes a requirement. The Needs lines come from the notes and are not audited.

##### Raider (Scrappy Raider)
- State: built and played. Six pieces, torso shotgun volley, arm effects.
- Ideas on file: claws (Kremvh's Tooth, Tessa's Fist arm swap), brick ram arm, "durability over protection" balance. **Arm blades as unarmed-type fist weapons so the suit keeps the unarmed block animation (owner, 2026-12-19): see `attachments/notes.md`, last section.**
- Open: the Raider list in the log.
- Needs: handmade shotgun CC (build); Nuka-World (the Overboss link, weakest entry).







##### Post-1.0 frames
- Warmonger Assaultron plates (dropped from the first release 12-03).
- Hellfire, Ultracite, Excavator, Nuka-World T-51 (DLC each).
- Second variants on a shared chassis are fine (owner, 2026-12-10: "we can reuse a chassis").
- Overboss, Hellfire, X-02: judged "strong enough already" (11-27).
- Own project: slim skin-tight Assaultron-style frame (needs a new frame model and skeleton).


##### To settle
- **Chassis for the two themed sets (owner, 2026-12-13):** Railroad Engineer / Sapper goes on **another T-51** (the Railroad paint is the T-51's own); Bone / Horror / Glowing went to **maybe the T-60** and then back to the **X-01** (owner, 2026-12-15; the X-01 carries Pack Pouncer too). Raider, T-45, T-51 and X-01 each already carry a set, and a second set on a shared chassis is fine (owner, 2026-12-10).
- The X-01 name: Dark Whisperer or Wandering Star.
- T-51: the perk, and whether to avoid the faction (Railroad vs dockside rigger).
- T-60: the hot rod perk; the Tesla ideas wait. The T-60 now carries the two sentry suits (owner, 2026-12-15).
- Sentry names: undecided; the candidate pairs are under "T-60 sentry suits" (2026-12-15).
- Children of Atom is folded into the X-01 (owner, 2026-12-10), so the T-60 does not carry it. The horror set is on the X-01 again (2026-12-15).
- Post-1.0 list: second variants on shared chassis.

#### B. Mechanics and non-frame things

##### In 1.0 as scoped (2026-12-03)
- Master PAX holotape (terminal menu): design only; test tape built, result not recorded.
- Tapes and the discovery mechanism: mechanism proven in a test mod; set tapes not built.
- PAX recipe tab at the chemistry station: in `main`, played.
- Training: Stability Compensators x2, Crushing Blows, Servo Control x2, armor wear x2. Designed; wear method untested.
- Training helmet: model done, not in PAX.
- SPECIAL-cost mechanism: designed; perk-point test done 11-25.
- Paxton lore and the "About this mod" entry: locked, in the notes.

##### Designed or sketched, not in 1.0
- Guard stance (Roll with the Punches): waits for a later phase (12-03).
- Suit Lockpick and Locksmith, Suit Intrusion, Fire Suppression: cut from release one. Intrusion is a helmet module for T-60 and X-01 only.
- Actuator Overclock (+1 STR per rank, up to 4): locked design, cut from release one.
- Overclocks and failsafes (Gemini draft: Mr. Handy thrusters, Overdrive Surge, Cryo dump, and others): unverified, mostly needs script.
- Sensor toggles (Low-Light Optics, Deep-Scan): unverified.
- Secondary weapons (shoulder launchers, grenade-slot launcher in the jetpack slot): read, nothing built; leans on X-01 and CC 40mm ammo.
- Companion support (Squad Ballistic Sync, Point-Defense Tesla): unconfirmed.
- Repair bot BARB1E: design and samples read, not built.
- Station-slot arm swap (keep tier on upgrade): spike built, result in game 11-27.

##### Future options (12-02, not core)
- Turret mine.
- Auto-firing device.
- Mounted guns.
- Animations in power armor.
- Slim frame (above).

##### Animation (owner question, 2026-12-10; read from notes, mostly untested)
- Animation stored in the model (scrolling texture, flicker, glow) copies with the shape and runs on armor: proven in game on the Assaultron suit.
- Parts skinned to the suit's bones swing with them but are rigid (crane arms on the forearm).
- Looping motion inside the model (a spinning fan or bobbing arm) might run on armor: untested, worth one cheap test.
- Reactive motion (a crane that extends on an action) needs animations for the power armor skeleton: post-1.0 at the earliest.

#### Working notes

- Where a mechanic feeds a frame it is named in both places: Suit Intrusion (T-60, X-01), launcher (X-01), Liquid Diet (T-51).
- Older notes disagree on suit themes; `common.md` "Suit themes" is the oldest table, "Newer (2026-11-29)" replaces it.
- **Simpler is better; stay standard (owner, 2026-12-12, from the Pack Pouncer suit).** Prefer the game's own parts over clever locking: put the real vanilla mods in their real slots (installed by default, by replacing the slot's null placeholder mod in the default combination, e.g. `PA_Misc_Null` 0x77D3A for Misc), and keep only what must be unremovable as a worn enchantment on the piece (EITM). Do not strip slots, invent slot keywords or label mods, or bundle mod properties: pre-installing a Misc mod next to the null mod does nothing, and the rest bought complexity and broke compatibility for the sake of locking. If a player removes a mod, that is fine; do not sweat the locking. A piece with a mod pre-installed keeps the full summed recipe cost. Details and the tests behind this: `bearowl/notes.md`.

## 2026-12-23: Pharos beacon (test)

Built and played in the one test mod "PAX Wide Lamp Test": wide helmet light, lamp node moved up, Fog Condenser pole with lighthouse housing and a flame, first on the torso (the light never spawned there), then on the helmet's HEAD bone. Two crashes (alpha string index; unskinned shapes in the headlamp model) found by bisecting. Full findings: `roadmap.md`, "Pharos", "The beacon". Older test mods "PAX Beacon Test", "PAX Light Test", "PAX Lamp Test" are superseded and stay unticked.

**Moved from the handoff (2026-12-23):** the old Pharos line: "design and mockups only, nothing built, nothing tested in game". Its decided looks and next steps now sit in the current Pharos line.

## 2026-12-22: Pharos mockups (right arm, legs)

Mockup work on `feature/pharos-seed`, flat colours only: the Broadsider frame fitted round the right forearm, then a sentry U-handle pipe on each outside calf (several rounds on placement, thickness and roundness). Full text in `roadmap.md`, "Pharos".

**Moved from the handoff (2026-12-22):**
- **Built as a test, result not recorded:** the training menu tape (`build/test/training.sh`, MO2 mod `PAX Training Test`, 2026-12-03). Ask the owner whether it was played.
- **Cherry Bomb and Sapper naming rules** now swap Lining C's word too (2026-12-19, played).

## 2026-12-21: Nuka-World sentry paused

Session work, all flat-colour mockups (no game model): found the Nuka-World sentry parts, tried T-51 and Hellfire frames (no better; Hellfire needs a CC master), stripped the T-60 torso and arms, and placed the sentry kit on the bare frame. Everything found is in `roadmap.md`, "T-60 sentry suits". The owner paused it to think; the next session is likely Sapper. No handoff lines were removed.

## 2026-12-20: Berserker built

**Moved from the handoff:** - **Berserker (second PAX sentry, Wasteland plates on the T-60; mockups finished 2026-12-20, nothing built yet, in main):** legs, chest (plus spikes), shoulders (plus spikes), both forearm drums, head plate, all placed in flat-colour mockups; every command and setting is in `berserker/notes.md`. **Next:** the real model (a `writeberserker.py` like `writesentry.py`), records and ids (`build/MAP.md`, next free `0x020009B3`), the melee-kill taunt, the in-combat power armor health effect, names and recipes; then tune in game.

## 2026-12-19: Sentry finished (named Bulwark T60)

**Moved from the handoff:** - **Sentry (T-60 in sentry bot armor; branch `feature/sentry-model`, 2026-12-18, in main PAX, built and installed, six pieces, recipes on hold):** arms (with the manhole-cover shield), legs and helmet cap approved in game; torso is the T-60 body with only its front plate on the sentry texture (2026-12-19, approved; `retex_plate` in `writesentry.py`). Defaults per piece (Lining F plus Dense / Braced / Pneumatic / Padded, Medic Pump, Optimized Bracers, VATS Matrix Overlay), +50% HP. Ids `0x02000990` to `0x020009AE`. Quick build: `build/sentry-quick.sh` (8 s; the full `build.sh` takes 8 minutes). Names in `docs/sentry/text.md`. Everything is in [`sentry/notes.md`](sentry/notes.md), "In the game".
  - **Sentry block taunt (left arm, 2026-12-19, played: pulled ghouls off a companion):** see `sentry/notes.md`. Boost numbers untuned.
  - **Next, Sentry:** (0) recipes (COBJ ids reserved); (1) pa

## 2026-12-19: Sentry torso solved

**2026-12-19, moved from the handoff (Sentry next steps as they stood on 12-18):** - **Next, Sentry:** (1) torso: fake it (owner, 2026-12-18): keep the plain T-60 chest and give its front plate a Sentry-like texture, with the handles and rails removed, to read as sentry bulk; no new geometry (the robot bib could not be made to fit the square T-60 front, see `sentry/notes.md`); (2) helmet: done enough; (3) recipes (COBJ ids reserved); (4) first-person pieces; (5) the other two T-60 sets.

## 2026-12-18: Sentry torso bib shelved

Moved out of the handoff: the torso was the robot-bib work (see `sentry/notes.md`, "Torso"); the owner reverted to the plain T-60 chest and will fake the look with a texture next session. Handoff lines then: torso bib built and installed, in-game check pending (fit, neckline, stomach push, lip trim).

## 2026-12-18: Sentry added; older state entries condensed

Moved out of the handoff, as they stood:

- **Scrappy lock pass (2026-12-14, branch `feature/scrappy-lock`, built, installed, welded stats confirmed in game 2026-12-14; the effects are not all checked yet):** Scrappy now locks vanilla mods the Cherry Bomb way (no mod slots; paint and look unchanged). Left and right leg: Calibrated Shocks. Bladed right arm: Hydraulic Bracers in the Misc slot plus Rusty Knuckles on a worn bundle enchantment (the poison Tooth Blade is gone). Brick left arm: Hydraulic Bracers plus the Brick Ram perk cut down to the 10% armor ignore (its +10% damage is gone). Torso: the shotguns, as before. Helmet: Optimized Bracers (power attacks cost 25% less) on a bundle, plus the headlamp. Recipes now add the locked mods' vanilla costs, no perk gates (owner's call pending). New text on each piece. Health stays 4x vanilla (owner: an ablative layer of scrap); DR and ER are vanilla Raider. Ids `0x02000951` to `0x02000954` are new; the Tooth ids `0x02000880` to `0x02000883` are retired, never reused. Stats seen in game match the table (torso 500/220/100, helmet 250/120/50, arms and legs 250/70/25). Still to check: no slots on any piece, Hydraulic and Calibrated effects felt, Rusty Knuckles bleed, power-attack AP cost with the helmet, recipes craft.
- **Sapper torso (Railroad Engineer, second T-51; branch `feature/sapper`, 2026-12-14, played and approved by the owner piece by piece):** one Mr. Handy arm on the back plate between the tanks, up and round the left shoulder, ending in the pincer. Crafted at Chem Lab, PAX tab (T-51 torso + Kinetic Dynamo + Lining C + 3 connecting rods, **placeholder**). Ids `0x02000955` to `0x02000958`. Pose values live in `models/writesapper.py` (`Namespace`); how the arm is posed is in `build/MAP.md`. Not done: the rest of the set (arms, legs, helmet, neck guard), the effects (torso explosion DR, arm tool damage, leg stagger), the final recipe, colour polish, trimming the leftover Cherry Bomb code in `writesapper.py`. Decision logged: many sets before publishing, T-45 models may be duplicated (`decisions.md`, PR #45).
- **Pack Pouncer (X-01 chassis): folded into main PAX on 2026-12-13, built, installed and played from the main plugin, "looks good" (owner, 2026-12-13; PR #37 merged). Six X-01 pieces with fur, feathers, blades, mask, collar and jetpack nozzles, locked the Cherry Bomb way (Misc mod in its slot, Lining D, every `ma_` keyword but X-01 and Material stripped, the rest on a worn enchantment); records in `build/bearowl.py`, model steps in `build/build.sh`; the six models are byte-identical to the played test mod's. The plugin now has **two masters** (Fallout4 and `DLCNukaWorld.esm`), so own ids read `02xxxxxx`; Pack Pouncer's ids moved up 0x1F (now `0x02000922` to `0x02000950`). All 27 recipes, Pack Pouncer's and Cherry Bomb's included, are on the PAX tab (Cherry Bomb already was). Test mod and `bearowl.sh` retired. Notes: [`bearowl/notes.md`](bearowl/notes.md).
- **Cherry Bomb T-51 frame (the Atom Cats / hot rod set, moved to the T-51 from the T-60 for its shoulders and look; folded into main PAX on 2026-12-13; was test mod `PAX CherryBomb Test`, PR #30; played 2026-12-12 and 12-13):** sentry launchers on the torso (housing and tube only, lowered `rise` 21), a car tail fin per forearm, glowing red brake lights (waist on the plate bolts, one per heel), white running lights (a fender-marker look-alike on each leg, a light on each shoulder hinge bolt, facing forward). All played and approved. The lights glow but cast no light. Built by `build/build.sh` (the Cherry Bomb steps are part of the main build) (close the game first). Start with [`cherrybomb/notes.md`](cherrybomb/notes.md); for placing parts, read `fo4-placement-vocabulary` first.
  - **Next, Cherry Bomb:** (1) test the recipes; (2) paint the launcher housings (still sentry grey and orange) and the bowl cowl (Nuka material); (3) optional chrome: 4 hex bolts per forearm, the pauldron hex bolt, the tank-top pipe tips (torso parts 8 and 9, `work/listparts.py`); (4) housekeeping is done (in the main plugin, recipes on the PAX tab). One unexplained crash to desktop on 2026-12-13 right after a leg install (not repeated; get a crash log first if it returns).
- **Dark Whisperer (Bone / Horror / Glowing, X-01 chassis): folded into main PAX 2026-12-17, built, installed and played from the main plugin: roar, pulse and glow confirmed 2026-12-17** (branch `feature/whisperer-torso`; the owner approved the test build: "looks good"). Six X-01 pieces made from the vanilla piece (used up in the recipe) with Lining C, headlamp fixed purple; records in `build/whisperer.py` (ids `0x02000959` to `0x0200098F`), model steps and source extraction in `build/build.sh` (sources land in git-ignored `work/whisperer/`; the build needs `work/sapper` and `work/cars` from the main checkout, symlinked in this worktree). Recipes on the PAX tab, locked costs in [`whisperer/notes.md`](whisperer/notes.md); names and descriptions come from [`whisperer/text.md`](whisperer/text.md) (the owner edits it, rebuild to apply). Effects: every piece Shadowed and Muffled (5 each), legs Sleek, left arm Frenzy pulse on block, right arm pacify +10, helmet fear roar on a kill, torso "Last Breath" under 20% health. The test messages and the console helper are gone from the scripts; the test mod `PAX Whisperer Test` and `build/test/whisperer.sh` are retired (untick the test mod in MO2). To check in game: recipes craft from the PAX tab, leg frame rate (legs about 9,400 triangles), glow ankle cluster not clipping, text reads well. Parked: the helmet's own idea, Shadowed and Muffled tuning, roar timing, aura after fast travel. The 12-17 quiet/sneaky redesign is not in `decisions.md` (wait for "log this").

## 2026-12-17 (later): Dark Whisperer folded into main PAX

Moved out of the handoff, as it stood (the test-build entry):

- **Dark Whisperer (Bone / Horror / Glowing, X-01 chassis; in-game test build, branch `feature/whisperer-torso`, 2026-12-17):** test mod `PAX Whisperer Test` (`build/test/whisperer.sh`, game closed; compile first: `build/compile.sh PAX:WhispererPulse PAX:WhispererReach PAX:WhispererRoar`). Visuals, lock and paint done and played ([`whisperer/notes.md`](whisperer/notes.md)). **Design changed 2026-12-17: a quiet, sneaky set, no visual stealth** (no Stealth Boy, Chameleon or Chinese field; the older plan in `decisions.md` and the notes is partly superseded, not yet updated: wait for "log this"). **Function:** every piece Shadowed and Muffled (our own peak-value effects on the AVs `0x183312` / `0x183316`, 5 each as vanilla's mods, set reads 30; copying vanilla's enchantments read 0), both legs also Sleek (+5% sneak speed each, played: crouched speedmult 110). Left arm: block fires the Frenzy pulse. Right arm: pacify chance +10. Helmet: fear roar on every player kill (`PAX:WhispererRoar`, 20 s cooldown, Yao Guai Demoralize on our explosion, radius 600 a guess; group-at-range check pending) plus a purple cloud and motes on the corpse (`0x01000845`, shader copy; grey and near-black were invisible, the shader adds light). Torso "Whisperer's Last Breath": vanilla Emergency Protocols (+25% speed, half damage) and the legendary slow time, all under 20% health, passive, no cooldown (played, works). Ids `0x01000810` to `0x01000845`. **Effects signed off by the owner 2026-12-17: helmet, arms, torso and legs are done as they are; no more mechanics.** **Lining C (was B) built and installed 2026-12-17, not yet checked in game (craft new pieces; worn ones keep their old lining).** **Visuals 2026-12-17 (built and installed, not played):** the collar curtain (`models/mockup_curtain.py`, 135 strands from the collar over the pauldrons, the back and the right chest, parting around horns and plants; replaces the shoulder drapes; back strands on `Tank_Armor`, sides on the pauldron bones, right front on `Chest`) and forearm and calf growth on both sides (`models/mockup_limbs.py`: elbow and knee fringe, one thorned vine, leaf tufts; on `*ForeArm_Armor` / `*Leg_Calf`; the vine borrows a blasted-forest vine's shader and a band of its texture). Both are wired into `writewhisperer.py` (`--no-curtain`, `--no-limbs`). To check: strands follow the bones, vine texture reads, leaf size. Next: tufts on torso, pauldrons, hips. **Old open items, now parked:** helmet's own idea (hallucinogen / Lovecraftian theme is suit-wide; maybe slow time while aiming via a script on `IsInIronSights`); the roar lands a beat after the kill (the kill event's delay); Shadowed and Muffled feel weak (tune); whether they change enemy detection; aura after fast travel. **More 2026-12-17 (built and installed, not played):** leg growth reworked (no hanging fringe on the legs; third thorned vine per leg; many more tufts and grass/fern sprout clumps, so legs are about 9,400 triangles each against the Pouncer's 8,400; whole set 46.7k against the Pouncer's 68.8k; thigh growth rides the thigh bone); new fever blossoms (right upper arm, outside; back left above the valve; back of the left thigh) and glow fungus (right pauldron; right ankle); the helmet's headlamp is fixed to the purple one (`HEADLAMP_PURPLE` in `build_whisperer.py`). **Recipes locked by the owner 2026-12-17, not built:** see `whisperer/notes.md`, "Crafting recipes" (X-01 piece plus Lining C, metal Shadowed, Muffled, Sleek on legs, the Frenzy and Intimidate grenade ingredients split across the pieces; Armorer 4 and Science 1, helmet Armorer 2). **Next (owner, 2026-12-17):** check Lining C's HP and the new visuals in game, then the fold into main PAX with the recipes on the PAX tab (second master DLCNukaWorld for fever blossom) and remove test messages ("PAX roar: fired", pulse, reach, the `Heal` helper). Unverified: the aura's 900 s.

## 2026-12-17: Dark Whisperer redesigned as a quiet set, torso and roar built

Moved out of the handoff, as it stood:

- **Dark Whisperer (Bone / Horror / Glowing, X-01 chassis; in-game test build, branch `feature/whisperer-reach`, merged to `main` 2026-12-16):** test mod `PAX Whisperer Test` (`build/test/whisperer.sh`, close the game first; compile the scripts first: `build/compile.sh PAX:WhispererPulse PAX:WhispererReach`). **Visuals done and played** (drapes, horns, plants and their glow, purple radiation aura, bone weights; notes in [`whisperer/notes.md`](whisperer/notes.md)). **Locked and painted:** Lining B, no mod keywords, fixed very dark green. **Function so far:** left arm, block fires the Frenzy pulse and the arm plays the aura (spike 1, played, `PAX:WhispererPulse`); right arm, `PAX:WhispererReach` adds 10 to the vanilla pacify chance global while worn, restoring the old value on unequip (spike 2, played 2026-12-16: 40 to 50 and back; range dropped; a perk cannot add to the roll; breaks with Pacify Overhaul, fine with Perfect Pacify). Test messages and the `Heal` console helper in the reach script come out before release. Ids `0x01000810` to `0x0100083B`. **Next (the torso session):** the torso's Stealth Boy Misc mod (vanilla `PA_X01_Torso_Misc_StealthBoy` `0x00183567`), then the Stealth Boy duration entry (a hidden perk copying Cloak & Dagger's duration entry only, `0x0008530E`, entry `0x1e`, bigger than 1.4), then the Sleek and Muffled leg mods, the helmet decision, and folding into main PAX with recipes (see "Function plan" in the notes). Unverified: the aura after fast travel, and whether its 900 s ever runs out in long play.

## 2026-12-16 (later): Dark Whisperer spike 2 done, handoff for the torso session

Moved out of the handoff, as it stood before spike 2 was finished:

  - **Dark Whisperer (Bone / Horror / Glowing, X-01 chassis; in-game test build, branch `feature/dark-whisperer`):** test mod `PAX Whisperer Test` (`build/test/whisperer.sh`, close the game first; `HEAD=1` for the old helmet). Played and approved: shoulder drapes, front and back waistcloths, Brahmiluff pauldron horns, plants (brain fungus, blight, brambles), flowers, horn ridge, forearm spurs, back blight, and (2026-12-16, "looks good") a **purple (#aa55ff) legendary-radiation aura**: torso = motes + dark cloud, arms, helmet and legs = motes only, motes 1.5x vanilla; the effect chain, offsets and the tests that failed are in [`whisperer/notes.md`](whisperer/notes.md). Ids `0x01000810` to `0x01000837`. Helmet parked (plain X-01); thigh bones dropped. Plant glow done 2026-12-16 (brighter material copies via `models/writeglow.py`, `GLOW=3`, played, approved). Vines and back blight re-weighted 2026-12-16 (front vines on Chest, back vines and back blight on Tank_Armor, the back plate bone, which moves when you enter the suit; played, move as expected). Motes cut to 0.75x vanilla (1.5x showed too many when moving). Visuals done for this round (owner, 2026-12-16). **Next (function plan agreed 2026-12-16, nothing built; see `whisperer/notes.md`, "Function plan"):** lock and paint are done (Lining B, keywords stripped, fixed dark green, owner approved 2026-12-16; built in the test mod), spike 1 done and played 2026-12-16 (left arm: block fires the vanilla Frenzy explosion, ghouls turn on each other; `PAX:WhispererPulse`, see notes; 30 s cooldown; the arm's script also plays and resets the aura, `AuraSeconds` 300; radius stays vanilla; aura after fast travel unchecked), spike 2 done and played 2026-12-16 (right arm: `PAX:WhispererReach` remembers the vanilla pacify chance global on equip, adds 10, restores it on unequip: 40 to 50 and back, confirmed with `getglobalvalue 00249AD9`; range dropped, a perk cannot add to the roll; incompatible with Pacify Overhaul, fine with Perfect Pacify; test messages and the `Heal` helper still in; branch `feature/whisperer-reach`; see notes, "Spike 2"), next the Stealth Boy duration entry, then Sleek and Muffled legs; then fold into main PAX. Unverified: the aura's 900 s duration may need a re-apply trigger in long play. 

## 2026-12-16: handoff trimmed, Dark Whisperer aura

Moved out of the handoff (older Pack Pouncer and Cherry Bomb detail), as it stood:

  - **Helmet locked (2026-12-13, branch `feature/pouncer-helmet-lock`, built, installed, names and Detect Life seen in game):** Detect Life in the Misc slot, Lining D ("Mk. IV"), no mod slots, paint allowed. Detect Life works (owner, 2026-12-13: Codsworth glows red through the scenery). Still to check: no slots left, paint does not change the look, the recipe lists. Untested still: landing, Hydraulic and Dynamo effects with the slots hidden.
  - **Renamed Pack Pouncer (2026-12-13, owner's call, logged in `decisions.md`):** names in `bearowl/text.md`; ids, files and EDIDs keep BearOwl. Played: all six pieces read "... Pack Pouncer ..." (Lining D's own name word "X-01 Mk. IV" is swapped too; the suit word alone never showed). Helmet DMG 280/200/150 in the screenshot.
  - **Bowl helmet DONE and played (2026-12-13): "looks good".** Glass dome and the Nuka neck cup (whole, 520 tris) on the torso's Chest bone, so it stays put when the head turns; the head and hair show inside; scale 1.25; one headlamp at the front centre of the ring (`--lamp 0,11,131.5`). Details below.
  - **Paint, chrome, straps and pins (2026-12-13, played, approved):** the car's red (`models/makecherry.py`; a vanilla paint does not change it), chrome launcher tubes and bowl ring that keep their detail (`models/makechrome.py`), leg lights sunk into the legs, black leather collar and straps with chrome pins and buckles (`models/makestraps.py`, runs after `makecherry.py`). The back wheel valve, hose and the pistons and rods are the frame's (`frame.nif`, shared by all power armor), so they stay as they are (owner's call). Details in `cherrybomb/notes.md`.

  - **Mechanics (2026-12-13, played: mods, lock and Lining C; recipes played and working; branch `feature/cherrybomb-mechanics`):** the real vanilla mod is the Misc mod of each piece (legs Overdrive Servos, torso Kinetic Dynamo; arms Kinetic Servos and helmet Optimized Servos are clones of the leg mods with the part's `MNAM`, `CLONES` in `build/cherrybomb.py`), Lining C replaces Lining A (+40 DR and ER a piece), and every `ma_` keyword except T-51 and Material is stripped, so no Misc or lining swap (paint stays). Played: `getav` reads Overdrive 50, Kinetic 3, Optimized 20. Recipes: T-51 piece, the mod's and Lining C's vanilla costs, one car part (`EXTRAS`: torso 2 coolant caps, helmet 3 nuclear material, each arm 2 connecting rods, each leg 1 hubcap), perks the mod's Science and Armorer 1. Detail and the history of the rounds: [`handoff-log.md`](handoff-log.md); lessons in Alexandria `fo4-modular-armor-mods`.

Also replaced: the Dark Whisperer bullet that said "Next: plants" (plants, flowers, horn ridge, spurs and the purple aura are now done). Aura record: `models/writeaura.py`, `build/test/build_whisperer.py`, notes in `whisperer/notes.md`.

## 2026-12-15 (later): Dark Whisperer thigh bones, tried and dropped

Moved out of the handoff: "Next: that side verdict (horns), then limb wraps (brambles), small bones and accents, paint, finer cuts, fold into main PAX." The horns were approved; the owner redirected "accents" to horns, bones and accoutrements (not vine wraps), then dropped the thigh bones after five rounds and moved on to plants.

What was built (none of it committed): a module with named slots (free ones kept for skulls and plants), three vanilla bones from `setdressing/skeletons` (hand `boneshandright`, forearm `bonesrightarm` part 1, `femur`), rope knots from `raidercampropeknotsm` (ClothRope material), first hung from the belt (the outer hips are hidden behind the hanging arms), then laid flat on the thigh's front surface and skinned to `LLeg_Thigh` / `RLeg_Thigh` in two new test pieces (ids `0x0100081C` to `0x01000821`), then a rope wound three turns round each thigh, tilted up on the outside. Owner's verdict on the in-game result: the bones and knots looked good, but the stub cords left them "not tied to anything"; the wrap, even tilted, "doesn't look right". Code and wiring diff are in `work/whisperer/dropped/` (git-ignored).

## 2026-12-15: Dark Whisperer in game

Moved out of the handoff (the mockup-only state): "mockup only, nothing built or played"; layout of front V waistcloth, back waistcloth along the ring, shoulder drapes, a hair-like hood with 7 tails, and horns rooted on the round spots on the pauldron fronts (12 long). The hood and tails were dropped in game (head parked); horns moved to the plate side at original size. Record in [`whisperer/notes.md`](whisperer/notes.md).

## 2026-12-14 (night): Dark Whisperer pivot to vines

Moved out of the handoff (the bone-first state): helmet look settled with Brahmiluff horns on the gas-mask canisters, 3 brahmin spikes on the centre line and a ragged radstag antler on the left; the whale-rib skirt and neck fins parked. All superseded by the vines direction (owner: the bones thing was not working out). The old helmet script `models/mockup_whisperer.py` stays; the vines mockup borrows its horn helper.

## 2026-12-14: Dark Whisperer mockup session

Helmet settled; shoulder whale-rib skirt and neck fins parked. Full record and lessons in [`whisperer/notes.md`](whisperer/notes.md). No state moved out of the handoff.

## 2026-12-14: Sapper torso, how it got posed

The mount (Handy base hub) turns on its own (yaw 90, pitch 270 about its anchor on the plate); section 1 straight up; section 2 pivots on its own disc (lean2 50, fwd2 15); section 3 has its own joint (lean3 60) and section 4's butt end is laid flat on 3's (`--snap`, elbow -28 makes them one line); section 5 rolls 45 on its long axis and lifts 3; section 6 and the claw swing 180 round 5's axis, 30 yaw, in 3 to 5.5 units, down 5.5. Tried and dropped: merging 3 and 4 by deleting 3 (folded the arm back), a custom bracket (the Handy's own base is used). The sign of every angle was found by trying; the mockup's printout of the claw centre is only a rough check.

## 2026-12-13: Bear-Boar-Bird fold plan

Moved out of the handoff (the plan before the fold was done):

- **Pack Bear-Boar-Bird (X-01 chassis; test mod "PAX BearOwl Test", PRs #26 and #35 merged 2026-12-13; was "Bear-Owl"):** six X-01 pieces with fur, feathers, blades, mask, collar, jetpack nozzles. Locked the Cherry Bomb way: the real vanilla mod replaces the Misc null in each default combination (vents in the legs, Hydraulic Bracers in the arms, Kinetic Dynamo in the torso), jetpack / Rusty Knuckles / Optimized Bracers on a worn enchantment, and on the five non-helmet pieces every `ma_` keyword but `ma_PA_X01` and `ma_PA_Material` is stripped (no Misc, lining or model slot; the helmet keeps its slots). Lining D replaces Lining A there (+60 DR and ER; torso +180 health, limbs +45); played: torso 380/270/300, 740 health, arms 230/170/150, 185, names Dynamo/Hydraulic/Vented. Recipes sum all mods and Lining D plus the X-01 piece and a Pack item, on the vanilla Utility tab. Text in `bearowl/text.md`; `build/test/bearowl.sh`; notes in [`bearowl/notes.md`](bearowl/notes.md). Not re-tested with the slots hidden: landing, Hydraulic, Dynamo effects.
  - **Next, the fold (owner, 2026-12-13):** (1) fold Bear-Boar-Bird into main PAX: renumber ids `0x0200xxxx` to the main plugin's range, add the `DLCNukaWorld.esm` master to the main plugin (Pack items are `0x01xxxxxx`), move `build/test/build_bearowl.py` to `build/` with its steps in `build.sh` (as `build/cherrybomb.py`), retire the "PAX BearOwl Test" mod and `bearowl.sh`; ids, file names and EDIDs keep "BearOwl"; (2) move the recipes of Bear-Boar-Bird **and Cherry Bomb** from the vanilla Utility tab (`RECIPE_UTILITY`) to the PAX tab (`PAX_CATEGORY` `0x010008EF`). Ask the owner first: when to fold, and one branch (`feature/fold-bear-boar-bird`) with a PR at the end. Update notes, map and this file after.

Found on the way: the Cherry Bomb recipes were already on the PAX tab (`cherrybomb.py` uses `PAX_CATEGORY`), so only Bear-Boar-Bird's moved.

## 2026-12-13: Bear-Boar-Bird before the slot lock

Moved out of the handoff:

- **Pack Bear-Boar-Bird (X-01 chassis; test mod, played and merged by PR #26 on 2026-12-12; was "Bear-Owl"):** six X-01 pieces with fur, feathers, blades, mask, collar, jetpack nozzles, and locked vanilla mods (a worn enchantment per piece; the jetpack flies); names in `bearowl/text.md`; `build/test/bearowl.sh`, branch `feature/bear-owl-forearm-test`, notes in [`bearowl/notes.md`](bearowl/notes.md). Frame rate held up in downtown Boston (2026-12-12). All locked bonuses played (Dynamo and Optimized by feel). Branch pushed with a PR; fold into main PAX later (needs the Nuka-World master).

## 2026-12-13: Cherry Bomb mechanics rounds

Moved out of the handoff (the round-by-round record):

- **Next, Cherry Bomb (as it stood):** (1) paint the launcher housings (still sentry grey and orange) and the bowl cowl (Nuka material); (2) optional chrome: the 4 hex bolts per forearm, the big hex bolt on each pauldron, the tank-top pipe tips (torso parts 8 and 9, `work/listparts.py` numbering); (3) mechanics: **round 1 (locked enchantments on all six pieces) played 2026-12-13: no difference noticed. Round 2 built and installed, not played: the real mod in each Misc slot, replacing the null placeholder (legs Overdrive Servos, torso Kinetic Dynamo; arms Kinetic Servos and helmet Optimized Servos are copies of the leg mods' records with the arm's or helmet's target keywords, since every Misc mod shares attach point `0x17DAA7` and differs only in `MNAM`; `CLONES` in `build_cherrybomb.py`), still swappable; no enchantments left. **Played 2026-12-13: all six pieces worn read Overdrive 50 (two legs), Kinetic 3 (two arms and the torso), Optimized 20 (helmet), by `player.getav PA_<name>_AV`: the copied mods apply and stack. Lock round 1 (removing `ma_PA_Misc` only) played 2026-12-13: the workbench still showed options, so that keyword is not the gate. Lock round 2 (every `ma_` keyword stripped) played: Misc options gone, but paint and the A to F linings went too. Why: Misc mods need {part, T-51}, linings {part, Lining, T-51}, paints only {Material, T-51}. Owner: paint (Atom Cats benefit) matters more than the linings; DR and ER must then be made up on the pieces. ****Lining C played 2026-12-13, "looks good, it works" (owner: lock it in).** **Recipes (coded 2026-12-13): each piece costs the T-51 piece, its mod's vanilla recipe, the Lining C recipe, one car part each in `EXTRAS` (torso 2 coolant caps, helmet 3 nuclear material, each arm 2 connecting rods, each leg 1 hubcap; halved on the owner's say; counts are ours to tune; owner's choice of parts), perks the mod's Science and Armorer 1.** Lining fixed at C (built and installed 2026-12-13, played): the real vanilla `Lining_C` replaces `Lining_A` in each default combination (`LINING`); a lining adds the same number to DR and ER per piece (B 20, C 40, D 60, E 80, F 100; weight and value +5% a step), so C is +240 each across six pieces.** Round 3 (built and installed, played: paint back, Misc and lining gone): keeps `ma_PA_T51` and `ma_PA_Material` (`KEEP_KEYWORDS`), strips the rest.** Round 1 was: `ma_PA_Misc` (`0x18DFC7`) removed from each piece's keywords, so the workbench should offer no Misc slot (Bear-Boar-Bird built a version of this and dropped it, result unrecorded). Check: no Misc slot at the armor workbench, and the getav values still read 50, 3, 20.** Round 1 was (branch `feature/cherrybomb-mechanics`): one locked worn enchantment per piece (`LOCKED` in `build/test/build_cherrybomb.py`, copies of the vanilla T-51 mods' effects via Bear-Boar-Bird's `locked_enchantment`; legs Overdrive Servos, arms Kinetic Servos, torso Kinetic Dynamo, helmet Optimized Servos, no Pain Train), so the player cannot swap them; to check in game: each effect on a clean save, and the arms plus torso all setting the same actor value (`22B646`) stacking; (4) housekeeping: fold into the main PAX plugin, add the fin lesson to Alexandria. One unexplained crash to desktop on 2026-12-13 right after a leg install (not repeated; get a crash log first if it returns).

## 2026-12-13: Cherry Bomb paint session

Moved out of the handoff (paint, chrome, straps and pins are done and played):

  - **Bowl helmet, one lamp:** (details in the log) two lamps tested and failed. Two lamp models with two `AddOnNode121` nodes (the second turned 90 degrees) gave ONE beam, forward: the game spawns one headlamp light per helmet. So the owner's fallback holds: one central lamp. Built (`--lamp 0,11,131.5` (was 134, owner: a bit high), front centre of the ring, Chest bone), not installed (game was running), not seen. The two-lamp code (`--lamps`, `--turn`, plugin `lamps=` option) stays but is off. Next: see where the central lamp sits; own cherry-red paint; enchantments; push and PR (ask first).
  - **Next, Cherry Bomb:** (1) helmet lamp: DONE as one central lamp (the game gives one light per helmet, so the other lights cannot cast light that way; see above); (2) paint: own cherry red, fixed appearance (no player paint changes it, owner 2026-12-13, same as the Super T45 green; some sets only; untested in game for both); (3) mechanics: a worn enchantment per piece (legs Overdrive Servos, arms Kinetic Servos, torso Kinetic Dynamo, helmet Optimized Servos, no Pain Train); (4) housekeeping: push and open a PR (ask first), fold into the main PAX plugin, add the fin lesson to Alexandria, check the chrome look beside the paint. One unexplained crash to desktop on 2026-12-13 right after a leg install (not repeated; get a crash log first if it returns).

## 2026-12-13: bowl helmet rounds

Moved out of the handoff (the helmet is done and merged, PR #30):

- Two-lamp test (history): round 5 played: "looks great"; the lamp sat in the shoulder. The lamp's light is the `AddOnNode121` value node inside `pa_t51_headlamp.nif` (the OMOD `0016B6E6` has no light data), so a model with two lamps and two such nodes may light twice. `writebowl.py --lamps OUT` writes `CherryBombHeadlamps.nif` (the vanilla lamp twice, +-13 in suit X) and the plugin carries a copy of the headlamp OMOD (`xx000919`) pointing at it, swapped into the helmet's default combination. The connect point is centred (x 0, y 8, z 133, `--lamp`). TEST: Pip-Boy light on, do both lamps light the world? If yes, keep two; if not, one centred lamp. Then place them (front of the ring, probably).
- Round 5 (history): round 4 played: "solid and doesn't move, fantastic"; gap to the torso, and the lamp floated on the glass. Round 5: the cowl was only half a ring (the loose-part filter split it at a texture seam); it is now the whole neck cup (520 tris, welded by position). The headlamp is the vanilla connect point `p-Headlamp` in the helmet nif (it was on HEAD at the dome top); `writebowl.py --lamp x,y,z` (suit coordinates, default 17,-4,136.5, the right side of the ring) hangs it on the Chest bone. Next: two lamps, if the owner wants.
- Round 4 (history): round 3 played: bigger and the cowl closed the gap, but when the head turned everything came off the frame (it rides the HEAD bone). Round 4 anchors dome and cowl to the torso's Chest bone (`writebowl.py --bone`, default Chest; `--bone HEAD` is the old way), so the head turns inside a fixed bowl. Fallbacks: put the cowl on the torso piece; hide the helmet and put the parts on the torso.
- Round 3 (history): round 2 played: it works (head at height) but looked small. Round 3: scale 1.25 (was 1.08) plus the Nuka suit's neck cup as a cowling under the dome (`--cowl`, 140 tris, from `nukaspacesuitf_body.nif`) to close the gap to the torso. Install was refused because the game was running; close it and run `build/test/cherrybomb.sh`. Check size, gap, head/hair visibility.
- **Bowl helmet, round 2 installed, not played (2026-12-13):** a Cherry Bomb helmet piece (chem lab, Utility tab; uses up a T-51 helmet) with our own model (`models/writebowl.py`: the Nuka-Girl glass bowl and collar on the suit's HEAD bone) and the hair and head slots left free. Round 1 (vanilla model) equipped but sat sunk in the torso. Ask what they saw: head and hair visible, where the bowl sits; see `cherrybomb/notes.md`.

## 2026-12-13: Cherry Bomb lights session

Moved out of the handoff: the Cherry Bomb line that said "Running lights (white) were being added on 12-13; the helmet lamp pair is last. Then paint and enchantments (not built); the center post behind the helmet is still on watch." All of that is now done except the helmet lamps, paint and enchantments. Played this session: waist and heel brake lights (car tail light, collar and dome; glow from the training hat's red effect shader), leg running lights (white), shoulder running lights (white), launchers without the center post and lowered 4 units. Failed glow routes and the numbers are in `cherrybomb/notes.md`.

## 2026-12-13: handoff cleanup after the Cherry Bomb and Bear-Boar-Bird sessions

Moved out of the handoff (it read as the next step but was already done): "Next: tweaks to the back, then lights, paint and enchantments (not built)" for the Cherry Bomb, and the header "nothing new was played". Previous Cherry Bomb line, kept whole:

> **Cherry Bomb T-51 frame (test mod, branch `feature/cherrybomb`; 2026-12-12):** sentry launchers on the torso (approved) and a car tail fin per forearm (played, "looks solid"; left is the mirror twin of the right). Next: tweaks to the back, then lights, paint and enchantments (not built). Start with [`cherrybomb/notes.md`](cherrybomb/notes.md).

Also changed: `common.md` lost its stale "next session" and suit-theme tables (git history has them); the frame themes now live only in `roadmap.md`. Review behind it: `work/review/pax-session-review.md` (local, not committed).

## 2026-12-11: the two-set first release scope, replaced

Was (owner, 2026-12-03): Two armor sets (Scrappy Raider, Super T45) plus the advanced training with its helmet and holotapes. No third set. Replaced by the bigger 1.0 in the roadmap.

Two armor sets (Scrappy Raider, Super T45) plus the advanced training with its helmet and holotapes. No third set.

| Still to build | Notes |
|---|---|
| The master PAX holotape (terminal menu) | Design: `docs/lore/notes.md`, "Master holotape and training menu" |
| Training options: Stability Compensators x2, Crushing Blows (Basher 1), Servo Control x2 (Sniper 1, costs Agility), armor wear x2 | `docs/perks/notes.md`, "First release training options"; the wear method is untested |
| The training helmet in PAX, with a recipe on the tape and a found copy | Model done (`models/writehat.py`) |
| The Scrappy tape and the Super T45 tape, on the proven pickup mechanism | All tapes go in Sanctuary for testing; final places later |
| Release trims: the "PAX disguise: ..." test messages | Owner's call |


## The whole handoff as of 2026-12-08, before the split into handoff and log


Updated: 2026-12-03, from Steam Deck (VS Code)

**Where things live (since 2026-12-04):** all PAX work is in this repo: `docs/` (this handoff and the area notes), `build/`, `models/`, `papyrus/`. `work/` is git-ignored: renders in `work/renders/<topic>/`, old plugin and model backups in `work/backups/`, listening copies in `work/audio/`. Pictures go there, never `~/Downloads`. Rhodes holds only cross-project things.

**Any other device (phone, iPad):** branch from `main` in this repo with a typed branch (`feature/...`) and open the PR into `main`.

One PAX work stream, one handoff: this file. Area notes hold the detail.

### Now (2026-11-29, evening)
- **The Raider set works in game** (owner, 2026-11-29): six crafted Scrappy pieces with their junk, the torso's shotguns firing on block, arm effects, first-person arms.
- **The mod lives in `fo4-pax`:** `build/build.sh` then `build/install-mo2.sh` make the MO2 mod "PAX" (`PAX.esp`, 8 models, 1 script). Change the mod there.
- **"PAX" works as expected in game** (owner, 2026-11-29, on a fresh save from just after leaving the vault). Pieces crafted under the old plugin are gone from saves and need recrafting.
- The old test mods are in `~/Games/pax-archive/` on the Deck; the old builder is in Alexandria `historical/pax/`.

### First release (owner, 2026-11-29; scope set 2026-12-03)
**Scope (owner, 2026-12-03): TWO armor sets (Scrappy Raider and Super T45, both built and seen in game), plus the advanced training with its helmet and holotapes. No third set in this release.** Master tape and training menu design: [`lore/notes.md`](lore/notes.md), "Master holotape and training menu". Training options: [`perks/notes.md`](perks/notes.md), "First release training options". Build order: (1) a throwaway terminal test tape (menu conditions, Confirm script, perk in the Pip-Boy); (2) Stability Compensators; (3) Crushing Blows and Servo Control; (4) armor wear, after its own test perk; with the Scrappy and Super T45 tapes and the hat on the proven pickup mechanism.

*Superseded (2026-12-02, kept for the later-sets list):* a third set was open (candidates in [`sets/notes.md`](sets/notes.md): Devil X-02, Quantum X-01, Nuka T-51, the engineer's T-51, the T-60 / Tesla re-think, and a **Warmonger** set from the Assaultron plates, owner 2026-12-02: see `scratch/fo4-assault/handoff.md` and Alexandria `fo4-parts-index`, Assaultron plate armor; its parts are about power-armor wide and deep but 60 to 70 percent of its height, so they would be scaled up about 1.4 to 1.65 times in height and refitted to the power armor skeleton; not tried). Left to build: the base PAX holotape (terminal menu; untested), the training helmet (hat) into the PAX build with its recipe and a found copy, the Scrappy tape and the Super T45 tape on the proven pickup-sets-a-global mechanism, and where each is found (all in Sanctuary for testing).

| Item | State |
|---|---|
| Holotape that gives the advanced training options | Not built |
| Recipe among those options to craft a training helmet if it is lost | Not built |
| An already crafted training helmet, found in the world | Helmet model built (test plugin); not placed |
| Holotape that teaches the Scrappy Raider plans | Tape not built (unlock method passed in test); the armor works |
| Separate holotape that teaches the Super T45 plans | Armor built and seen in game (all six pieces and the disguise); tape not built |

Picking up any holotape gives the base one with the overview and that subject; finding another unlocks its section. Design: [`lore/notes.md`](lore/notes.md).

### Next
**Super T45: all six pieces and the disguise are built, installed and seen in game (owner, 2026-12-01).** Branch `fo4-pax` `feature/super-t45-arm` (PR opened; 29 commits). Each piece is the vanilla T-45 piece (same stats, its default combination) with our model, a constant enchantment (+1 Strength, so **17 with all six**; the frame gives 11) and a recipe at the power armor station under Utility that uses up the T-45 piece and the super mutant items. Record IDs `0x010008D0` to `0x010008EE`; the next free is `0x010008EF` (never reused).

| Piece | Look | Also uses up |
|---|---|---|
| Left arm | Heavy Gauntlet as a shield on the forearm; blocking: explosions x0.5, all damage x0.8 (perk) | Heavy Gauntlets |
| Right arm | Bladed Helmet on the shoulder, ground flat at the pauldron's inner end, the pauldron cut away under it (the bolted disc stays), a liner and plugs so the slots do not show sky; the Wrist Wraps' own cloth | Bladed Helmet |
| Left leg | Cage Helmet knee guard; cloth from the waistcloth model's boots | Cage Helmet |
| Right leg | Chain-link band round the shin; boot cloth | Super Mutant Chains |
| Torso | Heavy Armor front plate bent to the body's profile; the waistcloth's skirt (long back, short front and sides) | Heavy Armor (the waistcloth's model stays; it is no longer an ingredient, owner 2026-12-01) |
| Helmet | Far Harbor bearskin cowl over the T-45 helmet (model only: no new master; Yao Guai Hide is a base game record; Far Harbor's textures show it) | Super Mutant Helmet, Yao Guai Hide |

**The disguise (passed in game, owner, 2026-12-01):** every piece's enchantment has an effect that runs `PAX:SuperPiece`: it counts the worn piece in the global `PAXSuperCount` (`0x8EE`) and at six gives the player the ability `PAXSuperDisguise` (`0x8EC`, script `PAX:SuperDisguise`: out of combat they join `SuperMutantFaction`; the first hit by the player or a companion blows the cover; back after 20 quiet seconds). Below six the ability is taken away. Its "PAX disguise: ..." messages are test notices; trim them for release (owner's call).

How it is built (`fo4-pax`): `models/writesuper.py` merges parts into the vanilla T-45 models (`--piece left|right|lleg|rleg|torso|helm`); `models/makegreen.py` writes the green (the T-45's diffuse is a grey mask, the colour is a palette; the owner chose "worn", a hue shift that keeps each column's tones) and one material per piece type; `build/build_plugin.py` holds the pieces as the table `SUPER_PIECES`. Lessons for the next set: borrow the super mutant models' own shapes and fit them bone to bone (`borrow()`), and **cut borrowed cloth finer before fitting** (big triangles sag into the armor); a thin generated sheet or a rope will not survive a vertex-by-vertex fit; a see-through check from several directions finds gaps no edge check does; the fit knobs are constants at the top of the file (`SINK`, `GRIND_AT`, `LINER_*`, `KNEE_*`, `PLATE_*`, `WAIST_*`, `COWL_*`).

Not done or not checked:
- Companion hits on the disguise. Save and reload with all six worn.
- **Shield numbers checked in game (owner, 2026-12-01, full set, `cgf "PAX:SuperTest.Blast"`; its box says "Shield OFF" because it looks for the test perk):** a frag grenade cost 57 health not blocking and 0 blocking. The factors cut the raw 150 to about 60 before armor, which soaks about 93, so a grenade-size blast is absorbed whole; a much bigger blast would get through. Not tested: the all-damage x0.8 on bullets or melee. The owner accepts it, given the finicky timing.
- The cowl has three small flaws the owner left alone: a bit of the helmet at the top right, fur tangled with the right vent hose, a little fur through the left pauldron. `helm_cleanup()` fixes them but also cut the fur beside the face, so `HELM_CLEANUP = False`; fix one at a time if wanted.
- Left out: the red sash at the right knee (no red cloth source), the waistcloth's ropes and skulls, first-person detail on the arms (the first-person arms are plain green).
- Test mod `PAX Super Test` also holds a `SuperDisguise`; keep it unticked with PAX.

Next for Super T45: the PR; the holotape that teaches its plans and where the pieces are found (the early-path table in [`sets/notes.md`](sets/notes.md)).

**Super T45 disguise voice lines (owner's picks, 2026-12-05; exploration done, nothing built).** One build session, this task only. Why and how the lines were found: [`sets/notes.md`](sets/notes.md), "Disguise voice lines".
- **Disguise starts** (`PAXSuperDisguise` gained, six pieces worn): `0017396e` "See me. I am Super Mutant, standing before you."
- **Cover blown** (first hit by the player or a companion): `000e5595` "So...the real monster...is man..."
- Files: `sound\voice\fallout4.esm\crsupermutant\<id>_1.fuz` in `Fallout4 - Voices.ba2`. `0017396e` also exists under `crsupermutant02` and `crsupermutant03`; **`000e5595` exists only under `crsupermutant`**, so use that voice for both. Topic records: `0017396e` is a banter-scene line (`SCEN`, quest `DialogueSuperMutantConversations0x`, quest not start-game-enabled); `000e5595` is in quest `DN020`, topic `0xE5594`, `SCEN`. Neither is a bark topic, so `Actor.Say` on a normal topic will not find them without work.
- **Open questions the build must settle by testing (none verified):** (1) how a script can play a vanilla voice file or INFO from the player (options: a new `SNDR` pointing at the vanilla `.fuz` path, or a loose copy of the audio under our own path; `Say` on a hidden mutant is the fallback; whether an `SNDR` accepts a `.fuz` is untested); (2) the suit filter: the owner hears a "weird microphone and speaker" modulation on anyone in power armor, but the game data has no record for it (read from `Fallout4.esm` on 2026-12-05: `AudioCategoryZPowerArmorInterior` is only the suit's ambient hum, not a voice filter), so it is probably engine-side and may not apply to a played sound. Test the same line three ways in power armor: plain player-side playback, through output model `SOMDialogue_FX_RADIOPIPBOY` (`0x1643C5`), and through `SOMDialogue_FX_VertibirdRadio` (`0x1D0206`); the owner picks by ear. `SOMDialogue_FX_INTERCOM_*` are further options. (`SOMDialogue_FX_PA_*` are public-address effects, not power armor.)
- **Hooks:** start in `PAX:SuperDisguise` where the ability is gained and where the first hit blows the cover (the faction is dropped). **Owner, 2026-12-05:** the 20-second return replays the start line. Leaving the power armor plays no "end" line, but the disguise must stop: check in game that stepping out (or taking a piece off, which drops the count below six and removes the ability) leaves the player out of `SuperMutantFaction` at once and cancels the pending 20-second return, so nothing replays the start line or rejoins the faction afterward. Not yet checked whether the script removes the faction when the ability is taken away, or only when the cover is blown. Trim the "PAX disguise: ..." test messages at the same time (already on the release list).
- **Do not commit game audio.** Keep extracted `.fuz` files in git-ignored `work/audio/` for listening; a release that needs a loose copy is the owner's decision (assets from the game are never committed). Add the new records' ids to the next-free list (`0x010008EF` is now the PAX tab keyword on branch `feature/pax-recipe-tab`; check the plugin for the next free id).
- Done when: the start line plays on gaining the disguise and on every 20-second return, the cover-blown line plays on the first hit, nothing plays on leaving the suit, the disguise stops on leaving, the owner has picked the filter, and the test is recorded in `sets/notes.md`.

Also waiting: the training helmet into the PAX build with its tape, and the Raider tape (details in the old list below).

1. Hat: **the model is finished and passed in game** (owner, 2026-11-29; MO2 mod "PAX Hat Test": T-45 helmet, bolt-ons, hazard sign, glowing light, wires). Next: move it into the PAX build with the hat tape, its recipe and a found copy, all in Sanctuary for testing. Ground model is still the plain T-45; the neck cover is parked.
2. Build the Raider tape on the proven mechanism: a global gates the Raider recipes, a pickup tape sets it. The base PAX holotape (terminal menu with conditional entries) is still untested.

Discovery test **passed in game 2026-11-29** (lore notes, "First discovery test"): a locked recipe is hidden, a tape taken from the world or a container unlocks it and removes itself, and the unlock survives a reload.

Also: Super T45 brainstorm is in `attachments/notes.md` (2026-11-29). Raider check: remove the welded lining from a Scrappy piece and read its look, name and values. Predicted from the build script, untested: stays Scrappy; torso 400/200/100, helmet 200/100/50, limbs 200/50/25 (health/armor/energy).

Super T45 (agreed 2026-11-29, details in `attachments/notes.md`): new item consuming a basic T-45 piece, upgraded normally at the station (fallback: crafted at F), no base record overrides, no stats beyond T-45 except modest poison and chemical resistance. Open: shield and piston layout, more mods to survey. The name is **Super T45**, the armor set (extra armor bits); planned separately (owner, latest): a T-51 engineer set (servo arms wanted on one suit) and an X-01 utility set (stealth, jumping).

**Super T45, latest (2026-12-01, [`sets/notes.md`](sets/notes.md), replaces the layout above where they differ):** green super mutant look from rare early items; left arm gauntlet shield (less damage, 50% less explosive while blocking); +1 Strength per piece; faction disguise with the full suit. The console faction test passed (2026-12-01): disguise works, retaliation is weak. Removing it turns them hostile at once; one hit blows the cover (agreed). Test mod `PAX Super Test` (`fo4-pax` branch `feature/super-test`): the shield passed and its numbers are kept; the disguise script passed (companion hits untested).

Engineer set (owner, 2026-11-29): self repair, and robot workbench arms on a scaled-down workbench rail as a collar (`repair-bot/notes.md`).

Engineer's story and the note hunt (PR #60, merged 2026-11-29; `collection/notes.md`, "Reconciled"): one pickup per recipe set in any order, the first also gives the master (base PAX) holotape. The pickups **must be visible**; tool case or bare holotape is a later thought (owner).

Scrappy torso rack (2026-12-02, merged, `fo4-pax` PR #10; owner: "both look fantastic"): the combat shotgun takes its small box magazine (the drum overlapped the helmet's hose) and the right hip double's barrels are longer (0.75, was 0.55) so the muzzles clear the hip's metal piece. The owner also tested removing and re-adding a lining: no drift in the piece's limit; a base-plus-upgrade Scrappy (plate off the default mods, as on the T-45) is possible, not wanted yet.

Scrappy balance (2026-12-01, merged): Machete and Sledgehammer recipes, each arm +10% unarmed, brick arm ignores 10% armor, bladed arm poisons, volley arc 30 degrees, first-person brick on the hand; the owner reports it looks good. Not separately reported: volley damage per blast with the arms.

### Open
Release and lore:
1. ~~Which training options ship?~~ Resolved (owner, 2026-12-03): Stability Compensators x2, Crushing Blows, Servo Control x2, armor wear x2. Settled 2026-12-03: Crushing Blows needs Basher 1; Servo Control needs Sniper 1 and costs Agility. Still open: Servo Control rank 2's prerequisite, the wear option's name, stat and prerequisite.
2. ~~Does Super T45 hold back the first release?~~ Resolved (owner, 2026-12-02): it ships, with the Scrappy Raider. ~~Third set?~~ Resolved (owner, 2026-12-03): none; two sets.
3. Final places for the tapes and the found helmet. For testing, all tapes go in Sanctuary and move later (owner, 2026-11-29). Raider tape suggestion: near Outpost Zimonja.
4. Is the hat needed after training?
5. Does a section tape gate anything besides recipes?
6. Engineer: his name, whose voice tells his fate (given to the Brotherhood: captivity, execution or the wasteland), his home's location, and what "boomer" meant.
7. Do notes replace the SPECIAL or perk cost, add to it, or stand in for research?
8. T-51: the engineer set (latest) against the military or Gunner theme near Quincy, with a Nuka-World T-51 later.

Raider set:
- Not reported in game: save and reload with the torso script, frame rate, the volley's 35 degree width, crafting the torso and the new arm recipes, helmet headlamp, wear rate, movement with the new junk.
- Backup recipes for the shoulder junk (clock, glove, dog bowl, lunchbox).
- The crafting warning (a holotape or the download page); the SPECIAL cost.
- Recipes in a `PAX` bench section instead of Utility (patch written, lore notes).
- `fo4-pax` `models/` still carries old claw and shield code inside files the live models use.

### Raider rules that hold
- Each recipe consumes the matching Raider piece, from the inventory or the workshop, and may take a legendary; the recipe description does not show.
- Durability over protection: Raider II protection, about 2.5 times its health (attachment notes). Tune in play.
- Blocking with the torso worn fires one fan of pellets and uses one shell.

### Areas
| Area | Notes |
|---|---|
| Later sets: Devil X-02, Quantum X-01, Nuka T-51; T-45 and T-60 re-think | [`sets/notes.md`](sets/notes.md) |
| Lore, holotapes, discovery, training hat | [`lore/notes.md`](lore/notes.md) |
| Perks, augments, SPECIAL costs | [`perks/notes.md`](perks/notes.md), [`perks/power-armor-durability.md`](perks/power-armor-durability.md) |
| Overclocks and overcharges | [`overclocks/notes.md`](overclocks/notes.md) |
| Attachments: Raider set, shields, claws | [`attachments/notes.md`](attachments/notes.md) (a dated log; paths in it to `test1/` and `scripts/nif/` are old) |
| Secondary weapons (grenade key, jetpack slot) | [`secondary-weapons/notes.md`](secondary-weapons/notes.md) |
| Future options, not core: temporary turret mine, ambient fire, mounted guns, animations in armor, slim armor | [`future/notes.md`](future/notes.md) |
| Repair bot (BARB1E) | [`repair-bot/notes.md`](repair-bot/notes.md) |
| Engineer story, note hunt, places for sets | [`collection/notes.md`](collection/notes.md) |

Shared: [`common.md`](common.md) (goal and rules); [`concept-spec.md`](concept-spec.md) is the unverified starting draft.

### Shared
- Round 2 proofs, no scripts, all passed in game: worn stat effects, suit-only perk (free sprint), suit-only lock prompt, crafting the shield from the super mutant gauntlet. Their code is in the archived builder.
- Test mods Addictol (keep unticked: saves crashed with it, Alexandria `fo4-testing`), its crash logger and Address Library are installed in MO2; PAX does not depend on them.
- A game exit with no crash report (2026-11-27) was SteamOS's low-memory guard (`earlyoom`). Close the browser before testing; restarting the Deck is very slow (owner).
- Compiling: `fo4-pax` `build/compile.sh`; background in Alexandria `fo4-papyrus` and `fo4-deck-mo2-setup`.

### Older attachment ideas (parked)
- Left arm shield (a T-45 option): "blocking looks great" on the T-60; position accepted for now. Shield types: which, bonuses, SPECIAL stat; does Tesla differ from the reflect legendary; drawback; re-entry, reload and other suits unchecked.
- Claws (ritual, officer, Assaultron) passed on the T-60 apart from crafting. Open: worn or built in, which suits, damage, SPECIAL stat, ingredients, effects. Unexplained: claws stacked in one slot until a restart.
- How many attachments should PAX have, beside the skills that cost SPECIAL?

### Perks
State: design notes only, plus the shared proofs. Suit Lockpick: any suit. Suit Intrusion: now a T-60 / X-01 helmet module. Slower armor wear is a SPECIAL-cost augment, floor about 25%; method untested. The durability note is Gemini, partly checked; two setting or keyword names were wrong.

Next: a test perk to see whether `Mod Incoming Limb Damage` slows power armor wear (not yet built).

Open:
1. Which SPECIAL stat each augment costs (proposed table, unconfirmed).
2. Prerequisites: Crushing Blows, Servo Control, Fire Suppression (on hold). Rank 2 requirements and the guard stance name.
3. Slower armor wear: which SPECIAL stat, how many ranks (suggested 75/50/25%), and what method?
4. In game: stat trade effects on owned perks, health and reload; durability note items 2 and 4.

### Overclocks
State: design notes only, nothing tested.

Next: build the detection test.

Open: does `WornHasKeyword` see a vanilla mod on a worn suit, and can both bracer arms be counted (in game)?

### Secondary weapons
State: idea only; the launcher takes the jetpack's slot (owner), themed to X-01 with sentry and Nuka launchers. Untested: firing it as a grenade type.

### Repair bot
State: design notes only (BARB1E, a repair follower). A repair option is wanted, including out of combat through dialogue (owner, 2026-11-27); repair kit and perk ideas recorded. Obtained by find and repair (owner). Dialogue tree with a Repair slot proposed. Player voice: reuse stock lines, to be picked later. Voice: Automatron bleep sets A, B or C. Follower and eyebot mods compared offline.

Next: test whether a script can read and repair a worn power armor piece's condition.

Open: can it repair in combat, threshold, kit restock rate and cap, bot or perk does the repair, where the wreck goes and what the repair costs, whether Repair shows while not active, player voice lines, which bleep set, whether it repairs while not active, whether the plain Automatron eyebot works as the body.
