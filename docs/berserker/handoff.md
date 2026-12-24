# Berserker: handoff

Phase: Prototype
Updated: 2026-12-23. Branch: `feature/berserker-tether`.

- **State:** every gap in the sheet is built and installed: +100 DR gone, war cry, Dense and Padded tethered, no cooldown on the war cry, texts drafted. Read back from the plugin; **war cry played with the torso on (2026-12-23): 4 in range, 2 on others, 2 of 2 switched; torso off and a gun kill do nothing**. The +10% melee damage did not show in the Pip-Boy, so it was rebuilt as a timed perk (the Fury chem's pattern). Not played: the new boost, Dense and Padded, the recipes. Temporary test messages are on for the rest. The models did not change.
- **Files:** `build/berserker.py`, `models/writeberserker.py`, `papyrus/PAX/BerserkerRoar.psc`; quick build `build/berserker-quick.sh`
- **What it should be:** [`sheet.md`](sheet.md).

## Next
1. The owner plays the sheet's checklist on a clean save with newly crafted pieces.
2. The owner edits the drafted words in [`text.md`](text.md) (helmet and both legs).
3. Take out the test messages (`Testing` in the script), then merge the branch.

## Open
- Names: should the built-in mods' words ("Bracers") be left out, as on Bulwark? Not decided for this set.

## Know first
- The tether copies Bulwark's ([`../production-spec.md`](../production-spec.md), "The tether rule"): marker `0x02000A63` on the torso, leg enchantments `0x02000A64` and `0x02000A65`.
- Pieces already crafted keep their old effects: craft new ones on a clean save.
