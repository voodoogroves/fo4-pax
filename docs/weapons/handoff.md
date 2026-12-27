Phase: Prototype

# Handoff: PAX-Weapons

Updated 2026-12-26. Held weapons for power armor wearers. A plugin of its own, `PAX-Weapons.esp`: it does not need PAX and PAX does not need it. The build lives in this repo (owner, 2026-12-26). Design notes so far: Rhodes `scratch/weapon-pack/held-weapons.md`.

## State

Test build in the MO2 mod `PAX-Weapons`. **Played 2026-12-26: the arm blades block with the left arm** *(in game, owner)*. The machete and Sledgehammer tests are still open, and the new mount has not been seen in game. Every weapon costs one steel at the chemistry station, Utility tab.

| Id | Weapon | What it tests |
|---|---|---|
| `0x800` | Assaultron Arm Blades | Position, left-arm block, punches. Three of the robot's own blade hands on a steel pedestal |
| `0x801` | Shishkebab Arm Blade | The same. Two blades facing each other like mandibles, tanks and pipes between them, on a bolted block. No flames and no fire damage yet |
| `0x802` | Block Test Machete | Does `CanUnarmedBlockKeyword` alone give a plain weapon the left-arm block? |
| `0x803` | Block Test Sledgehammer | The same, two-handed |

Both blades have the Deathclaw Gauntlet's stats and no workbench mods.

**Owner, 2026-12-26:** the Assaultron blades look OK, and being oversized on a bare arm is fine. The Shishkebab should be two blades, like a mandible, sized down if too long (done: 0.68 size, tips level with the Assaultron's; `JAW_` values in `models/writeblades.py`).

## How it is built

- `build/weapons/weapons.sh` does everything: models (`models/writeblades.py`), plugin (`build/weapons/build_weapons.py`), install.
- **The fist recipe** *(in game with WaFists' gauntlet, 2026-12-26)*: a copy of `DeathclawGauntlet` with animation type 1 equips in the suit, blocks with the left arm, and works outside the suit.
- **Look (owner, 2026-12-26):** the blades should not look like the gauntlet's frame, but fit their own style. A Deathclaw gauntlet, if we make one, may look like the vanilla one.
- **One mount for every arm (owner, 2026-12-26):** in game on a T-51 the first Shishkebab's rings stood well off the arm. Now a bracer closes around the bare forearm (hidden inside a suit) and a solid block comes out through the armor to a bed under the blades. Backs of the suits' arms, measured in the skeleton's pose: Z -8.3 to -8.6 on the T-51, -10.1 on the T-60, -10.7 on the Raider; the bed is at -9.2 to -10.4, so a Raider arm may touch it.
- The blades and bed lean down toward the hand (owner asked for 5 to 10 degrees, 2026-12-26): Shishkebab 7.5, Assaultron 5, because more would cut into the suit's hand.
- **The Assaultron's blades come out of the suit's arm** (owner, 2026-12-26): the pistons sink about halfway into the armor, about 3 units lower than before, so they also sit closer to a bare arm. The Shishkebab stays on top of the armor, because its canisters must show on the back of the hand. Letting the suit swallow part of the model is what WaFists' gauntlet does too: it is the vanilla model, human size.
- Models follow the hand (the `WEAPON` bone), not the forearm: a bent wrist will swing the mount.

## Next

1. Play the new mount: position in the suit, on a bare arm and in first person.
2. If the machete blocks with the left arm, the mace, axe and wrench can use the keyword with their normal swings.
3. Fit rounds, then flames and fire damage, real recipes and stats.
