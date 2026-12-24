# Bulwark: build sheet

> **Older plan.** [`../balance-pass.md`](../balance-pass.md) wins on effects, and the tether is dropped. Remove this line once the new layout is in this sheet.

**Job:** stand in front. Block, and every enemy in the fight turns on you instead of your friends.
**Frame:** T-60. **State:** built, played, locked. **Look:** sentry bot armor, hazard orange plates, a manhole cover for a shield. Fixed.

| Piece | Effect | Tether |
|---|---|---|
| Torso | Medic Pump, Dense | Root |
| Left arm | Block taunt: pulls enemies already fighting within 14 m, on every block (no cooldown). **Nothing else** | **Tethered** |
| | Braced | **Tethered** |
| Right arm | Optimized Bracers | Free |
| Legs | Pneumatic | **Tethered** |
| Helmet | VATS Matrix Overlay | Free |
| | Padded | **Tethered** |

**Numbers:** Lining F, health +50%. The defense is the armor itself; the taunt gives no resistance.

## Gaps
1. Drop the resist buff. **Built 2026-12-23**; resistance staying flat on a block was not reported. The spell is gone and its id `0x020009B1` is retired.
2. ~~Tether the taunt, Braced, Pneumatic and Padded.~~ **Done, played 2026-12-23.**
3. The descriptions in [`text.md`](text.md) say what each piece does and name the torso: **drafted 2026-12-23, waiting for the owner's edit.**

## Play checklist
- [ ] The taunt in a real fight, and how long enemies stay on you
- [ ] The helmet cap's rust-orange slivers are gone
- [ ] "Done means" list in the production spec

## Open
- If the taunt needs a reward: 10% less damage taken for a while, not resistance. Unproven.
- "Bulwark T60" here, "Berserker T-60" there: pick one style.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
