# Mercury (the overclock X-01): handoff

Phase: Concept, after 1.0 (the look is built, played and approved; three abilities in a first test build, partly played)
Updated: 2026-12-29. Everything decided and every look round: [`notes.md`](notes.md). There is no sheet yet.

**The look is approved (owner, 2026-12-31): Chrome Under, "looks much better now and feels more 'mercury'".** Six pieces on the X-01, in `main` (PR #180), installed in the MO2 test mod `PAX2` and seen in the game. The main PAX plugin does not have it.

- **What it is now:** white Institute paint, gray hoses, chrome on the bare metal, the chest's logo in color, "X01 - P4-10" on the back, a green helmet lamp, twinkling blue LEDs, steady blue ankle pucks, three applicators on each forearm, three sensors on each shin, a Stealth Boy under the chest, a synth component in the collar.
- **Left out on purpose (owner):** the recall beacons, as no spot suited them; the applicators and LEDs in first person, as they are on the outside of the arms.

## Color, round 13 (owner, 2026-12-31): Chrome Under is the look
The owner likes the white but wanted more chrome. Two sets are in `PAX2` beside the all-white one (same helmet, same abilities):
- **Mercury Chrome Under, played and approved, helmet unchanged:** shoulder skirts, upper arms, back, hips, heels, knee discs, plus the hip plate and the riveted thigh panel (the owner's arrows) and the lower back of the calves, which tucks under the band above it. The rule: chrome body, white armor plates.
- **Mercury Chrome Over, not chosen:** collar, shoulder tops, forearms, feet, knee discs; the back's lettering turns white.
- Which plate goes where: `LOOKS` in `models/mercuryplates.py`; any plate can move from one to the other. Drawn in `work/renders/mercury/chrome2/`. To do at the next build: make Chrome Under the plain "Mercury" and drop the other two.

## Next: the mechanics, after the color (owner)
**Every piece gets two things,** as Mercury, Kaiju and Aegis are end-game suits (owner, 2026-12-31). The second one on each piece is not designed; the arms wait for that.
1. Read "Abilities" in [`notes.md`](notes.md): the table, and what is the owner's and what is only proposed.
2. **Try the risky ones first:** a test build is in `PAX2` since 2026-12-29 (branch `feature/mercury-mechanics`), **partly played**. Craft new pieces, as old ones have no effects.
   - **Chest:** the Chinese Stealth Suit's cloak, as in the Assaultron frame's Infiltration Systems (owner): 50 while sneaking with AP left, and it drains 2 AP only while moving. The first build's free cloak was too strong (owner, 2026-12-31). **Played, works (owner, 2026-12-31):** it drains AP and the fusion core, and stops when AP runs out. **Left leg:** melee in VATS reaches twice as far, only out of combat. It does not need Blitz (owner) and multiplies with it: 4 times at rank 1, 6 at rank 2. No script in either.
   - **Recall, by hand:** two aid items, "Mercury Beacon (test)" and "Mercury Recall (test)". Nothing goes off at low health yet, and the right leg does nothing.
   - **Played (owner, 2026-12-29): the leg's longer reach works in the suit.** In Sanctuary, from across the street, Codsworth and the training dummy could be targeted in VATS with the leg and not without it, with no Blitz perk. That was at 5 times, too far without Blitz (owner: a moderate increase), so it is 2 times now, not played.
   - To see: does the attack itself carry you there and hit; how far it reaches with Blitz; does it stop in combat; does Recall work nearby, from another cell and in a fight.
3. **Decided (owner, 2026-12-29):** left arm day, right arm night; left leg Long Blitz, right leg Recall; overclock has no cost; BioCommMesh is shared with Scrappy's helmet; the beacon costs one Institute pulse grenade plus circuitry; Recall's cooldown is one in-game day.
4. Then a sheet, as the other suits have.

**Proposed:** the beacon item gets Mercury's white, chrome and blue, now that the suit does not wear one.

## Know before touching it
- **Build and install, game closed:** `build/test/mercury.sh` (`--build-only`, `--install-only`), about 40 seconds. It needs a finished `build.sh` and the unpacked sources in the git-ignored `work/x01/src`.
- **`build/test/pax2.sh` replaces this suit's plugin with an empty one,** as it writes to `PAX2` too. `mercury.sh` puts it back.
- `models/mockup_mercury.py` sets every part's place and size; `writemercury.py` writes the pieces, lights and lamp; `makemercury.py` paints the textures (lettering, logo, hoses, chrome). Records: `build/test/build_mercury.py`, ids `0x0100081A` to `0x0100082F` (look), `0x01000840` to `0x0100084A` (abilities) and `0x0100084B` to `0x0100086E` (the two chrome sets) in `PAX2.esp`. Scripts: `papyrus/PAX/Mercury*.psc`.
- A helmet keeps the lamp it was crafted with: after a change to the lamp, craft a new one. Paint and model changes show on the pieces you have.
