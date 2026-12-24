# Berserker: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.

## general
word: Berserker T-60
recipe: Uses up the matching T-60 piece, a Lining F, its mods and the sentry plating.

## torso
name: Berserker T-60 torso
description: A T-60 torso with a sentry bot's war plate on the chest and spikes welded to the front. Welded Rebar hurts anyone who hits you in melee, and Dense plating shrugs off explosions.
abilities: Welded Rebar: melee attackers get hurt. Dense.
lining name: Lining F, Dense
lining description: Lining F armor with Dense plating: reduces explosive damage.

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
description: A T-60 left leg in a sentry bot's war plate, with spikes up the shin. Pneumatic: hits have a harder time staggering you. Needs the Berserker torso.
abilities: Pneumatic (needs the torso).
lining name: Lining F, Pneumatic
lining description: Lining F armor, Pneumatic: harder to stagger. Needs the Berserker torso.

## right leg
name: Berserker T-60 right leg
description: A T-60 right leg in a sentry bot's war plate, with spikes up the shin. Pneumatic, and it adds to the left leg's: together, hits have a very hard time staggering you. Needs the Berserker torso.
abilities: A second Pneumatic that adds to the left leg's (needs the torso).
lining name: Lining F, Pneumatic
lining description: Lining F armor, Pneumatic: harder to stagger. Needs the Berserker torso.

## helmet
name: Berserker T-60 helmet
description: A sentry bot's horned crest and a red lamp. Kill something in melee and you let out a war cry: every enemy in the fight nearby comes for you, and you hit 10% harder in melee for 10 seconds. Needs the Berserker torso.
abilities: War cry on a melee kill: enemies already fighting within 14 m turn on you, and you do 10% more melee damage for 10 seconds. Needs the torso.
