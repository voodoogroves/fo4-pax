# Berserker: handoff

Phase: Prototype
Updated: 2026-12-24. Branch: `feature/berserker-tether`.

- **State:** every gap in the sheet is built and installed: +100 DR gone, war cry, the legs tethered, no cooldown on the war cry, texts drafted. Read back from the plugin; **war cry played with the torso on (2026-12-23): 4 in range, 2 on others, 2 of 2 switched; torso off and a gun kill do nothing**. The +10% melee damage did not show in the Pip-Boy, so it was rebuilt as a timed perk (the Fury chem's pattern); **the Pip-Boy damage now goes up**. A second kill keeps the boost on. The leg tether works (`player.hasperk`: 1 with the torso, 0 without), played with the old Dense and Padded legs. **Changed 2026-12-24: Dense moved to the torso, Pneumatic on both legs, Padded gone** (as Bulwark; a melee suit must not be staggered). All six recipes craft. Pneumatic follows the torso. **Open: Dense's perk (`00245B04`) still read 1 with the torso off**; likely left in the save from the old Dense leg, to be confirmed. Not reported: the new names. The models did not change.
- **Files:** `build/berserker.py`, `models/writeberserker.py`, `papyrus/PAX/BerserkerRoar.psc`; quick build `build/berserker-quick.sh`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
1. The owner plays the sheet's checklist on a clean save with newly crafted pieces.
2. The owner edits the drafted words in [`text.md`](text.md) (helmet and both legs).
3. Merge the branch.

## Know first
- The tether copies Bulwark's ([`../production-spec.md`](../production-spec.md), "The tether rule"): marker `0x02000A63` on the torso, leg enchantments `0x02000A64` and `0x02000A65`.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
