# Sapper: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- These words are a first draft by the assistant (2026-12-26); the owner has not been over them yet.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Sapper
recipe: Uses up the matching T-51 piece and the tools strapped to it, plus the parts for a Lining C and for any mod built in.
material name: Railroad Finish
material: Wear all six pieces for +1 Perception.

## torso
name: Sapper torso
description: A blast collar in front, a Mr. Handy arm and two fire extinguishers behind. Tools like wrenches, sledgehammers and the Railway Rifle hit harder, and you throw grenades farther.
abilities: Handy: 25% more damage with tools (Pipe Wrench, Tire Iron, Lead Pipe, Sledgehammer, Anchor Hammer, Railway Rifle, and the Creation Club Nailgun and Saw Blade Launcher), and longer throws.

## left arm
name: Sapper left arm
description: A screwdriver, wire cutters and a lot of padding. Explosions hurt less.
abilities: Dense: explosions hurt less.

## right arm
name: Sapper right arm
description: A wrench, strapped where you can reach it. Power attacks cost fewer Action Points.
abilities: Optimized Bracers: power attacks cost fewer Action Points.

## left leg
name: Sapper left leg
description: A sledgehammer on the thigh and a pouch on the calf. You can carry more.
abilities: Calibrated Shocks: carry more.

## right leg
name: Sapper right leg
description: A big wrench on the thigh and a pouch on the calf. Keeps you steadier when something hits you.
abilities: Stagger reduction, one step down. Adds to the training's.

## helmet
name: Sapper helmet
description: The Railway Rifle's sight, bolted over one eye. Mines, tanks and anything else about to blow up light up.
abilities: Hazard sight: armed mines, trap bombs, gas, oxygen and fuel tanks and cars within about 28 meters light up.
