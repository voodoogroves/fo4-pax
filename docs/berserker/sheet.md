# Berserker: build sheet

**Job:** ride or die on melee. Every melee kill pulls the rest onto you and makes you hit harder.
**Frame:** T-60. **State:** built, played, locked. **Look:** Wasteland sentry war plates, spikes, horned crest, red lamp.

| Piece | Effect | Tether |
|---|---|---|
| Torso | Welded Rebar (hurts melee attackers) | Root |
| Arms | Optimized Bracers | Free |
| Left leg | Dense | **Tethered** |
| Right leg | Padded | **Tethered** |
| Helmet | War cry on a melee kill: pulls enemies already fighting within 14 m and gives **+10% melee damage for 10 s. No resistance** | **Tethered** |
| | Red headlamp | Free |

**Numbers:** Lining F, the same as Bulwark. The two differ by what they do, not by their armor.

## Gaps: the code does not match this yet
1. **Drop the +100 DR.** `HIDE_DR` is still 100 in `build/berserker.py`. Remove that effect from the spell `0x020009CD` and keep the melee one.
2. **Turn off the test messages:** `Test = true` in `papyrus/PAX/BerserkerRoar.psc`.
3. Tether the war cry, Dense and Padded.
4. Say in the helmet's text what the war cry does.

## Play checklist
- [ ] Recipes craft
- [ ] "Done means" list in the production spec

## Open
- Its own paint, fixed or not. It shows the plain T-60's today.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
