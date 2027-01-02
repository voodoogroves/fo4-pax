# Zaku (working title): concept

Phase: Concept (sketches only: nothing is built, installed or played)
Updated: 2027-01-01. Not in 1.0. Aegis's offensive partner, on the T-51: one big gun that fires at designated targets. It should read as a tank. Gundam and Zaku suits are the inspiration, not something to copy. The name is a placeholder.

**The name has to change before release (owner): we cannot use Zaku.** Not picked yet. Candidates (owner, 2027-01-01):

- **Ballista:** the ancient siege weapon that threw one big shot a long way. Next to Aegis: the shield and the siege engine.
- **Bellona:** the Roman goddess of war, against Pax, which means peace. Fits "War and Peace".
- **Onager:** a Roman catapult named after a wild donkey, for its kick. The owner "also kinda" likes it.

The game's own tank has no name to borrow: its record is `Tank01`, and wikis call it the main battle tank *(web)*. Files and folders stay `zaku` until a name is picked.

## Newest (owner, 2027-01-02): part of a modular T-51 family

Its pieces should mix with Aegis's, Cherry Bomb's, Pharos's and stock T-51 pieces. **The gun moves to the wearer's left and the helmet stays stock, lamp included;** its front may have to rise to clear Aegis's shoulder launchers. Plan and order of work: [`../t51-parts.md`](../t51-parts.md). The sketch below is from before that.

## The look (owner)

- **Gun:** a missile launcher on the right, sitting low between the helmet and the shoulder pad, in a main ring with a slim triangular brace to a smaller second ring. No iron sights.
- **Arm:** one gimbal arm from the back, leaning about 45 degrees to the right and slightly forward. It is the Assaultron's forearm.
- **Back:** one housing over both tanks, sunk into them, as close to the body as it goes and leaning with them. Six missiles stand in a magazine on the left. It must never block the valve that opens the suit.
- **Helmet:** the T-51's own, with its normal eyes for now (a red slit eye is paused). The headlamp moves to the left, away from the gun.
- **Shoulders:** stock, and free to change later.
- **Arms:** a super mutant Heavy Gauntlet shield on the left, in dark worn metal; the right stays stock, free for the weapon. Two shields were drawn too; the owner left the choice open and the assistant picked one.
- **Shins:** the tank side pods from Aegis's arms.

## Rules so far

- **Every gun looks like its real self;** no made-up tank cannon (owner).
- **One torso per gun (proposed):** gun, mount and ammo rack are one piece, so nothing is swapped separately. Start with the missile launcher.
- **No Jet Pack** until we have designed how one looks; a jump assist with no jet is the likely stand-in (owner; [PR #240](https://github.com/voodoogroves/fo4-pax/pull/240)).

| Gun | Role | Ammo on the back |
|---|---|---|
| Missile launcher | first to build | missiles |
| Gauss rifle | one big shot | 2mm canisters |
| Ion or solar cannon (instead of the laser) | one big shot | fusion cores |
| Cryolator | freezes, 2 to 3 shots | cryo cells |
| Railway rifle, long barrel | 3 to 5 slower shots | spikes |
| *Maybe:* assault rifle, short barrel | a longer burst | drum and belt |

The cannons and the cryolator were added 2027-01-01 and have not been drawn. Shots and ammo: [`abilities.md`](abilities.md), "The guns and what they cost".

Only the missile launcher has been drawn on this back mount. The rest were drawn on the shoulder mount below.

## On hold: the shoulder mount

The gun lies on a smooth dome over the right shoulder, between a tall haute-piece (a standing neck guard) on the head side and a smaller one outside. The left shoulder stays stock. The owner likes it; it was set aside to try the back mount.

## Measurements worth keeping

Model units, standing pose, X to the wearer's right, Y forward, Z up. From mockups, not from the game.

- **Gun:** tube axis at X 22, Z 147. Lower means further out, because the helmet widens downward; X 17, Z 153 was the close option.
- **Tanks:** they lean 14.6 degrees forward. The frame has tanks of its own under the armor's, so the housing can hide them but not replace them. The gimbal arm clears them by 0.6.
- **Helmet:** of the T-45, T-51 and T-60, the T-51 needs the least room to turn. Checked at up to 80 degrees each way, which is a guess at what the game does.
- **Shoulder pads:** 0.6 from the pack at the tightest, swung up to 50 degrees.
- **Shields:** `models/placeshield.py` with `--arm pa_t51_larm.nif --slide 0 --tilt -12 --roll -40 --out 5.0 --mounts` for the left. If the right arm ever gets one, use `--slide -4.5 --out 10.8` and mirror it: 6.1 from the weapon grip, against 7.8 on a super mutant and 2.9 in the lower place.

## Not known yet

1. Does the suit still open and close with the pack on its back?
2. Does the launcher block the view, or clip with the arms raised?
3. What the pieces do in numbers: [`abilities.md`](abilities.md). What each one does was settled 2027-01-01.

## Next

1. **Settle what is left** ([`abilities.md`](abilities.md), "To settle"), then write `sheet.md`. This needs only the docs, so it works from any machine.
2. On the Deck: the clipping study and the gun on the left ([`../t51-parts.md`](../t51-parts.md)), then a looks-only test of the torso and the shield in game, to answer 1 and 2 above.

Mockup scripts and pictures are on the owner's Deck only, git-ignored: `work/zaku/mockup_zaku18.py` (this design), `work/zaku/hold_shoulder/` (the shoulder mount), `work/renders/zaku/zaku_concept.png`.
