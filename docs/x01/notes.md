# X-01 energy suit (no name yet): notes

Phase: Concept. Looks first; mechanics later (owner, 2026-12-29). Nothing is built or played. **(owner)** the owner said it; **(proposed)** the assistant suggested it.

## Change of direction (owner, 2026-12-29): read this first
- **If PAX gets an energy-damage suit like Aegis, its base is the Tesla T-60**, not the X-01. The pods, Voltaic cables and mockups below belong to that idea now.
- **The X-01 leans into overclock and efficiency, and looks more Institute:** more white, with chrome and some of the Institute's division colors. Details can be subtle; which ones is still open, and the owner may brainstorm them on the phone first.
- Read in the game files: the division uniforms come in blue, green, orange and yellow (`materials/clothes/instituteuniform/instuniform{f,m}dh_*.bgsm`), plus a black one (`instuniformf6_black`). Which division wears which was not checked.

### Answers and ideas, same day
- **Colors echo the abilities but never change (owner).** Each piece's basic ability is fixed first, then it is painted to match.
- **Condition (owner):** well maintained and restored; maybe not perfect, but without the usual wear.
- **Still open (owner):** whether overclock has a cost, and what happens to the Institute logo.
- **Wild idea (owner), not decided:** a different color per limb, dark on the core and brighter on the limbs. The assistant read this as Voltron; the owner has not confirmed it. Voltron's layout: black body and head, red right arm, green left arm, blue right leg, yellow left leg. The Institute uniforms have all of these except red, where they have orange.
- **(proposed)** Keep the suit white and chrome and use the five colors as accents, so it reads as Institute first and the joke second.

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
