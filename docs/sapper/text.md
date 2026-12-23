# Sapper: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- Only the torso is built. The build reads the other pieces once they exist.

## general
word: Sapper
recipe: Uses up the matching T-51 piece, a servo mod, a Lining C and a car part.

## torso
name: Sapper torso
description: A T-51 torso with a Mr. Handy pincer arm on the back plate, reaching over the left shoulder.
abilities: Kinetic Dynamo. Idea: explosions hurt less.

## left arm
name: Sapper left arm
description:
abilities: Idea: more damage with tools (needs the torso).

## right arm
name: Sapper right arm
description:
abilities: Idea: more damage with tools (needs the torso).

## left leg
name: Sapper left leg
description:
abilities: Idea: harder to stagger (needs the torso).

## right leg
name: Sapper right leg
description:
abilities: Idea: harder to stagger (needs the torso).

## helmet
name: Sapper helmet
description:
abilities: Undecided: lockpicking and hacking, or spotting mines (needs the torso).
