Phase: Prototype

# Handoff: the scavenger hunt

Updated 2026-12-29. The quest that helps people find the suits, and Pharos's tape in Far Harbor. The design, the agreed rules and the test's checklist: [`../collection/hunt.md`](../collection/hunt.md). The room it leads to has its own handoff, `docs/paxs-place/handoff.md` (PR #175); read both.

## Where it stands

- **The marker to Pax's Place works (owner, 2026-12-29), on the third try.** What was wrong before: the quest runs and shows its objective, but every alias whose target is set in the plugin is empty after `Restart`. The three filled by the script had theirs. The script now fills all ten. The rest of the test is not played.
- **For the real quest:** fill the aliases from the script. Not known: whether plugin-set targets also come up empty without a restart. The stages (10, 20, 100) stay, but were not the cause.
- The test is the whole quest in small, in the test plugin PAX2: `build/test/hunt.py`, `papyrus/PAX/HuntTest.psc`. The real quest is not built.
- **Far Harbor is a master of PAX** (owner). PAX's own records now read `0x03000xxx` in the file, not `0x02000xxx`; a branch that adds PAX records must use that.
- **Pharos's tape is on the crate on the Far Harbor pier.** The owner saw it there and likes it. Not reported: that taking it unlocks the suit.
- **Pharos's helmet costs 1 Condensed Fog.** Built and installed, not played.
- **The training tape is still in the vertibird.** It has not moved to Pax's Place.
- **Branch:** the work goes on in `feature/paxs-place`, PR #175, worktree `work/wt-office`, on top of `feature/hunt-marker-test`, PR #173. Neither is merged; the owner says when.

## Watch out

- **What is installed comes from `feature/paxs-place`.** Build and install from there, or from `main` once both are merged. A build from this branch alone takes the room out of PAX.
- `Restart` locks every suit again, so test on a save that doesn't matter. The owner plans to use an earlier save with fewer conflicts.

## Next

1. **The owner plays the marker test,** PAX and PAX2 both ticked. Checklist and all commands: [`../collection/hunt.md`](../collection/hunt.md), "The marker test". In short, one at a time:

   ```
   cgf "PAX:HuntTest.Restart"
   cgf "PAX:Tapes.Unlock" 0
   cgf "PAX:Tapes.UnlockTraining"
   cgf "PAX:HuntTest.Where"
   ```

   The first find should mark the ladder in the Back Bay garage; the training should switch to the closest suit; each later find (numbers 1 to 8) should move the marker on. Then save and reload.
2. **If the marker works:** move the training tape to Pax's Place, rewrite its hint and spot, and add the list page to the master tape.
3. **Then the real quest in PAX,** told by `PAX:Tapes.Unlock` instead of looking every 2 seconds. Take the test out of PAX2.
4. The words, with the other tapes' words.

## Open

- Where in the room the training tape goes. Proposed: the work table.
- A save where the vertibird tape was already taken must still reach phase 2.

Backups from before the changes are in `~/Games/pax-build/`: `backup-pax2-1229/`, `backup-PAX-two-masters-1229.esp`, `backup-PAX-before-farharbor-tape-1229.esp`. All three are older than the room's move into PAX.
