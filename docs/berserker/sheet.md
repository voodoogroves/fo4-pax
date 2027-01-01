# Berserker: build sheet

**Job:** they come to you, and you hit back harder. Every melee kill pulls the rest onto you.
**Frame:** T-60. **State:** new layout built, not played; locked. **Look:** Wasteland sentry war plates, spikes, horned crest, red lamp.

| Piece | The one thing it does | From |
|---|---|---|
| Helmet | **War cry:** a melee kill turns enemies already fighting within 14 m on you and gives +10% melee damage for 10 s. No resistance, no cooldown | Our script; built and played |
| Torso | **Reactive Plates:** half of melee damage goes back to the attacker | The T-60 torso's own vanilla mod; built, not played |
| Left arm | Optimized Bracers | Its own slot; no change |
| Right arm | Optimized Bracers | Its own slot; no change |
| Left leg | Kinetic Dynamo | A torso mod, moved to its home slot; the same record as Bulwark's left leg |
| Right leg | Pneumatic, our own copy: one step less stagger, and it adds to the training | A regular-armor mod, in its home slot; the copy is built, not played |

**Numbers:** Lining F, the same as Bulwark. The two differ by what they do, not by their armor.

**Material:** Military: +1 Strength, needs all six pieces on.

Why: war paint, and it hits harder (owner, 2026-12-26). Effect only, our own copy without the look; the paint slot is closed. Source: `PA_T60_Material_Military` `0x001979A8`. Built 2026-12-26 (`build/materials.py`, `0x04000B66`), not played.

No tether: every piece works without the Berserker torso. The helmet also has its red headlamp.

## Details

**(owner)** was said by the owner; **(proposed)** has not been confirmed.

- **Any melee weapon or fists** (owner), so no punch-only mods on the arms. Optimized Bracers stay on both (proposed).
- **Stagger reduction is on one leg only** (proposed) and must stack with the training (owner). Vanilla's Pneumatic is a one-rank perk, so two pieces that give it should count once; ours is a separate perk. This leg is one step, the Stability Compensators training is the second, and two is the most.
- **Gone:** Welded Rebar on the torso (Reactive Plates replaced it, owner, 2026-12-28: a melee suit has to be punishing), Dense on the torso, and the Pneumatic on the left leg.
- **Shelved:** payback (hits build up, then burst and knock enemies back).

## Gaps
None in the code: the new layout is **built 2026-12-24 and read back from the plugin.** What is left is proof in game.

1. ~~The material: build it, and close the paint slot.~~ **Built 2026-12-26** and read back from the plugin.

## Play checklist

The new layout, all in the one check session ([`../play-session.md`](../play-session.md)):

- [ ] War cry works with another torso on
- [ ] Kinetic Dynamo gives AP when you are hit
- [ ] The right leg alone makes you harder to stagger, with another torso on
- [ ] With the Stability Compensators training too, clearly harder again (once the training is built)
- [ ] Reactive Plates hurt a melee attacker
- [ ] Dense is gone: `player.hasperk 00245B04` reads 0 in the full suit
- [ ] Recipes craft again: the torso's and the left leg's change
- [ ] The material works: +1 Strength, needs all six pieces on
- [ ] "Done means" list in the production spec

Played on the old layout, and not changing:

- [x] Melee kill: nearby enemies turn on you, and melee hits land about 10% harder for 10 s
- [x] A gun kill does nothing

## Open
- Its own paint, fixed or not. It shows the plain T-60's today.

**Names** carry no word from a built-in mod, as on Bulwark (owner, 2026-12-23).

Notes: [`notes.md`](notes.md). Text: [`text.md`](text.md).
