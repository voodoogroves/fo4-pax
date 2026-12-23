# Pack Pouncer: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- In `recipe`, leave `{part}` as it is; the build fills it in.

## general
word: Pack Pouncer
recipe: Uses up an X-01 {part} and a Pack item.

## torso
name: Pack Pouncer Torso
description: A jetpack is built in and cannot come off. Kinetic Dynamo sits in the slot (regain AP when you take damage).
abilities: Kinetic Dynamo and a jetpack.

## left arm
name: Pack Pouncer Left Arm
description: Optimized Bracers is built in and cannot come off. Hydraulic Bracers sit in the slot (+15 unarmed damage).
abilities: Hydraulic Bracers. Optimized Bracers (needs the torso).

## right arm
name: Pack Pouncer Right Arm
description: Rusty Knuckles is built in and cannot come off. Hydraulic Bracers sit in the slot (+15 unarmed damage).
abilities: Hydraulic Bracers. Rusty Knuckles (needs the torso).

## left leg
name: Pack Pouncer Left Leg
description: Explosive Vent sits in the slot. Both legs together make the biggest landing.
abilities: Explosive Vent.

## right leg
name: Pack Pouncer Right Leg
description: Explosive Vent sits in the slot. Both legs together make the biggest landing.
abilities: Explosive Vent.

## helmet
name: Pack Pouncer Helmet
description: Fur, feathers and a mask. Detect Life and the Mk. IV lining are built in.
abilities: Detect Life.
