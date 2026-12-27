# Build code map

Where things are, so a session reads the right twenty lines instead of the whole file. Update this when a script is added, retired or takes on a new job, and when the next free id moves. Every script's docstring has its usage line.

**Reserved blocks (2026-12-23), for new records only:** Sapper `0x020009E0` to `0x02000A1F` (used: to `0x020009FA`, in `sapper.py`, of which `0x020009F0`, `0x020009F9` and `0x020009FA` are retired; next `0x020009FB`); Pharos `0x02000A20` to `0x02000A5F` (used: `0x02000A20` to `0x02000A48` in `pharos.py`, of which `0x02000A2E`, `0x02000A37` and `0x02000A38` are retired; next `0x02000A49`); tether markers and effects of the built sets `0x02000A60` to `0x02000ABF` (used: `0x02000A60` to `0x02000A62`, Bulwark's torso marker and its leg and helmet enchantments, in `sentry.py`; `0x02000A63` to `0x02000A65`, Berserker's torso marker and its two leg enchantments, `0x02000A66` and `0x02000A67`, its melee boost's perk and effect, `0x02000A68`, its torso lining, and `0x02000A69` and `0x02000A6A`, its own Pneumatic's perk and effect, in `berserker.py`; `0x02000A63` and `0x02000A64`, the marker and the left leg's enchantment, are retired with Berserker's tether; `0x02000A6B` to `0x02000A71`, Bulwark's two leg mods, its retired shield perk, effect and enchantment (`0x02000A6D` to `0x02000A6F`), and Guardian's effect and enchantment, in `sentry.py`; `0x02000A60` to `0x02000A62` are retired with Bulwark's tether; `0x02000A72` and `0x02000A73`, Super T-45's helmet effect and its left arm's Braced lining, in `supert45.py`; `0x02000A74` and `0x02000A75`, Pack Pouncer's leap effect and its helmet's enchantment, and `0x02000A76`, its sputter's effect, in `bearowl.py`, where `0x0200093F`, `0x02000940`, `0x02000942`, `0x02000943` and `0x02000950` are retired; `0x02000A77` to `0x02000A7A`, Dark Whisperer's torso, arm and helmet enchantments, in `whisperer.py`, where `0x02000982`, `0x02000984`, `0x02000988` and `0x02000989` are retired; `0x02000A7B`, `0x02000A7D` to `0x02000A7F`, Scrappy Raider's helmet and torso enchantments and their two effects, in `build_plugin.py`, where `0x020008C1`, `0x02000A7C`, `0x02000894` to `0x02000896` and `0x02000951` to `0x02000954` are retired; `0x02000A80` and `0x02000A81`, Cherry Bomb's launcher effect and its torso's enchantment, and its damage spell, flare weapon, projectile, blast and the blast's enchantment and script effect (`0x02000A86` to `0x02000A8B`), its shell, burst, floating bombs and white light (`0x02000A8C` to `0x02000A90`); `0x02000A82` to `0x02000A85` are retired, in `cherrybomb.py`; next `0x02000A91`); Juggernaut `0x02000B00` to `0x02000B5F` (used: `0x02000B00` to `0x02000B27` in `juggernaut.py`; next `0x02000B28`; light node number 3521); Kaiju `0x02000B80` to `0x02000BFF` (used: `0x02000B80` to `0x02000BA6` in `kaiju.py`, and `0x02000BC0` to `0x02000BC5`, his repair recipes, in `build_plugin.py`; next `0x02000BA7`). A session takes ids only from its own set's block.

**Next free record id outside the blocks: `0x020009D6` to `0x020009DD` (`0x020009DE` and `0x020009DF` are the bash test's, never in a release), then `0x02000B6B` to `0x02000B7F`** (`0x02000B61` to `0x02000B6A` are the suits' materials, in `materials.py`; `0x02000B60` is free) (`0x02000AC0` to `0x02000AFF` are the repair recipes, one per piece, by place in `REPAIRED` in `build_plugin.py`: add a new piece at the end of that list, which has room for four more; Kaiju's are in his own block, `REPAIR_IDS`; the plugin has two masters, Fallout4 and Nuka-World, so own ids read `02xxxxxx`; only the low three digits matter in game. Cherry Bomb holds `0x02000900` to `0x02000921` in `cherrybomb.py`, Pack Pouncer `0x02000922` to `0x02000950` in `bearowl.py`, the Scrappy locked bundles `0x02000951` to `0x02000954` in `build_plugin.py`, the Sapper torso `0x02000955` to `0x02000958` in `sapper.py`, the Dark Whisperer `0x02000959` to `0x0200098F` in `whisperer.py` (`BUNDLE`, built with `bearowl.locked_enchantment`), Sentry `0x02000990` to `0x020009B2` in `sentry.py` (`0x020009B1`, the dropped resistance spell, is retired), Berserker `0x020009B3` to `0x020009CA` in `berserker.py` (`0x020009CB` the helmet roar effect, `0x020009CC` its enchantment and `0x020009CD` its melee damage spell, `0x020009CE` to `0x020009D0` free; `0x020009D1` to `0x020009D5` its Welded Rebar, Blood Cleanser, red lamp and two leg linings), the retired Tooth Blade ids `0x02000880` to `0x02000883`, the PAX tab is `0x020008EF`; `backups()` counts up from `0x02000870`, so check a new range against it). Ids are never reused.

## The pipeline (`build/build.sh`, in order)

1. Unpack vanilla meshes, materials and textures with `baunpack` into `~/Games/pax-build/extracted/` (base game, Far Harbor, Nuka-World, the handmade shotgun CC).
2. **Scrappy Raider:** `models/writeleg.py --piece torso|helmet|left|right|bladed|brick` (plus `bladed1st`, `brick1st`), one at a time under a memory cap.
3. **Super T45:** `models/makegreen.py` (palette and materials), `models/placeshield.py --write` (the left arm's shield), then `models/writesuper.py --piece …` for each piece and the `_1st` arms.
4. **Cherry Bomb:** extracts the car, launcher and Nuka glass meshes and the T-51 materials; `models/makecherry.py`, `makestraps.py`, `makechrome.py`; `writecherrybomb.py --piece body|larm|rarm|lleg|rleg`; `writebowl.py` (the helmet); first-person copies.
5a. **Dark Whisperer:** extracts landscape plants, vines, sprouts and the hood into `work/whisperer/` once (`.sources` marks it), the X-01 materials and the radiation particles into `$OUT`; `models/makedark.py`, `writewhisperer.py --piece body|larm|rarm|helmet|lleg|rleg`, `writeaura.py` G/H/K, `writeglow.py`; scripts `PAX:Whisperer{Pulse,Reach,Roar}`.
5. **Pack Pouncer:** extracts the Pack meshes from Nuka-World; `models/writebearowl.py --piece rarm|larm|lleg|rleg|body|helmet`; first-person copies of the plain X-01 arms and torso.
5b. **Pharos:** `build/pharos-quick.sh --models-only`: unpacks his sources into `work/pharos/` once, then `models/writepharos.py` (torso: launchers, beacon), `writepharossuit.py` (all six pieces and the first-person arms), `writebeacon.py --own` (the lamp), `makepharos.py` (paint), `writeflash.py`.
5c. **Juggernaut (Aegis in the game):** `build/juggernaut-quick.sh --models-only`: unpacks the tank and Liberty Prime's hatch into `work/juggernaut/src/` once, and the paint's sources into `work/juggernaut/paint/`, then `models/writejuggernaut.py` (all six pieces and the first-person arms, the plain T-51's in his paint) and `makejuggernaut.py` (paint). Records: `build/juggernaut.py`.
5d. **Kaiju:** `build/kaiju-quick.sh --models-only`: unpacks his sources into `work/kaiju/src/` once, then `models/writekaiju.py` (all six pieces and the first-person arms) and `makekaiju.py` (paint). Records: `build/kaiju.py`.
6. `build/build_plugin.py`: `PAX.esp`; it imports `build/supert45.py` for the six Super T-45 pieces (T-45 copies, Lining C, the disguise, recipes; `0x020008D3` and `0x020008D4`, the old shield perk, are retired), `build/cherrybomb.py` for the six Cherry Bomb pieces (mods, Lining C, recipes, keyword lock; `CLONES`, `EXTRAS`, `KEEP_KEYWORDS`) `build/whisperer.py` for the six Dark Whisperer pieces (X-01 copies, Lining C, shared quiet effects, `layout()` for what each piece does, recipes; text from `docs/whisperer/text.md`), and `build/bearowl.py` for the six Pack Pouncer pieces (Misc mods, Lining D, the leap, the helmet's bite, recipes; `SLOT`, `HIDDEN`, `EXTRA`, `LINING`).
7. `build/compile.sh` for `PAX:TorsoVolley`, `PAX:SuperPiece`, `PAX:SuperHelmet`, `PAX:SuperDisguise` and the other sets' scripts; the `.pex` files are copied into the mod.

Then `build/install-mo2.sh` (game closed) copies `~/Games/pax-build/PAX` into the MO2 mod "PAX".

## `build/build_plugin.py` (about 460 lines)

| Lines (approx.) | What |
|---|---|
| 1 to 80 | Docstring, masters, `PAX_CATEGORY` (the tab), the Scrappy leg ids, naming ids. |
| 34 to 105 | Record helpers: `sub`, `text`, `u32`, `record`, `group`, `category_keyword`, `condition`, `english_strings`. |
| 105 to 170 | `naming` (the "Scrappy Raider ..." names), the bladed and brick naming tables. |
| 145 to 170 | **The Scrappy pieces table** (ids, vanilla piece, vanilla mod, model per piece). |
| 172 to 255 | `crafted_leg` (one Scrappy piece: mod, armor, recipe), `backups` (the shoulder-junk backup recipes). |
| 255 to 415 | Scrappy effects: `volley_gun`, `attached_script`, `torso_effects`. |
| 405 to 418 | `MEDIC_ABILITY`, `script_effect` (a worn script; used by several sets). |
| 420 to the end | `build()`: puts it all together. |

`build/esp.py` reads records from the game's plugins (the same reader as Rhodes `scripts/esp/esp.py`).

`build/settext.py` reads every set's words from `docs/<folder>/text.md` and checks them. `build/suits.py` writes `docs/suits.md`, every suit side by side, from the text files and sheets; every plugin build runs it. `build/text-quick.sh` rebuilds the plugin only, for a change of words, and installs it.
`build/materials.py` gives each suit its fixed material and takes away the paint slot. It runs over the finished pieces and recipes at the end of `build_plugin.build()`, so a new suit needs a line in its `SUITS` and `material name` and `material` lines in its `text.md`.

## Model scripts (`models/`)

| Script | Makes |
|---|---|
| `writeleg.py` | Every Scrappy Raider piece: the vanilla Raider piece with junk merged in. Loads (with `runpy`) `writeclaw.py`, `writeshield.py` and the `place*.py` scripts below. |
| `writesuper.py` | Every Super T45 piece (about 1,090 lines): borrowed super mutant parts fitted bone to bone into the T-45 models. Loads `writeclaw.py`, `writeshield.py`, `writeleg.py`, `placeshield.py` and `mounts.py`. Fit knobs are constants at the top (`SINK`, `GRIND_AT`, `LINER_*`, `KNEE_*`, `PLATE_*`, `WAIST_*`, `COWL_*`, `HELM_CLEANUP`). |
| `mockup_sapper.py`, `writesapper.py`, `build/sapper.py` | Railroad Engineer / Sapper torso on a second T-51: the Handy's middle arm (base hub, sections 1 to 6, pincer) on the back plate. `mockup_sapper.py` poses the arm (one knob per joint: `--base-yaw/pitch`, `--lean2/fwd2`, `--lean3`, `--elbow`, `--snap`, `--roll5/up5`, `--roll6/yaw6/in6/down6`) and renders `work/renders/sapper/`; `writesapper.py` carries the played values in its `Namespace` and writes `SapperTorso.nif`; `sapper.py` is the record group (Cherry Bomb pattern, `brand="Sapper"`). |
| `writesappersuit.py` | Sapper's six pieces: `kit` lists every strapped tool, one line each (part, place, bone); `put` tilts it to the slope of the armor and lets it down on it, `strap` makes a leather band over it; the mesh work is `writejuggernaut.py`'s `write`. The torso starts from `writesapper.py`'s. Quick build: `build/sapper-quick.sh`. |
| `mockup_bearowl.py`, `writebearowl.py` | Pack Pouncer (was Bear-Owl) on the X-01: the flat-colour mockup, and the writer that merges fur, feathers, blades, the helmet mask, the chest collar and the jetpack nozzles into the X-01 models (`--piece rarm|larm|body|lleg|rleg|helmet`; `--density` sets the fur; loads the mockup and `writeleg.py`). |
| `makegreen.py` | The Super T45 green palette and materials. |
| `makedark.py` | The Dark Whisperer's fixed very dark paint: a palette and four X-01 materials (`PAINT=green|purple`), and `--nif` to swap the material names in a plain nif (first-person arms); `SWAP` is used by `writewhisperer.py` for the six pieces. |
| `mockup_pharosfull.py`, `writepharossuit.py`, `makepharos.py` | Pharos: the mockup's own functions place every part (`arm_parts`, `diver_head`, `diver_tank`, `one_lamp`, and `gear` in `mockup_pharoslegs.py`); the writer measures each part's move from it and adds it as a skinned shape; the paint is palettes and two tinted textures. |
| `juggernaut_scratch/`, `writejuggernaut.py`, `makejuggernaut.py`, `writeburst.py`, `writesmoke.py` | Juggernaut (`writeburst.py`: the ram plate's burst; `writesmoke.py`: the countermeasures' smoke): the mockup (`full.py`, its knobs on the command line) and the writer, which runs it with the approved knobs (`C9`) and turns every placed part into a skinned shape on the bone `home()` names. Paint: `makejuggernaut.py`, with the colors in `juggernaut_scratch/colors.py`. |
| `texpreview.py` | Draws finished models with their real textures (`--root` folders holding materials and textures; `--box` for a close-up). For any suit; use it before an install to judge color and fit. |
| `mockup_kaiju.py`, `texfast.py`, `kaijupaint.py` | Kaiju (concept, `docs/kaiju/notes.md`): the mockup, knobs on the command line; `tex=1` draws the game's textures through `texfast.py`, which any mockup that moves parts about can use; `kaijupaint.py` is his rust and army green. |
| `writekaiju.py`, `makekaiju.py` | Kaiju's six pieces from the mockup, and his textures and materials. Records: `build/kaiju.py`; quick build: `build/kaiju-quick.sh` (`--records` for the plugin and script only). |
| `placeshield.py`, `writeshield.py`, `mounts.py` | The left arm's gauntlet shield: placed, cut into a skinned model, joined by mounting blocks. |
| `mockup_sentry.py`, `writesentry.py` | Sentry T-60 (arms, legs, chest, manhole shield; see `docs/sentry/notes.md`): the flat-colour mockup, and the writer that adds the sentry shells as skinned shapes on the T-60 models (`--piece larm|rarm|lleg|rleg|body`; the body also collapses the T-60 triangles the plate covers and the front handles). Records and recipes: `build/sentry.py`; quick build: `build/sentry-quick.sh`. |
| `mockup_berserker.py`, `writeberserker.py` | Berserker (Wasteland sentry plates on the T-60; `docs/berserker/notes.md`): the mockup places every plate and spike, and the writer reuses those placements (`moved.last_move`) to add them as skinned shapes on the T-60 models (`--piece lleg|rleg|larm|rarm|body|helm|all`, `--view`). Records in `build/berserker.py` (Cherry Bomb pattern, Lining F, null Misc, text in `docs/berserker/text.md`); `build/berserker-quick.sh` rebuilds just this set (models, plugin, install). |
| `placeharness.py`, `placerack.py`, `placeextras.py`, `placehelm.py`, `placeblade.py`, `placeram.py` | Scrappy placements, loaded by `writeleg.py`; run alone they render mockups. |
| `writehat.py` | The training helmet (test mod only so far). |
| `nifpreview.py` | A shared NIF reader: `info` (shapes, bones, connect points) and `render` (flat preview PNG). |
| `writeclaw.py` | **In the build:** both model writers load it for its shared model code (it also still holds the old claw code: handoff log, "Raider set"). Do not retire it. |
| `placeclaw.py`, `mockup_hat.py` | Claw and hat studies; not in the build. |

## Test builds (`build/test/`)

Pack Pouncer's test (`bearowl`) was folded into the main build on 2026-12-13 and retired. Each `<name>.sh` builds a throwaway plugin with `build_<name>.py` and installs its own MO2 mod. Keep these mods unticked when PAX is ticked.

| Test | MO2 mod | What |
|---|---|---|
| `discovery` | PAX Discovery Test (mod deleted 2026-12-13) | Hidden recipes, a tape unlocks one on pickup (passed) |
| `bash` | PAX itself (`bash.sh --remove` takes it out) | Which signals a bash gives a script (played 2026-12-24: `HitFrame` with a gun out) |
| `hat` | PAX Hat Test | The training helmet's model (passed) |
| `super` | PAX Super Test | The shield and disguise (passed; holds its own `SuperDisguise`) |
| `training` | PAX Training Test | The training menu tape (result not recorded) |
| `whisperer` | PAX Whisperer Test | Retired 2026-12-17: folded into main PAX, scripts gone |
| `widelamp` | PAX Wide Lamp Test | Pharos: the beacon on the T-51 helmet (current; overrides vanilla records, never ship) |
| `beacon`, `light`, `lamp` | PAX Beacon / Light / Lamp Test | Pharos: earlier tries, replaced by `widelamp`; keep unticked |

## Papyrus (`papyrus/PAX/`)

Live: `SapperHandy` (adds the Creation Club tools to Handy's list), `SapperSight` (the hazard sight), `Defend` (the shared "blocked, or bashed with a gun" trigger that `TorsoVolley` and `WhispererPulse` extend), `CherryLauncher` (Cherry Bomb's launchers, fired by drinking a Nuka Cherry), `TorsoVolley` (the Scrappy torso's volley on block), `SuperPiece` (counts worn Super T45 pieces), `SuperHelmet` (hands out the disguise at six), `SuperDisguise` (the faction disguise), `SentryTaunt` (Bulwark's block taunt), `SentryGuardian` (Bulwark's heal for friends on a block), `BerserkerRoar` (the melee-kill war cry), `PouncerSputter` (Pack Pouncer's coughing jetpack at a jump, looks only), `WhispererPulse`, `WhispererReach`, `WhispererRoar`, `PharosFlash` and `PharosFlashHit` (the flashbangs), `PharosBeacon` (resistance for friends nearby). Test only: `BashTest`, `LampTest`, `LightTest` and their helpers (Pharos), `DiscoveryTape`, `DiscoveryTest`, `SuperMeter`, `SuperTest`, `TrainingTest`, and the terminal fragments in `papyrus/Fragments/`. Compile with `build/compile.sh PAX:Name`.

## PAX-Weapons, a separate plugin

`build/weapons/weapons.sh` builds and installs it: `models/writeblades.py` (the arm blade models; its flames are copied with `models/nifgraft.py`) and `build/weapons/build_weapons.py` (the records). Its ids are its own (`0x800` to `0x803` weapons, `0x810` to `0x813` recipes, `0x820` to `0x822` the animation keyword and races, `0x830` to `0x836` the workbench mods; next `0x804` and `0x814`) and share nothing with PAX's. State: `docs/weapons/handoff.md`.
