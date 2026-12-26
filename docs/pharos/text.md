# Pharos: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- These words are a first draft by the assistant (2026-12-25); the owner has not been over them yet.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Pharos
recipe: Uses up the matching T-51 piece, plus the parts for a Lining E and for any mod built in.
material name: Photovoltaic Coating
material: Photovoltaic coating: AP comes back faster in sunlight, more with every piece.

## torso
name: Pharos torso
description: A lighthouse on your back, with a launcher tube on either side. Block, or bash with a gun, and two flashbangs leave your enemies reeling. Has a Medic Pump.
abilities: A block or a gun bash fires two flashbangs that stagger enemies in front of you and do no damage, at most every 10 seconds. Medic Pump.

## left arm
name: Pharos left arm
description: Gauges, a valve and a recon scope. Aim down your sights at an enemy to mark them.
abilities: Recon Sensors: sighted aiming marks enemies with a compass pip.

## right arm
name: Pharos right arm
description: A long scope and a glowing sight, so nothing sails past you. Increases Perception.
abilities: Sensor Array: more Perception.

## left leg
name: Pharos left leg
description: Plumbed with a pair of old copper pipes. Increases carry weight.
abilities: Calibrated Shocks: carry more.

## right leg
name: Pharos right leg
description: Comes with its own rope, anchor and buoy. Increases carry weight.
abilities: Calibrated Shocks: carry more.

## helmet
name: Pharos helmet
description: A diver's helmet that keeps the beacon lit. Friends who stay in its light are harder to hurt.
abilities: Beacon: friendly people and animals within 14 m get +50 damage and +50 energy resistance. Not you.
