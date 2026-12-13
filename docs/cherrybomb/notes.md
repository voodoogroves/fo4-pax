# Cherry Bomb (T-51 speed frame): notes

Branch `feature/cherrybomb`. Nothing here is in the main PAX plugin yet.

## Theme and agreed plan

Speed, like the Cherry Bomb car: cherry red and chrome on the T-51. Order: lights, paint, mechanics, housekeeping.
- **Mechanics (not built):** a worn enchantment per piece with vanilla-style mods: legs Overdrive Servos, arms Kinetic Servos, torso Kinetic Dynamo, helmet Optimized Servos. No Pain Train. Paint is our own cherry red and the appearance is fixed (see below); the "atom cats paint benefit" is unchecked.
- **Lights:** waist and heel brake lights built and played (2026-12-12, "looks good"); leg running lights built and played ("good", 2026-12-13); shoulder hinge lights built and played ("I think that did it", 2026-12-13); still to build: helmet lamp pair (last; study the X-01 headlamp: AddOnNode + connect point + fx mesh).
- **Brake light recipe:** car part 17/18 (the small tail-light dome, not 27/28, which is the exhaust bell) split at its collar (chrome, car shader) and a dome squashed to 55% depth, scaled 0.30 (about 3.6 across). The dome uses the training hat's unlit red effect shader (`glow_shader` in `writehat.py`): glows, shows at night. Failed routes: the X-01 headlamp fx shader recoloured (no red), a vanilla red bulb .bgsm (dark red). Waist: x 4.5, y -20.0, z 91.4 on `Tank_Armor`, over the plate bolts. Heels: x 18.4, y -17.6, z 13.5 on `LLeg_Foot`/`RLeg_Foot`, two new leg pieces (ids 0C-13).
- **The appearance is fixed (owner, 2026-12-13), as on the Super T45: whatever paint a player applies, the Cherry Bomb stays cherry red.** Build the red as our own material named in the model (not a vanilla paint's swap target), and test in game that a vanilla paint does not change it. This replaces the "fallback vanilla Atom Cats" idea.
- **Pipeline:** mockup, then stand-in piece, then own model, one object per round, the owner judges in game.

## What is built and installed (test mod `PAX CherryBomb Test`)

- `models/mockup_cherrybomb.py`: the mockup (looks in `main()`; the `full` look still uses plain triangle fins).
- `models/writecherrybomb.py`: writes the nifs (`--piece body|larm|rarm`); appends a skinned BSTriShape to the vanilla nif. `build/test/build_cherrybomb.py` makes `PAXCherryBombTest.esp` (ids from 0x01000900; torso 00-03, left arm 04-07, right arm 08-0B); `build/test/cherrybomb.sh` extracts, writes and installs (refuses if Fallout 4 runs; from inside the sandbox `pgrep` can't see the host game, so the script's own check is the one to trust).
- **Torso:** sentry launcher tubes on the two back canisters. Owner: "placement looks good"; from behind the housings looked pulled toward the middle (they sit forward of and above the domes; the geometry was on the axis, 8.4 against the canisters' 8.2), so `spread` 1.5 pushes each outward (2026-12-12, played: "good"; raise to about 2.5 if still inboard). Still the sentry's grey/orange material.
- **Center post (fixed 2026-12-13, played):** `KEEP = (1, 2)` drops it. Launchers also lowered: `rise` 21 (25 clipped the back wheel). Old note:  Each launcher carries its own connector arm (part 3) and hex cap (part 4); they rise to z 155.7, just under the helmet top (156.8), and show behind the head. With `spread` the two arms stand about 2.4 apart and the caps bridge them. Owner: not sure it is needed, keep an eye on it. Cheapest fix if it looks wrong: `KEEP = (1, 2)` in `writecherrybomb.py` (drops parts 3 and 4); or cut the arm below the helmet line.
- **Forearm fins (played, owner: "looks solid", 2026-12-12):** the sports car's tail fin on the outside of each forearm, tall end toward the elbow, fading out toward the hand, on its rounded fender base, chrome. Right arm uses car part 10, left uses its mirror twin part 11 (the left matches the mirrored right to 0.14 units). Code: `car_fins` in `mockup_cherrybomb.py`; `build/test/cherrybomb.sh` writes and installs.

## How the fin is made (what finally worked)

- The car part is a thin ridge (the fin) on a wide rounded fender piece; the tail-light drop hangs below its tall end. Earlier rounds failed because they trimmed or clamped it (a cut at X 60 to 238 threw away the tall end; the clamps made the hook and the spike) and flattened to the tail light's lowest point. **Use the whole part**, fit a straight line to the fender's lower edge (X 44 to 212) and lift every vertex by it; the tail-light drop falls below the line and sinks into the arm.
- Placement knobs on `car_fins` (all in game-checked values): `height` 6.0 (tallest point), `thick` 4.0, `sink` 1.0, `slide` 1.0 (toward the hand), `roll` 18 degrees round the forearm toward the front (between the rivets and the bolt channel), `top_back` 0.8 (swings the top end toward the back about the bottom end, so the top clears its rivet), `outer_line` shift (-4.4, -2.6) (about 2 degrees counter-clockwise in line with the ridge).
- Moving the fin sideways in Y left it half inside the arm (its up direction tilted with it). **Roll it round the forearm's axis and snap to the surface** (`roll_round`) instead.
- Pictures of a part on the car, to check which part is which: `work/renders/atomcats/car_fin_whole.png`, `car_fin_rear.png`.

## Other facts

- Forearm: bolts at y about 0.2..2.4 (front pair) and -11.9..-8.9 (back pair); the ridge is behind (−Y) the back bolt row; the plate edge at the elbow is near z 100-102; the cuff crease near the wrist.
- Suit axes: X right, Y front, Z up. Viewed from outside the right arm the screen's right is the front.
- Rhodes decisions 2026-11-24 and 2026-11-26: commit the script that makes an asset, never the asset.

- **Leg running lights:** a look-alike of the car's fender marker (the car's is part of its body mesh): chrome oval pod (radii 1.3, 2.75, 1.5) with a white unlit lens on the underside, facing the road, on the outside of each leg at z 51 (flat plate below the knee), on `LLeg_Calf`/`RLeg_Calf`. `marker_shapes` in `writecherrybomb.py`. White = `GLOW` (1, 0.96, 0.85). The game crashed to desktop twice on 2026-12-13 right after the first install of these lights (once with the lights, once with them switched off), before Addictol was turned on; the next launches, with the lights, were fine. The cause is unexplained (the Address Library message came from turning on Addictol without Address Library, and is unrelated). If it crashes again, get a crash log first.

- **Shoulder running lights:** same collar and dome, white glow, on the front face of each shoulder hinge hex bolt (`L_Pauldron`/`R_Pauldron`, in the arm nifs), dome facing forward. Played values: size 0.60 (about 7.2 across), x 18.15, y 6.6 (sunk into the bolt; at 7.6 the hex showed past it), z 123.9, mirrored. They glow but light nothing; casting light like the helmet headlamp is a question for the helmet session.
