# Mercury (the overclock X-01): notes

Phase: Concept, after 1.0. Looks first; mechanics later (owner, 2026-12-29). Nothing is built or played. **(owner)** the owner said it; **(proposed)** the assistant suggested it.

Until 2026-12-29 this was the energy suit with shoulder lasers. That idea is now [`../tesla/notes.md`](../tesla/notes.md), and **this suit has no guns**.

## Decided (owner, 2026-12-29)
- **Overclock and efficiency, with an Institute look:** more white, with chrome and some of the Institute's division colors. Details can be subtle.
- **Colors echo the abilities but never change.** Each piece's basic ability is fixed first, then it is painted to match.
- **Condition:** well maintained and restored; maybe not perfect, but without the usual wear.
- **The logo is a parody of the Institute's that hides a peace symbol, and it stays indirect:** people notice it late, or not at all.

## Name and story (2026-12-29)
- **Name: Mercury (owner, locked).** Chrome is quicksilver; the god has winged feet, as the legs hold the two movement effects; it is Latin, like Pax. Files stay under `x01`.
- **Story (owner):** an alternate Institute project for intrusive monitoring, shelved in favor of coursers and synth replacement.
- **Why the abilities fit (proposed):** someone had to sit unseen in a person's home for days (cloak, sealed air, long-lasting chems, AP at every hour), close the distance if they ran, and vanish without leaving proof. Replacing a neighbor turned out easier than watching one.
- **Argus is not the project's name:** it is the name of Pax's friend, who became Kaiju (owner, 2026-12-29). In myth Mercury kills the giant Argus; here, beating him leads you to Mercury itself, damaged, at the spot it recalled Pax to ([`../collection/war-and-peace.md`](../collection/war-and-peace.md)).
- **Line for Pax (proposed):** "He laughed when I named it Mercury. He knew the story."
- Whether Pax knew, stole or worked it out is never said ([`../lore/notes.md`](../lore/notes.md)).

## Abilities (chat, 2026-12-29)
Simplified by the owner. **Special or unusual (owner):** an ordinary effect moved to another piece is unusual, not special, and other suits do that too. Here BioCommMesh and the AP regen are the unusual ones. The legs hold two real specials; the owner likes the two movement effects there. It is mainly about stealth, not the jet pack (owner, leaning).

| Piece | Built in | Whose |
|---|---|---|
| Chest | **Courser stealth:** works like the Chinese stealth suit, crouch to cloak | Owner |
| Head | **BioCommMesh:** chems last 50% longer. The Sealed Suit mod ([`../roadmap.md`](../roadmap.md)) is the suggested choice for its ordinary mod slot | Owner |
| Arms | **Faster AP regen, one arm by day and one by night,** our own pair, so it is always there but never doubled. Which arm is which: open | Owner |
| Left leg | **Long Blitz:** more melee range in VATS, stacks with the Blitz perk | Owner; which leg is proposed |
| Right leg | **Recall:** about to die, it takes you to a beacon you set, from anywhere, once per long cooldown | Owner; which leg is proposed |

- **Courser stealth (proposed):** no AP drain. The game's power armor Stealth Boy already cloaks while crouched, and players report it drains AP *(web)*. No Stealth Boy in the chest's mod slot. The name is another quiet hint at Pax: coursers cloak and teleport.
- **Long Blitz:** perk entry point 151, `Mod VATS Blitz Max Distance` (read in xEdit's definitions, not tried), so no script. Vanilla Blitz is 2x and 3x the normal range *(web)*. Proposed: about 5x, only while not in combat (owner's idea), distance only and never damage, and a real AP cost, because a cloaked sneak attack from across a room could kill almost anything. VATS needs a target, so it cannot jump to an empty spot.
- **Recall:** the point expires and is set with an aid item that looks like a grenade (owner), which marks where you stand and can go on a favorites key. Proposed: it lasts one in-game day; fires at low health, so one huge hit can still kill you first; leaves a Tesla burst where you vanished (owner's idea, from an earlier version). It works anywhere because the Institute teleports (owner).
- **Day and night arms (owner):** two effects of our own, split by the clock only. One works 6:00 to 18:00, the other 18:00 to 6:00, indoors and out. Start from Photovoltaic and Nightfall (`build/materials.py`) and leave out their outdoors condition; those two stay as they are on Pharos and Dark Whisperer.
- **Balance (owner):** the pairs on the limbs never work at the same moment. One arm by day, one by night; one leg takes you in, the other takes you out. That is the price of the unusual effects. Proposed: since only one arm works at a time, it may need to be stronger than one piece's worth is on Pharos; judge it in play.
- **Dropped:** shoulder guns; snapping back to where you stood seconds ago; cheaper jet pack.
- **Accent colors (owner, 2026-12-29), matching the logo:** head green, chest blue, arms red, legs green. Where they go: "Looks" below.

**Test first**
1. In power armor, with a melee weapon and `player.addperk 001d2452`: does Blitz work in a suit?
2. Move the player in power armor, near and across a loading screen, also in the middle of a fight: no stuck falling pose, suit intact, companions?
3. Is "not in combat" checked early enough for Long Blitz?
4. Recall out of places a quest means to keep you in.
5. What the vanilla Stealth Boy mod really costs (record).

## The logo
- **Idea (owner):** color the figure's limbs apart, dark (green or blue) on head, body and one pair of legs, yellow and red on the arms and the other legs, matching the colors on the suit. It needs new breaks between body and straight legs, and maybe for parity between body and raised arms; the game's mark has both joined (checked on `x1bodyinst_d.dds`).
- **Chosen colors (owner, 2026-12-29):** head and outside legs green, body and center legs blue as one shape with no line between them, one pair of arms red, the other pair yellow, the ring black and closed at the feet. Yellow is only for limbs the suit does not have.
- **The center legs have to match the body.** In yellow the peace symbol loses its bottom stem and reads like a three-pointed star (drawn and compared, 2026-12-29).
- Proposed: the raised arms are the red pair, the level ones yellow.
- **Drawn:** `python3 -I models/logo_x01.py OUT.png`; the last of its four panels is the chosen one, the others are earlier tries. Pictures go in `work/renders/x01-logo/`.
- **Why it fits:** Pax is Latin for peace, so it is also a signature. Who Pax is: [`../lore/notes.md`](../lore/notes.md).

## Read in the game files
- Division uniforms come in blue, green, orange and yellow (`materials/clothes/instituteuniform/instuniform{f,m}dh_*.bgsm`), plus a black one (`instuniformf6_black`). Which division wears which was not checked.
- The white is the game's own Institute paint (`materials/actors/powerarmor/x01*inst.bgsm`). Its torso texture has the Institute's mark and a stencil, "X01-I P10".

## Looks (owner, 2026-12-29, ideas)
- **Style rules:**
  - Plating is always white.
  - Metal is always chrome, internal metal and highlights included. (Replaces the proposal of chrome only where it moves or vents.)
  - Hoses and rubber are dark gray, as the owner thinks the default helmet has them (to check).
  - **The color accents are the orange sections the applicators and sensors already have** (as the owner remembers; to check), recolored to the piece: red on the arms' applicators, or left as their orange-red; green on the thighs' sensors. Matching the logo's Vitruvian peace symbol.
  - **Wear:** used heavily but maintained well. Some wear on everything, no wasteland decay.
- **Institute applicators,** roundish pucks: a few on the forearm.
- **Institute sensors,** cylinders: a few on the thighs.
- **Belt and back (owner's picks, 2026-12-29).** Each one hints at something the suit does:
  - **A Stealth Boy, top mounted in a white Institute box** instead of its leather carrier, as if recovered and refitted: the courser stealth. Proposed: on the belt or lower back, and the box carries the chest's blue.
  - **Recall grenades on the belt:** the recall beacons, carried where you can see them. **The beacon is an aid item that looks like a grenade (owner):** you set it where you stand, it is not thrown. Proposed: the belt uses the same model.
  - **A courser chip, a synth component, or both:** quiet hints at who Pax is ([`../lore/notes.md`](../lore/notes.md)). Never explained. Proposed: the synth component at the back of the neck, half hidden; the chip by the collar.
  - **Institute storage devices,** maybe, if the back still looks empty. Proposed as another spare: a piece of the Signal Interceptor's relay dish between the shoulder blades.
  - Keep the middle of the back clear: the fusion core goes in there and the suit opens there, and a jet pack may be fitted. Use the neck, shoulder blades and belt sides.
- **Small blue nodes** at key places on the body, like the Chinese stealth suit's: a small nod to stealth and teleport.
- To find on the Deck: the models for the applicators, sensors, storage, Institute box, Stealth Boy, courser chip and synth component; none are named in these notes yet.
- The bare frame under the plates is a separate vanilla piece shared by every suit, so its metal stays as it is; only metal in our own pieces can go chrome.
- **Where the blue goes (owner, from a front picture of the X-01): fittings the armor already has that do not look like bolts,** each with a small blue LED or a small curved lamp, so nothing is added to the outline:
  - the round ring on the outside of each thigh;
  - the double pip on each side of the chest, up by the collar;
  - the round disc with two pips on the front of each pauldron (an arm piece);
  - the two small rings at the groin, one on each side of the hip plate.
  - One more candidate in the same picture (proposed): the ring on each side of the lower ribs.
  - To check: whether the groin and rib rings belong to the torso piece or to the bare frame. The frame is shared by every suit, so lights there would need a small part of our own on the torso.
  - Leave the four hex heads on each knee: those are bolts. The helmet gets the green eye light instead.
  - Proposed: one blue everywhere, and the thigh rings a little brighter, where the jumps are. Check whether these are modeled shapes or only painted on: a painted one needs a small lens laid over it, as on Cherry Bomb's leg lights (`../cherrybomb/notes.md`).

### The green eye light (owner, 2026-12-29)
**Our own green headlamp, built and locked on the helmet:** like the default lamp, but as bright as a bright Pip-Boy light. It carries the head's green, so the helmet needs no sensor.
- The game's lamp colors are standard, blue, bright, purple, red tactical and Vault Boy *(web)*. Vault Boy is the only greenish one, and it throws a picture.
- **Copy from:** Dark Whisperer, whose X-01 eye lights are fixed purple with the vanilla `PA_X01_Helmet_Headlamp_Purple` `0x1EC0EE` (`build/whisperer.py`); and Pharos, which has its own light, light node (ADDN) and lamp model in its own color, with no vanilla record changed (`build/pharos.py`). The green lamp needs those same three plus the lamp mod.
- **Known traps:** Aegis's red copy of the T-51 lamp was never seen lit (`build/juggernaut.py`); the T-45 lamp model lit 90 degrees off on T-60 helmets (`build/sentry.py`). So start from the X-01's own lamp model.
- To check: first person may use a different light (`build/test/build_widelamp.py`); whether the eyes glow only while the lamp is on; whether the lamp gives you away while cloaked.
- Proposed: a clear, slightly deep green like the logo's, not the Pip-Boy's yellow-green, and brightness between the standard and the bright lamp to start.

## Proposed looks
- Satin finish on the white.
- No stripes or other painted accents. The lights are a paler, brighter blue than the chest's accent, or they disappear into it.
- Wear as polished edges, fine scratches, a little chipped white at the corners and grime only in the seams; no rust.
- The stencil changed from P10 to P4-10, Pax's possible designation.
- A tape line, moved here from the lasers: "It runs cooler this way. Don't ask where I learned that. I'm not completely sure myself."

## Open
- What carries the blue on the chest? The Stealth Boy's white box could (proposed). (The head's green is the eye light.)
- **The side and back are not looked at yet** (owner: next). The light spots so far come from a front picture only.
- What the beacon costs to make, and how long the cooldown is.
- BioCommMesh is on Scrappy's helmet too: fine to share?
- Whether overclock has a cost (owner: undecided).
- Whether each piece still gets an extra slot, as on Aegis. Said before the change of direction.
