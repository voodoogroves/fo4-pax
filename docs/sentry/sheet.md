# Bulwark: build sheet

**Job:** stand in front. Block, and every enemy in the fight turns on you instead of your friends.
**Frame:** T-60. **State:** built, played, locked. **Look:** sentry bot armor, hazard orange plates, a manhole cover for a shield. Fixed.

| Piece | Effect | Tether |
|---|---|---|
| Torso | Medic Pump, Dense | Root |
| Left arm | Block taunt: pulls enemies already fighting within 14 m (30 s cooldown). **Nothing else** | **Tethered** |
| | Braced | **Tethered** |
| Right arm | Optimized Bracers | Free |
| Legs | Pneumatic | **Tethered** |
| Helmet | VATS Matrix Overlay | Free |
| | Padded | **Tethered** |

**Numbers:** Lining F, health +50%. The defense is the armor itself; the taunt gives no resistance.

## Gaps: not built, or not played yet
1. Drop the resist buff. **Built 2026-12-23, not played.** The spell is gone and its id `0x020009B1` is retired.
2. Tether the taunt (**played 2026-12-23, the owner: "the taunt works"**), Braced, Pneumatic and Padded (**built 2026-12-23, not played**).
3. In [`text.md`](text.md): say what the taunt does on the left arm, and add "Needs the Bulwark torso." to the tethered pieces once the tether works. The owner's words.

## Play checklist
- [ ] The taunt in a real fight, and how long enemies stay on you
- [ ] The helmet cap's rust-orange slivers are gone
- [ ] "Done means" list in the production spec

## Open
- If the taunt needs a reward: 10% less damage taken for a while, not resistance. Unproven.
- "Bulwark T60" here, "Berserker T-60" there: pick one style.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
