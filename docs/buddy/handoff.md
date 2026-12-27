# Buddy worker: handoff

Phase: Prototype (first fit; the guard and the medic are concept)
Updated: 2026-12-27. Branch `feature/buddy-worker`, not pushed. Look: [`notes.md`](notes.md); the suit in one page: [`sheet.md`](sheet.md); words: [`text.md`](text.md).

- **Look approved for a first fit** (owner, 2026-12-27: "let's go ahead and work on this one model first"): picture `work/renders/buddy/v9_dome.png`.
- **Built and installed 2026-12-27:** six pieces, twelve paints, records, in the MO2 mod `PAX`. No effects. The plugin from before is in `~/Games/pax-build/backup-buddy-1227`.

- **Round 1, played (owner, 2026-12-27), and fixed the same day, not played again:**
  - The dome's hood showed the robot's insides: its texture places fit none of the Protectron's sheets. It has a plain worn yellow of its own now (`enamel`).
  - The valve wheel was sunk in the back of the shell: the back is pulled in (`tuck`).
  - The shell's side flaps clipped the arms: each is now an elbow cuff on its forearm (`cuffup`, `cuffout`).
  - The vice grips were too big and sank into the hands: 0.95 to 0.75 in size, and off the wrist (`vice`, `vt`, `vu`).
- **Headlamps white (owner, 2026-12-27), not played:** they match the real beam's bulb: white at 1.2 (first cream at 2.0, then 0.8; `LIGHTS`, `STRENGTH` in `models/writebuddy.py`). The orange ones are unchanged.
- **Lamps moved (owner's screenshots, 2026-12-27), not played:** the shoulder ones in toward the head and sunk into the fender (they hung on its handle), the rear ones centered on the fender's back and sunk, the belly ones 2 in. The Protectron shell's own small work lights, half hidden behind the fenders, are gone (`work=1` brings them back). The orange lenses at 2.0 came out yellow: now 1.0.
- **Lamps and glass "look good now mostly" (owner, 2026-12-27).** The leather brown plates behind the thighs looked out of place: yellow now, not played (`thigh=1`; 2 is plain metal, 0 the leather). Both drawn: `work/renders/buddy/v13_thighs.png`.
- **Canopy glass, fixed, not played:** the pale streaks were the Nuka-Girl helmet's rubber ring on the shared sheet; the whole dome now takes one plain spot of it (`CLEAR`).
- **Helmet light works in game (owner, 2026-12-27).** The first try did not show at all: the raider's own lamp should have stuck 7 out of the shell and was not in the owner's screenshot; why is not known. Now the T-51 lamp mod Aegis and Sapper use (`LAMP_MOD`), inside a tractor headlamp on the center line just below the glass (owner's pick; first tried on the hood's right side) (`headl`, `headx`..; `LAMP`). It turns with the body, not the head. A helmet crafted before this keeps the old lamp mod: craft a new one. Scrappy uses the raider lamp too and its lamp was never checked in game.
- **Good (owner):** "the lift hands look nice". The face shows behind the glass (the owner's screenshot).

## Next
1. The owner tries it on: the checklist in [`sheet.md`](sheet.md).
2. Fix the fit, one thing per round.
3. Then decide what each piece does.

## Know before touching it
- Rebuild and install, game closed: `build/buddy-quick.sh`; `--records` for the plugin only.
- `models/mockup_buddy.py` places and paints everything; `on=` says what bone a part rides, `models/writebuddy.py` makes the models from it. The vanilla raider pieces are emptied and their parts put back one by one, so any of them can be left out.
- The shell is cut at `hatch=-9`: what is behind it rides `Tank_Armor`, as the raider's back plate does, or it would stay behind when the suit opens.
