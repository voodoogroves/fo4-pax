# Pack Pouncer: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- In `recipe`, leave `{part}` as it is; the build fills it in.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Pack Pouncer
recipe: Uses up an X-01 {part} and a Pack item.
material name: Shark Finish
material: Wear all six pieces for +1 Agility.

## torso
name: Pack Pouncer Torso
description: Feathers, fur and a pair of thrusters with one job: up. Leap: you jump three times as high.
abilities: Leap: every jump is 3 times as high.

## left arm
name: Pack Pouncer Left Arm
description: Fur, feathers and blades down the forearm. Your punches bleed for 3 seconds, and every punch adds more. With both arms on it bleeds twice as much.
abilities: Punches bleed, 4 damage a second for 3 seconds; both arms together 8. Every punch adds another bleed.

## right arm
name: Pack Pouncer Right Arm
description: Fur, feathers and blades down the forearm. Your punches bleed for 3 seconds, and every punch adds more. With both arms on it bleeds twice as much.
abilities: Punches bleed, 4 damage a second for 3 seconds; both arms together 8. Every punch adds another bleed.

## left leg
name: Pack Pouncer Left Leg
description: Fur down to the bladed foot. Explosive Vent: land hard, and everything around you feels it. Both legs together make the biggest landing.
abilities: Explosive Vent.

## right leg
name: Pack Pouncer Right Leg
description: Fur down to the bladed foot. Explosive Vent: land hard, and everything around you feels it. Both legs together make the biggest landing.
abilities: Explosive Vent.

## helmet
name: Pack Pouncer Helmet
description: Fur, feathers and a mask with a beak. Fear: when you kill something, the enemies near it run.
abilities: Fear: a kill makes enemies near it run for 10 seconds, every 20 seconds at most. Friends are left alone.
