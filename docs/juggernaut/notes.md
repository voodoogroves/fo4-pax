# Juggernaut (working title): T-51 in sentry bot and tank armor

Phase: Concept. Started 2026-12-25. Flat-colour mockups only: no game model, records or plugin, and nothing tried in game. Not in 1.0 (that is nine sets, `../decisions.md`, 2026-12-23). No sheet until the owner picks it up as a set.

**Intent (owner, 2026-12-25):** a juggernaut look. The most brutish suit: heavy armor and lots of defensive capability. The pre-war tank is a second inspiration.

**A special case (owner, 2026-12-25):** it may break some of the PAX rules, and it may not be in the default PAX lineup. What goes on which piece is worked out later, after some brainstorming.

It started from "combo A" (`../sentry/notes.md`), the sentry helmet, hood and neck bar set aside when Bulwark was made. That section keeps them for the Nuka-World sentry, which is paused; if both suits are ever made, they need to look different.

## The look so far: mockup C7

Coordinates: X wearer's right, Y forward, Z up. "Middle" is the centre of the part's box.

| Part | Source | Placement |
|---|---|---|
| Helmet | `dlc01/armor/roboarmor/roboarmorsentryhelmet.nif` (`0100864E`) | scale 1.0, (0, -1.5, 140.65); T-51 helmet off |
| Cowl | the big loose part of `headsentrytype1.nif` | scale 1.4, sideways 0.9, pitch -18 (bottom tucked in), (0, 4.5, 129.5) |
| Belly | `sentryfrontarmor.nif` | scale 1.25, sideways 0.8, (0, 4.5, 112); past 11 from the centre the sides are eased in to a half width of 18.5 ("smooth barrel", owner's pick) |
| Neck bar | `sentrytoparmor.nif` plus its mirrored copy | scale 1.4, sideways 0.85, pitch 50, (0, -17, 143); notched round the launcher tubes, ends capped |
| Back launchers | Cherry Bomb's, unchanged (`shoulder_launchers()` in `models/mockup_cherrybomb.py`) | housing and tube only |
| Shoulder launchers | pre-war tank `setdressing/tank/tank.nif`: three racks, their brackets and the blast shield | scale 0.24, three across each shoulder, facing forward, shield behind, tilted 26 degrees with the T-51 shoulder, at X 25, Y -7 |
| Upper arms | parts 1 and 3 of `armleftsentryarmor.nif` / `armrightsentryarmor.nif`: they lock into one dome | scale 1.15, (27, -8, 111) each side |
| Forearms | Bulwark's cuffs (parts 2, 4, 5) | Bulwark's fit on the T-51 forearm, width 1.1 (Bulwark is 0.9) |
| Lower legs, front | Bulwark's `sentryleftlegarmor.nif` / `sentryrightlegarmor.nif` | Bulwark's fit, scale 1.08, 2 further out, inside flattened at 0.8 from the centre line |
| Calves | `sentryrearlegarmor.nif`, the bot's back leg: a saddle with a lobe down each side | scale 0.66, (16.5, -17, 43), inside flattened the same way |
| Lower back | the tank's fuel drums | scale 0.24, across, (0, -22.5, 94) |

**Owner's calls:** the belly with its sides pulled in; Bulwark legs and forearms, bulked up; the Cherry Bomb launchers; the bot's back leg on the calf; legs a little smaller than 1.18; launchers on the shoulders, and bigger; clean ankles.

**Tried and dropped:** no belly (waist too slim); the whole belly squeezed narrower (looks like three bulges); the tank's side pods on the thighs (hidden by the arms); tank treads on the shoulders (owner); the whole tank pod on each shoulder (thin from the front).

## Abilities: ideas only

- **Shoulder launchers go off at low health** (owner, 2026-12-25), like Medic Pump or an emergency escape, and maybe not on a block. What they fire is open: smoke or grenades (assistant).
- **The back tubes** have no job yet. Cherry Bomb uses the same launchers for its Nuka Cherry volley, so they should do something different here (assistant).
- **Last stand** (assistant, not agreed): below about 30% health all six shoulder tubes fire at once, smoke bursts around the wearer, enemies up close are staggered, and the wearer takes much less damage for a few seconds; then a cooldown.
- **The usual lineup rules, for reference:** special effects on the torso and helmet, ordinary mods on limbs (`../decisions.md`, 2026-12-24); a moved Medic Pump on the right leg (`../balance-pass.md`). This suit may break them. The shoulder launchers are part of the arm models.

## To solve

- **Legs:** the shells are very wide and nearly meet. Expect clipping when walking or sprinting; test in game before polishing.
- **Arms:** the belly's sides cut into the arms at rest (roughly 1 arm point in 20). Trim where the arms hide it.
- **Shoulder launchers:** may hit the cowl when the arms go up.
- **Ankles:** the shared power armor frame stands out past the leg shell. The mockup tucks the T-51 shin in and swells the shell's lower front over the frame; the real model needs a clean version.
- **Belly texture:** its flattened sides may stretch or bunch.
- **Not done:** the lamp, first-person arms, paint. Idea (assistant): army green with a white star or number on the belly.
- **Frame:** the T-51 already carries Cherry Bomb, Sapper and Pharos.

## Files

- Scripts: `models/juggernaut_scratch/`. They run from `work/juggernaut/` (copy them there) and need the tank model extracted to `work/juggernaut/src/` with baunpack.
- Render: `python3 -I full.py jugg_C7 fix=1 leg=1.08 rear=.66 rz=43 arm=1.1 drum=1 rack=2 rk=.24 ankle=1`
- Pictures, on the Deck only: `work/renders/juggernaut/` (`jugg_A` to `jugg_C7`; `src_*` are the source parts alone).
