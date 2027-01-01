# PAX roadmap

What ships and in what order. How suits are built: [`production-spec.md`](production-spec.md). Where each one stands: [`handoff.md`](handoff.md).

## 1.0

All DLC required. Builds before it (0.x) are internal. Nine sets ship (owner, 2026-12-23). Aegis and Kaiju are 2.0 (owner, 2026-12-29). The construction worker is not a PAX suit: it is Settlement PAL, its own mod (owner, 2026-12-27).

**Sets:**

| Set | Built? | In 1.0 |
|---|---|---|
| Scrappy Raider, Big Brother, Cherry Bomb, Pack Pouncer, Black Goat (was Dark Whisperer), Bulwark, Berserker | Yes | Yes |
| Sapper | Six pieces built, not played | Yes |
| Pharos | Beacon test only | Yes |
| Nuka-World sentry | Paused | No |

**Also in 1.0:**

| Item | State | Notes |
|---|---|---|
| Finding a tape unlocks recipes | Proven in a test mod | [`lore/notes.md`](lore/notes.md) |
| One tape per set | Built 2026-12-27 with placeholder text (`build/tapes.py`), played; all ten are placed and every spot checked | [`collection/tape-plan.md`](collection/tape-plan.md) |
| Master holotape and training menu | Test tape played and working (owner, 2026-12-27). A first plain tape with only the training is in PAX and works; got by console | [`lore/notes.md`](lore/notes.md) |
| Training, one rank each: Stability Compensators, Crushing Blows, Blast Drill, Servo Control, Fire Suppression, Looming Presence, At Ease, Fine Manipulation, Force Entry. **These nine are the release list (owner, 2026-12-31)** | Built (`build/training.py`). Played: Fire Suppression, Looming Presence, At Ease, Fine Manipulation, Force Entry. Not checked: Blast Drill, Stability Compensators, Crushing Blows, Servo Control; words in [`training/text.md`](training/text.md) | [`balance-pass.md`](balance-pass.md) |
| Training tape | In PAX since 2026-12-27 (`build/tapes.py`): taking it opens Advanced Training. On the work table at Pax's Place, played (2026-12-29). The training helmet is out of 1.0 (owner); its model stays in the test mod | [`lore/notes.md`](lore/notes.md) |
| The scavenger hunt, a small quest | In PAX, played start to finish (owner, 2026-12-29); words are placeholders | [`collection/hunt.md`](collection/hunt.md) |
| Pax's Place, the hunt's first stop | In PAX, played (owner, 2026-12-29) | [`collection/office.md`](collection/office.md) |

**Order:** one set at a time, Bulwark first (it tries out the new layout), then the other built sets, Sapper, Pharos, tapes, training, the hunt with Pax's Place, release.

**Open for the owner:** the exact spots for some tapes ([`collection/tape-plan.md`](collection/tape-plan.md), "Where they are").

**Recipe ingredients (owner, 2026-12-27):** a special ingredient is something you would go out and get on purpose; other junk is paid in materials (table in [`balance-pass.md`](balance-pass.md)). No junk recipes, Scrappy's three are gone. **To do:** the base game has only two of each super mutant piece lying around, so the four that are not already at Weston lie beside the Big Brother tape there (built 2026-12-27, not played).

## After 1.0

**Capstones (owner, 2026-12-26):** Aegis (Juggernaut below) and [Kaiju](kaiju/notes.md) are the late rewards on top of PAX, not part of the first group of sets.

- **Suit ideas:** Devil X-02, Quantum X-01, Nuka-World T-51 ([`sets/notes.md`](sets/notes.md)); Warmonger Assaultron plates; Hellfire, Ultracite and Excavator frames; a slim Assaultron-style frame (its own project).
- **Aegis** (was Juggernaut), a brute T-51 in sentry bot and tank armor; a prototype since 2026-12-25 ([`juggernaut/handoff.md`](juggernaut/handoff.md)). Next: converting a T-51 from Pax's notes ([`juggernaut/notes.md`](juggernaut/notes.md), "Aegis as a conversion").
- **Two concepts after Aegis (owner, 2026-12-29):** **Mercury**, an [overclock X-01](x01/notes.md) with an Institute look, and maybe an [energy suit on a Tesla T-60](tesla/notes.md) with shoulder lasers.
- **The Nuka-World sentry**, paused ([`nuka-sentry/notes.md`](nuka-sentry/notes.md)).
- **Big Brother's voice lines** ([`sets/notes.md`](sets/notes.md)).
- **Separate work, not PAX (owner, 2026-12-27):** the weapons (`PAX-Weapons.esp`, branch `feature/pax-weapons`) and Settlement PAL ([`pal/handoff.md`](pal/handoff.md)). Each is its own mod with its own handoff, may live in this repo, and holds up nothing in PAX. The weapons' design notes: Rhodes `scratch/weapon-pack/`. Notes: [`attachments/notes.md`](attachments/notes.md), last section.
- **A BioCommMesh helmet mod for ordinary power armor** (owner, 2026-12-27: "potential", later): chems last 50% longer, fitted at the workbench. For now only Scrappy's helmet has it.
- **A Sealed Suit helmet mod for ordinary power armor** (owner, 2026-12-28; name proposed): nothing bad gets in. Better poison resistance, breathing underwater (you can drown in power armor), and no radiation from food and drink, Nuka-Cola included. A step up from the vanilla Rad Scrubbers, fitted at the workbench, not a training. It takes in the earlier idea of our own Rad Scrubbers ([`sets/notes.md`](sets/notes.md), with the records read). Poison resistance also helps against Kaiju's punches. The suggested helmet mod for the overclock X-01 ([`x01/notes.md`](x01/notes.md)).
- **Training:** Suit Intrusion, Actuator Overclock ([`perks/notes.md`](perks/notes.md)).
- **2.0, "Pax: War and Peace" (owner, 2026-12-29; working name):** a new note at Pax's Place starts the Aegis repair and the Kaiju hunt ([`collection/hunt.md`](collection/hunt.md), "2.0").
- **2.5 or 3.0, the King in Yellow** (owner, 2026-12-30): a madness suit Pax stopped working on, and a quest that tells you not to ([`king/notes.md`](king/notes.md)).
- **Always armored:** the convenience trainings not in the release list: chairs (wait for a sitting animation), Keyed Ignition, Quick Release, Flat Pack. Options, when not decided ([`training/always-armored.md`](training/always-armored.md)).
- **Bigger things:** the raider boss Kaiju and guns that fire at marked targets ([`kaiju/`](kaiju/notes.md), [abilities, fight and places](kaiju/abilities.md)), overclocks ([`overclocks/`](overclocks/notes.md)), shoulder launchers ([`secondary-weapons/`](secondary-weapons/notes.md)), the repair bot BARB1E ([`repair-bot/`](repair-bot/notes.md)), turret mines and moving parts ([`future/`](future/notes.md)).
