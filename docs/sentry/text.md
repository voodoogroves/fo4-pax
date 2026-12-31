# Bulwark: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `description` shows in the game. `word` starts the piece's name in your inventory ("Bulwark Torso"); the game builds that name itself, so `name` is normally not what you see. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- `lining name` and `lining description` are the text on that piece's lining mod.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Bulwark
recipe: Uses up the matching T-60 piece, plus the parts for a Lining F and for any mod built in.
material name: Minuteman Finish
material: Wear all six pieces for +1 Charisma.

## torso
name: Bulwark Torso
description: Sentry bot plating over the chest. The Medic Pump uses a Stimpak for you when you're badly hurt.
abilities: Medic Pump.
lining name: Lining F
lining description: Lining F armor.

## left arm
name: Bulwark Left Arm
description: A manhole cover for a shield. You hold the line, your friends feel better. Guardian: block in a fight, and everyone nearby who isn't an enemy heals a little.
abilities: Guardian: every block in combat heals everyone within 14 m who is not hostile, 10% of their full health.
lining name: Lining F
lining description: Lining F armor.

## right arm
name: Bulwark Right Arm
description: Sentry bot plating with a swing to match. Optimized Bracers make power attacks cost less AP.
abilities: Optimized Bracers.
lining name: Lining F

## left leg
name: Bulwark Left Leg
description: Sentry bot plating over the shin. Kinetic Dynamo: getting hit gives you back AP, and you'll be getting hit. Dense, so explosions hurt less.
abilities: Kinetic Dynamo. Dense: half damage from explosions.
lining name: Lining F, Dense
lining description: Lining F armor with Dense plating: explosions hurt less.

## right leg
name: Bulwark Right Leg
description: Sentry bot plating over the shin. Pneumatic: hits have a harder time staggering you.
abilities: Pneumatic, our own copy: one step less stagger, and it adds to the training.
lining name: Lining F
lining description: Lining F armor.

## helmet
name: Bulwark Helmet
description: Sentry bot plates over the top and back, and a face nobody can ignore. Block, and every enemy in the fight nearby comes for you.
abilities: Block taunt: enemies already fighting within 14 m turn on you, on every block.
lining name: Lining F
lining description: Lining F armor.
