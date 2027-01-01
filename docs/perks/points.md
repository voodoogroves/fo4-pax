# Training points: draft names and costs

From a chat on the phone, 2026-12-28. **The trainings' part is built (2026-12-28, `build/training.py`), played and working (owner, 2026-12-28): Advanced Training, Peace Dividends, with an explainer, Invest and Refund (owner). Aegis and Kaiju are still a draft.** Words: [`../training/text.md`](../training/text.md). **(owner)** the owner's idea or agreed; **(proposed)** the assistant's suggestion, not confirmed.

## The idea (owner)
- At the PAX terminal, trade in 1 SPECIAL, **your choice of stat**, for 1 point. This replaces a fixed stat for each option ([`notes.md`](notes.md), "Perk cost mechanism").
- Points can be banked and spent later on training and on the Aegis and Kaiju options. The regular suits cost no points.
- **Refund:** an unspent point turns back into a perk point.

## Name
**Peace Dividends** (owner, 2026-12-28). Others: Bench Hours, Overtime, Olive Branches.

## Costs

| Buy | Points | |
|---|---|---|
| Each training: Stability Compensators, Crushing Blows, Blast Drill, Servo Control, Fire Suppression, At Ease, Fine Manipulation | 1 each | owner, built |
| Looming Presence, because it grows with Heavy Gunner | 2 | owner, 2026-12-31, built |
| Suit Lockpick (after 1.0) | 2 | owner, "maybe" |
| Aegis: pilot it as is | 2 | owner |
| Aegis: change its T-51 mods | 1 | owner |
| Aegis: each advanced weapon system (laser, ion gun) | 1 each | owner; the list is proposed |
| Kaiju: pilot it as is | 2 | proposed, to match Aegis |
| Kaiju: change its T-45 or raider mods | 1 | owner |
| Kaiju: each advanced weapon system (40mm grenades, single shot) | 1 each | owner; the list is proposed |

- The weapon each suit comes with is free: suppression on Aegis, auto pipes on Kaiju (proposed).
- Totals: Aegis 5, Kaiju 5, the eight trainings 9: 19 for everything but Suit Lockpick. This replaces Aegis's seven points, one of each SPECIAL.

## Proposed rules
- A buy is permanent and covers the whole suit, not one crafted piece.
- Before the 2 points, the suit is only armor: its special effects stay off.
- Aegis keeps its perk requirements. Its extra guns still need Kaiju's tape first.
- Only a stat from 2 to 10 can be invested (built): above 10, perk points probably cannot buy it back (not checked).
- **A point that holds up a perk stays (owner, 2026-12-28; built):** with Local Leader, Charisma 6 cannot go to 5; a page names the perk. It checks the vanilla chart only (`build/perkchart.py`), not perks from other mods.

## Why our own count
No plain script can read the game's unspent perk points, and F4SE is PC only (owner wants PlayStation to stay possible). `AddPerkPoints` ignores negative numbers, so a perk point cannot be charged safely; adding one, for the refund, is what Cheat Terminal does.

**Known effect of the refund:** a stat can be turned into perk points, one for one, but only a point no perk needs.
