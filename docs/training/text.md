# Advanced training: names and descriptions

Edit the words after each colon. Keep every text on one line.

- `word` is the tape's name in your inventory. `name` is the training's name on the tape and in the Pip-Boy. `description` shows in both places.
- The build adds the cost and the perk it needs after the description on the tape (for example "Costs 1 Peace Dividend. Needs Adamantium Skeleton 1."), so leave them out here.
- `abilities` is the plan in plain words. It does not show in the game.
- `peace dividends` is the shop: `description` is the explainer, `invest` and `refund` are its two pages. The build adds "You have 2 Peace Dividends." after each.
- To see a change: close the game, then run `build/text-quick.sh`.
- All words here are a first draft by the assistant, 2026-12-27.

## general
word: PAX Field Notes

## peace dividends
name: Peace Dividends
description: Peace Dividends are training points. Invest a point of any SPECIAL stat to get one, then spend it on a training. You can buy the stat back with a perk point.
invest: Trade a point of a SPECIAL stat for a Peace Dividend. A perk point buys the stat back. A point that holds up a perk stays put.
refund: Changed your mind? Turn an unspent dividend into a perk point. Trainings you have learned can't be refunded.

## stability compensators
name: Stability Compensators
description: You've learned to ride out a hit. In power armor, incoming staggers drop one step.
abilities: Incoming stagger one step down, like Pneumatic. Adds to a suit's own.

## crushing blows
name: Crushing Blows
description: You know where armor is thin, and you have the weight to use it. In power armor, melee and punches ignore 10% of armor.
abilities: Melee and unarmed attacks ignore 10% of the target's armor, like one Weighted arm.

## blast drill
name: Blast Drill
description: You know how to stand when something goes off. In power armor, explosions do 25% less damage.
abilities: Explosions do 25% less damage, like Padded. Works on top of a suit's Dense.

## servo control
name: Servo Control
description: You've stopped fighting the servos. In power armor, your scope is 4% steadier.
abilities: Scope sway 4% steadier, like two Stabilized arms.

## fire suppression
name: Fire Suppression
description: Vent, seal, smother, repeat. In power armor, being on fire or standing in it doesn't burn you.
abilities: No damage from burning or from fire on the ground. A flamer's direct hit still hurts.

## looming presence
name: Looming Presence
description: Seven feet of steel gets people listening. In power armor, you persuade people more often, and more still with Heavy Gunner 2 and 3.
abilities: Persuasion chance +5, then +10 and +15 with Heavy Gunner 2 and 3. Half of Lady Killer, but on everyone. Off where Lady Killer or Black Widow already works.

## at ease
name: At Ease
description: The best bed is the one you don't have to undress for. In power armor, you can sleep in beds and sleeping bags.
abilities: Sleep in any bed in the suit, with the usual rest bonus. You wake up in first person. Chairs still say no.

## fine manipulation
name: Fine Manipulation
description: Big hands, light touch. In power armor, you can use crafting benches. Craft stays grayed out, but it works.
abilities: Every crafting bench but the power armor station, the Nuka mixer and the robot workbench too. You step out in first person.

## force entry
name: Force Entry
description: Every lock has a weak point, and you hit like a truck. In power armor, spend Action Points to bash open locks your Basher rank can handle and your Locksmith rank can't. It's loud.
abilities: Basher 1 opens Advanced locks (40 AP), 2 Expert (55), 3 Master (70), and 4 does any of them for half. Never key or terminal locks.
