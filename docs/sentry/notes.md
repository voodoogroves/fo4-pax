# Sentry (T-60 dressed in sentry bot armor)

Mockups only so far (flat colour, `models/mockup_sentry.py`); no game model, plugin or in-game test. Three T-60 sets are planned from different sentry armor combos (owner, 2026-12-17).

## Combo A, kept for the Nuka World sentry: sentry helmet, hood chest, neck bar, lamp (saved, not used for the basic Sentry)

Coordinates: X wearer's right, Y forward, Z up. All pieces are flat-colour mockups, T-60 helmet off. Scripts that rebuild each render are in `models/sentry_scratch/` (they expect game files in `~/Games/pax-build/extracted` and import `models/mockup_sentry.py`; they were written to run from `work/`, so copy them back there).

- **Helmet:** `DLC01_Armor_Robot_Helmet_SentryBot` (0100864E), mesh `meshes/dlc01/armor/roboarmor/roboarmorsentryhelmet.nif`, scale 1.0, at (0, -1.5, 140.65). Not in `build.sh` yet (extracted by hand from `DLCRobot - Main.ba2`).
- **Chest (the hood):** the 370-triangle loose part of `actors/robot/parts/headsentrytype1.nif`, scale 1.4, sideways scale 0.75, at (0, 9, 130). 63 of 618 torso points poke through it (worst 3.3); 167 of 6001 T-60 triangles poke through (the T-60 front armor, to be sliced). Script: `slice_view.py`.
- **Neck bar:** `sentrytoparmor.nif` (a crescent) plus a copy mirrored across its open edge so it is a full bar. Scale 1.4, sx 0.75, pitch +50, at (0, -17, 143). The hood's rear edge is stretched down onto it (`stretch.py`; farthest vertex move 4.1). Scripts: `neck_cyl.py`, `gap_neck.py`, `stretch.py`.
- **Lamp:** the T-60 helmet's bulb (loose part 11 of `pa_t60_helmet.nif`), shifted by the gap between the two helmet centres plus 2.5 outward; right side, top. Script: `lamp.py`.
- Belly (`sentryfrontarmor.nif`) was not needed. Piece identities: belly = `sentryfrontarmor`, behind-the-neck = `sentrytoparmor`, chest = the hood shell in `headsentrytype1.nif`.

## Basic Sentry (this set): arms and legs kept, new chest

- **Legs:** `sentryleftlegarmor.nif` / `sentryrightlegarmor.nif` over the T-60 lower legs, scale 1.0. Left: `leg --close --scale 1.0 --spin=-45 --roll=-1.5 --pitch=-1.6 --at=-14.0,5.95,48.5`; right: `leg --side R --close --scale 1.0 --spin=45 --roll=1.5 --pitch=-1.6 --calf-axis=-0.15,0.31,0.94 --at=14.0,5.95,48.5` (`legs()` in `sentry_basic.py`).
- **Forearms:** the three forearm armor pieces (parts 2, 4, 5 of `armleftsentryarmor.nif` / `armrightsentryarmor.nif`, bone `LForearm1`) carried bone to bone onto the T-60 `LArm_ForeArm1` / `RArm_ForeArm1`: scale 1.0, lower end level with the forearm's, spun 30 degrees about the forearm axis (left counter-clockwise seen from the hand, right the opposite) so the U's gap faces the inner arm. Script: `forearm_both.py`. Lesson: take axes from the skeleton bones, never from a statistical guess at the mesh.
- **Chest:** the sentry hood shell (see combo A) with the cowl cut off: keep triangles below z 137 (about 184 of 370), tilted back 12 degrees, moved 2 forward of (0, 9, 130), scale 1.4, sx 0.75. With the T-60 body's front wire handles removed (loose parts 12 to 17 of `PA_T60_Body:0`), none of 409 T-60 body points under it poke through (tilt 18 loses coverage; less tilt pokes). The T-60 helmet stays. Not done: fold the cut top edge onto the chest. Script: `sentry_basic.py` (`search`, `render`).
- **Tried and dropped:** the player's robot torso shell (`roboarmortorsolight/medium/heavy`, part 1, 1103 triangles, identical in all three): human-sized, sits inside the T-60 body, a thousand T-60 points still poke at 1.5x scale. The heavy one adds a finned plate (part 7) the owner did not want.

### Chest, approved as a mockup (2026-12-17; render `work/renders/sentry/basic_c.png`)
Replaces the earlier tilted placement. T-60 helmet on, front wire handles (loose parts 12 to 17) removed.
- Plate: hood shell with the cowl cut off (tris with centroid z < 137, pitch-0 placement at scale 1.4, sx 0.75, at (0,9,130)).
- Placement (`plate_folded(theta=-30, dy=6, rise=12)` in `models/sentry_scratch/sentry_basic.py`): top edge first put at the T-60 front armor top (z 132.6), rotated -30 degrees about that edge (bottom swings in), pushed forward dy 6 (sunk into the chest; 12 was the no-poke standoff), then raised 12.
- Fold: everything above z 132.6 is folded back flat onto the top of the armor.
- Cut: 211 T-60 body triangles in front of the plate removed (centroid in front of the plate surface). Known flaw: the cut also took some back triangles (orange shows through the back view); limit it to the front armor when this goes to a real model.
- Run: `python3 -I work/sentry_basic.py render3 basic_c -30 6 12`.

### Shield on the left forearm (2026-12-18; render `work/renders/sentry/shield_f.png`, to be checked in game)
- Model: `meshes/setdressing/sidewalkclutter/roadmanholefree01.nif`, loose cover only (shapes 0, 3, 4: rim and lid; the frame ring is left off). Extract with baunpack from `Fallout4 - Meshes.ba2` (not in `build.sh` yet).
- Placement (`manhole()` in `models/sentry_scratch/sentry_basic.py`): diameter 68 (first try was 34; 2.5x, diameter 85, touches the helmet in the side view), face pointing straight out from the left forearm (perpendicular to the elbow-to-hand axis), back face 13 off the forearm axis, slid 10 toward the hand from the forearm middle (final after the owner's "up 2, closer 1"; 12 and stand 14 was the step before). It leans out and up toward the shoulder, square to the forearm; not tilted flat.
- Not measured: clipping against the arm, shoulder pad and body. Run: `python3 -I work/sentry_basic.py render4 NAME 68 13 10 0`.
