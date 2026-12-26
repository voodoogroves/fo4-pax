# Berserker: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Berserker T-60
recipe: Uses up the matching T-60 piece, a Lining F, its mods and the sentry plating.
material name: War Paint
material: Wear all six pieces for +1 Strength.

## torso
name: Berserker T-60 torso
description: A T-60 torso with a sentry bot's war plate on the chest and spikes welded to the front. Welded Rebar hurts anyone who hits you in melee.
abilities: Welded Rebar: melee attackers get hurt.
lining name: Lining F
lining description: Lining F armor.

## left arm
name: Berserker T-60 left arm
description: A T-60 left arm with a spiked sentry bot barrel for a forearm and a spiked cap on the shoulder.
abilities: Optimized Bracers.

## right arm
name: Berserker T-60 right arm
description: A T-60 right arm with a spiked sentry bot barrel for a forearm and a spiked cap on the shoulder.
abilities: Optimized Bracers.

## left leg
name: Berserker T-60 left leg
description: A T-60 left leg in a sentry bot's war plate, with spikes up the shin. Kinetic Dynamo: every hit you take gives you back AP, so let them come.
abilities: Kinetic Dynamo.
lining name: Lining F
lining description: Lining F armor.

## right leg
name: Berserker T-60 right leg
description: A T-60 right leg in a sentry bot's war plate, with spikes up the shin. Pneumatic: hits have a harder time staggering you.
abilities: Pneumatic, our own copy: one step less stagger, and it adds to the training.
lining name: Lining F, Pneumatic
lining description: Lining F armor, Pneumatic: harder to stagger.

## helmet
name: Berserker T-60 helmet
description: A sentry bot's horned crest and a red lamp. Kill something in melee and you let out a war cry: every enemy in the fight nearby comes for you, and you hit 10% harder in melee for 10 seconds.
abilities: War cry on a melee kill: enemies already fighting within 14 m turn on you, and you do 10% more melee damage for 10 seconds.
