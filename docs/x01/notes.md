# Mercury (the overclock X-01): notes

Phase: Concept, after 1.0. Looks first; mechanics later (owner, 2026-12-29). The look is built, played and approved, in the MO2 mod `PAX2`; no abilities. Where it stands: [`handoff.md`](handoff.md). **(owner)** the owner said it; **(proposed)** the assistant suggested it.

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
Simplified by the owner. **Special or unusual (owner):** an ordinary effect moved to another piece is unusual, not special, and other suits do that too. Here BioCommMesh and the AP regen are the unusual ones. (Until 2026-12-31 the legs held two real specials.) It is mainly about stealth, not the jet pack (owner, leaning).

**The layout since 2027-01-01 (phone chat, second pass; owner, or offered by the assistant and agreed). Not built; the test build in `PAX2` has an older one.** Watch, strike, slip away, settle, and again.

| Piece | Locked | Regular slot, a suggestion |
|---|---|---|
| Helmet | **Life signs:** the living glow red, robots and synths blue (owner) | Recon Sensors |
| Torso | **Recall:** about to die, it takes you to a beacon you set, from anywhere, once per in-game day | The game's own Stealth Boy mod (owner) |
| Left arm | **Ghost:** strike from hiding and you stay cloaked through the leap; kill, and you stay cloaked about 3 s more, moving or not (agreed) | Optimized Bracers |
| Right arm | **Long reach** (was Long Blitz): more melee range in VATS, with or without the Blitz perk, and stacks with it | Optimized Bracers |
| Both legs | **AP comes back while standing still** (owner), the same effect as Aegis's left leg, **Potential Energy** (sharing the name: proposed) | Overdrive Servos on one, Optimized on the other |

- **Only the locked column is fixed (owner):** a regular slot takes anything an X-01 piece normally takes, a Jet Pack included, plus ours: our own stealth, Sealed Suit, BioCommMesh. Recon Sensors are a helmet mod in the game, so they left the right arm.
- **Hide for as long as you like, in one place (owner):** the stock Stealth Boy drains 1 AP a second and cloaks only while crouched and still *(read)*; the legs pay for it. It fits the story, a suit made to sit unseen in someone's home for days.
- **Our own stealth stays as a swap, the one for moving.** AP a second (owner, 2027-01-01, to play; each leg gives 1, only while still):

| Cloak | Still | Moving |
|---|---|---|
| Stock Stealth Boy | costs 1, two legs give 2: you gain 1 | the cloak drops |
| Our stealth | costs 2, two legs give 2: even | costs 4 or 5, the legs give nothing. Start at 4 (proposed): about 22 to 40 s on 90 to 160 AP *(calculated)* |

  One leg alone covers the stock cloak; ours needs both. This replaces ours as built and played: nothing while still, 2 while moving.
- **The legs need our own effect that adds AP directly (owner, 2027-01-01):** ordinary recovery does not run while AP is being spent, so a faster rate would do nothing under the cloak. Kinetic Servos show it: they work while walking, not while sprinting. To check in play: the numbers, and that adding AP works under the drain.
- **Life signs:**
  - Step 1, no script: two copies of the Targeting HUD's cloak effect (`EnchPA_TargetingHUD` `00084286`, [`../pal/notes.md`](../pal/notes.md)) with a condition each, one red, one blue. The stock one makes no difference: Codsworth glowed red.
  - Step 2: synth settlers, by the game's own check, `WorkshopNPCScript.IsSynth` *(web)*.
  - **Named characters who are secretly synths: not until the owner hears back from SKK,** whose Synth Vision (Nexus 81440) uses a list made by hand. Its page forbids reusing its files without permission: nothing is taken from it.
  - To check: what shows with a Targeting HUD in the regular slot as well.
- **Ghost:** works only from hiding, and only a kill gives the extra seconds: that is its limit, so no AP cost. Harder to spot, not a promise: the noise of the hit may still bring someone ("Perfection isn't a game system", owner).
  - To check: does the leap drop the stock cloak? One guide says the game treats Blitz as a teleport, not as movement *(web)*. And how to tell a kill from hiding without the script extender.
- **Gone (owner):** BioCommMesh as the helmet's own, since it becomes an ordinary helmet mod for everyone; Photovoltaic on the left arm; Kinetic Servos built into the legs, which are a regular leg mod again.

The bullets below are older than this table where they differ.

- **Courser stealth (owner, 2026-12-31):** the cloak we made for the Assaultron frame (`stealth_ench()` in `fo4-assault-frame/build/buildplugin.py`), based on the Chinese Stealth Suit: no drain while still, AP and fusion core drain while moving. Both effects are vanilla's, no script. The game drains the core for AP spent (`fPowerArmorPowerDrainPerActionPoint`, 0.05); it counts this drain too (played, owner, 2026-12-31). The game's power armor Stealth Boy already cloaks while crouched, and players report it drains AP *(web)*. Since 2027-01-01 it is a swap; the stock Stealth Boy is the suggestion. The name is another quiet hint at Pax: coursers cloak and teleport.
- **Long Blitz:** perk entry point 151, `Mod VATS Blitz Max Distance` (read in xEdit's definitions, not tried), so no script. Vanilla Blitz is 2x and 3x the normal range *(web)*. 5x was played and is too far without Blitz; the owner wants a moderate increase, so 2x is in test (2026-12-29). **Only while not in combat, as long as the opening is very strong; if play shows it is not, drop the limit (owner, 2026-12-29).** On paper it is: the chest cloaks you on the way in, Ninja 3 adds 7 to the melee sneak attack multiplier, and Blitz 2 has a 3x damage entry (`Ninja03` `000E3705`, `Blitz02`, *read*; how they combine is not tested). Proposed: distance only and never damage, and a real AP cost, because a cloaked sneak attack from across a room could kill almost anything. VATS needs a target, so it cannot jump to an empty spot.
- **Recall:** the point expires and is set with an aid item that looks like a grenade (owner), which marks where you stand and can go on a favorites key. Proposed: it lasts one in-game day; fires at low health, so one huge hit can still kill you first; leaves a Tesla burst where you vanished (owner's idea, from an earlier version). **The beacon is Pax's own grenade, never used up, and it also summons Mercury; there is only one Mercury (owner, 2026-12-29):** [`../collection/war-and-peace.md`](../collection/war-and-peace.md), "Pax's recall grenade". It works anywhere because the Institute teleports (owner).
- **[Dropped 2026-12-31] Day and night arms (owner):** two effects of our own, split by the clock only. One works 6:00 to 18:00, the other 18:00 to 6:00, indoors and out. Start from Photovoltaic and Nightfall (`build/materials.py`) and leave out their outdoors condition; those two stay as they are on Pharos and Dark Whisperer.
- **Two things on each piece (owner, 2026-12-31):** Mercury, Kaiju and Aegis are end-game suits. Both are in the table above.
- **[Gone with the 2026-12-31 layout] Balance (owner):** the pairs on the limbs never work at the same moment. One arm by day, one by night; one leg takes you in, the other takes you out. That is the price of the unusual effects. Proposed: since only one arm works at a time, it may need to be stronger than one piece's worth is on Pharos; judge it in play.
- **Settled (owner, 2026-12-29):** overclock has no cost; BioCommMesh is shared with Scrappy's helmet. The beacon's cost (a pulse grenade plus circuitry) fell away the same evening: it is Pax's own grenade, above.
- **Dropped:** shoulder guns; snapping back to where you stood seconds ago; cheaper jet pack.
- **Accent colors (owner, 2026-12-29), matching the logo:** head green, chest blue, arms red, legs green. Where they go: "Looks" below.

**Test first**
1. In power armor, with a melee weapon and `player.addperk 001d2452`: does Blitz work in a suit?
2. Move the player in power armor, near and across a loading screen, also in the middle of a fight: no stuck falling pose, suit intact, companions?
3. Is "not in combat" checked early enough for Long Blitz?
4. Recall out of places a quest means to keep you in.
5. What the vanilla Stealth Boy mod really costs: **1 AP a second, and it cloaks only while you crouch and stand still** (read from `SpellPA_Stealth` `000976E5`, 2026-12-29). Ours is the Chinese suit's instead, which also cloaks and drains while moving. The Blitz perks (`001D2451`, `001D2452`) have no condition about power armor *(read)*.

## The logo
- **Idea (owner):** color the figure's limbs apart, dark (green or blue) on head, body and one pair of legs, yellow and red on the arms and the other legs, matching the colors on the suit. It needs new breaks between body and straight legs, and maybe for parity between body and raised arms; the game's mark has both joined (checked on `x1bodyinst_d.dds`).
- **Chosen colors (owner, 2026-12-29):** head and outside legs green, body and center legs blue as one shape with no line between them, one pair of arms red, the other pair yellow, the ring black and closed at the feet (on the suit it keeps the game's gaps: owner, same day). Yellow is only for limbs the suit does not have.
- **The center legs have to match the body.** In yellow the peace symbol loses its bottom stem and reads like a three-pointed star (drawn and compared, 2026-12-29).
- Proposed: the raised arms are the red pair, the level ones yellow.
- **Drawn:** `python3 -I models/logo_x01.py OUT.png`; the last of its four panels is the chosen one, the others are earlier tries. Pictures go in `work/renders/x01-logo/`.
- **Why it fits:** Pax is Latin for peace, so it is also a signature. Who Pax is: [`../lore/notes.md`](../lore/notes.md).

## Read in the game files
- Division uniforms come in blue, green, orange and yellow (`materials/clothes/instituteuniform/instuniform{f,m}dh_*.bgsm`), plus a black one (`instuniformf6_black`). Which division wears which was not checked.
- The white is the game's own Institute paint (`materials/actors/powerarmor/x01*inst.bgsm`). Its torso texture has the Institute's mark and a stencil, "X01-I P10".

## Looks (owner, 2026-12-29, ideas)
- **Style rules:**
  - Armor plates are white; the layer under them is chrome (owner, 2026-12-31, played; `LOOKS` in `models/mercuryplates.py`). Replaces "plating is always white".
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

## Mockup, round 1 (2026-12-29)
`python3 -I models/mockup_mercury.py parts | frame | look NAME [waist]`; pictures in `work/renders/mercury/`. Spots and sizes are **proposed** unless round 2 below says the owner picked them. Flat light: no chrome, glow or shine shows.
- **Models found (read):** applicator `props/institute/institute_applicator01` (6.6 wide, orange face); sensor `institute_sensor01` (14 long, orange ends only); box `setdressing/institute/institutecontainer01`; Stealth Boy `props/stealthboy01`, whose satchel is separate shapes and can be left off; relay grenade `weapons/grenade/transmittergrenadems02placed` (a black radio with an antenna and a red button). An Institute pulse grenade also exists, `pulsegrenadeinstitute`.
- **The courser chip and the synth component are the same model,** `props/synthchip/synthchip`: showing both would just look like two of one thing.
- **The groin and rib rings are on the torso piece,** not the frame, so lights can go there. The spoked ring around the fusion core is the frame's.
- The outside of the thigh is mostly behind the hand and forearm when standing, so sensors there show best from behind.
- The torso's red hoses are painted in the texture and turn dark gray in the mockup; the helmet has two hoses, a deep red one and a thick brown one.
- Not checked: which light fittings are modeled and which are only painted.

**Round 2, the owner's placements (2026-12-29):**
- **Applicators:** three on the outside of the forearm, on a slanted line along it: higher and farther back near the elbow, lower and farther forward at the wrist.
- **Sensors:** one or two more on the front of each thigh, upright, just above the round ring, beside the two on the outside. One or two is open.
- **Recall beacons on one hip, the Stealth Boy on the other,** on the side and maybe a bit forward; the Stealth Boy's buttons face up. Both get more work later. Which hip is which is proposed: beacons right, Stealth Boy left. This replaces the back of the hips.
- The hip plates there belong to the **leg** pieces, not the torso. Parts fixed to them come with the legs and swing with them; the recall fits that (a leg ability), the Stealth Boy is the chest's.
- To watch: the Stealth Boy's box sits close to the left forearm.

**Round 3, the owner's corrections (2026-12-29), drawn, not yet approved:**
- **Applicators:** each one in the middle of its section of the forearm; two ribs split it in three. On the slanted line, in the bind pose: rim 106.8, ribs 99.2 and 90.7, rim 83.4, so centers at 103.0, 94.9 and 87.0.
- **Sensors (round 4):** every top hangs the same distance (1 unit) under the **crease above the raised lip**, the owner's line, not the lip itself. The crease is at about 84.1 outside, 83.6 in the middle, 84.2 at the front. Each runs down its own panel, following the seams, crosses the lip and ends about level with the top of the round ring. Four per leg, two thirds size.
- **Beacons:** lie along the hip plate's slope and lean with the leg; raised 3 units in round 4. **Applicators: "look ok" (owner).**
- **Stealth Boy:** higher and farther forward ("good move", owner), and since round 4 tilted with the leg like the beacons, which also clears the forearm. There it sits in front of the hip plate and over the bare frame, so it needs a bracket, or a place on the torso piece's belt.

**The look test, `PAX2` (2026-12-29), built, not played:** `build/test/mercury.sh` (`--build-only`, `--install-only`), from `models/writemercury.py` and `build/test/build_mercury.py`. All six pieces, 1 steel each, in the "PAX2" tab of the chemistry station. Places and sizes come from `look()` in `models/mockup_mercury.py`: change them there and run it again.
- The sensors now lean with the thigh bone, about 9 degrees off upright, drawn a little stronger (`LEAN` 1.3).
- Rides on: sensors on the thigh, beacons on the hip plate (leg piece), Stealth Boy on the pelvis (torso piece), so it does not swing with the leg.
- Not in it yet: chrome; dark gray hoses (still red and brown); the parts in first person (plain white arms); the real green headlamp (the eyes are glowing discs, and the lamp is the X-01's own); the white end of the synth component and a small effect piece on each beacon.
- One of the two rib lights is hidden inside its ring.

**Round 5, after the first look in the game (owner, 2026-12-29), built, not played.** It replaces the sensor and Stealth Boy places above:
- **Seen working in the game:** the white paint, the applicators, the lights and the parts show up where the mockup has them. In sunlight the blue reads as a deep, flat blue, not a glow.
- **Sensors: off the thighs** ("just not working with the suit geometry"), **three on the front of each shin,** one in each groove the two ribs make. Half size, on the calf bone.
- **Stealth Boy: under the chest,** in the middle of the belly plate, buttons up; on the hip it did not clear the arm. The box is now lying, about 7 wide, on the chest bone.
- **Synth component:** 1.2 units deeper into the collar.
- **Lettering on the back:** the headline reads "X01 - P4-10"; the two small lines stay the game's (proposed). `models/makemercury.py` draws it into our copy of the body texture.
- The body's red hoses are dark gray in that same texture. The helmet's hose is not done.
- **Lights:** the first ones "were not that great" (owner). Now a paler blue ring with a near-white middle; the green eyes got a pale middle too (proposed). Glow strength stays near 1, because more shifts the color.

**Round 6, after the second look in the game (owner, 2026-12-29), played:**
- **Applicators** 75% of what they were (`APPLICATOR` .54 of the game's size): the lowest overlapped its section's edge.
- **Shin sensors** larger, .65 of the game's size (were .5), nearer the ribs and leaning as they do; the middle one is 1.5 higher, level with the others.
- **Stealth Boy** up onto the white belly plate, above its lower edge, leaning out 12 degrees with it (the owner guessed 10).
- **Lights:** flat discs are out ("just not doing well"). The blue ones are small bulbs, `LED` .42 in radius, our own shape, in the middle of the armor's own fittings, which now show. The eyes are still discs.
- **Recall beacons:** "they aren't there yet"; the owner is thinking about them.

**Round 7, after the third look in the game (owner, 2026-12-29), played; the lights "look a lot better":**
- **Sensors:** length .9 of the game's size (width still .65), all level, the same .55 gap from each rib. The side panels slant, so the outer two are set off along the panel, not straight across.
- **LEDs** were off center: now on centers measured from the model (`FITTINGS`, `STUDS` in `mockup_mercury.py`). Left and right are not exact mirrors, so mirroring a spot misses. Two on each shoulder disc, on its two studs (the owner's arrows).
- **Synth component:** out of the back, standing in the neck groove between the collar and the helmet, left of the middle. To check: whether the helmet touches it when the head turns.
- **Eyes:** the discs are gone (owner: "it should be the normal helmet lamp", in green). It is now the game's blue X-01 lamp recolored: our own light, light node (number 3521) and lamp mod, plus green lens glow. An already crafted helmet keeps its old lamp.
- **Stealth Boy** half a unit lower.

**Round 8 (owner, 2026-12-29), built, not played:**
- **Synth component:** in FRONT of the helmet, not behind it: upright in the tray of the collar on the wearer's left, between the middle beam and the round knob, above the Institute logo. Scale .7; then sunk 1 unit more (owner).
- **The blue LEDs pulse as the holotapes' light does:** `pulse()` and `PULSE` come from `models/tapeled.py`, one slow swell every 3 seconds; it runs by itself, no script.
- **Ankle pucks:** Cherry Bomb's heel light in the LEDs' blue, in the round hub on the outside of each foot, 6 across, always lit (no pulse). The sports car's tail light collar and our own low dome (`PUCK`). The hub's floor is the bare frame's, not the leg piece's.

**Round 9 (owner, 2026-12-29), played: "twinkle looks good":**
- **Synth component turned over:** the plug is down in the tray and the white rounded end shows, "the more recognizable" one. That end is an effect shape (`.bgem`), now carried over with its see-through settings.
- **The LEDs twinkle:** same pulse, each bulb starts at its own point of the loop (`started()` in `writemercury.py`), spread by the golden ratio.
- **Dirt on the Stealth Boy's box and the synth component,** "just a bit", in the suit's own tan, patchy along edges and seams: `grime()`, `DIRT`, `GRIME` in `mockup_mercury.py`.
- **Applicators sunk .35:** their edges stood up to .26 off the arm; now all are under the surface.
- **The chest's logo in the chosen colors:** head and spread legs green, body and straight legs blue, raised arms red, level arms yellow, ring black (`makemercury.py`). It is the game's own mark recolored, scratches kept, with a cut between the raised arms and the body. Each 4 by 4 block of the texture goes to one limb at every stored size: a block holds about two colors, and a second limb's bled (blue on the head, red on the yellow arm; owner saw it). **The ring keeps the game's gaps at the feet (owner)**, unlike the drawing in "The logo".

**Round 10 (owner, 2026-12-29), played: glows "look good", sensors "much better", the red "helps sell the peace symbol":**
- **Sensors** "just feel off": the shin curves, so they touched in the middle and floated up to .3 at the ends, each by its own amount. Each now lies on the best flat fit of the armor under its whole length, all sunk the same .3 (`SUNK`).
- **Very small glows** on the sensors' green ends and the applicators' red: flat cards with the holotapes' round glow texture, added to what is behind, always lit (`halo()`; lights 8 and 9).
- **Ankle pucks centered** on the hub's opening, from a circle through its rim (`HUB`): .45 back and .43 down.
- **Synth component** .35 forward, away from the head. In the game its white end is clear, with the inside showing.
- **The logo's red** faded a quarter toward the plate, so the peace sign comes forward.

**Round 11 (owner, 2026-12-29), played: "looks decent!":**
- **Stealth Boy:** the dark bar on the box was the device's own front rail, half sunk in it: removed (`drop` in `part()`). Its red button is now a tiny blue LED that twinkles with the others (proposed; the owner asked whether it should have a light).
- **Ankle pucks** still looked off center: they now tilt up with the hub's face (`HUB_TILT`), and the dome is a third lower, so it shifts less when seen from the side.
- **Synth component** .6 lower.

**Round 12 (owner, 2026-12-29), played: chrome, white and synth component all "look good":**
- **The green helmet lamp** "is good" (owner).
- **Both helmet hoses** are dark gray like the body's: the red one and the thick brown one over the back of the head (`makemercury.py`, `HOSES`).
- **Chrome, first round,** on the bare metal the pieces already have: helmet canisters, cheek caps and snout; the fittings in the collar tray, pauldron discs, groin caps, knee bolts and pins, the back's round cap and thin pipes. All boxes are in `METAL`; the paint's scratches stay, the rust goes. Bright but less of a mirror than Cherry Bomb's (`chromed()`).
- **Dark on purpose:** the tray's floor (so the synth component stands out), the rivets, the thin cables. The floor shared its texture with the back's pipes, so `dark_tray()` in `writemercury.py` moves it to a dark patch.
- **How it shines:** the game's X-01 paint reflects a dim picture of an Institute room. Our four materials use the bright picture of the same room, and the white's shine is turned down by the difference (`DIM` .48), so the white should look as before. The owner saw no change in the white.
- **The recall beacons are off the suit (owner):** no spot suited them, and the suit already hints at teleporting with its blue lights. Proposed: the beacon item itself gets Mercury's white, chrome and blue.
- **The dark square on the snout** is gone (owner; played: "looks good"). It was only painted on, part of the game's Institute paint and not of the plain X-01; the white below it is copied over (`unpatched()` in `makemercury.py`).
- **First person stays plain (owner):** the applicators are on the outside of the arms. The first-person arms have the white and the chrome.

## Proposed looks
- Satin finish on the white.
- No stripes or other painted accents. The lights are a paler, brighter blue than the chest's accent, or they disappear into it.
- Wear as polished edges, fine scratches, a little chipped white at the corners and grime only in the seams; no rust.
- The stencil changed from P10 to P4-10, Pax's possible designation.
- A tape line, moved here from the lasers: "It runs cooler this way. Don't ask where I learned that. I'm not completely sure myself."

## Open
- What carries the blue on the chest? The Stealth Boy's white box could (proposed). (The head's green is the eye light.)
- Whether each piece still gets an extra slot, as on Aegis. Said before the change of direction.
