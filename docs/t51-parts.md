# T-51 parts: one modular family (plan)

From a phone chat, 2027-01-02. **Nothing is built or measured.** (owner) the owner said it; (proposed) the assistant suggested it.

**The goal (owner):** the pieces of our T-51 suits can be worn together and fit within tolerance, like an Aegis arm on Ballista, or Cherry Bomb's dome. **Fitting other T-51 pieces is the main goal; fitting other frames is not.**

The game lets any piece go with any other. Our full custom sets have ignored that, and that is fine (owner).

"Ballista" below is the suit in [`zaku/handoff.md`](zaku/handoff.md); the name is still a candidate.

## The family

| Suit | Torso: only one is ever worn | What its other pieces bring |
|---|---|---|
| Cherry Bomb | Sentry launchers | The glass dome, fixed to the chest, so it never turns |
| Pharos | The lighthouse lamp, beside the left canister | The diver helmet, which has to turn; slim arms with gauges and valves |
| Aegis | Sentry launchers, the same pair | The cowl (below); arms with three launcher racks across each shoulder |
| Ballista | The gun (owner: a T-51 torso option) | A shield on the left arm; the helmet stays stock |

The stock T-51 pieces belong to it too.

## Tolerance: what the game already accepts

**The idea (owner):** find out what the animations really do and how much clipping the stock pieces already have, and accept that much. The owner doubts that the X-01's shoulders never cut into its back while falling, with the seam they have.

**Deck study, stock suits only, third person:**
1. Falling, landing, sprinting, blocking, bashing, a power attack, getting in and out.
2. For T-51 and X-01 first, then T-45 and T-60: where do the shoulders cut into the back, the helmet or the chest, and how deep?
3. How far do the head and the shoulder pads really turn? Our mockups guessed 80 and 50 degrees.
4. Write the numbers here. They are the allowance, in place of the guesses.

## Zones (proposed)

Give each piece its own space: helmet, each shoulder, back, chest, forearms. A part that stays in its zone through those animations fits everything else in the family, so nobody has to check every pair.

## Ballista's gun

- **On the wearer's left (owner).** The older sketch has it on the right with the headlamp moved over; now the lamp stays put, so any T-51 helmet works.
- **Raise the front to clear Aegis's launchers (owner: "we may need to").** Proposed: fit it over an Aegis left arm from the start, as that is the tightest case.
- **Beside Cherry Bomb's dome:** the dome is about 28 wide, 14 to a side, and the old gun axis was 22 out. That leaves about 8 for half the gun, its ring and the gap *(calculated from the notes)*. The dome's lamp is on the wearer's right, away from the gun.
- The shield is now on the same side as the gun: check the unarmed block, which is when it fires.

## Aegis's cowl goes with the helmet

- **The idea (owner):** part of the cowl belongs to the helmet piece, so it goes away with a stock T-51 helmet. It becomes "kinda like the Cherry Bomb helmet". Why: Aegis's helmet had to be made to fit inside the cowl.
- **The method is played:** Cherry Bomb's dome and neck cup are in the helmet piece but on the `Chest` bone, so the head turns inside them (`models/writebowl.py --bone`). Aegis's lamp, on the cowl's front, is already a helmet part on that bone.
- To find out: how much of the cowl moves, and what shows under it. The torso has to look finished without it, with no hole at the neck, and with the helmet off too.

## The other suits (owner)

- **Kaiju:** a raider's bastardized T-45. No expectation that his pieces fit anything else.
- **Mercury:** the Institute's. Largely the stock X-01's shape, so it should keep to the stock tolerances.
- **The King:** just weird. Probably fine mixed too, but the owner would love him to refuse: [`king/notes.md`](king/notes.md), "He does not mix".

## Order of work (proposed)
1. The clipping study.
2. The zones, from its numbers.
3. The gun on the left, over an Aegis arm and beside the dome.
4. The cowl moved to Aegis's helmet.
5. Pharos's diver helmet turning beside the gun.

**1.0 (owner):** "I don't think we'd change much at all", mostly making sure the glass dome fits. So Cherry Bomb and Pharos stay as they are, and the new parts are fitted round them. Proposed: nothing here holds up 1.0; if the dome does need a small change, before the release is the time to make it.
