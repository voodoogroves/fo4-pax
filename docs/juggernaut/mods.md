# Juggernaut: mod list (tentative, edit freely)

One mod per piece, on top of the piece's own bonus. Why and how it unlocks: [`notes.md`](notes.md), "The system". Nothing here is built or tested. Started in chat, 2026-12-26; perks are the assistant's suggestions unless marked (owner), and most are still blank.

To edit: add, move or strike a row. Aim for up to about 5 per piece (owner). "Direction" is only a guide to what a build would pick.

## Helmet (own bonus: return fire)
| Mod | Direction | From | Perk to ask for | Notes |
|---|---|---|---|---|
| Rusty Knuckles | Offense | Vanilla, moved | | Punches bleed |
| Recon Sensors | Utility | Vanilla | | |
| Intimidation mod | Defense | Ours, not designed | Intimidation (owner) | Late game; Lady Killer / Black Widow leads into it |

## Torso (own bonus: countermeasures)
| Mod | Direction | From | Perk to ask for | Notes |
|---|---|---|---|---|
| Motion-Assist Servos | Offense | Vanilla | | +2 Strength |
| Tesla Coils (owner) | Offense | Vanilla | | The aura |
| Core Assembly | Utility | Vanilla | | Faster AP |
| Heavy jump, 2x (owner) | Utility | Ours, Pack Pouncer's way (`JumpHeightMult`, 3 there) | | On the torso like Pack Pouncer's leap (owner), so the two can never be worn together. **Played with the stat set by hand (owner, 2026-12-26): 3 sets off the power armor landing, 2 does not** |
| Better Stimpak | Defense | Ours, not designed | Medic | Makes the countermeasures' Stimpak stronger |

## Left arm (own bonus: ram plate)
| Mod | Direction | From | Perk to ask for | Notes |
|---|---|---|---|---|
| Hydraulic Bracers (owner) | Offense | Vanilla | | |
| Optimized Bracers | Offense | Vanilla | | Cheaper power attacks |
| Tesla (owner) | Offense | Vanilla Tesla Bracers, to confirm | | Punches shock |
| Sensor Array | Utility | Vanilla, moved | | More Perception |
| Braced | Defense | Regular armor | | |

## Right arm (own bonus: Reactive Plates)
| Mod | Direction | From | Perk to ask for | Notes |
|---|---|---|---|---|
| Hydraulic Bracers (owner) | Offense | Vanilla | | |
| Optimized Bracers (owner) | Offense | Vanilla | | |
| Tesla (owner) | Offense | As the left arm | | |
| Ricochet mod | Defense | Ours, not designed | Ricochet | Late game |

## Left leg (own bonus: Dense)
| Mod | Direction | From | Perk to ask for | Notes |
|---|---|---|---|---|
| Explosive Vent | Offense | Vanilla | | |
| Tesla | Offense | Ours, not designed | | **Open: did the owner mean legs too, or arms only?** |
| Calibrated Shocks | Utility | Vanilla | | Carry more |
| Kinetic Servos (owner) | Utility | Vanilla | | AP comes back faster while moving |
| Kinetic Dynamo | Defense | Vanilla, moved | | Hits give AP |

## Right leg (own bonus: stagger reduction)
| Mod | Direction | From | Perk to ask for | Notes |
|---|---|---|---|---|
| Explosive Vent | Offense | Vanilla | | |
| Tesla | Offense | Ours, not designed | | As the left leg |
| Calibrated Shocks | Utility | Vanilla | | |
| Kinetic Servos (owner) | Utility | Vanilla | | AP comes back faster while moving |

## Watch for over-stacking
The owner's main rule for this list (2026-12-26): curate it, and look for stacks that go too far. Check every new row against this table.

| Stack | Pieces | Worry | First answer (proposed) |
|---|---|---|---|
| AP: Core Assembly, Kinetic Servos twice, Kinetic Dynamo | Torso, legs | Endless power attacks with Optimized Bracers | Both legs are spent on it, since Dynamo and Servos share the left leg. Play it before changing anything |
| Tesla on every piece | Torso, arms, legs | The same aura several times over | A different job per piece |
| Two Explosive Vents and the 2x jump | Torso, legs | None: a jump at 2 does not set off the landing (owner, played 2026-12-26), so the vents still need a real drop | Keep both vents; keep the jump at 2, below 3 |
| Damage cuts: Braced, countermeasures (25%), Dense, the Guard Stance training | Left arm, torso, left leg | Hard to kill already without mods | No more plain damage cuts on this list |
| Two Hydraulic Bracers and Motion-Assist | Arms, torso | None: a vanilla suit can do it (owner) | Fine |

## Not on this suit
- **Jet Pack** (owner).
- **Faster sprinting**, so no Overdrive Servos (owner): base sprint is all a suit this heavy gets.
- **Doubles of the base kit:** Medic Pump, Emergency Protocols, Reactive Plates (the owner wants stacking kept in check; the names are the assistant's).
- **The PAX suits' signature effects**, like the taunt and the frenzy pulse (proposed), or a finished Juggernaut beats each suit at its own job.

## Ideas
- **Tesla as its own build** (proposed): a different job per piece instead of the same aura again. Torso: the aura. Arms: punches shock. Legs: the aura reaches farther, or slows. No PAX suit uses Tesla.
- **Stranger in power armor** (owner): once this is unlocked, the Mysterious Stranger turns up in a suit. As the reward for all seven points, or as a late mod. Would be our own stranger, since PAX overrides no vanilla record. Untested.
- **Builds it should allow:** punching, power attacks (owner), Tesla, jump and landing blasts, pure wall.

## Test first
1. Is the Tesla aura safe near settlers?
2. Does the jump effect set `JumpHeightMult` or add to it? Compare `player.getav JumpHeightMult` with Pack Pouncer's torso on and off. If it adds to a normal value of 1, use 1 here to land on 2.

Two Hydraulic Bracers with Motion-Assist are fine: a vanilla suit can already do that (owner).
