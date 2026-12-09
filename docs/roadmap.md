# PAX roadmap (draft, 2026-12-09)

**Draft sort, not decisions.** Built from every note in `docs/`; the owner's calls are in `Rhodes/docs/decisions.md`. Current state is in [`handoff.md`](handoff.md).

## Targets (owner, 2026-12-09, conversation; not yet logged)

- **1.0:** some number of frames and options, the training and the tapes, **with all DLC required**. Room for grace on the exact count.
- The base-game frames are Raider, T-45, T-51, T-60 and X-01 (read from `Fallout4.esm`, 2026-12-09).
- **Post-1.0:** other frames and the future ideas.
- Builds in between are **internal** (0.x), never published.

## A. Frames and frame-specific ideas

A DLC or CC plugin named under "Needs" becomes a requirement. The Needs lines come from the notes and are not audited.

### Raider (Scrappy Raider)
- State: built and played. Six pieces, torso shotgun volley, arm effects.
- Ideas on file: claws (Kremvh's Tooth, Tessa's Fist arm swap), brick ram arm, "durability over protection" balance.
- Open: the Raider list in the log.
- Needs: handmade shotgun CC (build); Nuka-World (the Overboss link, weakest entry).

### T-45 (Super T45)
- State: built and played. Six pieces, shield, +1 STR each, full-set disguise.
- Planned, nothing built: disguise voice lines.
- Left out: wolf hood, bear arm.
- Needs: Far Harbor textures (cowl); Scorched Sierra CC only if its arm is used.

### T-51
- State: ideas only. Two themes on file, not reconciled.
- **Engineer** set (owner, 2026-11-29): no detail yet.
- **Nuka-World T-51:** Nuka radiation helmet mod (our own Rad Scrubbers), "Liquid Diet" torso, Mr. Frosty propellers, Nuka boost.
- Needs: Nuka-World; Far Harbor (older table).

### T-60
- State: ideas only. The Tesla re-think is not yet described.
- Robot and Tesla: Tesla shield (block and reflect shock), arcing Assaultron blades, back Tesla array or lobber, Tessa's Fist swap at the station, Suit Intrusion helmet.
- Needs: Automatron.

### X-01
- State: ideas only. Three themes on file, not reconciled.
- **Quantum X-01** (12-01): quantum pump, chiller, cryo resist, blue jets and visor.
- **Utility "Batman"** (11-29): stealth, jumping.
- **Sentry launcher** backpack (11-27).
- Suit Intrusion helmet.
- Needs: Nuka-World (Quantum, launchers); Automatron (sentry).

### Post-1.0 frames
- Warmonger Assaultron plates (dropped from the first release 12-03).
- Hellfire, Ultracite, Excavator, Nuka-World T-51 (DLC each).
- Overboss, Hellfire, X-02: judged "strong enough already" (11-27).
- Own project: slim skin-tight Assaultron-style frame (needs a new frame model and skeleton).

### To settle
- T-51: engineer or Nuka?
- X-01: which of the three?
- T-60: the re-think.

## B. Mechanics and non-frame things

### In 1.0 as scoped (2026-12-03)
- Master PAX holotape (terminal menu): design only; test tape built, result not recorded.
- Tapes and the discovery mechanism: mechanism proven in a test mod; set tapes not built.
- PAX recipe tab at the chemistry station: in `main`, played.
- Training: Stability Compensators x2, Crushing Blows, Servo Control x2, armor wear x2. Designed; wear method untested.
- Training helmet: model done, not in PAX.
- SPECIAL-cost mechanism: designed; perk-point test done 11-25.
- Paxton lore and the "About this mod" entry: locked, in the notes.

### Designed or sketched, not in 1.0
- Guard stance (Roll with the Punches): waits for a later phase (12-03).
- Suit Lockpick and Locksmith, Suit Intrusion, Fire Suppression: cut from release one. Intrusion is a helmet module for T-60 and X-01 only.
- Actuator Overclock (+1 STR per rank, up to 4): locked design, cut from release one.
- Overclocks and failsafes (Gemini draft: Mr. Handy thrusters, Overdrive Surge, Cryo dump, and others): unverified, mostly needs script.
- Sensor toggles (Low-Light Optics, Deep-Scan): unverified.
- Secondary weapons (shoulder launchers, grenade-slot launcher in the jetpack slot): read, nothing built; leans on X-01 and CC 40mm ammo.
- Companion support (Squad Ballistic Sync, Point-Defense Tesla): unconfirmed.
- Repair bot BARB1E: design and samples read, not built.
- Station-slot arm swap (keep tier on upgrade): spike built, result in game 11-27.

### Future options (12-02, not core)
- Turret mine.
- Auto-firing device.
- Mounted guns.
- Animations in power armor.
- Slim frame (above).

## Working notes

- Where a mechanic feeds a frame it is named in both places: Suit Intrusion (T-60, X-01), launcher (X-01), Liquid Diet (T-51).
- Older notes disagree on suit themes; `common.md` "Suit themes" is the oldest table, "Newer (2026-11-29)" replaces it.
