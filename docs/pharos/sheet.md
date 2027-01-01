# Pharos: build sheet

**Job:** a walking lighthouse: stay in the light and you are safe, come at it and you are blinded.
**Frame:** T-51. **State:** prototype, second look (owner, 2026-12-30): look and abilities built, played and working.
**Look:** bronze and verdigris, diver helmet, the lighthouse lamp beside the left canister and leaning as it does, four glowing lamps on the chest, diver tank low on the back, a small red lamp on the left shoulder pad and a green one on the right. No launchers, no scopes. Gauges and a valve on the left forearm, a valve with its hose on the right. `models/mockup_pharoslamp.py`.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **Flash:** falling under 30% health, the lighthouse flashes and staggers enemies within 5 m. Once each time; the health has to rise over 30% again first | Ours; was on the torso, tied to a Stimpak at 40% (owner, 2027-01-01) |
| Torso | **Medic Pump:** a hit under 50% health uses a Stimpak | The T-51 torso's own vanilla mod (owner, 2027-01-01) |
| Left arm | Reload 15% faster | Scrappy's effect, the same on all three suits that have it (owner, 2026-12-31; was 25%) |
| Right arm | Recon Sensors: sighted aiming marks enemies with a compass pip | Moved from the helmet |
| Left leg | Calibrated Shocks: carry more | Its own slot; no change |
| Right leg (the anchor) | **Hold Steady:** friendly people within 14 m get +50 damage and energy resistance | Ours; was the helmet's beacon (owner, 2027-01-01). Was Calibrated Shocks |

**Split (owner, 2027-01-01), built, not played:** the Stimpak stays on the torso as the vanilla Medic Pump, the flash goes to the helmet at 30%, so it is for when the Stimpak was not enough or there is none. It bursts from the lamp on the torso, or from the helmet with another torso on. The helmet keeps its light. **Perks:** Science 3 on the torso and helmet (level 28; the torso asked Science 4), the rest at 25.

**Before the split, the flash (owner, 2026-12-30):** hit threshold, use a Stimpak, defensive response. Stimpaks are the limiter: none left, no flash; no cooldown of our own (a preference, not a rule). It is triggered as the Medic Pump is, at a different point, and like it waits 5 seconds after a Stimpak before it looks again. Aegis may take the same model later.

**Numbers:** Lining E, a tier under Bulwark's F: it isn't a paper lighthouse. Hold Steady +50 / +50 within 14 m. Starting guesses (proposed): reload 15% (as Scrappy and Sapper; Quick Hands 35%).

**Material:** Photovoltaic: AP comes back faster in sunlight, outdoors, 6:00 to 18:00, on each piece.

Why: the lighthouse runs on light (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_T51_Material_APSunRegen` `0x00203A15`. Built 2026-12-26 (`build/materials.py`, `0x04000B68`), played and working 2026-12-30.


## Details
**From before the second look (2026-12-25).** What it says about launchers, flashbangs, scopes, the beacon's place and the Manwell is history; the table above is right.

- **The beacon's shelter:** every 5 seconds the helmet's script gives each friend within 14 m a spell of +50 / +50 that lasts 8, so it fades soon after they leave (`papyrus/PAX/PharosBeacon.psc`). Friends are whoever is not hostile, as for Bulwark's Guardian.
- **Paint** (`models/makepharos.py`): the T-51 in bronze with verdigris in its hollows, matched to the Far Harbor diving suit, whose helmet and tank keep their own texture. The launchers and the lantern are tinted to match. A vanilla paint cannot change it.
- **Recon Sensors work from the arm** (played 2026-12-25): vanilla's script only asks whether the player has the effect.
- **The beacon's light works** (played 2026-12-25) and overrides nothing vanilla: like each vanilla lamp color, it has its own light, light node and lamp model.
- **The flash works** (played 2026-12-25): enemies stagger, settlers ignore it. The blast does nothing itself; its script has the player stagger each enemy caught. The owner found the electric arcs a bit much, so it now has its own model without them, in warm white (`models/writeflash.py`; played, "looks good").
- **A bright flash** (owner, 2026-12-25). In the test: a warm white light reaching 20 m, and the screen part white for 0.6 seconds, weaker with distance.
- **Lining E** (owner, 2026-12-25: "D or E"; E picked as the sturdier). +80 DR / +80 ER a piece (read from the game file).
- **No stealth penalty of our own** (owner, 2026-12-25): the game already counts light when enemies try to spot you, so the beacon should be the cost. It is: "there is no hiding - they find you near instantly" (played, same day).
- **Two flashbangs, not ten bombs** (owner): one from each tube, a bigger area than Cherry Bomb's, no damage or next to none. The stagger does the work, and it protects the wearer too.
- **Where they burst** (owner: close, 30 to 45 degrees off straight ahead, one left and one right). Proposed: 30 degrees, about 5 m out, so the two overlap on whoever is in front.
- **Enemies only, the Cherry Bomb way** (owner): the blast's enchantment lets only those hostile to the player through (`build/cherrybomb.py`). Settlers were unbothered by those bombs (played 2026-12-25). Here the effect is a stagger instead of 20 damage.
- **Block or bash** (owner, 2026-12-24): `papyrus/PAX/Defend.psc`.
- **The beacon is for allies only.** The wearer gets the stagger and the arms.
- **Sensors on the arms** (owner): the other arm mods are all heavy combat. Vanilla T-51 mods to copy: Recon `0x00183586` (enchantment `0x00185922`), Sensor Array `0x001CFEAE` (enchantment `0x0023841E`).
- **Scopes on the forearms** (owner, 2026-12-25), on the outside, pointing from the elbow to the hand. Left: a small recon scope, so it carries Recon Sensors. Right: the pipe gun's glow reflex sight and the Manwell rifle's long scope, shrunk to 0.6 and 1.5 times as thick. They follow the arm's slope and stand on copper feet; the long scope is clamped at both ends, close beside the reflex sight (owner, 2026-12-25). They replace the cannon frame. The Manwell is Creation Club, so it is a requirement ([`compatibility.md`](../compatibility.md)).
- **Beacon** (owner, 2026-12-25): lower than first drawn. **Upright** (owner, 2026-12-25: leaning with the launchers, it hung in front of them), with the launch tubes cut to 45% (owner, same day: "go with the short one"). The hose that hung in front of a launcher is trimmed off (owner). Its top is about 36 to 44 units above the helmet. The pole stands behind the helmet and ends between the launcher housings. **It is part of the torso, not the helmet:** the pole stands between the launchers with a unit or two to spare, so on the helmet it would cut into them as the head turns. The helmet holds only the light, because a light node works only in a headlamp model.
- **Gauges and a valve** (owner likes them) on the front of the left forearm, with the recon scope close beside them (owner, 2026-12-25). Three real gauge faces from the game's machine kit in copper rims; the models first picked turned out to be knobs.
- **Legs** (owner, 2026-12-25): right, rope wound round the calf with a ship's anchor (`setdressing/boats/anchorstatic.nif`) and a Far Harbor buoy (`buoyhangsm01.nif`) hanging from it; left, two round pipes. The script makes the rope and the pipes, so they stay round.
- **Gone:** the right forearm's cannon frame, the U-handles, diver's boots (only the ankles are separate parts, and the T-51's feet hide them), healing people nearby, courage, calm, enemies marked by the beacon, the ten-grenade volley, the tether.

## Gaps
1. Nothing on the real pieces has been played.
2. A flicker on the flame.
3. The words and the recipes' extra materials (for the camera, light bulbs, lantern, lenses, pipe and anchor) are the assistant's first draft.
4. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist
- [ ] A hit under 50% health uses a Stimpak (torso)
- [ ] Falling under 30%: the lamp flashes and enemies stagger, with and without Stimpaks; it goes off again only after healing over 30%
- [ ] The same with another torso on: the flash comes from the helmet
- [ ] Hold Steady: friends near get the resistance with the right leg on, and lose it soon after it comes off
- [x] Before the split: hit under 40% health with a Stimpak: one is used, the lamp flashes, enemies within 5 m stagger, friends do not
- [x] The same with no Stimpaks: nothing happens
- [x] Reload is faster with the left arm, on the harpoon gun too
- [x] Aiming down sights marks enemies with the right arm on (all four: owner, 2026-12-30)
- [x] The material works: AP comes back faster in sunlight, outdoors, 6:00 to 18:00, on each piece (owner, 2026-12-30)
- [x] The workbench offers nothing to swap, paint included (owner, 2026-12-30)

## Open
- Does the anchor clip the foot when walking? It hangs down to z 17.7, near the ankle.
- Can the beacon flare as the flashbangs go off? (proposed)
- Does the beacon's light really make the wearer easier to spot? (test it when built)

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md), a first draft.
