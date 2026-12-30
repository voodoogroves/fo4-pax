# Mercury (the overclock X-01): handoff

Phase: Concept, after 1.0 (the look is built, played and approved; no abilities yet)
Updated: 2026-12-29. Everything decided and every look round: [`notes.md`](notes.md). There is no sheet yet.

**The look is done for now (owner, 2026-12-29).** Six pieces on the X-01, in `main` (PR #180), installed in the MO2 test mod `PAX2` and seen in the game. The main PAX plugin does not have it.

- **What it is now:** white Institute paint, gray hoses, chrome on the bare metal, the chest's logo in color, "X01 - P4-10" on the back, a green helmet lamp, twinkling blue LEDs, steady blue ankle pucks, three applicators on each forearm, three sensors on each shin, a Stealth Boy under the chest, a synth component in the collar.
- **Left out on purpose (owner):** the recall beacons, as no spot suited them; the applicators and LEDs in first person, as they are on the outside of the arms.

## Next: the mechanics, in a session of their own (owner)
1. Read "Abilities" in [`notes.md`](notes.md): the table, and what is the owner's and what is only proposed.
2. **Try the risky ones before building anything:** the list "Test first" there. The first two decide the legs: whether Blitz works in power armor at all, and whether the player can be moved in power armor, also across a loading screen.
3. **For the owner to decide:** which arm is day and which is night; which leg is Long Blitz and which is Recall; whether overclock has a cost; whether BioCommMesh may be shared with Scrappy's helmet; the beacon's cost and Recall's cooldown.
4. Then a sheet, as the other suits have.

**Proposed:** the beacon item gets Mercury's white, chrome and blue, now that the suit does not wear one.

## Know before touching it
- **Build and install, game closed:** `build/test/mercury.sh` (`--build-only`, `--install-only`), about 40 seconds. It needs a finished `build.sh` and the unpacked sources in the git-ignored `work/x01/src`.
- **`build/test/pax2.sh` replaces this suit's plugin with an empty one,** as it writes to `PAX2` too. `mercury.sh` puts it back.
- `models/mockup_mercury.py` sets every part's place and size; `writemercury.py` writes the pieces, lights and lamp; `makemercury.py` paints the textures (lettering, logo, hoses, chrome). Records: `build/test/build_mercury.py`, ids `0x0100081A` to `0x0100082F` in `PAX2.esp`.
- A helmet keeps the lamp it was crafted with: after a change to the lamp, craft a new one. Paint and model changes show on the pieces you have.
