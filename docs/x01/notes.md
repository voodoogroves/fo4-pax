# The overclock X-01 (no name yet): notes

Phase: Concept, after 1.0. Looks first; mechanics later (owner, 2026-12-29). Nothing is built or played. **(owner)** the owner said it; **(proposed)** the assistant suggested it.

Until 2026-12-29 this was the energy suit with shoulder lasers. That idea is now [`../tesla/notes.md`](../tesla/notes.md), and **this suit has no guns**.

## Decided (owner, 2026-12-29)
- **Overclock and efficiency, with an Institute look:** more white, with chrome and some of the Institute's division colors. Details can be subtle.
- **Colors echo the abilities but never change.** Each piece's basic ability is fixed first, then it is painted to match.
- **Condition:** well maintained and restored; maybe not perfect, but without the usual wear.
- **The logo is a parody of the Institute's that hides a peace symbol, and it stays indirect:** people notice it late, or not at all.

## The logo
- **Idea (owner):** color the figure's limbs apart, dark (green or blue) on head, body and one pair of legs, yellow and red on the arms and the other legs, matching the colors on the suit. It needs new breaks between body and straight legs, and maybe for parity between body and raised arms; the game's mark has both joined (checked on `x1bodyinst_d.dds`).
- **Drawn:** `python3 -I models/logo_x01.py OUT.png`, four color versions, picture in `work/renders/x01-logo/`. The peace symbol needs head, body and both pairs of legs in one dark tone, plus a ring that also closes between the feet (the game's is open there).
- **Why it fits:** Pax is Latin for peace, so it is also a signature. Who Pax is: [`../lore/notes.md`](../lore/notes.md).

## Read in the game files
- Division uniforms come in blue, green, orange and yellow (`materials/clothes/instituteuniform/instuniform{f,m}dh_*.bgsm`), plus a black one (`instuniformf6_black`). Which division wears which was not checked.
- The white is the game's own Institute paint (`materials/actors/powerarmor/x01*inst.bgsm`). Its torso texture has the Institute's mark and a stencil, "X01-I P10".

## Proposed looks
- Satin white plates; chrome only where it moves or vents: knee discs, elbows, collar ring, helmet pipes.
- One thin accent stripe and a small light a piece, in the color of its ability.
- The stencil changed from P10 to P4-10, Pax's possible designation.
- A tape line, moved here from the lasers: "It runs cooler this way. Don't ask where I learned that. I'm not completely sure myself."

## Open
- Which ability goes on which piece, and in which color.
- Whether overclock has a cost (owner: undecided).
- Whether each piece still gets an extra slot, as on Aegis. Said before the change of direction.
- Green or blue for the dark tone; what the arms wear.
