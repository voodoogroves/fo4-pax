# PAX 1.0: the punch list

2026-12-31. The one list of what is left before release, **besides the text pass and the pictures**. Tick things here. Where a line says "sheet", the exact steps are in that suit's `sheet.md` checklist; console setup is in [`play-session.md`](play-session.md).

Already played and working is not listed: Sapper's torso and right arm, Pharos's abilities, Black Goat's puncher layout, Scrappy's guns and arms, Pouncer's bleed, fear and jet, Cherry Bomb's launchers, the tapes, Pax's Place, and five of the nine trainings (the other four are in B4).

## A. Work at the desk (assistant, no game)

- [ ] **A1. Full clean build** with `build/build.sh`, into a separate folder, and compare it with the installed mod. No whole run is on record since Scrappy's build changed (2026-12-30). If it fails or differs, the release cannot be rebuilt.
- [ ] **A2. Build check for ids:** stop on a duplicate id, or one outside its block. Asked for in [`production-spec.md`](production-spec.md), never written.
- [ ] **A3. What the shipped files need:** check that every texture and material our models name is in the base game, the DLC or our own files. Open question: the handmade shotgun (Creation Club).
- [ ] **A4. "No shells" message:** Scrappy's torso says "PAX torso guns: no shells" on every block without shells, and no switch turns it off. Reword or remove (C1).
- [ ] **A5. Bring the old docs up to date:** [`compatibility.md`](compatibility.md) (its counts are from 2026-12-20, and it says Automatron is not a master in one place and that it is in another), [`roadmap.md`](roadmap.md), [`handoff.md`](handoff.md).

## B. Play (owner)

One save that never wore older pieces, everything crafted new, test messages on. Most important first.

**Changed or never played**
- [ ] **B1. Bulwark,** after the 2026-12-31 moves: Guardian from the left arm, also with another suit's torso; Medic Pump from the torso; Dense on the left leg; harder to stagger with the right leg. Guardian heals a companion and a settler, not enemies, and nothing happens out of combat. (sheet)
- [ ] **B2. Berserker:** sprinting costs less AP with the legs; war cry with another torso on; Reactive Plates hurt a melee attacker. His whole layout is unplayed. (sheet)
- [ ] **B3. Big Brother:** the disguise starts with all six on in any order, stops when one comes off, drops after a hit, and survives a save and reload. His whole layout is unplayed, and the helmet's script is new. (sheet)
- [ ] **B4. Trainings:** Blast Drill and Stability Compensators do something; Crushing Blows and Servo Control break nothing; Looming Presence takes two dividends; the Nuka mixer works with Fine Manipulation.

**Loose ends on suits already played**
- [ ] **B5. Pack Pouncer:** the landing blast (fun, or better than punching?), no fall damage, settlers stay friendly, save and reload. (sheet)
- [ ] **B6. Sapper:** the look while moving, reload on a launcher, the sight and the lamp. (sheet)
- [ ] **B7. Cherry Bomb:** no shot with the torso off or from another drink; companion and settlers unhurt. His sheet also says "Weapon away: a drink, no shot", but since 2026-12-25 the weapon should not matter: check that it fires. (sheet)
- [ ] **B8. Black Goat:** madness on enemies over level 50, and after quitting and relaunching; friends stay calm. (sheet)
- [ ] **B9. Scrappy:** one shell left gives one blast; carry weight on each leg; traffic light and toy car clear the head. (sheet)
- [ ] **B10. Pharos:** does the anchor cut into the foot when walking; reload at 15%.

**Every suit, while wearing it**
- [ ] **B11.** All six recipes craft; the material bonus works; the workbench offers nothing to swap; first-person arms look right; the headlamp works; frame rate is fine on the Deck.

**The hunt, on a fresh save, as a player would**
- [ ] **B12.** Start to finish without the console: taking the training tape points to the closest suit, each find moves the marker on, the Nuka-World and Far Harbor ones come last, and it survives a save and reload partway.
- [ ] **B13.** PAX added to a save already far along: the hunt waits for a first find, then starts.

## C. Small calls (owner)

- [ ] **C1.** Scrappy with no shells: a short message (new words), or nothing?
- [ ] **C2.** Big Brother's disguise: is 20 seconds right? Decide while playing B3.
- [ ] **C3.** Sapper's sight: should cars light up? A street has many.
- [ ] **C4.** Scrappy's recipes: which perks, if any?
- [ ] **C5.** Berserker: is the plain T-60 paint the final look?
- [ ] **C6.** Where does 1.0 go first? It decides the packaging (D2).

## D. Release, after A to C

- [ ] **D1. Test messages off** in the six scripts that still show them: `SentryGuardian`, `SuperDisguise`, `PharosFlash`, `PharosBeacon`, `SapperDrop`, `SapperBlanket`. Then the final full build.
- [ ] **D2. Packaging script:** archives, readme and zip. PAX has none; Regalia's `build/package.py` is the start.
- [ ] **D3. Test the zip itself:** installed by itself on a clean profile with a new save, no test mods: find a tape, craft a piece, wear it, save, reload.
- [ ] **D4. Page, requirements** (all DLC) **and what it changes in the game,** from `compatibility.md`.
- [ ] **D5. Tag and release record** under `docs/releases/`: build commit, file list with checksums, channel.
