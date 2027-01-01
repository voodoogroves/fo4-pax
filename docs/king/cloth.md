# The King's cloth: findings

2026-12-31. A sketch: **nothing has been seen in the game.** The newest look is the belted robe below ("The robe"), shaped by the owner over four rounds of pictures; the owner had it built as a rough suit; the game decides. (*read*) seen in the game's files; (*render*) seen only in our pictures. The idea behind it: [`notes.md`](notes.md), "Cloth".

## Where it stands
- **Drawn:** the robe, from every side and in five poses (`models/mockup_kingcloth.py`).
- **Written as models:** the robe, by `models/writeking.py`, with the hood and crown ([`handoff.md`](handoff.md)). `writekingcloth.py` writes only the older tabard, look B; the new writer uses its helpers.
- **Installed** in the test mod `PAX3`, not yet looked at.
- **Kept out of git**, in this worktree's `work/`: the pictures (`work/renders/king-cloth/`: `7_robe3.png` standing, `8_robe3_poses.png`, `9_robe3_back_close.png`, `10_forearm.png` are the newest) and the study scripts (`work/king-cloth/`).

**Said by the owner (2026-12-31)**
- More than a tabard: cloth round the sides of the chest, a long moth-eaten strip down the front, a rag belt high on the waist, a split back with a rear piece, and shoulder cloth from under the upper plates, different on each side.
- The opening round the wheel must not look like a symmetric window; it only has to clear the wheel.
- The first short, clean front was turned down; so was a belt low enough to lie on the legs.
- One forearm wrap, on the left, was asked for as a picture. Bare shins and a bare right forearm are the assistant's proposal; the owner had it built that way.
- The T-60 is the lean, not final. The test goes in `PAX3`, not `PAX2`.
- The helmet and crown belong to [`crown.md`](crown.md); the cloth starts below the collar. Whether the two touch at the top of the back has not been looked at.

**Next:** [`handoff.md`](handoff.md).

## The cloth: raider tents (base game, *read*)
`setdressing/habitat/raidercamptentcloth01` to `07` (`Fallout4 - Meshes.ba2`), textures `HabitatCloth01` to `04`. Gray, so it takes our yellow by multiplying; folds, holes, loose threads and ragged edges are already in the texture.

| Model | Shape | Use |
|---|---|---|
| `06` | Narrow strip, forked hem | Tabard, back |
| `07` | Wide, torn away to one long tail | Tabard, front |
| `05` | Wide, deep neckline, few holes | A calmer tabard |
| `01` to `04` | Triangles and big sheets | Sashes, arm rags, a cloak |

- **Use the static material** (`HabitatCloth0NStatic.BGSM`). The plain one differs in two flags only, probably the wind. Both already have holes and show from both sides.
- Looked at and passed over: super mutant rags (fused with metal and rope), Diamond City tarps and museum banners (red, soft see-through edges), street banners (lettered), Minutemen flags, Memory Den curtains (10,520 triangles), Children of Atom skirt (made for cloth physics). Maxson's cape is the lookup session's.

## The tabard (first round; the models on disk)
`models/mockup_kingcloth.py` draws it, `models/writekingcloth.py` writes the torso. Each panel is the tent model itself, cut finer and laid on the suit: over whatever sticks out most, tight across the hollows, straight down from there, its corners folded over the armor's edge by the handles.

| Look | Front | Back |
|---|---|---|
| A `strip` | 06 | 06 |
| **B `torn`** (the one written) | 07 | 06 |
| C `full` | 05 | 05 |

Colors: yellow 222, 168, 62; the gray in the pictures is only a tint, not the stone texture.

### The robe (owner's direction, 2026-12-31; fourth round, the one built)
`--look robe`, the default of the mockup. `models/writeking.py` writes it.

- **Front, two layers:** a wide ragged cloth (07) round the sides of the chest, and over it the long moth-eaten strip (06, as in look A). The chest handles stick out through it.
- **Belt:** a twisted rag with a knot and two loose ends, all the way round. Heights: 103 in front, 109 at the sides, 99 at the back, under the wheel. The thigh plates reach 106 at the sides, so a level belt lies on the legs; Strength in Steel's runs at about 102 in front and 107 at the sides. The band and knot are our own shape in the tent cloth's texture.
- **Back:** two strips (06) cover the back up to the pipe, open round the wheel and close again below it. The opening is uneven on purpose: the wearer's right side comes in close to the wheel, the left is torn away higher up, and both edges are bitten ragged (`NEAR`, `WIDE`, `tear`). Nearest cloth at wheel height is 7.6 from the middle; the wheel reaches 7.4, so nothing may come closer. They end above the knee. A third piece (05) covers the backside from under the belt.
- **Shoulders:** cloth over the whole lower shoulder plate, its top edge hidden under the upper one, ending above the elbow; a different one each side (05 right, 06 left). Under each, at the back, a second darker rag fills the gap toward the body (06 right, 05 left). All of it rides the pauldron bone, as both plates do. It belongs to the arm pieces, so the test needs arms too.
- **Left forearm wrap:** two ragged strips wound tight round the plate and a short torn end at the wrist, all on `LArm_ForeArm1`. The right forearm and both shins stay bare. The end is stiff: with the arm raised (`--pose aim`) it points along the forearm toward the hand, so it is kept short. To see in game: whether it gets in the way of a weapon in first person, and whether the forearm plate's second bone (`LArm_ForeArm_Armor`) ever moves apart from the first.
- **Front below the belt follows the thighs** (`--low legs`), split down the middle like a coat. On the spine (`--low spine`) the thighs came right through it in a crouch. This replaces the spine for that part in the table below.
- **Round three (2027-01-01).** The cloth used to be pressed into the plate at the chest handles, and the plate came through in the game (owner's screenshots); now it never goes below the armor's hull above the belt. Top edges are torn (`raw`). The back strips stop at 134, under the hatch plate: higher up they showed behind the neck. The hatch itself is not part of what the cloth is laid on, so the back comes out from under it.
- **Two textures** (`HabitatCloth03` and `04`), so two materials.

## What it is tied to
The tabard's ties. The robe's differ where its section says so: the front below the belt, the shoulders and the forearm.

| Part | Bone | Why |
|---|---|---|
| Front, down to the belt | `Chest` | |
| Front, below | `SPINE2`, then `SPINE1` | They hang from the body's middle (`COM`), not the pelvis, so hip sway does not reach them (*read*) |
| Back, down to the belt | `Tank_Armor` | The T-60's back plate and handles are on it, and it opens when you get in. A Whisperer piece on the chest hung in mid air there (played) |
| Back, below | `Tank_Armor` too, since 2027-01-01 | It was `SPINE1`, and stayed down while the top rose with the hatch (owner, in the game). Flares a little in a crouch (*render*) |

- The older, longer tabard back stood out like a board in a crouch on the hatch (*render*); the robe's is short enough not to. `--back spine` is the old way.
- The T-60 torso lacks both spine bones, so the writer adds them. An added bone worked before, on an arm (`fo4-nif-models`).

## Learned from Strength in Steel (T-60 Overhaul, 1.7.1)
**For learning only: none of its models, textures or records go into ours (owner).** Read from its files, not seen in the game.

| What it does | For us |
|---|---|
| No cloth physics in any of the cloth pieces opened; all tied to armor bones | The same way as ours |
| Back cape and lowered hood: all on `Tank_Armor`, nothing on the spine | Supports the hatch for the top of our back |
| The cape is slung to one side and **leaves the wheel free**, hem at 84 | The robe's back is split round the wheel for the same reason |
| Tabard: `Chest` to the belt, then `Pelvis`, blended over about 12 units | The robe's front follows the spine and the thighs, because of the Whisperer's hip sway. The pelvis is the fallback |
| **A belt lies over the spot where the bones change** | It hides the bend. The robe has one now |
| The cloth lies **under** the two chest handles, which stick out through it | Looks pinned on. The robe does this too |
| The tabard ends in a point between the legs, hem at 71 to 76 | The legs hardly reach it. Our front ends at about 57 |
| Raised hood: `HEAD` on top, blended into `Chest` at the collar | For the King's hood, if he gets one |
| Shoulder capes: all on the pauldron bone (left one read) | The robe's shoulder cloth does the same |
| Materials: hard cut-out holes, seen from both sides | The same as the tent cloth's |
| Each piece is a mod of its own in a new slot, which means changing the vanilla T-60 records | Not for us: we override no vanilla record. Our cloth stays part of the torso model |
| No first-person models | Fits the reports that its pieces float there |

## Checked, without the game
- Both tabard models read back: game blocks unchanged, cloth within 0.02 units of the mockup, 99% of it facing out (the rest is the folded corners; the cloth shows from both sides). 10,110 triangles added; the plain torso has 2,778.
- Poses turned by hand, not the game's animations: in a stride the right thigh comes through the short side of B a little; in a crouch the front tail falls between the legs.
- The robe, same poses: walking looks clean; in a deep crouch the front below the belt bunches up at the belt and only scraps show; the back hangs well.

## Untested
1. That it loads, and that the two added spine bones work on a torso.
2. Walk, crouch, sprint, jump: clipping, stiffness, hip sway.
3. Getting in and out: the back stretching, and the hand reaching the wheel through the cloth.
4. First person. The game has no first-person torso. `writeking.py` makes no first-person torso, as on our other suits; the tabard writer saves a plain one as `ClothTorso_1st.nif`, untested.
5. The yellow in game light, and the cost of the cloth on the Deck.
6. Cloth physics in power armor: still only what two mod pages say.

## The game test
**Goes in a new test mod, `PAX3` (owner, 2026-12-31).** Installed there now; what to look at is in [`handoff.md`](handoff.md). The plan below was made for the two tabard torsos ("Cloth, spine" and "Cloth, hatch"); with the robe, add its arms and look at the shoulder cloth and the forearm wrap in every step.

Clean save, third person first, daylight, then a dark room. One torso, then the other:
1. Stand and turn: does it look tied on? Any gaps, black or missing patches?
2. Walk, then sprint, from the front and the side: do the legs come through? Does it swing with the hips?
3. Crouch and crouch-walk: does the back hang or stick out?
4. Jump and land; aim a gun; bash.
5. Get out and in, watching from behind: does it stretch, or stay in the air?
6. First person: look down, crouch, sprint, aim. Any cloth floating in view?
7. Leave the suit standing and walk round it.

| If | Then |
|---|---|
| The legs come through a lot | Shorten the front to about 75, then try the pelvis below the belt |
| The back stretches when it opens | The hatch model, with a shorter back |
| Cloth floats in first person | Check that the `_1st` file is used at all |
| It crashes on loading | Suspect the two added bones first: put the front on `Chest` alone |
