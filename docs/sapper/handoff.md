# Sapper: handoff

Phase: Prototype
Updated: 2026-12-31. Branch `feature/sapper-second-look`, worktree `work/wt-sapper`.

**Rebuilt as a T-45 bomb disposal suit (owner's yes on the look and the layout, 2026-12-31).** Built; **not installed yet**: the game was running (2026-12-31). The finished build waits in `~/Games/pax-build/PAX`; close the game, run `build/install-mo2.sh`, and delete the old `SapperHandy`, `BlanketTest` and `BlanketCover` `.pex` from the installed mod; not played. What it does: [`sheet.md`](sheet.md). How it got there: [`../second-look.md`](../second-look.md), "Sapper".

- **Pieces made before 2026-12-31 are the T-51's:** they keep their ids but changed or lost their effects. Craft new ones.
- **The mod as it was before** is in `~/Games/pax-build/backups/PAX-2026-12-31-before-t45-sapper`.
- Quick rebuild: `build/sapper-quick.sh` (`--records` for numbers and scripts only). Records: `build/sapper.py`. The look: `models/mockup_sapper45.py`, whose knobs the writer `models/writesapper45.py` also takes. Paint: `models/makesapper45.py`. Scripts: `papyrus/PAX/SapperDrop.psc`, `SapperBlanket.psc`, `SapperSight.psc`; the first two show test messages while their `Testing` is true.
- Pictures of the finished models: `work/renders/sapper/t45_built.png`, `t45_built_top.png`.
- The pads and parts add about 21,000 triangles. If the frame rate suffers, the pads are the place to save.

## Next
Play the checklist in the [sheet](sheet.md).

## Open for the owner
- Should cars light up? A street has many.
- The torso asks for Science! 4, late for an early suit.
- The words in [`text.md`](text.md) are a first draft.

New ids: next free in Sapper's block is `0x03000A06`.
