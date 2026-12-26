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
name: Bulwark T60 torso
description: You hold the line, your friends feel better. Guardian: block in a fight, and everyone nearby who isn't an enemy heals a little.
abilities: Guardian: every block in combat heals everyone within 14 m who is not hostile, 10% of their full health.
lining name: Lining F
lining description: Lining F armor.

## left arm
name: Bulwark T60 left arm
description: A manhole cover for a shield. Braced, so the melee hits that push through your block hurt less.
abilities: Braced, as strong as the vanilla mod: less melee damage while blocking.
lining name: Lining F, Braced
lining description: Lining F armor, braced for blocking.

## right arm
name: Bulwark T60 right arm
description: Sentry bot plating with a swing to match. Optimized Bracers make power attacks cost less AP.
abilities: Optimized Bracers.
lining name: Lining F

## left leg
name: Bulwark T60 left leg
description: Sentry bot plating over the shin. Kinetic Dynamo: getting hit gives you back AP, and you'll be getting hit.
abilities: Kinetic Dynamo.
lining name: Lining F
lining description: Lining F armor.

## right leg
name: Bulwark T60 right leg
description: Sentry bot plating over the shin. The Medic Pump uses a Stimpak for you when you're badly hurt.
abilities: Medic Pump.
lining name: Lining F
lining description: Lining F armor.

## helmet
name: Bulwark T60 helmet
description: Sentry bot plates over the top and back, and a face nobody can ignore. Block, and every enemy in the fight nearby comes for you.
abilities: Block taunt: enemies already fighting within 14 m turn on you, on every block.
lining name: Lining F
lining description: Lining F armor.
