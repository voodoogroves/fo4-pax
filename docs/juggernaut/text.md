# Juggernaut: names, descriptions and abilities

Edit the words after each colon. Keep every text on one line.

- `name` and `description` show in the game. `word` starts the piece's name in your inventory. `recipe` shows at the crafting station.
- `abilities` is the plan in plain words. It does not show in the game. Change it and the next session updates the sheet and the code to match.
- To see a change: close the game, then run `build/text-quick.sh`. Pieces you already crafted may keep their old text; craft a new one.
- **Juggernaut is the working title.** These words are a first draft by the assistant (2026-12-25), and only say what is built so far.

## general
word: Juggernaut
recipe: Uses up the matching T-51 piece, plus steel and the parts for a Lining F and for any mod built in.

## torso
name: Juggernaut torso
description: A sentry bot's hood and belly over a T-51, with launchers and tank drums on the back. Hurt it badly enough and it blows smoke.
abilities: Countermeasures: in a fight, under 35% health, a ring of smoke goes up, enemies within about 5 meters stagger, you take half damage for 10 seconds, and a Stimpak is used if you carry one. At most every 20 seconds; Stimpaks every 10 while you stay that low. Double armor health.

## left arm
name: Juggernaut left arm
description: Tank plates bolted over sentry bot armor. Block a hit, and a sonic blast staggers everyone in front of you.
abilities: Ram plate: each melee hit you block, with fists or a melee weapon, lets off a sonic burst that staggers the enemies within about 3 meters in front of you and pushes them back a step. Not on a gun bash. Double armor health.

## right arm
name: Juggernaut right arm
description: Reactive plates off a tank. Hit it up close and half of it comes back at you.
abilities: Reactive Plates: half of melee damage goes back to the attacker. Double armor health.

## left leg
name: Juggernaut left leg
description: Sentry bot plating all the way round, packed dense. Explosions do less damage.
abilities: Dense: half damage from explosions. Double armor health.

## right leg
name: Juggernaut right leg
description: Sentry bot plating all the way round. Harder to stagger.
abilities: Stagger reduction, adds to the training's. Double armor health.

## helmet
name: Juggernaut helmet
description: A sentry bot's helmet, deep inside its own hood. Shoot at it and the shoulder launchers shoot back.
abilities: Return fire: get shot from a distance, and the shoulder launchers lob three pairs of smoke shells at the feet of the farthest shooter in front of you, a stagger each and very little damage. About 20 seconds between volleys. Double armor health.
