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
description: A T-60 torso built tough. Dense plating, and a Medic Pump on the inside.
abilities: Medic Pump and Dense.
lining name: Lining F, Dense
lining description: Lining F armor with Dense plating: reduces explosive damage.

## left arm
name: Bulwark T60 left arm
description: A T-60 left arm in sentry bot forearm armor, with a manhole cover for a shield.
abilities: Block taunt: enemies already fighting within 14 m turn on you, on every block. Braced. Both need the torso.
lining name: Lining F, Braced
lining description: Lining F armor, Braced: improved blocking.

## right arm
name: Bulwark T60 right arm
description: A T-60 right arm in sentry bot forearm armor. Optimized Bracers keep power attacks cheap.
abilities: Optimized Bracers.
lining name: Lining F

## left leg
name: Bulwark T60 left leg
description: A T-60 left leg with a sentry bot's leg armor over the shin.
abilities: Pneumatic (needs the torso).
lining name: Lining F, Pneumatic
lining description: Lining F armor, Pneumatic: harder to stagger.

## right leg
name: Bulwark T60 right leg
description: A T-60 right leg with a sentry bot's leg armor over the shin.
abilities: Pneumatic (needs the torso).
lining name: Lining F, Pneumatic
lining description: Lining F armor, Pneumatic: harder to stagger.

## helmet
name: Bulwark T60 helmet
description: A T-60 helmet with sentry bot plates over the top and back. VATS Matrix Overlay is built in.
abilities: VATS Matrix Overlay. Padded (needs the torso).
lining name: Lining F, Padded
lining description: Lining F armor, Padded: reduces explosive damage.
