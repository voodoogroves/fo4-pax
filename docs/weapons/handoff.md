Phase: Prototype

# Handoff: PAX-Weapons

Updated 2026-12-27. Held weapons for power armor wearers. A plugin of its own, `PAX-Weapons.esp`: it does not need PAX and PAX does not need it. The build lives in this repo (owner, 2026-12-26). Design notes so far: Rhodes `scratch/weapon-pack/held-weapons.md`.

## State

Test build in the MO2 mod `PAX-Weapons`. **Played 2026-12-26: the arm blades block with the left arm** *(in game, owner)*. **The machete and Sledgehammer still parry with the right arm**, so the keyword alone does not change the block *(in game, owner)*. Punches with both blades look fine, and on the T-51 the blades look like part of the armor, which is OK. The first bracer clipped out of the inside of the wrist; the slimmer one below has not been seen in game. Every weapon costs one steel at the chemistry station, Utility tab.

| Id | Weapon | What it tests |
|---|---|---|
| `0x800` | Assaultron Arm Blades | Position, left-arm block, punches. Three of the robot's own blade hands on a steel pedestal |
| `0x801` | Shishkebab Arm Blade | The same. Two blades beside the hand, curving in like mandibles, each with its tank on top, burning. The vanilla Shishkebab's extra damage and sounds |
| `0x802` | Block Test Machete | Does `CanUnarmedBlockKeyword` alone give a plain weapon the left-arm block? **No** |
| `0x803` | Block Test Sledgehammer | The same, two-handed. **No** |

Both blades have the Deathclaw Gauntlet's stats and no workbench mods. The Shishkebab adds the vanilla one's 13 extra damage, which the game records as energy, not fire, and its attack and idle burning sounds (2026-12-26, not played). **The owner tunes all numbers later.** Its hits use the vanilla Shishkebab's impact set.

**Owner, 2026-12-26:** the Assaultron blades look OK, and being oversized on a bare arm is fine. The Shishkebab should be two blades, like a mandible, sized down if too long.

**Shishkebab layout (owner, 2026-12-26):** placed like the claws of the Deathclaw Gauntlet, beside the hand, but curving in, not down. Each canister stands on its own blade, with nothing crossing the back of the hand (owner, 2026-12-26, replacing a plate over the hand). **In game on a suit: much better (owner, 2026-12-26)**; the outer side's valve faced the hand, so that side is now a true mirror of the thumb's (its canister is turned instead, so the lettering still reads) and sits closer; looks good *(in game, owner)*. Blades at hand height, 8 units out on the thumb's side and 7.2 on the other, tips about 5 apart; a rail on each side runs from the cuff out through the sleeve to the blade (`JAW_` values in `models/writeblades.py`). The vanilla claws leave Y -5.6 to 1.5 free, and **in game they do not clip the suit's hand** (owner), though the offline render shows them doing so: the render's suit hand is in the skeleton's open rest pose, so do not trust it for hand clearance.

## How it is built

- `build/weapons/weapons.sh` does everything: models (`models/writeblades.py`), plugin (`build/weapons/build_weapons.py`), install.
- **The fist recipe** *(in game with WaFists' gauntlet, 2026-12-26)*: a copy of `DeathclawGauntlet` with animation type 1 equips in the suit, blocks with the left arm, and works outside the suit.
- **Look (owner, 2026-12-26):** the blades should not look like the gauntlet's frame, but fit their own style. A Deathclaw gauntlet, if we make one, may look like the vanilla one.
- **One mount for every arm (owner, 2026-12-26):** in game on a T-51 the first Shishkebab's rings stood well off the arm. Now a bracer closes around the bare forearm (hidden inside a suit) and a solid block comes out through the armor to a bed under the blades (since the new layout only the Assaultron uses that high bed). Backs of the suits' arms, measured in the skeleton's pose: Z -8.3 to -8.6 on the T-51, -10.1 on the T-60, -10.7 on the Raider.
- **The bracer is slim and short** (2026-12-26): it follows the hand, so a bent wrist swings its far end out through the armor. It ends at X 14.6 (was 22), radius about 3 (was 4 to 5). Offline test on the Assaultron's cuff and lower bracket, wrist bent 20 degrees each way: up to 32% of points outside the armor before, none now, on T-45, T-51, T-60, X-01 and Raider. At 25 to 30 degrees the Raider, and barely the T-60, still show some.
- The Assaultron's blades and bed lean 5 degrees down toward the hand (owner asked for 5 to 10, 2026-12-26); more would cut into the suit's hand. The Shishkebab now lies level at hand height.
- **The Assaultron's blades come out of the suit's arm** (owner, 2026-12-26): the pistons sink about halfway into the armor, about 3 units lower than before, so they also sit closer to a bare arm. Letting the suit swallow part of the model is what WaFists' gauntlet does too: it is the vanilla model, human size.
- **Flames** (2026-12-26, not seen in game): the vanilla Shishkebab's are switched by a behavior file (`ShishkebabFX.hkx`: off, idle, swing) that drives one blade's nodes by name. The Automatron robot's Shishkebab hand has the same set burning by itself, so `flames()` in `models/writeblades.py` copies that onto each jaw with `models/nifgraft.py`: flame sheet bent to the blade, glow, flame particles, sparks, and one light between them. They burn all the time; nothing turns them off or up. Particle size, rate and speed are first guesses, between vanilla's idle (no particles) and the robot's. The textures are the base game's; Automatron is needed to build, not to play.
- Models follow the hand (the `WEAPON` bone), not the forearm: a bent wrist will swing the mount.

## Now (2026-12-27; overrides older text above)

- **Assaultron Arm Blades only.** The Shishkebab is retired (owner): out of the plugin and the install, its model code kept, id `0x801` never reused.
- **Unarmed animation, one-handed category (owner):** `WeaponTypeMelee1H` replaces `WeaponTypeUnarmed`; `AnimsUnarmed` and `CanUnarmedBlockKeyword` stay. By the records: Big Leagues applies, Iron Fist does not, and Tesla Bracers and Rusty Knuckles do not (they are not meant to stack with weapons).
- **Swapping only that keyword made the blades invisible** (in game 2026-12-27: bare punches, no blades). An animation entry applies only if the weapon has **every** keyword it lists (read: knives and the Ripper carry each one on theirs), and the third-person punch entries list `WeaponTypeUnarmed`. Fix, **works in game (owner, 2026-12-27)**: our own keyword `PAXW_AnimsArmBlade` (`0x820`) and two races that add to `PowerArmorRace` (`0x821`, 1 entry) and `HumanRaceSubGraphData` (`0x822`, 21 entries), copies of the vanilla punch entries with our keyword in its place. Automatron does the same for its buzz blade.
- **40 damage**, a plain Super Sledge (owner: at least on par with a Super Sledge). In the suit in third person, two-handed weapons use the one-handed swings (owner; the race record and animation files agree): next swing after about 1.17 s, a suit punch 1.10 s. So compare damage per hit. In first person the sledge appears to stay slow (about 1.8 s).
- Base damage before perks: Super Sledge 40, heated 40 + 20 energy; Deathclaw Gauntlet with extra claw 31; rocket sledgehammer with blades, heated 63 + 20 and bleed; rocket bat with large spikes, heated 48 + 20.
- **Workbench upgrades (owner approved), not played:** one slot (`ap_melee_MeleeMod`), one at a time, vanilla "No Upgrade" to go back. Electrified `0x831`: +20 energy and the vanilla shock effect (properties of the Baton's shock mod). Serrated `0x832`: +25% damage (50) and the vanilla bleed, 2/s for 5 s (properties of the Switchblade's). No look of their own. One steel each, no perks yet. Blades made before this build may lack the slot: craft a new pair.

## Next

1. Play the upgrades: listed at the weapons workbench, damage 40 / 40 + 20 / 50, bleed and shock on a hit, item name. Also not reported yet: does the slim bracer clip at the wrist?
2. Real recipes and perks. Vanilla for comparison: the Assaultron Blade's Electrified costs 8 aluminum, 4 adhesive, 3 circuitry, 3 rubber with Blacksmith 2 and Science 1; serrated blades need Blacksmith 1 or 2. Ours are stronger.
3. Parked by the owner (2026-12-26), for mace, axe and wrench: the left-arm block. The animation entry that worked for the blades could be made for them (with the punches, or perhaps the one-handed swings and the unarmed block; not tried). The two test weapons can go once that is settled.
