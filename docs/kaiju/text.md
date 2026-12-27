# Kaiju: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line. **First draft by the assistant, 2026-12-27: rewrite freely.**

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- `material` is added to the end of the torso's description. `material name` is the name on that mod.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.

## general
word: Kaiju
recipe: Uses up the matching T-45 piece, a Lining F, its mods and some raider scrap.
material name: Army Surplus
material: Wear all six pieces for +1 Strength.

## torso
name: Kaiju Torso
description: Rusted T-45 plate, four blades on the back and a tail. It leaks something foul: enemies close to you in a fight are poisoned. Welded Rebar hurts anyone who hits you in melee.
abilities: Poison aura: hostile enemies close by in a fight take poison damage. Welded Rebar: melee attackers get hurt.

## left arm
name: Kaiju Left Arm
description: Your punches go through some armor and mark whoever they hit, for the shoulder guns. Hydraulic Bracers hit harder.
abilities: Punches ignore 10% of armor and mark the target, as a recon scope does. Hydraulic Bracers.

## right arm
name: Kaiju Right Arm
description: Your punches poison, and leave a wound that bleeds. Hydraulic Bracers hit harder.
abilities: Venom: punches do 10 poison and 3 bleed a second for 5 seconds; more punches restart it, they do not stack. Hydraulic Bracers.

## left leg
name: Kaiju Left Leg
description: Tires, scrap and a trapper's shin blade. Explosions hurt less, and Explosive Vent makes your landings hurt.
abilities: Dense: explosions hurt less. Explosive Vent.

## right leg
name: Kaiju Right Leg
description: Slabs of robot plate with blades at the toe. Hits have a harder time staggering you, and a Medic Pump uses a Stimpak when you are low.
abilities: Stagger reduction, one step down. Adds to the training's. Medic Pump.

## helmet
name: Kaiju Helmet
description: Horns, yellow eyes, and two pipe guns on the shoulders that fire at marked enemies, one each. Mark with a punch or a recon scope. They hold fire while you sneak. Targeting HUD lights up the living.
abilities: Shoulder guns: both fire at marked enemies from 5 to 50 meters, the right one at the closest, the left one at the second closest; steadier with more Perception; quiet while sneaking. Targeting HUD: living things glow.
