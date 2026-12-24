# Berserker: build sheet

**Job:** ride or die on melee. Every melee kill pulls the rest onto you and makes you hit harder.
**Frame:** T-60. **State:** built, locked; the tether is built and not played yet. **Look:** Wasteland sentry war plates, spikes, horned crest, red lamp.

| Piece | Effect | Tether |
|---|---|---|
| Torso | Welded Rebar (hurts melee attackers) | Root |
| Arms | Optimized Bracers | Free |
| Left leg | Dense | **Tethered** |
| Right leg | Padded | **Tethered** |
| Helmet | War cry on a melee kill: pulls enemies already fighting within 14 m and gives **+10% melee damage for 10 s. No resistance, no cooldown** | **Tethered** |
| | Red headlamp | Free |

**Numbers:** Lining F, the same as Bulwark. The two differ by what they do, not by their armor.

## Gaps: the code does not match this yet
1. Take out the temporary test messages (`Testing` in `papyrus/PAX/BerserkerRoar.psc`) once the war cry is proven.

## Play checklist
- [ ] Recipes craft
- [ ] Melee kill with the torso on: nearby enemies turn on you, and melee hits land about 10% harder for 10 s
- [ ] The same with the torso off: nothing happens
- [ ] A gun kill does nothing
- [ ] Dense and Padded: explosions hurt more with the torso off
- [ ] "Done means" list in the production spec

## Open
- Its own paint, fixed or not. It shows the plain T-60's today.

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
