# Black Goat: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Black Goat
recipe: Uses up the matching X-01 piece.
material name: Nightfall Coating
material: Nightfall coating: AP comes back faster outdoors at night, more with every piece.

## torso
name: Black Goat Torso
description: Fall under a fifth of your health and Emergency Protocols kick in: you take half damage and move faster.
abilities: Emergency Protocols: under 20% health, half damage and 25% faster.

## left arm
name: Black Goat Left Arm
description: Your punches hit harder.
abilities: Hydraulic Bracers: +15 punch damage.

## right arm
name: Black Goat Right Arm
description: Your punches hit harder.
abilities: Hydraulic Bracers: +15 punch damage.

## left leg
name: Black Goat Left Leg
description: Your punches bleed.
abilities: Rusty Knuckles: punches bleed, 3 damage a second for 3 seconds. Every punch adds another bleed.

## right leg
name: Black Goat Right Leg
description: Fall under a fifth of your health and the enemies closest to you go mad and turn on each other.
abilities: Under 20% health: enemies close to you go mad for 30 seconds.

## helmet
name: Black Goat Helmet
description: When you make a kill, the enemies closest to it go mad and turn on each other.
abilities: A kill drives the enemies close to it mad for 30 seconds.
