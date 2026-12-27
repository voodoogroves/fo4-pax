# Buddy worker: handoff

Phase: Prototype (first fit; the guard and the medic are concept)
Updated: 2026-12-27. Branch `feature/buddy-worker`, not pushed. Look: [`notes.md`](notes.md); the suit in one page: [`sheet.md`](sheet.md); words: [`text.md`](text.md).

- **Look approved for a first fit** (owner, 2026-12-27: "let's go ahead and work on this one model first"): picture `work/renders/buddy/v9_dome.png`.
- **Built and installed 2026-12-27, not played:** six pieces, twelve paints, records, in the MO2 mod `PAX`. No effects. The plugin from before is in `~/Games/pax-build/backup-buddy-1227`.

## Next
1. The owner tries it on: the checklist in [`sheet.md`](sheet.md).
2. Fix the fit, one thing per round.
3. Then decide what each piece does.

## Know before touching it
- Rebuild and install, game closed: `build/buddy-quick.sh`; `--records` for the plugin only.
- `models/mockup_buddy.py` places and paints everything; `on=` says what bone a part rides, `models/writebuddy.py` makes the models from it. The vanilla raider pieces are emptied and their parts put back one by one, so any of them can be left out.
- The shell is cut at `hatch=-9`: what is behind it rides `Tank_Armor`, as the raider's back plate does, or it would stay behind when the suit opens.
