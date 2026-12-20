# Berserker (second PAX sentry suit)

Automatron Wasteland sentry armor fitted over the T-60 frame. Taunt on a melee kill plus a small in-combat power armor health addition (design: owner, 2026-12-19). Third suit (Nuka-World) comes later; first is Bulwark (`docs/sentry/notes.md`).

## Legs (mockup only, 2026-12-19; to be finished in game)

The Sentry Bot Butcher's own plates: 05 and 06 (`sentry{left,right}legwastelandarmor_NN.nif`), worn swapped (left leg wears the right file). Mockup: `models/mockup_berserker.py` (extracted plates in `work/berserker/src`, git-ignored).

```
python3 -I models/mockup_berserker.py legs --left 05 --right 06 --swap --wh 0.65,1.0 --pitch 22 --roll-l=-4.5 --roll-r=4.5 --at-l=-16,7.7,38 --at-r=15.5,7.7,38 --spin-l=40 --spin-r=-40
```

Owner: more tweaking in game. The T-60 ankle loop and its 172-triangle part are cut as in Bulwark; the thin grey spikes beside the feet remain (part not identified).

## Chest, shoulders, arms, head (mockup only, 2026-12-20; the initial modeled placement, to be finished in game)

All from the Sentry Bot Butcher's Wasteland plates (extract with `baunpack "<FO4>/Data/DLCRobot - Main.ba2" -- <substring>` inside `work/berserker/src`; the file names do not always contain "wastelandarmor"). Same mockup script, `models/mockup_berserker.py`.

- **Chest:** `sentrywastelandfrontarmor_06.nif` on the front of the T-60 torso.
  `python3 -I models/mockup_berserker.py chest --scale 0.75 --pitch -45 --at 0,18,119`
- **Shoulders:** the T-60 shoulder cap with the hole is peeled off; the Wasteland caps (`sentryarmleftwastelandarmor_03`, `sentryarmrightwastelandarmor_04`, cap only) go on, scale 1.38, no roll or pitch.
- **Forearms:** leg plate 02 (the half barrel, `sentryleftlegwastelandarmor_02.nif`) mirrored on the right forearm, scale 0.75, spin -90, where the old right sleeve was. Plate 09 on the left forearm with its shin part (everything above z 40) removed, so barrel and barbs only, spin 90.
  `python3 -I models/mockup_berserker.py arms --scale 1.38 --pitch 0 --roll 0 --at-l=-28,-6,135 --at-r=28,-6,135 --lf -33,-6,96 --lf-spin 90 --lf-file sentryleftlegwastelandarmor_09.nif --lf-barrel --rf 33,-6,96 --rf-spin=-90`
- **Head:** `sentryheadwastelandarmortype1_07.nif` with the jaw (its biggest loose part) dropped, on the back of the T-60 helmet, tipped 65, base just above the hoses.
  `python3 -I models/mockup_berserker.py head --file sentryheadwastelandarmortype1_07.nif --dropjaw --scale 1.6 --pitch 65 --at 0,-13.5,150.8`
  (`--flat` squashes the whole plate, spikes too; the owner rejected it.)
- Other head plates seen (proofs in `work/renders/berserker/heads/`): 11 ram-horn skull, 08 bull skull, 10 spiked skull, 05 skull cap, 01/02 face masks, jangles dome, teddy.
- Not started: waist, rear plate, real model, records, the melee-kill taunt, the in-combat power armor health effect.
