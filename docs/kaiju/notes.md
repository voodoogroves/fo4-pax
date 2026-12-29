# Kaiju: a raider boss, his suit, and guns that fire at marked targets

**Future idea (owner, 2026-12-26). Not in the first release. Only a looks-only test suit is built ("Test suit" below); where it stands: [`handoff.md`](handoff.md); today's Aegis does not change.** From a chat on the phone.

**(owner)** the owner said it. **(proposed)** the assistant suggested it and the owner has not agreed or objected. *(web)* read on a wiki, forum or mod page, not checked in the game files.

## In short
- A boss wears an overdone raider suit: like Aegis, but raider, with shoulder guns such as drum-fed auto pipe rifles (owner).
- **What beating him unlocks (owner, 2026-12-28): Kaiju, and changing Kaiju's mods.** You take the suit off his body; his tape lets you modify it. Not crafting another. Replaces "the tape also lets you refit Aegis": Aegis comes from Pax's notes and waits for nobody ([`../juggernaut/notes.md`](../juggernaut/notes.md), "Aegis as a conversion").
- In your hands the guns fire at targets you have **marked**, and keep firing (owner).

## The suit (chat, 2026-12-26; mockup, and a test suit made from it)
- **Frame: T-45 (proposed; the owner went on with it).** An advanced frame raidered up, so it stands with the end-game suits; the numbers are ours to set on any frame. Bulwark and Berserker are on the T-60, Scrappy on the Raider.
- **Reference (owner): Gomora**, the Ultraman kaiju (said as "gamora"; not Gamera the turtle).
- **Back (owner): two rows of spines, finning out slightly.** Now the Gorgon's blades, below. The scrap steel fins on rebar are dropped for now; other scrap and flair comes later (owner, 2026-12-26).
- **Helmet (owner): the horns dropped from the Dark Whisperer's helmet.** The Brahmiluff pair as the crescent, a small brahmin horn on the nose (proposed). The Whisperer still wears the same pair on its shoulders.
- **Shoulders (owner): pipe guns.** One automatic pipe rifle a side in a rebar cradle, a drum on the outside of each (second play).
- **Raider bits (owner):** wire mesh, chain link, rebar, corrugated steel. In the mockup so far: chain link on the shoulders (mostly hidden), corrugated plates on the thighs.
- **Bulk (owner): "don't hold back", bulky like Aegis.**
- **Robot parts (which parts: owner, unless marked; fit and sizes proposed), all from Automatron.** Which robot wears what was read from their records in `DLCRobot.esm`.
  - Back: the Gorgon's rear plate, `assaultronwastelandreararmor_08`, split into its two halves, three curved blades each. **Two halves a side (owner, 2026-12-26):** an inner pair 55 degrees off his back, 8.3 from the middle and lower; an outer pair at 25 degrees, 13 from the middle and 8 higher (the owner's angles and order; exact distances proposed). The straight seam edge stands upright.
  - **Which way up:** on the Gorgon the hub is on top and the blades hang down with the tips curling forward (posed on its skeleton). **Kaiju: all blades up (owner, 2026-12-26)**, tips still forward, which needs a mirrored copy; it also leaves the core clear, where hanging blades cross it.
  - **Watch:** the inner blades reach about 79 behind the middle; check the third-person camera.
  - Left shoulder: the Hag's left arm, `assaultronwastelandarmleftarmor_09`. Right shoulder: the Gorgon's left arm, `_10`, mirrored.
  - Chest: the Sentry Bot Carnage's, `sentrywastelandfrontarmor_06`, with plate 10's spikes (proposed). **Berserker's chest is the same plate 06**, smaller and tilted 45 degrees.
  - **Chest height (owner: it looked low):** raised 6, to `chestz=118`, onto the T-45's own chest, which bulges from about 108 to 130. At 123 it covers the mask. Width `chestw=.74` (Aegis's is .8; the owner is fine with narrower to clear the shoulders); at .68 the T-45's chest pokes through the side plates.
  - **Tires (owner, 2026-12-26):** steal from Far Harbor's trapper armor (`DLCCoast - Main.ba2`, `meshes/dlc03/armor/trappera/`) for the left leg and as accents. Its torso (`moutift_torso.nif`, spelled so) has a collar of tire lugs with rebar through it (loose part 2, rebar 28 and 30 to 33) and a tread belt (15, 16); its left leg has a rusty shin blade (part 1); its texture brings its own rust and flaked blue paint.
  - **Left leg (which parts: proposed):** three loose tires (`setdressing/tires/tire01.nif`, squeezed to clear the other leg) round the shin, the trapper's blade down the front, lugs on the knee. No calf plate on this leg: no room. Replaces Carnage's leg, which the owner was not a fan of because it mirrors the chest (`tires=0` brings it back).
  - **Accents (proposed):** the lug collar under his chin, on top of the chest plate; tread on the hips.
  - **Elbows and bedroll (owner: "go nuts - elbows? whatever"; which parts proposed):** the trapper's finned shoulder shell down the back of each upper arm; a stub of a tail from the same shell on his lower back (third play).
  - **To settle:** the trapper parts draw their texture from Far Harbor's files, so the finished suit would need that DLC (as the robot plates need Automatron) unless we repaint them with a base-game texture. The loose tire is base game.
  - Left leg before the tires: Carnage's, `sentryleftlegwastelandarmor_03`, a half barrel with a studded fin over the knee. Right leg (proposed): plate 10, slabs with blades at the toe.
  - Forearms (proposed): the cuffs of `sentryarm{left,right}wastelandarmor_10`. Calves: `sentryrearlegwastelandarmor_01`. Hips (proposed): the front band of `sentrywaistwastelandarmor_03`.
- **Fitting:** the Wasteland sentry plates share the factory plates' bones. Aegis's fits work for the forearms (`sleeve_map`) and chest (`belly`); **its leg fit does not** (it tips them 45 degrees), Berserker's does (plate 05's placement carries 08 and 10).
- **Horns (owner):** forward, and pointing up a bit more than the first try.
- **To check in motion:** the back blades close behind the arms; the right leg's toe blades and the left leg's barrel handle near the other leg; the chest against the forearms.
- **Claws with venom (owner):** a poison attack. Drawn as three rebar talons over each fist and a jar on the forearm (proposed).
- **Mods (owner):** two a piece like Aegis, one from a curated list for the frame and one of ours.
- **Order:** Aegis no longer waits for Kaiju (2026-12-28, "In short" above). Tape and placement come later.
- **Paint (owner, 2026-12-26): rust and detritus.** The T-45 underneath is army green gone rusty ("maybe he found an army piece"), the rest bolted on top. Mockup: `models/kaijupaint.py`, small rust spots on the green (`rust=.12`), the plates mostly brown rust with some dark steel (`crust=.8`), grime over both (the amounts are proposed). Bright orange rust and more of it on the green looked like camouflage. For the game: the green can be a palette, as on the Super T-45 (`makegreen.py`); the rust and grime need textures of their own.
- **Real textures:** `tex=1`, drawn by `models/texfast.py`. The robot plates use one material, `wastelandrobotkit.bgsm`: dark olive and rust. Unpacked into `work/kaiju/src`: that, `brahmiluffhorns`, `brahmin_d`, the T-45's and `paframe01`'s, `pa_palette_d`, `pipegunpalette_d`, the pipe rifle's receiver, drum and barrels, `shared/black01_d`. Rebar, chain, corrugated plates, claws and jars are made up here and stay flat. No shine is drawn, so steel looks darker than it will in the game.
- **Mockup:** `models/mockup_kaiju.py` (knobs in its docstring), pictures in `work/renders/kaiju/` on the Deck. Horns curling down run into the guns; up and forward are clear of them at rest. Not checked: the head turning, arms raised.

## Test suit (looks only; second build played 2026-12-26, fourth installed and played 2026-12-26, fifth played 2026-12-26, sixth (reptile eyes) installed; the look is approved)
- **Retired 2026-12-27:** he is in `PAX.esp` now, built by `build/kaiju-quick.sh`. What follows is how the test mod was.
- `build/test/kaiju.sh` made everything and installed the MO2 mod **PAX Kaiju Test** (`PAXKaijuTest.esp`, only Fallout4.esm as master, its own ids). It does not touch `PAX.esp`. Six pieces, one steel each, on a KAIJU TEST tab at the Chemistry Station. Vanilla T-45 stats, no effects.
- Models: `models/writekaiju.py` runs the mockup and puts each part on the bone its `on(...)` names. Paint: `models/makekaiju.py`, 1024 and uncompressed, about 30 MB; compress before a release.
- Bones: guns, cradles and shoulder plates ride the pauldrons; the drums ride with their guns. Claws and jars ride the forearms, the finned shells the upper arms.
- First person shows the plain T-45 arms in his paint: no cuffs yet.
- **Look at:** walking (tires and toe blades against the other leg), looking down (collar and mask), arms raised (guns, tubes, back blades), third-person camera against the 55 degree blades, sitting or entering the frame.

### First play (owner, 2026-12-26)
Where this differs from the lists above, this is newer. The second build has all of it.
- **The four Gorgon fins "look fantastic".** Leave them alone.
- **Horns** hung out over the forehead and cut into the guns: moved back on the head, a little higher (`hornx= horny= hornz=`).
- **Guns** sat on top of their rings and were long: lowered so they slide through two hoops a side, the receiver's middle squeezed to about a third (`gunz=`, `short=`).
- **Chest tire** had the chest plate showing through it (owner: bring it forward or drop it). Now bent to the plate's own shape (`lugs()`), the bar under it taken off.
- **Venom claws and jars:** off for now (`claws=1` brings them back).
- **Arm cuffs** stood about 8 beside the forearm. Aegis's fit is for a closed sleeve; this one is a half tube. Drawn in round the arm (`on_arm()`).
- **Left leg:** the shin blade did not sit right on the tires. Now the heavy trapper armor's own shin, blade and bolts together (`tires=2`; 1 is the stack of tires, 0 Carnage's leg).
- **Thighs:** the corrugated plates did not read as anything; tire lugs instead (`thigh=1`).
- **Seen in the screenshots:** the rust shone like chrome. The plates' shine texture is turned down (`duller()` in `makekaiju.py`: strength .4, gloss .6, both guesses).

### Second play (owner, 2026-12-26)
Newer than the list above, older than the third play below.
- **Nose horn** floated off the front of the helmet. It now starts inside the brow: the script pushes it in until its whole root is under the mask.
- **Elbow shells** looked likely to clip the shoulder on the outside. Turned to the back of the upper arm, along the bone, and riding that bone. At rest 4.9 from the nearest shoulder plate and 5.3 from the nearest fin; not checked with the arm raised.
- **Feed belts** ran through the Gorgon fins. Belts and back drums are gone; one drum lies on the outside of each gun and moves with it. It touches only its own receiver.
- **More spikes on the back (owner; "maybe trapper bits on top of the cannisters?"):** the same finned shell on top of each canister and the trapper's forearm plate between them (`crest=` sizes all three). The core stays in the clear.
- **Bars and hoops** looked striped in the screenshots: they now shade round, and they mirror nothing. The robot plates mirror half as much (a guess).

### Third play (owner, 2026-12-26)
The fourth build has all of it.
- **Bedroll** stayed behind when the suit opened: it rode `Pelvis`; the lower back swings on `Pelvis_Armor`. The owner swapped it for a tail of trapper armor: three lapped finned shells, spikes out (`tail=`; `roll=1 tail=0` brings the bedroll back). Not checked with him seated, running or the suit open.
- **Gun drums** faced sideways. Their round faces now point front and back, as in the pipe rifle, at three quarters size to fit between gun and shoulder plate.
- **Shells on the canisters and arms were inside out:** the hollow now faces the suit, the spikes out. The odd plate in the middle was one-sided; a smaller finned shell instead. The left arm's shell is 1.7 from the shoulder plate at rest, the right 7.8.
- **Right shin's plate** went into flat ground (its tip was 1.2 below the soles). Shrunk to .88 toward the knee, the lowest tip now 6.2 above them (`shin=`).

### Fourth play (owner, 2026-12-26)
Newest.
- **The tail "totally sells kaiju".** Leave it alone.
- **Right shoulder's plate** had a rib through the gun barrel: turned 18 degrees back round the shoulder and moved out 2, 2.4 clear of the barrel; a strut still meets the underside of the receiver, out of sight (`padturn=`, `padout=`).
- **Right shin's plate** is off the floor but pointed out: turned 16 degrees to the front, in line with the foot (`shinturn=`).
- **Glowing eyes (owner): yellow, picked over green, with a reptile's upright slit.** A lit lens in each socket, a brighter middle and a dark slit, drawn with the training hat's bulb shader (`eyes=`; colors in `EYES`, `writekaiju.py`). They light nothing around them; the headlamp is untouched.
- **Poison aura (owner): the look only for now; how it works is for another session. "It could be a tesla coil but poison."** The torso wears the game's own poisoned look all the time (owner: "put the effect on it like it IS poisoned"): shader `PoisonDamageFXS` `0006F123`, unchanged, carried as in [`../whisperer/notes.md`](../whisperer/notes.md), "Aura effects" (`haze()` in `build_kaiju.py`). It harms no one. Not seen in the game yet.
  - Proposed for the mechanics: short range, weak damage over time, on the torso so it stops when the torso breaks; it must spare settlers and companions when the player wears it.

## The fight (chat, 2026-12-26; nothing tested)
- **His weakness is the fusion core (owner):** no extra one for now. It sits in plain sight between the spine rows (proposed).
- **Rear defense (owner): melee him from behind and you are staggered or knocked down.** Proposed: "Tail Lash", a warning rattle, then a stagger in a cone behind him, about 5 s apart, from the ram plate's script turned round. Stagger, not a throw: the ram plate's throw locked enemies down.
- **Radscorpions (owner): he keeps them, "because he's insane".** They do the burrowing, not him.
- **Core, read in the records:** the weak spot is the body part `Wheel` in `PowerArmorBodyPartData` `0001D322`, shared by every suit, so do not edit it. A no-steal core exists: ammo `AmmoFusionCoreNoSteal` `001BBFCA`, keyword `001BBFC8`, mod `001BBFC9`; used by locked-core Brotherhood paladin furniture `001BBFCC`. Whether it also stops the core being shot is not known.
- **Second phase (proposed):** he climbs out when the core goes. From memory, not checked.

## The boss
- **Name (owner):** he calls his suit something like the Monster or Kaiju. Kaiju for the suit, and other raiders call *him* the Monster (proposed).
- **Story (owner):** he had other ideas and expanded on Pax's. His tape is recorded over one of Pax's (proposed).
- **Who he shoots (proposed):** whoever he is fighting. He needs no marks; `GetCombatTarget()` has worked for us (Alexandria `fo4-papyrus`).
- **Fair fight (proposed):** a blown-out loudspeaker roars and the drums rattle before each burst; the drums run dry and the reload is your opening.

## The guns
First idea (owner, 2026-12-26): one area, one slow and direct, one fast for each suit.

**Each suit has its own class of weapon (owner, 2026-12-28).** Replaces the older table, where Aegis had a laser and an Ion Gun and Kaiju had the grenades. It keeps the shapes on the shoulders simple: tubes, gun barrels or pods.

| Suit | Class | Options |
|---|---|---|
| **Aegis** | Launchers only | Suppression by default; 40mm can be fitted (owner) |
| **Kaiju** | Direct fire only | Pipe guns as now; ideas (owner, "maybe"): auto combat shotguns, small harpoon flechettes, railway rifle. Proposed three: auto pipes to spray, shotguns up close, railway rifle slow and heavy; flechettes are too close to the shotguns |
| **Tesla T-60**, if it is made ([`../tesla/notes.md`](../tesla/notes.md); the X-01's until 2026-12-29, which has no guns now) | Lasers | Two pods, almost like a wall or ceiling turret: auto, heavy beam or splitter (owner). The Ion Gun goes here: ion or laser is a matter of ammo and color (owner) |

- **A safe mode and an irresponsible one (owner, 2026-12-28)** on Aegis and the energy suit. The second is for big fights only, not for defending a settlement. Which weapon is which is proposed:

| | Safe | Irresponsible |
|---|---|---|
| **Aegis** | Suppression: smoke and stagger, very little damage, hostile only | 40mm: real explosions that hurt anyone they reach |
| **Tesla T-60** | Auto or splitter: short aimed bursts | Heavy beam: goes through everything in its path and takes a lot of cells a shot |

  - Kaiju needs no split: the whole suit is irresponsible (proposed).
  - **They take ammo, and that is the safety (owner):** stash the ammo and the weapon is quiet. No automatic cutoff inside settlements.
  - Proposed: the irresponsible ones fire only at targets you marked, never by themselves at whoever shot you; they hold fire while you sneak ("Marking"); Pax's description warns you.
  - Tesla T-60: the pods take **fusion cells** (owner, 2026-12-28), so stashing them does not touch the suit's own power. Fusion cores were only a brainstorming idea.
  - Open: does suppression take ammo as well? It is free today. What does each of Kaiju's guns take?
  - To check: ordinary settlers are thought to die only to the player, and these shots should count as the player's.
- **40mm on Aegis (proposed):** the smoke canisters' lobbed aim (`ReturnFire.psc`) should serve.
- **Tesla T-60, look (owner):** borrow from Automatron's Voltaic robot parts, which boost energy damage. Proposed: as trim, since the scrolling lightning on them is busy enough that a mod exists to remove it *(web, Nexus 13926)*; its color could show laser or ion; a small energy bonus a piece, bigger if it covers only the pods. Yardstick: the Tesla T-60 gives +5% a piece on three pieces *(web)*. To read on the Deck: Voltaic's real numbers, and whether the lightning still moves on armor.
- **Tesla T-60, ion (proposed):** if ion is only ammo and color, recolor a laser and the Creation Club Ion Gun is not needed.
- **Tesla T-60, blue Institute lasers (owner, 2026-12-28: an idea, if the suit is made; said of the X-01):** Pax knew, stole or worked out the technology, and the mod never says which ([`../lore/notes.md`](../lore/notes.md), "Who Pax is"). Proposed: take the look, not the damage, since Institute lasers hit softer; blue may also settle the ion color.
- **Tesla T-60:** comes after Aegis, with the slot in [`../juggernaut/notes.md`](../juggernaut/notes.md), "Aegis as a conversion". It takes fusion cells.
- **Feel (owner):** periodic, slower, bigger hits; possibly faster ones too, at lower damage.
- **Ion Gun:** Creation Club. Automatic, burns fusion cores, can be modded into a rifle *(web)*. Its pack would become a requirement. Which pack, and its record: look on the Deck.
- **40mm:** Creation Club grenade pack, `ccsbjfo4003-grenade.esl`. See [`../secondary-weapons/notes.md`](../secondary-weapons/notes.md).
- **Bursts of three to five (proposed),** not true full auto: scripts are too slow. A longer sound covers it.
- One gun at a time (proposed).

## Marking
- **Owner:** needs recon sensors or a recon scope; once something is marked, the gun keeps shooting it. In this future version the helmet works only on marked targets.
- **Built into the refit (proposed).** Each Aegis piece takes one mod, and Recon Sensors are on the helmet's list ([`../juggernaut/mods.md`](../juggernaut/mods.md)), so a gun there would leave no room for them.
- **Or in two slots (proposed, 2026-12-26):** Aegis will likely have a mostly locked slot of its own beside a T-51 mod slot ([`../juggernaut/notes.md`](../juggernaut/notes.md), "The system"). The gun could be an option in the first and Recon Sensors sit in the second, so marking need not be built in.
- **Newer (owner, 2026-12-26):** Aegis's launchers would fire only at marked targets even before the tape, with a sensor that marks whoever shoots you: [`../juggernaut/notes.md`](../juggernaut/notes.md), "Marking and shooting". How the game marks is read there too.
- **Rules (proposed):** hold fire while sneaking, so you can mark a whole camp and then stand up; stop when the target is dead or out of sight; never fire at someone no longer hostile.
- **How the game marks** *(web, one modder's account)*: quest `ReconScopeQuest` keeps marked enemies in the alias collection `ReconTargets`, which gives them the keyword `reconMarkedEnemy`. While you aim down sights a script casts the marking spell every 0.25 s. https://forums.nexusmods.com/topic/12093313-red-diamond-recon-marker-mesh-and-texture
- Known here: Recon Sensors work from an arm; `AliasTargetingScopeScript` only asks whether the player has the effect ([`../pharos/sheet.md`](../pharos/sheet.md)).

## Aegis, before and after
**Out of date since 2026-12-28:** the tape is not what refits Aegis. Kept for the ideas; the laser and Ion Gun are the Tesla T-60's now, and Aegis's 40mm comes from Pax's notes (proposed).
- **Before the tape:** exactly as now. Suppression answers whoever shoots you.
- **After the tape and the SPECIAL (owner):** the helmet can be refitted with suppression, the laser or the Ion Gun, and fires only at marked targets.
- Not refitting keeps the automatic suppression (proposed).
- **Price:** the helmet already costs one Perception point in [`../juggernaut/notes.md`](../juggernaut/notes.md), "The system". One more for the guns (proposed).

## What we can reuse
- **Aiming:** `papyrus/PAX/ReturnFire.psc` picks a target, leads it and fires from the shoulders. Swap "who shot me" for "who is marked".
- **Guns on a raider torso:** Scrappy's shotguns, `papyrus/PAX/TorsoVolley.psc`.
- Both stop unless the wearer is the player, so a boss needs that opened up.

## Test first
1. Mark an enemy with Pharos. Can a small script see it, by the keyword or the `ReconTargets` collection? Everything on the player's side depends on this.
2. Can a plain raider wearing one gun fire it at you, and does the damage count as his?
3. Shoot the core of a raider wearing the no-steal core: does it still go, after how many shots, does he climb out, and do the pieces survive the blast?
4. Can a script take ammo from the inventory for each shot, and hold fire at none? (Was: draining a fusion core; dropped for cells, 2026-12-28.)
5. What can be taken from a dead wearer? Expected: the pieces, not the frame. A broken torso would need repair.

## Open
- Does the looted suit fire at once, or only after the tape? What does changing his mods cost?
- Which SPECIAL stat?
- Where does he live?

## Other ways to fire without a hotkey (all proposed, none picked)
- **Favorites button:** a reusable item on the favorites wheel fires the launcher, and a script gives it back. Could unstick the X-01 backpack launcher.
- **Designator:** a held tool; the suit's launchers hit where you shoot. Nexus 99411 works this way *(web)*.
- **Siege stance:** crouch and stay still to shell what you aim at. Clashes with "hold fire while sneaking".
- **Stored swings:** melee hits build a charge that a power attack releases. Would suit the weapon pack's mace or wrench.
- **Drop-off guns:** a small turret or a drone. See [`../future/notes.md`](../future/notes.md).
