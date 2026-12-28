# Big Brother: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- In `recipe`, leave `{part}`, `{item}` and `{kind}` as they are; the build fills them in. `{item}` is each piece's `made from`.
- `lining name` and `lining description` are the text on the left arm's lining mod.
- `material` is added to the end of the torso's description. `material name` is the name on that mod (a first draft by the assistant, 2026-12-26).

## general
word: Big Brother
recipe: Uses up a T-45 {part}, yours or one in the workshop, and {item}. Nothing from the {kind} carries over. Keep any you value out of both.
material name: Lead Plating
material: Lead plating: every piece keeps out radiation.

## torso
name: Big Brother Torso
description: A T-45 torso with a super mutant's Heavy Armor plate on the chest and a waistcloth hanging from it. Motion-Assist Servos: +2 Strength.
abilities: Motion-Assist Servos (+2 Strength).
made from: a super mutant's Heavy Armor

## left arm
name: Big Brother Left Arm
description: A T-45 left arm with a super mutant's Heavy Gauntlet as a shield. Braced, so the melee hits that push through your block hurt less.
abilities: Braced, as strong as the vanilla mod: less melee damage while blocking.
lining name: Lining C, Braced
lining description: Lining C armor, braced for blocking.
made from: a super mutant's Heavy Gauntlets

## right arm
name: Big Brother Right Arm
description: A T-45 right arm with a super mutant's Bladed Helmet worn on the shoulder, and a cloth wrap. +1 Strength.
abilities: +1 Strength.
made from: a super mutant's Bladed Helmet

## left leg
name: Big Brother Left Leg
description: A T-45 left leg with a super mutant's Cage Helmet as a knee guard, and cloth wraps. +1 Strength.
abilities: +1 Strength.
made from: a super mutant's Cage Helmet

## right leg
name: Big Brother Right Leg
description: A T-45 right leg with super mutant chains round the shin, and a cloth wrap. +1 Strength.
abilities: +1 Strength.
made from: super mutant chains

## helmet
name: Big Brother Helmet
description: A T-45 helmet under a bearskin cowl, from a super mutant's helmet and a yao guai hide. Wear all six pieces and super mutants take you for one of their own, until you hit one.
abilities: Super mutant disguise (needs all six pieces): one hit on a mutant blows it, and it comes back after 20 quiet seconds.
made from: a super mutant's Helmet and a Yao Guai Hide
