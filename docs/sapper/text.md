# Sapper: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- These words are a first draft by the assistant (2026-12-31, for the T-45); the owner has not been over them yet.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-31).

## general
word: Sapper
recipe: Uses up the matching T-45 piece and the padding strapped to it, plus the parts for the lining and for any mod built in.
material name: Bomb Squad Finish
material: Wear all six pieces for +1 Endurance.

## torso
name: Sapper Torso
description: Quilted padding and a blast collar. When Health is low, uses one of your Stimpaks and drops one of your frag grenades at your feet.
abilities: Dead drop: a hit that finds you under 40% Health uses a Stimpak, and 1.5 seconds later a frag grenade goes off at your feet. Both come from what you carry. The blast hurts you too, less with the left leg on.

## left arm
name: Sapper Left Arm
description: Padded to the elbow and beyond, with the fingers left free. You reload faster.
abilities: Reloads are 15% faster.

## right arm
name: Sapper Right Arm
description: Padding enough to share. Explosions hurt nearby friends less.
abilities: Blast blanket: friends within about 14 meters take half damage from explosions. Not you.

## left leg
name: Sapper Left Leg
description: Two quilts deep, front and side. Explosions hurt less.
abilities: Dense: explosions hurt less.

## right leg
name: Sapper Right Leg
description: Two quilts deep, on springs. You can carry more.
abilities: Calibrated Shocks: carry more.

## helmet
name: Sapper Helmet
description: The Railway Rifle's sight, bolted over one eye. Mines, tanks and anything else about to blow up light up.
abilities: Hazard sight: armed mines, trap bombs, gas, oxygen and fuel tanks and cars within about 100 meters light up.
