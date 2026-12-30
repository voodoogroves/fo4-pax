# Second look at the suits

Owner and assistant, in chat, 2026-12-30. **Draft: do not build from this page yet.** Nothing here is built or played, and `sheet.md`, `text.md` and [`balance-pass.md`](balance-pass.md) stay as they are until the owner settles a suit.

Tags: **(owner)** the owner said it. **(proposed)** the assistant suggested it and the owner has not settled it.

## Where the suits stand (owner)

| Verdict | Suits |
|---|---|
| Work | Bulwark, Berserker, Cherry Bomb, Big Brother |
| Close, a few tweaks | Pharos, Scrappy Raider |
| Fun, but need some work | Dark Whisperer, Pack Pouncer, Sapper |

## Gun arm mods

Why: power armor's own arm mods are all for punching or power attacks, so a gun suit has nothing to put there (owner).

| Arm mod | Side | What it does | Notes |
|---|---|---|---|
| Marking (Recon Sensors) | Right only (owner) | Sighted aiming marks enemies | Works from an arm (played on Pharos's left one). The right suits one-handed guns (owner) |
| Recoil reduction | Left or either (owner); left by default (proposed) | The gun kicks less | The off hand controls recoil (owner) |
| Tighter hip fire | Either (proposed) | Shots spread less when not aiming | Perk entry point "Mod Cone-of-fire Mult" in the Creation Kit wiki |
| Stabilized | Either (proposed) | Steadier scope | Same effect as the Servo Control training |
| Faster reload | Left only, a maybe (owner) | Reloads take less time | |

- **Home slots:** the balance pass has Recon Sensors on the left arm and Sensor Array on the right. Marking on the right means swapping them (proposed).
- **No speed mod for heavy guns:** power armor already ignores that slowdown (owner).
- **No plain bash damage bonus:** the minigun's Shredder scales with the Basher perk (wikis), so it would probably grow too (concern: owner). Anything for bashes should need the bash button (owner).

## Scrappy Raider: a gun suit, not a puncher

It need not be a puncher: its block is also a gun (owner). "Maybe" settled (owner).

| Piece | Now | Draft |
|---|---|---|
| Helmet | BioCommMesh, headlamp | No change |
| Torso | Shotguns on a block or gun bash, Optimized Bracers | Shotguns on a block or gun bash: **more pellets, not more damage a pellet (owner)**. Two real loads, 9 pellets of 5 each, a split second apart, a shell each, the number of guns one setting (proposed). No Optimized Bracers (proposed) |
| Left arm | Hydraulic Bracers | Faster reload, 15% (recoil has no clean way, see "To check on the Deck") |
| Right arm | Hydraulic Bracers | Tighter hip fire, **15% (owner)** |
| Legs | Calibrated Shocks | No change |

- **Keep the double health on every piece (owner).** It is written on the pieces themselves (`TORSO`, `ARM` and `LIMB` in `build/build_plugin.py`, then +10% in `build/materials.py`), not on an arm mod, so new arm mods must leave those numbers alone. Built today at about two and a half times a Raider II piece.
- **Turned down:** a second shotgun fired by the left arm (owner).
- **The text says two shotguns fire, the script fires one blast for one shell** (`TorsoVolley.psc`). Two shells would make the text true.
- **Open, for Scrappy's session:** are the shotguns strong enough to hold the torso alone? On 2026-12-24 they were not (owner). They work as they do now because an earlier version stacked too much with the bleed and poison the suit had then (owner, 2026-12-30); the draft has neither, so they may get another look.
- **Read from the script, not played:** eight of the nine pellets are fired from invisible points, not by the wearer, and `TorsoVolley.psc` sets their spread. So the right arm's tighter hip fire probably does not reach them.
- **Some looks will likely be redone (owner):** the brick and the blade on the arms matter less on a gun suit. A lot of work went into them, so keep the models and their scripts (proposed): they could suit a melee suit or Kaiju later.
- **Built, installed and played 2026-12-30, the effects all work (owner):** two shotguns a split second apart instead of Optimized Bracers, reload 15% on the left arm, hip fire 15% on the right, and the new look (orange guns, shell belts, steering wheel over a car grille, traffic light, toy car, bowling pin, kettle; no traffic cone, owner). What it does now: [`scrappy/sheet.md`](scrappy/sheet.md).

## Pharos: a harpooner in a lighthouse

**Settled and built 2026-12-30** (owner): [`pharos/sheet.md`](pharos/sheet.md) is right where it differs from the draft below. The look and the abilities are played and work. The flash hangs on a Stimpak at low health, not on a block or bash.

The pole and the recon sight on the arm felt like a stretch; the all-around light and the rest of the look are good (owner). Picture it with a harpoon gun (owner). In play: aim to tag them, harpoon one and reload fast, bash when they reach you (proposed).

| Piece | Now | Draft (the owner said yes to writing it down) |
|---|---|---|
| Helmet | Beacon: allies nearby get +50 / +50 | No change; the light moves to the new lamp |
| Torso | Two flashbangs from the tubes on a block or gun bash, Medic Pump | A flash at the suit staggers **enemies only** (owner) on a block or gun bash; all around the wearer (proposed, owner has no preference); still 10 s cooldown. Medic Pump stays. **No launchers** (owner) |
| Left arm | Recon Sensors, scope | **Faster reload; tighter hip fire if reload does not work.** Gauges and valve stay (proposed) |
| Right arm | Sensor Array (Perception), scopes | Marking (Recon Sensors), no scope. Perception goes |
| Legs | Calibrated Shocks | No change |

- **Lamp off center on the back, left or right (owner).** The Deck mocks up two (owner): **A,** a caged ship's lantern hanging from a short curved bracket (proposed); **B,** today's lighthouse lamp and pole, moved off center. Draw both behind the left shoulder and one on the right to compare: the third-person camera sits over the right shoulder (proposed). Show the chest lamps in each.
- **A bunch of lights on the torso (owner):** three to five round ship's lamps that glow (proposed). They cannot cast light: only a headlamp model can (`pharos/notes.md`). Making them flare with the flash is not tested.
- **The light can hang off another bone,** as Sapper's does from `R_Pauldron` (`shoulder_lamp`, played). It then no longer turns with the head.
- **Keep clear of the round valve in the middle of the back:** it turns when you get in (`sapper/sheet.md`).
- **Why reload:** the harpoon gun fires one shot, then reloads slowly. Recoil hardly matters on it, and it takes no scope, so Stabilized would do nothing.
- **If it is settled:** the Manwell Rifle requirement should go with the long scope, and the right arm's Orange Mentats (there for Perception) need a new home or go.
- **Open (proposed):** should the beacon shelter the wearer too, perhaps at half strength?

## Dark Whisperer: back to the source

A spooky, Lovecraftian being of branches, horns and bones that brings madness (owner). The name can be tweaked (owner); ideas: Whisperwood, Old Growth, The Hollow (proposed).

| Piece | Now | Draft |
|---|---|---|
| Helmet | A kill makes enemies flee; +10 to pacify | A kill makes enemies attack each other (owner), with a cooldown, 20 s to start (proposed). The +10 to pacify goes, on purpose (owner, 2026-12-30). The fear may go to Pack Pouncer (owner: maybe) |
| Torso | Frenzy pulse on a block or bash; under 20% health, slowed time and half damage | The escape stays (owner). Proposed: dropping under 20% also sends out the frenzy, and the block or bash trigger goes |
| Limbs | Stealth; Sleek on the legs | Open. The owner is not sure stealth matters here |

**Its defense is fear, and the way it shows is frenzy (owner: "we frenzy").** Enemies panic and turn on each other; they do not flee. So both the kill and the escape (proposed) use frenzy, and fleeing stays free for Pack Pouncer.

**Story (owner's idea, "could simply be"):** it is boffo, in the Discworld sense: Pax built it over the top scary on purpose, to panic people and deter fights. Proposed: that is peace through theater, so it suits Pax; the tape can admit it is all props; Fever Blossoms, already in the recipe, can explain the madness; and the tape's place, the Museum of Witchcraft, is a spooky show too. Nod to the idea only: no Discworld names or quotes in the game.

### Look brief, for Opus

The owner wants Opus to rebuild the look; Sonnet never quite got the idea. **Start fresh from this brief, not from the current layout.** Use the old notes only for what they learned about the game's models.

- **The feeling (owner):** a spooky Lovecraftian being. Branches, horns, bones. It brings madness.
- **The idea (owner): a horned stag helm.** Vines, branches, horns, bones and antlers, with the bones asymmetric. This is the heart of the look; all three silhouettes have it.
- **How far gone (owner):** the armor is half overgrown, leaning toward nothing human left. A collection of sticks and bones with moss, vines and other decay, maybe flayed skin or hide.
- **How the helm can work (proposed):** antlers that rise up and out clear the shoulders, where the horns curling from the gas-mask canisters did not. They turn with the head, so check them against the pauldrons and the collar at full turn.
- **Grown, not built (proposed):** one antler much larger, or one broken. Branches from behind one shoulder echo the antlers, ribs close round the back, moss and vines hang below. The face stays dark.
- **Learned already** (`whisperer/notes.md`): gas-mask horns on the head did not clear the shoulders; one ragged radstag antler on the left of the helmet was built up in the mockups and liked ("looking real good", owner), and the only workable antler source is `taxidermyradstag01.nif`; a few big vines on the head read as spikes, while hundreds of small cards on real surfaces read as growth; whale ribs work on the back plate and not at the sides; the shoulder drapes were liked ("absolutely imposing and threatening", owner).
- **Keep clear:** the entry valve in the middle of the back, the head turning, the arms coming up to aim, and the first-person view.
- **How to work (proposed):** three rough, clearly different takes on the stag helm first, in flat color, from the front, side and back. The owner picks one before any detail, paint or build. Keep the current look until a new one is approved.
- **The secret (proposed):** it has to frighten first. Only up close do you find the wire, stitches and bolts that show somebody made it.

## Pack Pouncer: leap, blast, claw

**Built 2026-12-30;** [`bearowl/sheet.md`](bearowl/sheet.md) is right where it differs from the draft below. The bleed is 4 a second for 3 seconds an arm (owner), played: the arms add up and punches stack.

**Its defense is fear and jumping. A big opener, bleed second, run and jump away if needed (owner).** Leap in, both vents go off, claw them so they bleed, and a kill sends the rest running.

| Piece | Now | Draft |
|---|---|---|
| Helmet | Bite: punches bleed | **Fear** (owner): **just the kill** sets it off (owner), and enemies nearby run. No second trigger at low health. The effect is Dark Whisperer's today |
| Torso | Leap, 3x jump; three short coughs of jet flame | Leap stays, with a small jetpack burst on the jump (owner). It exists and was played 2026-12-24 (`PouncerSputter.psc`); proposed: one bigger burst instead of three coughs |
| Arms | Hydraulic Bracers | **Rusty Knuckles on both, tuned (owner): each arm 3 bleed a second for 4 seconds** |
| Legs | Explosive Vent on both | No change: **the blast on both is the trick, then punch** (owner) |

- **The bleed, worked out:** 12 a hit from one arm, 24 from both. Rusty Knuckles is 9 a hit, a serrated blade 10, the Wounding legendary 25 (wikis). Plain Wounding felt too strong to copy (owner); this comes close only with both arms on, and only on punches.
- **Stacking matters more than the number.** At one punch a second with both arms: about 24 damage a second if each punch adds to the last, 6 if a new punch only restarts it. The owner wants it to be about stacking.
- **Use our own copies, one per arm** (proposed): two of the vanilla mod may count once, and its numbers cannot change without changing every Rusty Knuckles in the game.
- **Given up:** 30 unarmed damage from the two Hydraulic Bracers.

## Sapper: maybe a larger rebuild

Not worked out. **Maybe a larger rebuild (owner):** the suit feels lifeless. The tool idea and the bomb sight are liked and stay (owner).

One idea, not discussed (proposed): the two never meet today, so let tools **plant charges**. A tool hit or a Railway Rifle spike sticks a small charge to an enemy; it goes off a few seconds later and sets off whatever the sight has lit up nearby.

## To check on the Deck

1. **Recoil, hip fire and reload without the script extender: answered from the game files, 2026-12-30; hip fire and reload then played, both work.**
   - **Hip fire: yes.** Perk entry point 134, "Mod Cone-of-fire Mult". Vanilla uses it in Steady Aim (x0.8, x0.6; only when not aiming, and never shotguns), Commando and Heavy Gunner (x0.9, x0.8). An arm gives a hidden perk the way our other pieces do. Entries that multiply stack, with those perks and with a second arm, if each arm has its own perk.
   - **Reload: yes, probably.** Quick Hands is an ability with effect `AbFortifyReloadSpeedMult` (`00127560`) at 0.35 on hidden actor value `0x2D3`. A worn effect should set the same value; that is not tried.
   - **Recoil: no clean way found.** The game's list of perk entry points has none, and neither do its actor values. Recoil is on the gun: its mods and its aim model. One mod on Bethesda.net, Power Armored Gunplay, scripts a hidden mod onto the gun in hand and takes it off again (search summary). That changes the player's own guns: the wiki says it fails when you carry two of the same gun and reloads the gun's model, and a missed removal might leave the mod on. Nexus 70343 is said to reduce recoil through the power armor frame; how is not known (Nexus refuses automated reads).
   - **Stabilized is not recoil:** it is entry point 102, scope sway only.
2. **Hip fire and reload from an arm: both work (owner, 2026-12-30).** (Whether it reaches the torso's own shotguns: probably not, see Scrappy.)
3. **Faster reload works on the harpoon gun (owner, 2026-12-30).**
4. Does a spinning Shredder minigun set off Scrappy's shotguns? `Defend.psc` listens for `HitFrame` whenever a gun is out. Wear the torso, carry shells, spin it beside something.
5. **Must work (owner):** with both of Pack Pouncer's arms on, the two bleeds add up. Also: does each punch add to the last?

## Said about the other suits, not worked out yet (owner)

- Keep a taunt or mind effect on suits: roar, fear and frenzy all stay somewhere.
