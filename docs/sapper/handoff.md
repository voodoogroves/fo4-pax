# Sapper: handoff

Phase: Prototype
Updated: 2027-01-01. Branch `feature/balance-pass`: **the Medic Pump on the torso, the frag on the left leg, Explosive Shielding as the material, Lining D throughout (Dense and +1 Endurance are gone), level 13 to 18; built, not played.** Craft all six anew.

**Rebuilt as a T-45 bomb disposal suit (owner's yes on the look and the layout, 2026-12-31).** Built; installed in MO2's PAX 2026-12-31; the torso and right arm are played and work (owner). What it does: [`sheet.md`](sheet.md). How it got there: [`../second-look.md`](../second-look.md), "Sapper".

- **Pieces made before 2026-12-31 are the T-51's:** they keep their ids but changed or lost their effects. Craft new ones.
- **The mod as it was before** is in `~/Games/pax-build/backups/PAX-2026-12-31-before-t45-sapper`.
- Quick rebuild: `build/sapper-quick.sh` (`--records` for numbers and scripts only). Records: `build/sapper.py`. The look: `models/mockup_sapper45.py`, whose knobs the writer `models/writesapper45.py` also takes. Paint: `models/makesapper45.py`. Scripts: `papyrus/PAX/SapperDrop.psc`, `SapperBlanket.psc`, `SapperSight.psc`; the first two show test messages while their `Testing` is true.
- Pictures of the finished models: `work/renders/sapper/t45_built.png`, `t45_built_top.png`.
- The pads and parts add about 20,000 triangles. If the frame rate suffers, the pads are the place to save.

- **First play (owner, 2026-12-31):** the charge and wire spool on the belt clipped badly; both are off (`belt=1` in the mockup brings them back). Installed without them the same day.

- **The frag comes out of the wearer's pack** (owner, 2026-12-31): the Stimpak and the frag are each checked first, separately. Take the torso off and on once after this update, so the script starts fresh.

## Next
Play the checklist in the [sheet](sheet.md).

## Open for the owner
- ~~Should cars light up?~~ Yes, the ones that explode, as built (owner, 2026-12-31).
- The words in [`text.md`](text.md) are a first draft.

New ids: next free in Sapper's block is `0x04000A08`.
