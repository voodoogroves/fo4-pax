# Bulwark: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `description` shows in the game. `word` starts the piece's name in your inventory ("Bulwark Torso"); the game builds that name itself, so `name` is normally not what you see. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- `lining name` and `lining description` are the text on that piece's lining mod.

## general
word: Bulwark
recipe: Uses up the matching T-60 piece, its servo mod, a Lining F and the light metal armor mod that lining borrows.

## torso
name: Bulwark T60 torso
description: The heart of the set: the other pieces lean on it. Dense plating shrugs off explosions, and the Medic Pump uses a Stimpak for you when you're badly hurt.
abilities: Medic Pump and Dense.
lining name: Lining F, Dense
lining description: Lining F armor with Dense plating: reduces explosive damage.

## left arm
name: Bulwark T60 left arm
description: A manhole cover for a shield. Block, and every enemy in the fight nearby comes for you. Braced, so melee hits hurt less while you block. Needs the Bulwark torso.
abilities: Block taunt: enemies already fighting within 14 m turn on you, on every block. Braced. Both need the torso.
lining name: Lining F, Braced
lining description: Lining F armor, Braced: less melee damage while blocking. Needs the Bulwark torso.

## right arm
name: Bulwark T60 right arm
description: Sentry bot plating with a swing to match. Optimized Bracers make power attacks cost less AP.
abilities: Optimized Bracers.
lining name: Lining F

## left leg
name: Bulwark T60 left leg
description: Sentry bot plating over the shin. Pneumatic: hits have a harder time staggering you. Needs the Bulwark torso.
abilities: Pneumatic (needs the torso).
lining name: Lining F, Pneumatic
lining description: Lining F armor, Pneumatic: harder to stagger. Needs the Bulwark torso.

## right leg
name: Bulwark T60 right leg
description: Sentry bot plating over the shin. Asbestos lining: a little more energy resistance. Needs the Bulwark torso.
abilities: Asbestos: +15 energy resistance (needs the torso).
lining name: Lining F, Asbestos
lining description: Lining F armor, Asbestos: more energy resistance. Needs the Bulwark torso.

## helmet
name: Bulwark T60 helmet
description: Sentry bot plates over the top and back. VATS Matrix Overlay raises your VATS hit chance. Padded against explosions: needs the Bulwark torso.
abilities: VATS Matrix Overlay. Padded (needs the torso).
lining name: Lining F, Padded
lining description: Lining F armor, Padded: reduces explosive damage. Needs the Bulwark torso.
