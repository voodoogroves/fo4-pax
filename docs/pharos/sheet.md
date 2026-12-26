# Pharos: build sheet

**Job:** a walking lighthouse: stay in the light and you are safe, come at it and you are blinded.
**Frame:** T-51. **State:** prototype; effects and look agreed, the beacon was tried as a test, no real armor pieces yet.
**Look:** bronze and verdigris, diver helmet, a lit beacon behind the head, the sentry launcher tubes on the back, diver tank low on the back, one red lamp on the left shoulder and one green on the right. The whole suit: `models/mockup_pharosfull.py`.

Agreed with the owner, 2026-12-25. Nothing here is built.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Beacon:** friendly people nearby get more damage and energy resistance | Ours |
| Torso | **Flash:** a block or a gun bash fires two flashbangs that stagger enemies. Medic Pump beside it | Ours; Medic Pump is in its own slot |
| Left arm | Recon Sensors: sighted aiming marks enemies with a compass pip | Moved from the helmet |
| Right arm | Sensor Array: more Perception | Moved from the helmet |
| Legs | Calibrated Shocks: carry more | Its own slot; no change |

**Numbers:** Lining E, a tier under Bulwark's F: it isn't a paper lighthouse. Starting guesses (proposed): beacon +50 / +50 within 14 m; flash at most every 10 seconds.

## Details
- **Recon Sensors work from the arm** (played 2026-12-25): vanilla's script only asks whether the player has the effect.
- **The beacon's light works** (played 2026-12-25) and overrides nothing vanilla: like each vanilla lamp color, it has its own light, light node and lamp model.
- **The flash works** (played 2026-12-25): enemies stagger, settlers ignore it. The blast does nothing itself; its script has the player stagger each enemy caught. The owner found the electric arcs a bit much, so it now has its own model without them, in warm white (`models/writeflash.py`; played, "looks good").
- **A bright flash** (owner, 2026-12-25). In the test: a warm white light reaching 20 m, and the screen part white for 0.6 seconds, weaker with distance.
- **Lining E** (owner, 2026-12-25: "D or E"; E picked as the sturdier). By the pattern of the other tiers, +80 DR / +80 ER a piece; check it in the game files at the build.
- **No stealth penalty of our own** (owner, 2026-12-25): the game already counts light when enemies try to spot you, so the beacon should be the cost. Not checked for our lamp.
- **Two flashbangs, not ten bombs** (owner): one from each tube, a bigger area than Cherry Bomb's, no damage or next to none. The stagger does the work, and it protects the wearer too.
- **Where they burst** (owner: close, 30 to 45 degrees off straight ahead, one left and one right). Proposed: 30 degrees, about 5 m out, so the two overlap on whoever is in front.
- **Enemies only, the Cherry Bomb way** (owner): the blast's enchantment lets only those hostile to the player through (`build/cherrybomb.py`). Settlers were unbothered by those bombs (played 2026-12-25). Here the effect is a stagger instead of 20 damage.
- **Block or bash** (owner, 2026-12-24): `papyrus/PAX/Defend.psc`.
- **The beacon is for allies only.** The wearer gets the stagger and the arms.
- **Sensors on the arms** (owner): the other arm mods are all heavy combat. Vanilla T-51 mods to copy: Recon `0x00183586` (enchantment `0x00185922`), Sensor Array `0x001CFEAE` (enchantment `0x0023841E`).
- **Scopes on the forearms** (owner, 2026-12-25), on the outside, pointing from the elbow to the hand. Left: a small recon scope, so it carries Recon Sensors. Right: the pipe gun's glow reflex sight and the Manwell rifle's long scope, shrunk to 0.6 and 1.5 times as thick. They replace the cannon frame. Mockup only: `models/mockup_pharossights.py`. The Manwell is Creation Club (`ccsbjfo4002_manwellrifle`, in MO2's `overwrite`); list it in `compatibility.md` when it is built in.
- **Beacon** (owner, 2026-12-25): lower than first drawn. **Upright** (owner, 2026-12-25: leaning with the launchers, it hung in front of them), with the launch tubes maybe shortened; both are in the test to compare. Its top is about 36 to 44 units above the helmet. The pole stands behind the helmet and ends between the launcher housings. **It is part of the torso, not the helmet:** the pole stands between the launchers with a unit or two to spare, so on the helmet it would cut into them as the head turns. The helmet holds only the light, because a light node works only in a headlamp model.
- **Gauges and a valve** (owner likes them) on the front of the left forearm, with the recon scope rolled 15 degrees back to make room.
- **Legs** (owner, 2026-12-25): right, rope wound round the calf with a ship's anchor (`setdressing/boats/anchorstatic.nif`) and a Far Harbor buoy (`buoyhangsm01.nif`) hanging from it; left, two round pipes. The script makes the rope and the pipes, so they stay round. Mockup only: `models/mockup_pharoslegs.py`.
- **Gone:** the right forearm's cannon frame, the U-handles, diver's boots (only the ankles are separate parts, and the T-51's feet hide them), healing people nearby, courage, calm, enemies marked by the beacon, the ten-grenade volley, the tether.

## Gaps
1. The real helmet and torso as their own pieces; the test overrides vanilla records, which PAX never does.
2. Color, and a flicker on the flame.
3. Every effect above.

## Open
- Does the anchor clip the foot when walking? It hangs down to z 17.7, near the ankle.
- Can the beacon flare as the flashbangs go off? (proposed)
- Does the beacon's light really make the wearer easier to spot? (test it when built)

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md), first ideas only.
