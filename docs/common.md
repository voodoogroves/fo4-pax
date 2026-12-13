# PAX: goal and rules shared by every piece

Edit freely: **Keep?** (yes / no / maybe) and **My notes**, or change any cell. Everything in the effect and cost columns is from the Gemini draft and **unverified**. The draft itself is in `concept-spec.md`.

## Goal (owner, 2026-11-25)

A framework that lets someone who plays in power armor keep investing in it and turn it into a walking tank. Not tuned to one character.

So far: Locksmith and Hacker yes; carry weight is a low priority (other equipment mods cover it); Action Boy/Girl style perk of interest.

## Vision and framework (owner, 2026-11-25)

- Mostly expertise and engineering capabilities that let a player who leans into power armor turn it into a Swiss Army knife.
- A few are add-ons; be careful with those, as they may conflict with other mods.
- **Built** augments cost the perk cost and materials (locks). **Trained** augments cost the perk cost only.

## Categories (owner, 2026-11-25)

1. Perk replacers: skip the SPECIAL requirement, power armor only. **Working on now.**
2. New suit-only abilities bought with the perk cost (e.g. Stagger Dampeners). **Working on now.**
3. Overclocks: make existing pieces stronger.
4. Grenade replacers: mounted system fired with the grenade key (parked).
5. Condition triggers: passive, fire on low health and similar.

Draft sensor toggles and companion support are not in these.

## Rules so far (owner, 2026-11-25; costs updated 2026-11-27)

- **The aim is balance** (owner, 2026-11-27). Every upgrade has a cost:
  - If it **takes the place** of something the game already offers (a module slot, say), giving that up is cost enough.
  - If it comes **on top** of what the game offers, it needs a SPECIAL or perk cost. The price is delayed progress: points spent here are levels not spent toward other perks.
- Materials count as a cost only when they are rare or hard to find: the price is the time to find them, or using up a rare or single item. Steel is easy; super mutant gauntlets from a few locations, or several officer swords, are a hunt.
- The perk cost is paid in SPECIAL: lower a named base stat by 1 per rank, which the player rebuys with a perk point (see [`perks/notes.md`](perks/notes.md), "Perk cost mechanism"). Replaces "must spend a real perk point": a script cannot subtract one. Without a real cost it is free power with a small build barrier.
- Overclocks sit on top of a vanilla mod, so they cost SPECIAL. Shields follow the same research and cost rule as claws.
- Upgrades **stack** on top of vanilla mods.
- Do not change existing records, so other power armor mods don't conflict.
- Example: a perk that overclocks Motion-Assist Servos, +1 Strength per perk spent up to a maximum, only in power armor.

## Frames and themes

Which frame carries which theme, and what is built, lives in one place: [`roadmap.md`](roadmap.md) (decision 2026-12-11 in Rhodes `docs/decisions.md`). Do not copy a theme table here; it went stale four times. In short: Raider = Scrappy Raider and T-45 = Super T45 (built); T-51 = engineer, plus the Cherry Bomb speed frame (test); T-60 = Atom Cats and more; X-01 = glowing, feral, bones, plus Pack Bear-Boar-Bird (test).

Kept from the early notes (owner, 2026-11-27): skills go with any suit; hardware (claws, shields, launchers, overclock variants) belongs to a suit theme; hacking (Suit Intrusion) is a helmet module for the Automatron-related suits only; Overboss, Hellfire and X-02 get nothing (strong enough). All DLC is required from 1.0 (2026-12-11); Creation Club content is assumed owned.

## History of this file

The earlier "next session" notes (install the Creation Kit, the first Papyrus tests), the first suit-theme table and the 11-29 "newer" themes were removed on 2026-12-13: all done or superseded. They are in git history (`git log -p docs/common.md`).
