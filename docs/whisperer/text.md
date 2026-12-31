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
description: Fall under a fifth of your health and the enemies closest to you go mad and turn on each other. You take half damage, and time slows.
abilities: Under 20% health: enemies close to you go mad for 30 seconds, half damage, slowed time.

## left arm
name: Black Goat Left Arm
description: Your punches poison.
abilities: Punches poison, 5 damage a second for 5 seconds; more punches restart it, they do not stack.

## right arm
name: Black Goat Right Arm
description: Your punches bleed, twice as much on the mad.
abilities: Punches bleed, 4 damage a second for 3 seconds, 8 on enemies gone mad. Every punch adds another bleed.

## left leg
name: Black Goat Left Leg
description: Sprinting costs fewer Action Points.
abilities: Optimized Servos.

## right leg
name: Black Goat Right Leg
description: Sprinting costs fewer Action Points.
abilities: Optimized Servos.

## helmet
name: Black Goat Helmet
description: When you make a kill, the enemies closest to it go mad and turn on each other.
abilities: A kill drives the enemies close to it mad for 30 seconds.
