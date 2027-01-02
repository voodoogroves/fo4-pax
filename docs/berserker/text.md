# Berserker: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Berserker
recipe: Uses up the matching T-60 piece, a Lining F, its mods and the sentry plating.
material name: War Paint
material: Wear all six pieces for +1 Strength.

## torso
name: Berserker Torso
description: A T-60 torso with a sentry bot's war plate on the chest and spikes welded to the front. Reactive Plates: half of any melee damage goes back to whoever hit you.
abilities: Reactive Plates: half of melee damage goes back to the attacker.
lining name: Lining F
lining description: Lining F armor.

## left arm
name: Berserker Left Arm
description: A T-60 left arm with a spiked sentry bot barrel for a forearm and a spiked cap on the shoulder.
abilities: Optimized Bracers.

## right arm
name: Berserker Right Arm
description: A T-60 right arm with a spiked sentry bot barrel for a forearm and a spiked cap on the shoulder.
abilities: Optimized Bracers.

## left leg
name: Berserker Left Leg
description: A T-60 left leg in a sentry bot's war plate, with spikes up the shin. Bloodlust: kill something in melee and you get Action Points back, so go find the next one.
abilities: Bloodlust: a melee kill gives back 30 AP.
lining name: Lining F
lining description: Lining F armor.

## right leg
name: Berserker Right Leg
description: A T-60 right leg in a sentry bot's war plate, with spikes up the shin. Hit you up close, and they get hurt too.
abilities: Spikes: 10% of melee damage goes back to the attacker, on top of Reactive Plates.
lining name: Lining F
lining description: Lining F armor.

## helmet
name: Berserker Helmet
description: A sentry bot's horned crest and a red lamp. Kill something in melee and you let out a war cry: every enemy in the fight nearby comes for you, and you hit 10% harder in melee for 10 seconds.
abilities: War cry on a melee kill: enemies already fighting within 14 m turn on you, and you do 10% more melee damage for 10 seconds.
