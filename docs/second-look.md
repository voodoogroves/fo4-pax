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
| Torso | Shotguns on a block or gun bash, Optimized Bracers | Shotguns on a block or gun bash, two shells at once (proposed; two shotguns: "maybe", owner). No Optimized Bracers (proposed) |
| Left arm | Hydraulic Bracers | Recoil reduction (proposed) |
| Right arm | Hydraulic Bracers | Tighter hip fire (proposed) |
| Legs | Calibrated Shocks | No change |

- **Keep the double health on every piece (owner).** It is written on the pieces themselves (`TORSO`, `ARM` and `LIMB` in `build/build_plugin.py`, then +10% in `build/materials.py`), not on an arm mod, so new arm mods must leave those numbers alone. Built today at about two and a half times a Raider II piece.
- **Turned down:** a second shotgun fired by the left arm (owner).
- **The text says two shotguns fire, the script fires one blast for one shell** (`TorsoVolley.psc`). Two shells would make the text true.
- **Open:** are the shotguns strong enough to hold the torso alone? On 2026-12-24 they were not (owner).
- **Some looks will likely be redone (owner):** the brick and the blade on the arms matter less on a gun suit. A lot of work went into them, so keep the models and their scripts (proposed): they could suit a melee suit or Kaiju later.
- **Arm looks to try (proposed):** left, a padded rest or strap that steadies the gun; right, a welded brace along the forearm. The rest of the suit stays.
- **If it is settled,** the sheet's job line and the recipes change too: the sledgehammer and machete are ingredients today.

## To check on the Deck

1. Do recoil and reload speed work from an arm without the script extender? Nexus mods do both: ACTUALIZED Power Armor Mechanics (69751) for recoil, Power Armor Enhancements (21708) for reload.
2. Does tighter hip fire work from an arm, and does it reach the torso's own shotguns?
3. Does a spinning Shredder minigun set off Scrappy's shotguns? `Defend.psc` listens for `HitFrame` whenever a gun is out. Wear the torso, carry shells, spin it beside something.

## Said about the other suits, not worked out yet (owner)

- Keep a taunt or mind effect on suits: roar, fear and frenzy all stay somewhere.
- **Pack Pouncer:** maybe gets the fear.
- **Dark Whisperer:** frenzy on a kill. The suit may be rebuilt; the look stays.
- **Pharos:** the pole and the recon sight on the arm look like a stretch. The all-around light and the rest of the look are good.
