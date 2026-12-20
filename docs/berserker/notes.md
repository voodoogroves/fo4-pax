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

## Spikes borrowed from other plates (mockup only, 2026-12-20)

Plates from one family share a file space, so loose parts of one can be copied onto another and land in place (`--borrow`, `--rf-borrow`, `--leg-borrow`). Single cones can be placed by hand (`--extra spike:FILE:PART,scale,dx,dy,dz,x,y,z`, tip along (dx,dy,dz), middle at x,y,z). Plate 10's spikes are its loose parts 19-29 (32-tri cones 19-26, 20-tri 27-28, 10-tri 29 and studs 30-37, thin barbs 38-46).

- **Chest:** the four outer cones of front plate 10 (parts 23-26) onto plate 06: add `--borrow sentrywastelandfrontarmor_10.nif:23-26` to the chest command. The rest of plate 10 (rib bands, centre plate) is not used; its front barbs dangle on 06.
- **Forearms:** plate 09's barbs (parts 3-7, 9-11, 18-27, 29-30) onto the right forearm drum: add `--rf-borrow sentryleftlegwastelandarmor_09.nif:3-7,9-11,18-27,29-30` to the arms command (the left forearm is plate 09 with its shin part cut, `--lf-barrel`).
- **Legs:** grafting 09's barbs onto plates 05/06 did not work (the plates are not built on the same drum; spikes bury or poke past the feet). Instead six cones (plate 10 part 23) placed by hand on the shins, asymmetric, scale 0.4 to 0.55:
  `--extra spike:sentrywastelandfrontarmor_10.nif:23,0.55,-0.85,0.25,0.45,-29,10,48` `...:23,0.45,-0.8,0.4,-0.4,-28,16,30` `...:23,0.4,-0.4,0.8,0.45,-24,23,54` `...:23,0.55,0.9,-0.1,0.4,30,6,40` `...:23,0.4,0.5,0.75,0.4,26,23,46` `...:23,0.45,0.85,0.3,-0.4,28,12,24` (each prefixed `--extra spike:sentrywastelandfrontarmor_10.nif:` on the legs command).
- **Other blade and spike plates seen** (proofs in `work/renders/berserker/blades/`): front 10 (rib cage, studded centre plate), front 08 (plain ribs), arm 08 (stacked plates with two big blade cones), arm 09 and 10 (studded bands), waist 03 (spiked half-rings), top 10 (arch with two skulls and a spike). Not placed yet.

## Shoulder spikes (mockup only, 2026-12-20)

Five hand-placed cones (plate 10 part 23, scale 0.4 to 0.6) seated on the shoulder caps, asymmetric: two on the left cap (a tall one by the neck ring, a long one angled out over the edge), three on the right (tall by the ring, a long outer one, a short one pointing back). Add these `--extra`s to the arms command (each `--extra spike:sentrywastelandfrontarmor_10.nif:23,...`):
`0.6,-0.3,0,1,-30,-6,144` `0.5,-0.8,0,0.6,-41,-8,136` `0.5,0.2,0.1,1,24,-8,144` `0.6,0.8,-0.1,0.5,38,-6,136` `0.4,0,-0.6,0.8,16,-4,141`.
The caps span x 10 to 46 (mirrored for the left), z 122 to 148; a first try 6 units higher floated off the caps.

## Chest centre plate spikes (mockup only, 2026-12-20)

Four hand-placed cones (plate 10 part 23, scale 0.3 to 0.4) on the front face of plate 06's centre plate (its loose part 12: x -6 to 6, z 113 to 134, front face normal about (0, 0.97, 0.24)), staggered up the plate and fanned. Add to the chest command (each `--extra spike:sentrywastelandfrontarmor_10.nif:23,...`):
`0.35,-0.3,0.9,0.3,-2,32.7,119` `0.4,0.35,0.9,0.2,3,29.8,125` `0.3,-0.2,0.8,0.55,-3,27.4,130` `0.3,0.5,0.8,0.3,5,31.5,121.5`.
They are short (studs or barbs); longer or more of them is an easy bump.

## Where to pick up (end of the mockup stage, 2026-12-20)

Every piece is placed in the mockups above (legs, chest and chest spikes, shoulders and spikes, both forearm drums, head plate). Owner: finish the tuning in game. Next: build the real model with a `writeberserker.py` in the style of `writesentry.py` (the `moved()` placement function in `mockup_sentry.py` is exposed as `moved.last_move` for the writers), the records and ids in `build/MAP.md` and `build/berserker.py` (next free id `0x020009B3`), the melee-kill taunt script, the in-combat power armor health effect, names and recipes.
