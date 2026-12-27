Phase: Prototype

# Handoff: PAX-Weapons

Updated 2026-12-26. Held weapons for power armor wearers. A plugin of its own, `PAX-Weapons.esp`: it does not need PAX and PAX does not need it. The build lives in this repo (owner, 2026-12-26). Design notes so far: Rhodes `scratch/weapon-pack/held-weapons.md`.

## State

Test build installed 2026-12-26 as the MO2 mod `PAX-Weapons`, **not played**. Every weapon costs one steel at the chemistry station, Utility tab.

| Id | Weapon | What it tests |
|---|---|---|
| `0x800` | Assaultron Arm Blades | Position, left-arm block, punches. Three of the robot's own blade hands on a steel shell |
| `0x801` | Shishkebab Arm Blade | The same. Two blades facing each other like mandibles, tanks and pipes between them, on bands. No flames and no fire damage yet |
| `0x802` | Block Test Machete | Does `CanUnarmedBlockKeyword` alone give a plain weapon the left-arm block? |
| `0x803` | Block Test Sledgehammer | The same, two-handed |

Both blades have the Deathclaw Gauntlet's stats and no workbench mods.

**Owner, 2026-12-26:** the Assaultron blades look OK, and being oversized on a bare arm is fine. The Shishkebab should be two blades, like a mandible, sized down if too long (done: 0.68 size, tips level with the Assaultron's; `JAW_` values in `models/writeblades.py`).

## How it is built

- `build/weapons/weapons.sh` does everything: models (`models/writeblades.py`), plugin (`build/weapons/build_weapons.py`), install.
- **The fist recipe** *(in game with WaFists' gauntlet, 2026-12-26)*: a copy of `DeathclawGauntlet` with animation type 1 equips in the suit, blocks with the left arm, and works outside the suit.
- **Look (owner, 2026-12-26):** the blades should not look like the gauntlet's frame, but fit their own style. A Deathclaw gauntlet, if we make one, may look like the vanilla one.
- One model serves both arms. The shell sits on the suit (Z -10 at the wrist); a bare arm is half as deep, so there it is an open cage held by an inner cuff.
- Models follow the hand (the `WEAPON` bone), not the forearm: a bent wrist will swing the shell.

## Next

1. Play it: block, punch, position in the suit, on a bare arm and in first person.
2. If the machete blocks with the left arm, the mace, axe and wrench can use the keyword with their normal swings.
3. Fit rounds, then flames and fire damage, real recipes and stats.
