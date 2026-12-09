# PAX roadmap (draft, 2026-12-09)

**Draft sort, not decisions.** Built from every note in `docs/`; the owner's calls are in `Rhodes/docs/decisions.md`. Current state is in [`handoff.md`](handoff.md).

## Targets (owner, 2026-12-09, conversation; not yet logged)

- **1.0:** some number of frames and options, the training and the tapes, **with all DLC required**. Room for grace on the exact count. The base-game frames are Raider, T-45, T-51, T-60 and X-01 (read from `Fallout4.esm`, 2026-12-09).
- **Post-1.0:** other frames and the future ideas.
- Builds between are **internal** (0.x), never published.

## A. Frames and frame-specific ideas

Where an item says a DLC or CC plugin, that plugin becomes a requirement.

| Frame | State | Ideas on file | Needs |
|---|---|---|---|
| **Raider** (Scrappy Raider) | Built, played: six pieces, torso shotgun volley, arm effects | Left open: the Raider list in the log. Claws (Kremvh's Tooth, Tessa's Fist swap), brick ram arm, "durability over protection" balance | Nuka-World (the Overboss link), handmade shotgun CC (build) |
| **T-45** (Super T45) | Built, played: six pieces, shield, +1 STR each, full-set disguise | Disguise voice lines (planned, nothing built); wolf hood and bear arm left out | Far Harbor textures (cowl), Scorched Sierra CC only if its arm is used |
| **T-51** | Ideas only. Two themes on file, not reconciled | **Engineer** set (owner 2026-11-29, no detail). **Nuka-World T-51:** Nuka-rad helmet mod (our own Rad Scrubbers), "Liquid Diet" torso, Mr. Frosty propellers, Nuka boost | Nuka-World; Far Harbor (older table) |
| **T-60** | Ideas only. Owner said the Tesla re-think is not yet described | Robot and Tesla: Tesla shield (block and reflect shock), arcing Assaultron blades, back Tesla array or lobber, Tessa's Fist swap at the station, Suit Intrusion helmet | Automatron |
| **X-01** | Ideas only. Three themes on file, not reconciled | **Quantum X-01** (quantum pump, chiller, cryo resist, blue jets and visor; 12-01), **utility "Batman"** (stealth, jumping; 11-29), **sentry launcher** backpack (11-27), Suit Intrusion helmet | Nuka-World (Quantum, launchers), Automatron (sentry) |
| Post-1.0 | Not started | Warmonger Assaultron plates (dropped from the first release 12-03); Hellfire, Ultracite, Excavator, Nuka-World T-51; Overboss, Hellfire, X-02 judged "strong enough already" (11-27) | DLC each |
| Post-1.0, own project | Not started | Slim skin-tight Assaultron-style frame (needs a new frame model and skeleton) | None known |

**For you to settle:** T-51 (engineer or Nuka), X-01 (which of three), T-60 (the re-think).

## B. Mechanics and non-frame things

**In 1.0 as scoped (2026-12-03):**

| Item | State |
|---|---|
| Master PAX holotape (terminal menu) | Design only; test tape built, result not recorded |
| Tapes and the discovery mechanism | Mechanism proven in a test mod; set tapes not built |
| PAX recipe tab at the chemistry station | In `main`, played |
| Training: Stability Compensators x2, Crushing Blows, Servo Control x2, armor wear x2 | Designed; wear method untested |
| Training helmet | Model done, not in PAX |
| SPECIAL-cost mechanism | Designed; perk-point test done 11-25 |
| Paxton lore, "About this mod" entry | Locked, in the notes |

**Designed or sketched, not in 1.0:**

| Item | Notes |
|---|---|
| Guard stance (Roll with the Punches) | Waits for a later phase (12-03) |
| Suit Lockpick and Locksmith, Suit Intrusion, Fire Suppression | Cut from release one; Intrusion is a helmet module for T-60 and X-01 only |
| Actuator Overclock (+1 STR per rank, up to 4) | Locked design; cut from release one |
| Overclocks and failsafes (Gemini draft: Mr. Handy thrusters, Overdrive Surge, Cryo dump, and others) | Unverified, mostly needs script |
| Sensor toggles (Low-Light Optics, Deep-Scan) | Unverified |
| Secondary weapons: shoulder launchers, grenade-slot launcher in the jetpack slot | Read, nothing built; leans on X-01 and CC 40mm ammo |
| Companion support (Squad Ballistic Sync, Point-Defense Tesla) | Unconfirmed |
| Repair bot BARB1E | Design and samples read; not built |
| Station-slot arm swap (keep tier on upgrade) | Spike built, result in game 11-27 |

**Future options (12-02, not core):** turret mine; auto-firing device; mounted guns; animations in power armor; slim frame (above).

## Working notes

- Where mechanics feed a frame they are listed in both: Suit Intrusion (T-60, X-01), launcher (X-01), Liquid Diet (T-51).
- Older notes disagree on suit themes; `common.md` "Suit themes" is the oldest table, "Newer (2026-11-29)" replaces it.
