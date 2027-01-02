# The energy suit on a Tesla T-60 (no name yet): notes

Phase: Concept, after 1.0, **if we make one** (owner, 2026-12-29). Nothing is built or played. **(owner)** the owner said it; **(proposed)** the assistant suggested it.

It began as the X-01 and moved here on 2026-12-29, because the Tesla T-60 already looks the part. **The mockups and mesh findings below were made on an X-01**; nothing has been tried on the T-60. The X-01 is now another suit: [`../x01/notes.md`](../x01/notes.md).

## The direction (chat, 2027-01-01), newest
- **Less artillery, more short range (owner).** Zaku has the long shots ([`../zaku/abilities.md`](../zaku/abilities.md)).
- **A Tesla coil aura and a Tesla rifle on the back or a shoulder (owner): "just dangerous to everyone".**
- **Its place among the end-game suits (proposed wording):** the hazard. Aegis shields, Zaku is artillery, Kaiju melee rage, Mercury infiltration, the King gets into heads (the last three: owner). Its range is a room or a crowd, between Kaiju's contact and Zaku's distance.
- **The danger is the drawback (proposed):** leave companions at home, and use it for big fights, not settlement defense, as the owner once said of irresponsible weapons (`../decisions.md`, 2026-12-28).
- **Proposed: one Tesla rifle replaces the turret pods and their lasers** below, and the Ion Gun goes to Zaku, which has "ion or solar cannon" on its list.
- To check:
  1. Do the aura and the arcs hurt settlers and companions, and do they turn hostile? The same question is open for Aegis's Tesla mod ([`../juggernaut/mods.md`](../juggernaut/mods.md), "Test first").
  2. Does the rifle's arc jump between targets when a script fires it? From general knowledge, not read in the files.
  3. What sets the rifle off: marks, a block, or by itself. Not discussed.

## Said before the move, carried over (owner, 2026-12-29)
- Like Aegis: an extra slot on each piece that holds a special ability.
- **No added defense and no extra plating.** Energy and utility instead.
- **Shoulder energy weapons, on fusion cells only:** direct-fire blue lasers, a Tesla lobber, an arc. No plasma.
- The pods are the small wall and ceiling turret. Voltaic couplings and cables on arms, legs, chest and back; it may go further than that.
- Looks first, mechanics later.

Its guns: [`../kaiju/notes.md`](../kaiju/notes.md), "The guns". Where they differ, this page is newer.

## Read in the game files, 2026-12-29
- **Pod:** `actors/turret/characterassets/turretbubbleloadscreen.nif` is the whole turret, not skinned. Gun, lid, dome and base ring are loose parts; `bubbleturretmod_laser6shot.nif` is a head with six lenses.
- **Voltaic** is `...construction...armor_09.nif` in `DLCRobot - Main.ba2`, for all five robots (`DLC01Bot_*_Construction09`). Each part gives 20 damage and 20 energy resistance, plus two energy damage enchantments of size 1 and 2 (what those amount to in play is not worked out).
- **The lightning is a shape of its own** (`..._Shock:0`, material `dlc01/effects/teslatilescroll.bgem`), a shell over the cables, so it can be used or left off part by part. Not tried on worn armor.
- **Extra slot, as on the X-02** (`ccbgsfo4115-x02.esl`): one attach point keyword of its own per piece (`..._ap_PowerArmor_Tesla_BodyMod` `000A53` and five more), a mod that swaps the piece's whole model, and a "TeslaNone" mod that puts the plain model back. Whether the station's slot list has to change was not checked.

## Mockups (on an X-01)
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
