Phase: Prototype

# Handoff: the scavenger hunt

Updated 2026-12-29. The quest that helps people find the suits, and Pharos's tape in Far Harbor. The design, the agreed rules and the checklist: [`../collection/hunt.md`](../collection/hunt.md). The room it leads to: [`../paxs-place/handoff.md`](../paxs-place/handoff.md); read both.

## Where it stands

- **The quest is in PAX itself** (`build/hunt.py`, `papyrus/PAX/Hunt.psc`), moved out of the test plugin, and played there. Not reported: a save and reload partway.
- **Played in the test plugin (owner):** a find starts it, the marker leads to the garage ladder, and with every suit found it completes. The markers in between were too far from the tapes, so **each now leads to the tape itself** (owner). Played at Grandchester, works. The way to another land stays on the game's own markers (owner: fine).
- **Finishing gives 200 XP and a closing message** (owner's idea; words are placeholders, `hunt done` in `../tapes/text.md`). Played, works.
- **The training tape is at Pax's Place,** on the work table's front edge. Played: the spot is good and it can be taken (owner).
- **PAX2 is free** for another session: an empty plugin, `build/test/build_pax2.py`, which says how to use it.
- Pharos's tape is on the crate on the Far Harbor pier, seen and liked. Not reported: that taking it unlocks the suit. His helmet's 1 Condensed Fog is not played.
- **Installed 2026-12-29, 14:07:** PAX and the empty PAX2; PAX again with the new markers. Backups: `~/Games/pax-build/backup-installed-1229-1406/` (the test version) and `backup-installed-1229-1410/`.
- **In `main` since 2026-12-29** (PR #173 and #175).

## Watch out

- **Build from `main` or a branch that has it.** An older branch takes the room and the quest out of PAX.
- **The script fills every alias.** Targets set in the plugin came up empty after `Restart`, and no marker showed. Not known: whether they also do without a restart.
- `Restart` locks every suit again, so use a save that doesn't matter.
- Far Harbor is a master of PAX (owner): our own records read `0x03000xxx` in the file.

## Next

1. **Play it in PAX.** Checklist in `hunt.md`. One at a time:

   ```
   cgf "PAX:Hunt.Where"
   cgf "PAX:Hunt.Restart"
   cgf "PAX:Tapes.Unlock" 0
   cgf "PAX:Tapes.UnlockTraining"
   ```

2. **Play the master tape's new menu** (PR #177, installed): the list of areas is in its Custom Power Armor folder, one line for each suit still missing, once the training tape is found.
3. The words (stages, objectives, hints), with the other tapes' words.
