# The King in Yellow: crown and mask

Sketch, 2026-12-31. **Mockup pictures only: no game model, no record, nothing played.** The shape is the Yellow Sign ([`notes.md`](notes.md), "The Yellow Sign"; [`sign.svg`](sign.svg)).

**The pick (owner, 2026-12-31): iron spikes on the armor, sticks and bone for the one made by hand.** So it is two small models, not one. The first round was "a bit too CHAIR looking and not CROWN with a CHAIR HINT", so both now stand on an oval hoop (owner's idea).

**Round three (owner, 2026-12-31):** not one spike for everything, but mixed sharp metal: the Gorgon's curved blades as the ribs behind, one each way, and the ring and straight blade from the heavy metal right arm. No nose on the mask; the first one looked "a bit too owl-ish". Maybe a whole new helmet on a sentry bot base, with a very simple mask.

**Round four (owner, 2026-12-31): the head is the Disciples' heavy helmet,** a hood with a blank face of overlapping **metal** plates (not cloth), scaled as if a power armor helmet were inside it. The points of both Gorgon blades are raised.

**The pick (owner, 2026-12-31): pale enamel for the face plates,** and both Gorgon points raised ("looking good"). The look is settled as a sketch; next is a real model and a test in the game.

## The hood and the plated face

- `DLC04_Armor_Disciples_Heavy_Helmet`, `xx026BBD` in Nuka-World; model `dlc04/armor/disciples/dlc04_armor_disciples_heavy01_helmet_m.nif` in `DLCNukaWorld - Main.ba2`, one shape, 924 triangles. *(read)*
- It comes apart at the texture seams: the hood, the rim inside it, and the face (two islands, 112 triangles). So each can take its own color. *(read)*
- **Since 2027-01-01 hood, face and crown are then brought down to 75%** (owner, in the game: "comically big"): in the helmet's place, not round it. About (0, -1, 126.6), so the face stays on the collar and the hood's top is at Z 155, the crown's tips at 176. The tail keeps its width inside the chest. `fit=` in the script; the sizes below are from before it.
- **Scale 1.7, at (0, -2, 137.5)** in skeleton space. At that size the hood goes round the whole T-60 helmet except its snout, where the plated face goes instead (measured at 137.5 less 2.5; it was then raised to show the chin over the collar). So the T-60 helmet is left out, not kept inside.
- The hood's tail goes down inside the chest; the pictures cut it off below Z 118.
- **Paints for the face (2027-01-01, `models/kingface.py`):** the game's texture already paints the plates' worn edges and scratches as light lines, so the silver goes there. The hood's shader (type 0) cannot mirror; the two with metal use the crown's (type 1) and the car's chrome material. The mirror is the game's fixed picture of a surrounding, never the player.
- **The hoop is an egg-shaped oval, narrower in front, fitted to the hood** (the owner saw it was too round): 25.6 wide and 30.5 deep to the middle of the band, where the cloth is 23.6 by 28.5. The hood itself is a little lopsided, so the gap is not quite even.
- The iron crown is 1.22 times larger on it than on the sentry helmet: 41 wide, 37 deep, 41 tall, its tips at Z 193, about 39 above a T-60's own top.
- This gives the King his yellow cloth on the head too, and the blank pale face. **There are no eye holes,** which also settles the owl.
- Rendered and set aside: the sentry helmet with a plain oval mask (`head=1`); the draped light Disciples hood, with its own cloth face or our mask (2, 3); the player's Assaultron helmet with its four face panels (5; the panels were placed by eye); Dixie's taped mask (6). Also looked at: the Hubologist, Inquisitor, trapper and raider hoods, the Mechanist, synth, diving and lancer helmets, the Pack's masks.
- The King would need Nuka-World as well as Automatron; PAX already requires both.

## The two crowns

| | Handmade: sticks and bone | On the armor: iron spikes |
|---|---|---|
| Hoop | Seven branches woven round each other | Four railroad spikes bent round, end to end |
| Tall points, behind | **A radstag antler (owner's idea)** on the wearer's right, a whole shin bone on the left | The metal arm's ring, bar and serrated blade in one line, blade up, on the wearer's right; a railroad spike on the left |
| Bars behind | Two branches | **Two of the Gorgon's curved blades, both swept up: the upper reaches out to his left, the lower to his right (owner's idea)** |
| Bar in front | One branch | None: the hoop itself joins the two front points, so the Sign still holds |
| Short points, in front | Two snapped thigh bones, broken end up | A bent Automatron blade on the right, a railroad spike on the left |
| Between them | Eight forked twigs, lower than the points ("more branchy and busy", owner) | Seven short spikes of four kinds round the hoop (proposed) |
| Joined by | Cord, made by our script | Nothing yet; they pass through each other |

The points lean outward, and the back is a little lower than in round one. The side rails like a chair seat are gone: they were what made it a chair.

**Shown in round two, railroad spikes only** (`mixed=0`): A with a front bar, B with the hoop as the front bar, C with one bar behind. The mixed crown is built on B.

- The same in tarnished yellow metal, for Dunwich Borers' "strange yellow metal", was shown in round one and not picked.
- Tried and dropped: no hoop; three bars behind; snapped bones for the tall points (lumpy); the two blades bowed against each other (round three).

## Parts *(read; seen with their textures)*

Under `meshes/`, in `Fallout4 - Meshes.ba2` unless marked **Automatron** (`DLCRobot - Main.ba2`). "Part" is the loose part, largest first, counting from 0. Sizes in game units.

| Use | Model | Part | True size | Material |
|---|---|---|---|---|
| Tall bone point | `setdressing/skeletons/tibia.nif` | 0 | 39 long, 7 thick, 114 triangles | `SetDressing/Skeletons/Skeleton.BGSM` |
| Antler | `actors/radstag/characterassets/static.nif` | cut from the body, see below | about 44 long | `actors/Radstag/stag.BGSM` |
| Short bone point | `setdressing/skeletons/femursnapped01.nif` | 0 | 19 long, 7 thick, 124 | the same as the shin |
| Branch, tapered | `landscape/trees/treebranchgs01.nif` | 1 | 176 long, 76 | `Landscape/Plants/TreesGlowingSea.BGSM` |
| Branch, straight | `landscape/trees/treefallenbranch02.nif` | 0 | 248 long, 148 | `Landscape/Trees/MapleAtlas01.BGSM` and `MapleAtlas02.BGSM` (the model names both) |
| Branch, crooked | `landscape/trees/blastedforestburntbranchpile02.nif` | 2 | 152 long, 74 | `Landscape/Trees/BlastedForestBurntTreeAtlas.BGSM` |
| Forked twig | the same | 0 | 153 long, 166 | the same |
| Branch in the hoop | `landscape/trees/treebranchpile01.nif` | 0 | 148 long, 58 | `Landscape/Trees/MapleAtlas02.BGSM` |
| Tall spike, bars, hoop | `weapons/railwayrifle/railwayriflespikeprojectile.nif` | 0 | 16 long, 98 | `Weapons/RailroadRifle/RailroadSpike.BGSM` |
| Short spike | `ammo/railwayspikes/railwayriflespikes.nif` | 0 | 8 long, 98 | the same |
| Curved rib | **Automatron** `actors/dlc01/robot/parts/assaultron/assaultronwastelandreararmor_08.nif` (the Gorgon's back) | 0 (six alike, 0 to 5) | 42 long, 92 | `Actors/Robot/WastelandRobotKit.BGSM` |
| Ring, bar and serrated blade | `armor/metal/farmr_heavy_1.nif` | 6, 27 and 8 together | 116, 12 and 96 triangles | `Armor/Metal/MetalArmor1.BGSM` |
| Bent blade | **Automatron** `actors/dlc01/robot/parts/assaultron/assaultronwastelandarmleftarmor_08.nif` | 5 | 19 long, 22 | `Actors/Robot/WastelandRobotKit.BGSM` |
| Wedge with a head | **Automatron** `actors/dlc01/robot/parts/assaultron/assaultronwastelandreararmor_07.nif` | 9 | 21 long, 28 | `Actors/Robot/WastelandRobotKit.BGSM` |
| Thin sliver | **Automatron** `actors/dlc01/robot/parts/assaultron/assaultronwastelandarmleftarmor_08.nif` | 10 | 18 long, 14 | `Actors/Robot/WastelandRobotKit.BGSM` |
| Helmet | **Automatron** `dlc01/armor/roboarmor/roboarmorsentryhelmet.nif` | whole | 15 wide, 21 deep, 23 tall, 2,880 | the sentry helmet's own |

- The Gorgon's blades carry dark painted stripes; they are toned down in the pictures.
- The King now needs Automatron, which PAX already requires.
- **The antler** is welded to the radstag, which has two heads. In `static.nif` it is three pieces when the body is split at its texture seams: those above Z 127 and wholly at X below -20 (440, 311 and 67 triangles). It is used at about three quarters of its real length, a little slimmer still. Its open end at the skull is hidden in the hoop's cord.
- A part that bends round the hoop is cut finer along its length first (`finer()` and `ring()` in the script).
- Also seen, not used: driftwood, super mutant camp spikes (flat rusty blades). The wrought iron fence parts did not show their texture in our previews, so they were not judged.

## On the sentry bot helmet, round three (skeleton space, as `models/mockup_kingcrown.py` has it)

- **The sentry bot helmet replaces the T-60's:** scale 1.3, at (0, -4, 136.6). The same helmet sits on Aegis at scale 1.0. It is narrower than the T-60 helmet, with a wheel on each side instead of hoses, and only 6 of its triangles stand in front of the mask, so it hardly needs trimming.
- The hoop: an oval 22 wide and 26 deep to the middle of the band, tipped up in front; about Z 148 behind, 152 in front.
- Tall points, iron: 5.6 from the middle plus the lean, tips 8 out, at Z 177 to 179; the owner wanted them closer together (they were 10 out). `near=4.4` is closer still. Bone keeps 10. Short points: tips about 11 out, at Z 165.
- The iron crown is about 34 wide across the blades, 31 deep and 33 tall, 3,944 triangles, most of them from cutting the hoop fine; it can be far fewer. Bone is 34 wide and 35 deep with the antler, 9,706 triangles; the cord and the hoop can be cut a lot.
- **The mask is made by our script:** a plain oval shell, no nose and no mouth, two eye holes, wearing the game's `plaster01` texture made paler.
- On the T-60's own helmet (`head=0 rx=13.2 ry=12.8 hoop=151.3`) the hoop needs to be wider.

## Untested

- The hood is made to bend with a person's neck; at this size, on the power armor's head bone, it is untried. It may cut into the collar and shoulders when he turns his head. The crown moves with it.
- Everything in game: first person, the head bone, whether the tall points hit doorways or the camera, how it looks at a distance.
- **The pictures have no shine and no normal maps,** so metal and mask will look different in the game. The helmet's gray is a plain tint, not the stone texture. On the whole suit the arms, legs and frame are flat gray or black, because their textures were not unpacked.
- The mask's edge floats off the helmet at the jaw and has no thickness.
- A smaller copy for the regalia item and the throne: a person's head is much narrower than the helmet (about 13 against 22), so about 0.6 of this size (worked out, not tried).
- Whether the spires throw shadows from a light inside the crown (`notes.md`, "Strange shadows").

## Making the pictures

`python3 -I models/mockup_kingcrown.py bone|iron|gold OUT.png [size=480] [alone=1] [suit=1] [eyes=1] [mixed=0] [near=5.6] [reach=10] [bust=1] [head=4 veil=0|1|3]`; `head` and `veil` are listed in the script. It reads the models above, their materials and their textures from `work/king-crown/src` (unpack with `baunpack`, see Alexandria `fo4-archives`). Pictures: `work/renders/king-crown/`, git-ignored.

## Where this stands (2026-12-31, for the session that takes over)

**Decided by the owner**
- Iron spikes on the armor, sticks and bone for the handmade crown.
- It must read as a crown with a hint of a chair, not the other way round; so a hoop at the base, and the hoop fitted to the hood, not round.
- Mixed sharp metal, not one spike for everything. The two Gorgon blades both sweep up, one out to each side, both points raised. The back spikes stand closer together than first drawn.
- In the bone crown: branchier and busier, and one tall point is a radstag antler.
- The Disciples' heavy helmet for the head, sized as if a power armor helmet were in it; its face is metal plates, in pale enamel. No nose.

**Rejected**
- The first crowns without a hoop ("too CHAIR looking"); a mask with a nose ("owl-ish"). The sentry bot helmet was the owner's own idea, and gave way to the hood.
- By the assistant, seen in pictures: straight or opposed ribs behind, a separate bar in front on the iron crown, side rails.

**Not confirmed by the owner**
- The bone crown as it is now: shown after the antler and branches went in, never answered on its own. One low tine of the antler sweeps out to the side and can be turned or trimmed.
- The seven short spikes round the iron hoop, and the exact yellow of the hood. **The hood's yellow and the cloak's must match** (`cloth.md`); the color in the pictures is a tint made in the script, not a texture.
- The Gorgon ribs make the crown a looser match for the drawn Sign, whose bars are straight. The assistant's view: fine, since the plain mark is what gets scratched on walls and notes.

**Next step (proposed): a rough model in a test mod,** to answer three things before any finish work: does the hood cut into the collar when he turns his head; do the tall points get in the way in doorways or of the third-person camera; what is seen in first person. The test mod PAX2 holds Mercury's look: ask the owner before using it.

**For the model, still to do**
- The pieces only pass through each other. They need bolts, wire or welds where they meet.
- The hoop and the cord have far more triangles than they need.
- A smaller copy for the regalia item and the throne, and which of the two crowns the throne gets.

**Not in git:** the pictures (`work/renders/king-crown/`; the last ones are `final.png`, `final-alone.png`, `final-bone.png`, `hoop.png`, and `heads.png` for the heads set aside), the unpacked game files (`work/king-crown/src/`), and the throwaway scripts that made the part sheets and measured the fit (`work/king-crown/*.py`), all in the worktree `work/wt-king-crown`. The mockup script needs `src/`; to make it again, unpack the models in the parts table with their materials and diffuse textures.
