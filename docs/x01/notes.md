# X-01 overclock suit (no name yet), and the energy suit it began as: notes

Phase: Concept. Looks first; mechanics later (owner, 2026-12-29). Nothing is built or played. **(owner)** the owner said it; **(proposed)** the assistant suggested it.

## Change of direction (owner, 2026-12-29): read this first
- **If PAX gets an energy-damage suit like Aegis, its base is the Tesla T-60**, not the X-01. The pods, Voltaic cables and mockups below belong to that idea now.
- **The X-01 leans into overclock and efficiency, and looks more Institute:** more white, with chrome and some of the Institute's division colors. Details can be subtle; which ones is still open, and the owner may brainstorm them on the phone first.
- Read in the game files: the division uniforms come in blue, green, orange and yellow (`materials/clothes/instituteuniform/instuniform{f,m}dh_*.bgsm`), plus a black one (`instuniformf6_black`). Which division wears which was not checked.

### Answers and ideas, same day
- **Colors echo the abilities but never change (owner).** Each piece's basic ability is fixed first, then it is painted to match.
- **Condition (owner):** well maintained and restored; maybe not perfect, but without the usual wear.
- **Still open (owner):** whether overclock has a cost.
- **Logo idea (owner), a parody of the Institute's:** color the figure's limbs apart, dark (green or blue) on head, body and one pair of legs, yellow and red on the arms and the other legs, matching the colors on the suit; done right it makes a **peace symbol**. It needs new breaks between body and straight legs, and maybe for parity between body and raised arms; the game's mark has both joined (checked on `x1bodyinst_d.dds`). Not Voltron: that was the assistant's wrong guess.
- **Drawn (assistant):** `python3 -I models/logo_x01.py OUT.png`, four color versions, picture in `work/renders/x01-logo/`. The peace symbol needs head, body and both pairs of legs in one dark tone, plus a ring that also closes between the feet (the game's is open there).

- **The joke stays indirect (owner, 2026-12-29):** people should notice the peace symbol late, or not at all.

### Pax's past (owner, 2026-12-29; logged)
- **Who Pax is lives in [`../lore/notes.md`](../lore/notes.md), "Who Pax is" (PR #163):** always "they", secretly a synth or something similar, hinted at and never confirmed. This section only adds to it.
- **Added here:** the name is just Pax, self-chosen, and the real one is a synth designation. The logo may be a clue to the projects Pax was involved with. Paxton is retired; the handoff log keeps it as history.
- **To revisit:**
  - PR #163 lets the synth past explain blue Institute lasers on the X-01, with a tape line about them. The energy guns have since moved to a possible Tesla T-60: move the line there, or find the X-01 one of its own.
  - PR #163 proposes an older, Gen 2 kind of synth. A designation like P4-10 (below) is how the game names Gen 3s (from memory). Pick one, or let the clues disagree.
  - The Brotherhood holds Pax's research ([`../collection/notes.md`](../collection/notes.md)) and hunts synths. Do they know whose work they have?
  - The tape texts ([`../tapes/text.md`](../tapes/text.md)) are all placeholders, so the voice can carry the clues from the first draft.
- It fits what exists: Pax hides like an escaped synth, Sapper is the Railroad suit kept ready to run in ([`../sapper/notes.md`](../sapper/notes.md)), and the Boston office is where Pax learned the trade ([`../collection/office.md`](../collection/office.md)).
- **(proposed)** Designation **P4-10**: 4 reads as A and 10 is the Roman X, so P4-X is PAX. Letter, digit, dash, two digits is the game's pattern from memory (K1-98, X6-88); not checked in the game files, nor whether P4-10 is taken.
- **(proposed)** Pax worked on the Institute's power problem, which is why this suit is about efficiency and overclock.
- **(proposed)** Never say "synth" in a tape. Leave the logo, the number and one odd line, and let players argue.

Everything below was written before this change.

## Decided (owner, 2026-12-29)
- The last Aegis-level suit: an X-01 with an extra slot on each piece that holds a special ability. Pax never built one: there are only ideas.
- **No added defense and no extra plating.** Energy and utility instead.
- **Shoulder energy weapons, on fusion cells only:** direct-fire blue lasers, a Tesla lobber, an arc. No plasma.
- The pods are the small wall and ceiling turret. Voltaic couplings and cables on arms, legs, chest and back; it may go further than that.

Older notes on its weapons: [`../kaiju/notes.md`](../kaiju/notes.md), "The guns". Where they differ, this page is newer.

## Read in the game files, 2026-12-29
- **Pod:** `actors/turret/characterassets/turretbubbleloadscreen.nif` is the whole turret, not skinned. Gun, lid, dome and base ring are loose parts; `bubbleturretmod_laser6shot.nif` is a head with six lenses.
- **Voltaic** is `...construction...armor_09.nif` in `DLCRobot - Main.ba2`, for all five robots (`DLC01Bot_*_Construction09`). Each part gives 20 damage and 20 energy resistance, plus two energy damage enchantments of size 1 and 2 (what those amount to in play is not worked out).
- **The lightning is a shape of its own** (`..._Shock:0`, material `dlc01/effects/teslatilescroll.bgem`), a shell over the cables, so it can be used or left off part by part. Not tried on worn armor.
- **Extra slot, as on the X-02** (`ccbgsfo4115-x02.esl`): one attach point keyword of its own per piece (`..._ap_PowerArmor_Tesla_BodyMod` `000A53` and five more), a mod that swaps the piece's whole model, and a "TeslaNone" mod that puts the plain model back. Whether the station's slot list has to change was not checked.

## Mockups
`python3 -I models/mockup_x01.py NAME [rig=0|1] [paint=0|1] [close=1]`; pictures in `work/renders/x01-energy/`.
- **A2** (`rig=0`): pods, couplings, cables. **B2** (`rig=1`): also spools on back, forearms, knees and breastbone. **B2-dark** (`paint=0`): B on the plain X-01.
- The white is the vanilla Institute paint; the Voltaic yellow is turned to copper.

## Known faults
- The breastbone spool is half sunk into the chest; the lower couplings of the chest cables are buried.
- The Institute's mark is on the chest and has to go.
- The cables are drawn as plain bright blue: no glow and no lightning in the picture.
- Not checked: pods against raised arms and the turning helmet, low doorways, which bone carries the pods (the cables run from pod to back plate), the back spools when the suit opens.
- About 23,000 added triangles, too many: the cables and copied turret parts need thinning before a build.
- Aegis is ivory with gold; white with copper may be too close.
