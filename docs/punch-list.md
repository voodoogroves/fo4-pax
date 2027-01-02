# PAX 1.0: the punch list

2026-12-31. The one list of what is left before release, **besides the text pass and the pictures**. Tick things here. Where a line says "sheet", the exact steps are in that suit's `sheet.md` checklist; console setup is in [`play-session.md`](play-session.md).

Already played and working is not listed: Sapper's right arm, Pharos's reload, marking and material, Black Goat's first puncher layout, Scrappy's guns and arms, Pouncer's bleed, fear and jet, Cherry Bomb's launchers, the tapes, Pax's Place, and five of the nine trainings (the other four are in B4).

## A. Work at the desk (assistant, no game)

- [x] **A1. Full clean build** with `build/build.sh`, run into a separate folder 2026-12-31: it finishes, and matches the installed mod. All 313 files are there; models, materials, textures and plugin are identical, and the 37 scripts do the same (the compiler stamps the time and shuffles the order). One thing not covered: some model scripts read the game's unpacked files from `~/Games/pax-build/extracted` whatever folder is being built, so this was not a test on an empty machine.
- [x] **A2. Build check for ids** (`build/ids.py`, every plugin build runs it): stops on a duplicate id, or one outside its block. Today's plugin passes; three broken copies were caught.
- [x] **A3. What the shipped files need** (`build/needs.py`): the base game, all DLC, and the Creation Club Handmade Shotgun for Scrappy's torso (C7).
- [x] **A4. "No shells" message:** reworded (C1).
- [x] **A5. Old docs brought up to date:** [`compatibility.md`](compatibility.md), [`roadmap.md`](roadmap.md), [`handoff.md`](handoff.md).

## B. Play (owner)

One save that never wore older pieces, everything crafted new, test messages on. Most important first.

**Changed or never played**
- [ ] **B1. Bulwark,** after the 2026-12-31 moves and the 2027-01-01 left leg: Guardian from the left arm, also with another suit's torso; Medic Pump from the torso; AP back while standing still from the left leg; explosions hurt a little less with every piece; harder to stagger with the right leg. Guardian heals a companion and a settler, not enemies, and nothing happens out of combat. (sheet)
- [ ] **B2. Berserker:** a melee kill gives AP back (left leg); attackers get hurt by the right leg alone; war cry with another torso on; Reactive Plates hurt a melee attacker. His whole layout is unplayed. (sheet)
- [ ] **B3. Big Brother:** the disguise starts with all six on in any order, stops when one comes off, drops after a hit, and survives a save and reload. His whole layout is unplayed, and the helmet's script is new. (sheet)
- [ ] **B4. Trainings:** Blast Drill and Stability Compensators do something; Crushing Blows and Servo Control break nothing; Looming Presence takes two dividends; the Nuka mixer works with Fine Manipulation.

**Loose ends on suits already played**
- [ ] **B5. Pack Pouncer:** the landing blast (fun, or better than punching?), no fall damage, settlers stay friendly, save and reload. (sheet)
- [ ] **B6. Sapper:** the 2027-01-01 split: Stimpak from the torso at 50%, frag from the left leg at 40%, explosions hurt less with every piece; the look while moving, reload on a launcher, the sight and the lamp. (sheet)
- [ ] **B7. Cherry Bomb:** sprinting costs clearly less AP with both arms (new 2027-01-01); no rads from a Nuka Cherry with the helmet on (new); no shot with the torso off or from another drink; companion and settlers unhurt. His sheet also says "Weapon away: a drink, no shot", but since 2026-12-25 the weapon should not matter: check that it fires. (sheet)
- [ ] **B8. Black Goat:** the 2027-01-01 layout: bleed from the left leg, both arms hit harder, madness from the right leg, also with another torso; madness on enemies over level 50, and after quitting and relaunching; friends stay calm. (sheet)
- [ ] **B9. Scrappy:** one shell left gives one blast; carry weight on each leg; traffic light and toy car clear the head. (sheet)
- [ ] **B10. Pharos:** the 2027-01-01 split: Stimpak from the torso at 50%, flash from the helmet at 30%, Hold Steady from the right leg; does the anchor cut into the foot when walking; reload at 15%.

**Every suit, while wearing it**
- [ ] **B11.** All six recipes craft; the material bonus works; the workbench offers nothing to swap; first-person arms look right; the headlamp works; frame rate is fine on the Deck.

**The hunt, on a fresh save, as a player would**
- [ ] **B12.** Start to finish without the console: taking the training tape points to the closest suit, each find moves the marker on, the Nuka-World and Far Harbor ones come last, and it survives a save and reload partway.
- [ ] **B13.** PAX added to a save already far along: the hunt waits for a first find, then starts.

## C. Small calls (owner, answered 2026-12-31)

- [x] **C1.** Scrappy with no shells says "Insufficient shotgun shells to fire." Built and installed, not played.
- [x] **C2.** Big Brother's disguise comes back after 60 seconds out of combat (was 20). Built and installed, not played; check it with B3.
- [x] **C3.** Sapper's sight lights the cars that explode. That is how it is built: only cars that blow up are in its list, and wrecks are not lit.
- [ ] **C4. Review every recipe and the trainings' perks** (owner): materials, perks and the lowest level, all on one page: [`recipes.md`](recipes.md). The aim: suits spread well over the levels, tuning recipes where needed (owner, 2026-12-31).
- [ ] **C5.** Berserker's own plates use the standard T-60 paint. Keep it, or give him a color of his own?
- [x] **C6.** Nexus Mods first.
- [x] **C7. Scrappy's two right-hand shotguns** stay. All DLC and the Creation Club bundle (Anniversary Edition), which has the Handmade Shotgun, are requirements.

## D. Release, after A to C

- [ ] **D1. Test messages off** in the six scripts that still show them: `SentryGuardian`, `SuperDisguise`, `PharosFlash`, `PharosBeacon`, `SapperDrop`, `SapperBlanket`, and `BerserkerLust` (new 2027-01-01). Then the final full build.
- [ ] **D2. Packaging script, for Nexus:** archives, readme and zip. PAX has none; Regalia's `build/package.py` is the start.
- [ ] **D3. Test the zip itself:** installed by itself on a clean profile with a new save, no test mods: find a tape, craft a piece, wear it, save, reload.
- [ ] **D4. Page, requirements** (all DLC, and the Creation Club bundle or at least the Handmade Shotgun; check Nexus's rule on Creation Club models inside a mod's own files before uploading) **and what it changes in the game,** from `compatibility.md`.
- [ ] **D5. Tag and release record** under `docs/releases/`: build commit, file list with checksums, channel.
