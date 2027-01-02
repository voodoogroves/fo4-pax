# The King in Yellow: a suit and a quest, ideas

From the phone, 2026-12-30. **PAX episode 3 (owner, 2026-12-31; episode 2 is Kaiju, Aegis and Mercury). Nothing is built or settled.** The darts, Dunwich, the royal voice lines and Maxson's cape were looked up in the game files on 2026-12-31: **[`lookups.md`](lookups.md)**, which wins over the guesses here. **(owner)** the owner said it or agreed; **(proposed)** the assistant's; *(web)* read on a mod page.

The partner of the black goat ([`../whisperer/black-goat.md`](../whisperer/black-goat.md)). From the old stories of Robert W. Chambers (1895), where a play drives whoever reads it mad.

## The hook (owner)
**Pax started the research, then stopped. TOO CRAZY. DO NOT PURSUE. And of course the player will.**

## The mechanics (chat, 2027-01-01): the current direction
**Wins over the aura, "One job a piece" and the right arm's range further down.** Nothing is built or played. The random aura on its own clock is out: the owner wants more control, so each piece has its own trigger and its own effect. Names are the game's: **Pacify** (Pax dart) stops them fighting, **Incite** (Berserk dart) makes them attack whoever is near, **Command** makes one fight for you, **Mind Cloud** makes them lose you, **Lock Joint** paralyzes, **Endangerol** takes 25% off damage resistance.

| Piece | You do | Effect | Whose |
|---|---|---|---|
| Helmet | Kill | **Fear:** enemies near the dead run | Owner |
| Torso | Drop to low health | **Mind Cloud:** everyone near loses you | Owner |
| Left arm | Block | **Pacify** the attacker | Owner |
| Right arm | Bash | **Stagger;** Lock Joint on that one enemy, about 4 s, is penciled in and may be too strong. Play decides | Owner |
| Left leg | Nothing | **Poise:** a better chance to pacify out of combat (owner); 40% to 60% (proposed) | Owner |
| Right leg | Stand still in a fight | **Hold Court** (name proposed): enemies close by are weakened, Endangerol | Owner's aura, effect agreed |

- **Slots as on the PAX 2 suits (owner):** the effect above is locked, the regular slot is the player's. AP back while standing still, as planned for Aegis and Mercury, starts in the right leg's regular slot (proposed).
- **How strong (owner):** taking an enemy out of the fight is about half of making one switch sides; paralyzing is strong too. So Command, Incite and Lock Joint hit one enemy and cost AP; the others may hit a group (proposed).
- **Needs Chemist and Intimidation (owner),** unlike the other suits. The crafting screen shows two perks at most, so they replace Armorer and Science. Proposed: Chemist on the rod and its barrels, Intimidation (rank 2, where Incite starts) on the crown, mask and cloak.
- **The rod has all the effects; Berserk and Command are the most useful,** as the suit has neither (owner). Seven barrels: Berserk, Command, Pax, Yellow Belly, Lock Joint, Mind Cloud, Endangerol. All seven have a place on the trail since 2027-01-01 ("Each step matches a piece of the suit"). Command needs our own dart; Berserk's strength of 10 may be a level cap ([`lookups.md`](lookups.md), 1).
- **AP:** a block costs none (`fActionPointsBlockBase` is 0, read). A plain bash probably costs none, not checked. Ours can (Aegis: about 15). A gun cannot block, so with the rod out the left arm does nothing.
- **Overlap, accepted for now:** fear on a kill is also Pack Pouncer's helmet.
- **Dropped:** everyone turning on one enemy you pick (owner). Left off the suit: Incite, because Intimidation already gives it (owner), and Command (proposed; the same perk's rank 3).
- **Robots** are immune to most of it: a stagger instead (proposed). Robotics Expert has a frenzy of its own for robots (`002495DA`), not looked into.

**From the game files, 2027-01-01 (read):** Mind Cloud `00058AF5` is three effects: calm for 1 s (`0017E8F8`, strength 999), then deaf (`0017E8FB`) and blind (`0017E8F9`), 100 each for 30 s. All skip the poison-immune. Endangerol `00058AF2`: 0.75 for 120 s. The DLCs add no new syringes.

**Test first, no suit needed (replaces the five-pulse aura test):**
1. Pacify on a block: does it hold when you or a companion hits them?
2. Mind Cloud on a group in the middle of a fight: do they lose you?
3. Hold Court: does it start and stop cleanly as you stand and move?

## The suit
- **Fear, frenzy and stagger, all of it, of everything (owner).** He is a late suit, so he can be crazier (owner).
- **[Replaced 2027-01-01 by "The mechanics" above, down to "Leaning gun"; kept for the ideas.]** **An aura like Tesla coils, but it cycles through syringer effects (owner).** Replaces the three acts.
  - **Mind control is on the list (owner).**
  - **Random; a longer time between pulses, not every second; only in combat (owner).**
  - **The aura may change color to show what is next (owner, "possibly").**
  - **It runs on its own clock (owner);** no bash to set it off.
- **The pulses (proposed):**

| Color | Effect | What happens |
|---|---|---|
| Pale white | Stare, like the Pax dart | They stop and lower their weapons |
| Sickly green | Fear, like Yellow Belly | They run |
| Red | Frenzy, like Berserk | They attack each other |
| Violet | Collapse, like Lock Joint | They drop where they stand |
| Bright gold | Mind control | One enemy fights for you until the next pulse |

- **Rules (proposed):** about 20 s apart; the next one is picked right after each pulse, so the color is true; never the same twice in a row; effects of about 5 s, except mind control; each pulse catches some, not all; enemies only, so settlers and companions are safe; it skips anyone you have pacified. Screen edges take the color, with a different whisper for each, because you barely see your own aura.
- **Leaning gun (owner),** because pacify and intimidate need one: Intimidation wants a ranged weapon aimed at a human below your level *(web)*. The perk stays optional (proposed).
- **[Replaced 2027-01-01, see "The mechanics".]** **One job a piece (proposed):** helmet runs the clock and shows the next color; torso sets off all five when you are nearly dead; left arm, the generic faster reload (owner, 2026-12-31: fine with the new syringer); right arm, command (below); legs, maddened enemies lose track of you.
- **The price (proposed):** thin armor, no damage bonus.
- **Look (proposed):** a blank pale mask, a tall ragged crown, tattered yellow cloth over gray stone armor, the Sign at the chest.

### He is the Charisma suit (owner)
- **[The aura is out, 2027-01-01.]** **The aura is madness, the arm is command, the rod is choice** (proposed wording). The aura stays as it is: nothing makes the madness last longer (owner).
- **The rod stays a syringer, not a mind control gun,** because the syringer is the inspiration (owner). It also gives his other commands (owner).
- **[Now Poise, on the left leg, 2027-01-01.]** **Right arm (owner's idea): the pacify chance and range the Whisperer once had,** plus a boost to the level limit. Free to use: the Black Goat gave up its +10. It does nothing without the perk (Intimidation, Charisma 10; Wasteland Whisperer, 9). Numbers proposed:

| | Normal | King | State |
|---|---|---|---|
| Chance (`holdupPacifyChanceGlobal`) | 40% | 60% | A flat roll, so the number is the chance. Method played on the Whisperer (40 to 50 and back) |
| Pacify range (`holdupDistanceGlobal`) | 1600, about 23 m | 2400, about 35 m | **Built and tried once, 2026-12-16: the prompt's edge did not follow, and range was dropped.** That test may have been invalid (the globals had drifted), and Perfect Pacify does set this global to 3200. Worth one clean retest. Raise the break distance (3000) too |
| Incite range (`holdupInciteDistanceGlobal`) | 600, about 9 m | 1400, about 20 m | The same |
| Level | Below yours | Up to 10 above | Needs a test |

- **The level limit** is a condition in the perk itself (`LevelMinusPCLevel < 0`), not a setting. To raise it: a hidden copy of the perk with a looser limit, for those who own the real one, that answers only for enemies the real one refuses. The perk's script only casts the pacify spell on the target, which should make a copy easier (read, not tried). Risk: the prompt may show twice. If it fails, the rod's raised limits cover it. How the vanilla perks work: [`../whisperer/notes.md`](../whisperer/notes.md), "How pacify and incite work" and the "Spike 2" parts, which are newer.
- Pacify Overhaul ignores the chance bonus ([`../compatibility.md`](../compatibility.md)).
- **Material: it should reflect Charisma (owner).** Proposed: our own, like the Black Goat's Nightfall: **+3 Charisma, all six pieces on** (0.5 a piece). It takes the place of a Charisma bonus on the crown, so it is not counted twice. The game's own Charisma paints give +1, and Bulwark has one of them (Minuteman). Name: **Carcosan Stone** (agreed 2026-12-31).
- A Charisma bonus does not unlock perks, and **Charisma does not change the pacify chance** (read from the game's script, 2026-12-16). It helps speech and prices.

### No core, and a mask that never breaks (owner's idea, agreed 2026-12-31: "appropriately creepy")
- **Nothing powers him.** No fusion core drain, and if we can, no core needed. Where the core goes there is only smooth stone (proposed).
  - **Never drains, likely:** the wearer's own drain rate, `PABatteryDamageRate` `0015A8B2`, at 0 while he is worn and put back after. Players report that 0 by console stops the drain *(web)*. It is on the player, not a global setting. Untested by us; check the jet pack, sprinting, VATS and getting hit.
  - **Not needed, harder:** with no drain the suit still wants a core in it *(web, one mod's page)*. To try: he carries a hidden one of his own. It must not be possible to pull it out and sell it again and again. Companions already need none *(web)*.
- **All six pieces at A, never breaking (owner's pick, 2026-12-31, knowing it is a stretch and may not work).** He is stone and does not dent, but every hit gets through to you. You never repair him; the only thing that wears out is you. **If it fails: only the mask (the helmet) never breaks,** and the rest cracks and falls away as usual.
  - **For the mask alone:** very high health on that piece, the way Scrappy and Aegis have extra. It still wears, too slowly to matter. No true per-piece switch was found.
  - **For the whole suit:** `PowerArmorPreventArmorDamageKeyword` `001EDF43`, which Paladin Danse has, stops wear on the whole suit. A script may be able to add it to the player while he is worn, and take it off after; untested, so test it first.
- **If a piece does not break, leave it at A (owner).** Read as the lining: the weakest level, A, and not F. So it protects little but never goes.

### He does not mix (owner's idea, 2027-01-02: "I'd maybe love")

Mixing his pieces with others would probably be fine, but he could refuse: a "will not work mixed", and the suit **dumps you out**.
- Proposed: a script on his pieces looks when you get in; with a stranger's piece on the frame, you hear the line and are put out again.
- **Better than a message (owner): a voice line from Nate or Nora,** "that won't work" or similar. Proposed: the one you do not play as, as below under "He follows you", so the suit seems to answer in your lost spouse's voice; the plain choice is the player's own voice.
- To find: a recorded line that fits, in both voices. Playing a base game line from a script is still an open question for this whole suit. If it fails: a short text message.
- To check: whether `SwitchToPowerArmor(None)` puts the player out cleanly, in a fight and in tight places. Bare spots on the frame: refuse those too, or not?

### Helmet
- **Newer, and it wins over the proposals here: [`crown.md`](crown.md)** (owner, 2026-12-31). The head is the Disciples' heavy hood in yellow with a blank face of pale enamel plates; the crown is mixed iron spikes on an oval hoop. Pictures only so far, nothing built.
- **It has to be able to wear a crown and a mask; if the helmet needs changing for that, we change it (owner).**
- Proposed: a trimmed T-60 helmet. The crown is the Sign: two tall spires behind, two short ones in front, slightly wider. The mask covers the whole front, snout and lamp too: smooth, pale, dark eye holes, no mouth. Check the first-person view.

### Glow in the cracks
- **Newer, and it wins over the lines below (owner, 2027-01-01): always gold to start,** seen in the game and "amazing". Maybe a brief flash of another color when that color is triggered. The changing aura is out ("The mechanics"), so the next-color lines below no longer apply. State: [`handoff.md`](handoff.md).
- **Yes, if we can (owner).** Proposed: gray stone until a fight starts, then the cracks glow in the color that is coming next.
- A glow limited to chosen parts by a glow map worked on the Assaultron suit; as cracks on power armor it is untried ([`../whisperer/notes.md`](../whisperer/notes.md), "Glowing cracks"). It does not light its surroundings.
- **Test early: changing its color during a fight.** If that fails, the cracks keep one color, and the screen edges and whispers tell what is next.

### The light
- **A light all around him like Pharos's, less warm and more baleful (owner). It casts strange shadows, and maybe sits inside the crown (owner).**
- Proposed: a sour, greenish yellow, dimmer than Pharos, with a slow, uneven flicker. It keeps one color; only the cracks change.
- **Shadows, painted (proposed; real ones are below):** the game's headlamp light casts none as it is set (`../juggernaut/handoff.md`, "The lamp"), so paint them into the light: a light's mask picture (gobo) with the long shadows of the crown's four spires. An all-round light's picture is laid out in two halves ([`../pharos/notes.md`](../pharos/notes.md), "No flashlight mask"). Painted shadows can be wrong on purpose: five spires instead of four, or an empty chair. They turn with him; they do not react to walls and people as real ones do. Untried.
- **The price:** with Pharos's light on, enemies find you near instantly (played). So the light can be turned off to sneak; it works against his legs, which make enemies lose track of you.

### Strange shadows (owner's idea)
**Lights that do cast shadows: you cast two, or there are a bunch of sticks or a crown shape; on a random timer, so not all the time (owner).**
- **Real shadows are possible:** a small mod only adds a shadow flag to the Pip-Boy light and the headlamps, power armor too. Its page calls all-round shadows a bit glitchy, mostly in third person, and spotlight ones far cleaner *(web)*: https://www.nexusmods.com/fallout4/mods/281
- **The lean (proposed, agreed 2026-12-31): a hidden light now and then.** It appears low behind the wearer for about 5 s and is gone. It stays where it appeared: a light that follows the player by script was tried on Pharos and rejected.
  - A second you, pointing the wrong way: a real shadow.
  - A giant crown up the wall: the same light, lower.
  - Sticks, or an empty chair: a picture in the light, since nothing real casts it.
- Every 3 to 8 minutes, out of combat, indoors or at night.
- To test: the cost on the Deck; whether the crown's own spires throw shadows from a light inside it.

**To test:** see "The mechanics"; also the darts' level limits ([`lookups.md`](lookups.md), 1).

## The rod: his syringer
- **A new weapon that works like Fallout 76's: the dart type is set on the gun, so reloads are just reloads (owner).** Level limits raised (owner). Slow reload is fine (owner).
- **All the effects, seven barrels, since 2027-01-01** (see "The mechanics").
- In 76 the barrel sets it, and the gun fires plain syringes *(web)*. Proposed: five barrels, one for each color, found along the trail. The base game's syringer is left alone.
- **The generic faster reload is fine for it (owner).** Built and played on Scrappy (15%) and Pharos (25%), on the harpoon gun too, so a one-shot gun should be no problem. Try it on the rod once there is one. The wikis say Quick Hands can lose its speed bonus on getting in or out of power armor until the weapon is equipped again *(web)*; ours uses the same effect, so **check Scrappy and Pharos for it.**

### The simplest plan (owner, 2027-01-01, if the tests below hold)
**A skin on a normal syringer, with a spiked barrel and a spooky stock. Then you learn other darts and load them (owner).** It wins over the pipe revolver base and the seven barrels where they differ; those stay as the other option.

- **Made of parts (proposed):** a new barrel and a new stock for the base game's syringer, which has both slots, so there may be no new gun to make. You find a normal syringer at the hospital and turn it into the rod at a bench. If parts alone do not do it, a copy of the syringer.
- **The muzzle (owner):** two long spikes and two short, arranged like a crown, with wire around the barrel. It is the Sign. Teeth, horns, antlers or nails (the spikes, resized).
  - Proposed: the long pair below the barrel and the short pair above, slightly wider, so the view is clear when you aim; all leaning out a little. A scrap of yellow cloth under the wire.
- **The stock (owner):** antler or bone. Proposed: one family each, antler on the stock and teeth along the barrel, nails for a crude first version.
- **The wrap (owner): yellow cloth, the way snipers wrap a rifle.** Proposed: tight, uneven strips around the barrel behind the spikes and the thin part of the stock, one short stiff tail. It is part of the model and does not move. It hides the syringer and the joins. Leave the loading place, the sights and the glass bare. The first step is only a wrapped plain stock. Pax: "Wrapped the grip. It was cold."

**Two ways to load (owner); the first is the lean, not settled:**

| | Load each dart | Generic darts, the receiver sets the effect |
|---|---|---|
| Changing the shot in a fight | Yes | Only with a second rod |
| Speed | Slow | Fast |
| What holds it back | Each dart costs something to make | Needs a limit, such as AP |
| On the trail | You learn better darts | You find receivers |
| Glass reservoir of glowing liquid, its glow a little different for each shot (owner) | One color, gold like his cracks (proposed) | Easy, one for each receiver |

**Check first, on the Deck:**
1. Normal syringer, two kinds of dart, in a fight: does tapping reload open the Pip-Boy and stop time, so you can pick (owner thinks so)? Players do say tapping reload changes the dart *(web)*.
2. Do our own darts show in that list? Does a copy of the syringer open it too?
3. Can a new barrel and stock go on the base syringer without changing its own record?
4. The bash: can our barrel count as a bayonet, and is that a stab? The syringer may have no muzzle slot, so the spikes would be part of the barrel. If it is not a stab, you hit with the stock.

### What it looks like, and how it is held (chat, 2027-01-01)
Nothing is modeled or tested. Looks and grip only; what it does is above.

- **Base, before the simplest plan above: the pipe revolver, with some pneumatics, extra tubes and pipes, on a wood and antler frame (owner, leaning).**
- **One weapon, two forms (owner's idea, from the pipe guns):** a grip makes a pipe gun a pistol, a stock makes it a rifle. Same barrels, swapped at the bench. Both are guns, so Intimidation works with both.

| | Scepter (grip) | Staff (stock) |
|---|---|---|
| Shape (proposed) | The shaft is the grip: it runs up through the fist and a little below it | Long and level |
| Bash | The pistol's chop down, like a mace | The rifle's twist and hit with the butt: a mess of antlers on the outside of the stock (owner) |

- **Head: an antler crown on top, for the scepter and the staff (owner).** Proposed: the four-point Sign; you aim between its two tall points.
- **Spike: if a bayonet makes the bash a stab, the bayonet is the spike at the end (owner).** Proposed: at the front, where the dart comes out, since a stab goes forward; a spike at the bottom of the shaft would not touch anyone.
- **Keep clear (proposed):** antlers on the outside and back of the stock only, as the inside is at the shoulder and would show in first person. A thin, even shaft, not far below the fist.
- **Turned down for now:** a melee staff. It could block, so the left arm would work, but it cannot fire or intimidate.

**Free test, nothing to build. In power armor, with a pipe revolver:** bash with a grip, with a stock, and with each plus a bayonet (chop, twist or stab?), in first and third person; then watch the reload. The same for a pipe bolt-action and the base syringer, to compare. What the bashes look like is from the owner and from memory, not read in the files.

**Then the cheapest mock-up:** a plain stick on a pistol in the suit. Does the fist sit right on an upright shaft?

**Syringer and scepter mods to learn from** *(web)*. Study how they work; ask the author before using any of their files.

| Mod | What to learn |
|---|---|
| [Pistol grips for the syringer](https://www.nexusmods.com/fallout4/mods/22762) | The three pipe grips fit it, so a syringer can be a pistol |
| [Pipe bolt-action stocks for the syringer](https://www.nexusmods.com/fallout4/mods/96055) | Full, Comfort, Skeletal and Sniper stocks carry over |
| [A syringer renaming mod](https://www.nexusmods.com/fallout4/mods/34248) | Names it Syringer Pistol or Syringer Rifle by its form |
| [Makeshift Air Dart Rifle](https://www.nexusmods.com/fallout4/mods/61943) | A syringer alternative with its own frames; names S.R.O. - Syringer Overhaul as the fuller rework (no link yet) |
| [Alien Sceptre Replica](https://www.nexusmods.com/fallout4/mods/37383) | A scepter that is a pistol, with Pax and Frenzy shots set by a mod. Its thick, uneven handle clips the hand, and the body when walking in first person |

## The quest: "Do Not Pursue" (proposed)
- The notes are warnings, not hints, and each one gives away the next place by accident.
- The objectives argue: "Stop." "Leave it alone." "(Optional) Go home." "Fine."
- The tape: Pax never recorded a second act, and there is one on it.
- **A real way out:** at each item you can make it, or "give up; this is crazy" (owner). The last choice is at the throne (owner). Giving up ends the quest with a thank-you, and you keep the rod and every barrel found so far (proposed), so walking away is a real choice.
- **The last objective is "Oops."** (the owner's word)
- The place is now a chapel, not a ruined theater (see the trail). Apart from War and Peace: that story is three suits and three answers.
- For Pax: there they cannot choose; here they chose, at once, and were right.

## Pax's side of it
- **Pax is experimenting with non-lethal options (owner),** inspired by their work on the Black Goat and by finding HalluciGen. **Then they question it, and give up (owner).**
- **Being a synth protected Pax, but also made it hard for Pax to understand (owner, "maybe").**
- **The rule (proposed):** everyone who looks sees someone they lost. Pax lost no one, so Pax sees only a mask, or a chair. Never explained: it hints at the secret.
- **Pax's notes (proposed words):**
  - "Tested on myself. No effect. Possibly broken."
  - "Fourth helper gone. All four drew the same symbol. I've measured it. It's only a symbol."
  - "Everyone sees something when they look at it. I see a mask. Why do I only see a mask?"
  - "They all say there's someone in the chair. I've looked for hours. It's a chair."

## The regalia (owner's idea)
**Pax crafts a crown, a mask, a cloak, the rod, maybe something else; the player can choose to make them too. At the end the items, except the rod, are gone: you have manifested the King's armor (owner).**

| Item | Becomes (proposed) |
|---|---|
| Crown and mask | The helmet |
| Cloak | The torso |
| The Yellow Sign, as the cloak's clasp (the "something else") | Hold Court (proposed; it was the old aura) |
| The rod | Stays in your hand |

### The Yellow Sign
- Chambers never drew it. He gives only a clasp of black onyx with a symbol in gold that belongs to no human script *(web)*.
- **Do not use the well-known three-armed swirl:** it is from the Call of Cthulhu game (Kevin Ross, 1989), and Chaosium says it needs their permission *(web)*. Draw our own.
- **Ours (owner): four points.** Two large ones at the back, two shorter ones at the front, slightly wider than the back. Two or three bars join the tall ones, one or two the short ones. Simple line art; made with sticks, bones or metal spikes. A crown first, then an empty chair. Pax: "It's a chair."
- **Picked (owner, 2026-12-31): metal spikes on the armor, sticks and bone for the crown made by hand: [`crown.md`](crown.md).** The next line is from before that.
- **Sketches: [`sign.svg`](sign.svg).** Number 1, the plain one, where it is drawn or scratched; the real thing is **3 (sticks and bone) or 4 (metal spikes), not picked yet** (owner, not set either way; to be seen on the Deck). Proposed: bone when you make it, metal on the finished armor. Number 2 was turned down.
- **Proposed:** the throne has the same shape at full size, so the Sign was a drawing of the throne all along. The plain mark is scratched at the asylum, on a note at Nahant Chapel, and faintly on Lonely Chapel's door.

### The cloak (owner)
- **Maxson's, in yellow instead of red, with the Brotherhood medallion made black with the gold four-pointed Sign.** Read as the unused cape in the game's files (under "Cloth"), not his battlecoat; the owner has not said otherwise.
- **Two steps:** first made with no symbol, in dusty yellow or whatever our cloth color will be. Then the Sign is put on it.
- To check: whether the medallion is painted on the cape or a piece of its own. The cape clips through most clothes *(web)*.

### Yellow cloth or yellow armor
- **If the cloth is yellow, the suit is draped in cloth. If the cloth and cape are just burlap or cotton, the armor is yellow (owner).**
- **Going with yellow cloth over ash gray armor (agreed 2026-12-31), with a stone texture (owner likes it):** a statue in an old chapel. White would hide the mask, the one pale thing on him; yellow would swallow the cloth. Yellow armor with a few burlap rags is the backup, if the tabard test looks bad.
- **Stone (proposed):** worn, with fine cracks and dust in the hollows, not shiny. Look for a statue or old stone texture in the game's own files first. Keep it apart from Pharos, who is a bronze statue.

## A recipe at every step (owner's idea; the table is proposed, agreed 2026-12-31)
**Pax was looking into syringers and got sucked into the King (owner).** Each stop gives something useful, and something better left alone.

### Each step matches a piece of the suit (owner's idea, 2027-01-01)
**The suit's effects line up with the new darts. A step whose effect is a duplicate, or blank, takes an advanced dart that has no match, or a syringer upgrade. The bash arm's step is also the one that puts the spiked muzzle on (owner).** The order below is proposed. It wins over the older table under it.

| Stop | Dart you learn | Syringer upgrade | The King | The piece it hints at |
|---|---|---|---|---|
| HalluciGen | **Endangerol** | None: no gun yet | Nothing yet | Right leg: stand still, Hold Court |
| Medford Memorial | **Pax** | The syringer itself, then the yellow wrap | A strange patient file | Left arm: block, Pacify |
| Parsons Asylum | **Yellow Belly** | The antler stock | The mask | Helmet: kill, Fear |
| Dunwich Borers | **Lock Joint** | **The spiked muzzle** | The crown | Right arm: bash, Stagger and maybe Lock Joint |
| Nahant Chapel | **Mind Cloud,** then **Command** (no match) | None | The cloak | Torso: low health, Mind Cloud. Left leg: Poise, which repeats Pacify, so it takes Command |
| Lonely Chapel | **Berserk** (no match on the suit), before you go in | None | The Sign, then the throne | None |

- Seven darts, six pieces, each used once. Each dart does by hand what the suit later does by itself.
- Crown and muzzle come from the same strange metal at Dunwich (proposed).
- Command stays at Nahant, because it is what makes Pax quit.
- **Berserk is last and Endangerol first (owner, 2027-01-01).** His reasons: two things cause berserk, HalluciGen and Fever Blossom; the chapel is near Nuka-World, where you can farm the blossoms; and the darts are 1 for 1: one ingredient, one dart.
  - **One Fever Blossom makes one Berserk dart (owner). Not HalluciGen's gas: it does not respawn.** The blossom is from Nuka-World, so the dart needs that DLC. To check: that the blossoms grow back.
  - Proposed story: HalluciGen's reports show the frenzy as the failure. At the chapel, the last recipe is that same failure, made on purpose. Pax never got that far; the recipe is Castaigne's.
  - Endangerol is Pax's first try, and wrong: it makes people easier to hurt. Pax (proposed words): "Opposite of the point. Start over."

**The older table (barrels and colors):**

| Stop | Useful: a barrel for the rod | Crazy: the King |
|---|---|---|
| HalluciGen | Red, frenzy: the gas that went wrong | Nothing yet |
| Medford Memorial | The rod itself, and white, stare: it works | A strange patient file |
| Parsons Asylum | Green, fear | The mask |
| Dunwich Borers | Violet, collapse | The crown |
| Nahant Chapel | Gold, mind control | The cloak, then the Sign |
| Lonely Chapel | Nothing left to learn | The throne |

- Pax has what they wanted at the second stop, and keeps going. By gold it is not calming anyone, it is control; that is when Pax quits.
- By the time you wear him, you know what most of his effects do.
- Pax's note with the white barrel (proposed words): "It works. Nobody hurt. I could stop here."

## Carcosa (owner's idea; the details are proposed, agreed 2026-12-31)
**Carcosa is part of the quest, as a person's or a place's name (owner):** an inmate's scribbles say a recipe was found in Carcosa, or the doctor was from there. Nobody agrees on what it is, and Pax keeps trying to pin it down.

| Stop | What it says | What Pax thinks |
|---|---|---|
| Medford Memorial | Patient file: "Transferred to Parsons. Home address: Carcosa." | A town |
| Parsons Asylum | "Learned this in Carcosa." | A school, or a lab |
| Dunwich Borers | A crate stamped "Carcosa" | A company |
| Nahant Chapel | "Dr. Carcosa says it's nearly time." | A person |
| Lonely Chapel | "You're here." | Pax never saw this one |

- Pax's note: "Checked every map I have. No Carcosa. Checked the phone book. Checked the maps again."
- **The payoff:** as the last vision starts, the game's own message says "Carcosa discovered". Afterwards there is no marker on the map. To test: showing it without a real map marker; if not, a plain message.
- **The inmate is Hildred Castaigne, his doctor is Dr. Archer:** names from Chambers's own book (1895, free to use), where Castaigne reads the play, believes he will be king, and ends in an asylum. The scribbles are signed "H. Castaigne".
- **Pax takes him for the doctor,** and praises "Dr. Castaigne's brilliant work" until Nahant: "Found Dr. Castaigne's file. He wasn't the doctor." That is when Pax quits.

## The trail (order proposed; the hospital, asylum and scribbles are the owner's)
Places are from wikis and general knowledge, not checked in the game.
1. **HalluciGen, Inc.:** a riot gas meant to pacify; the test subjects went into a frenzy and killed each other *(web)*. Pax wants to do it right.
2. **A hospital where you can find a normal syringer (owner).** Proposed: Medford Memorial, by the operating theater *(web)*; it is locked, and full of super mutants. Pax reads something there that leads to the asylum.
3. **Parsons State Insane Asylum:** scribbled writing. Pax does not know the writer was an inmate (owner). The inside is locked until the last Cabot quest *(web)*, so put it in the yard behind (proposed); there are guards.
4. **Dunwich Borers (proposed):** where the scribbles lead; the strange yellow metal for the crown. The altar is under water, and a suit sinks there with no way out *(web)*, so keep our things somewhere dry.
5. **Nahant Chapel (proposed):** the first vision. Pax tests it, asks who wrote the notes, and quits. Near the Aegis barge.
6. **Lonely Chapel,** in the northwest (proposed): the throne. Pax never got this far. Skeletons, brain fungus and a hatch to an army stockpile *(web)*; check what uses it.

- **Set aside from the first version,** good for side notes: the Museum of Witchcraft, Pickman Gallery, the North End Graveyard, Cabot House.
- Also looked at: the Forgotten Church (Glowing Sea), Charles View Amphitheater (a cult, used by a Cabot quest), the Combat Zone (once the Orpheum Theatre), Wildwood Cemetery, Old Granary.
- **A tease (proposed):** a scrap of yellow cloth on Lonely Chapel's door, long before 2.5.

## The visions
**The owner's idea:** you follow the trail and look, there is a cutscene like the ones at Dunwich Borers, and the armor appears behind you. In it, Nate or Nora in prewar dress sits on a throne of bone and scrap wood, wearing a crown. Your spouse or yourself: either, both are spooky (owner). The staging below is proposed.

- **Vision 1, Nahant: your spouse.** Look, flash, the chapel is whole and candlelit. They sit on the throne in clean prewar clothes and the crown, smiling. Flash, an empty chapel. No suit yet: a scrap of yellow cloth and Pax's note.
- **Vision 2, Lonely Chapel: you.** The same throne and candles, but the figure has your build and prewar clothes, and wears everything you made: crown, mask, cloak and clasp. It takes off the crown and holds it out to you. Flash. The throne is empty, and those items are gone from your pack; you turn around, and the King stands in the doorway, open, wearing them. You did not find him, you made him.
- About 10 seconds each. No dialogue, no music. The objective says "Oops." only once you turn around.
- **If one has to go,** keep the second.
- **Open:** if you leave without him, does he turn up at another stop, never moving while you watch? Once or twice at most.

**How (proposed, nothing tried; F4SE looks unnecessary):**
- Two groups of objects, ruined and whole, switched by a trigger's script, with a screen effect for the flash. Look at how Dunwich does it first.
- The suit is there all along, switched off, and switched on during the flash. Simpler than Mercury's recall.
- The throne is base game bones and wood with an ordinary chair hidden inside. One throne, crown, candle set and script, used twice.
- The crown is a small new model, shared with the King's helmet.
- Hold the player still in first person, facing the throne; no moving camera.

**To test first:**
- Does a copy of the spouse keep the face made at the start of a game? If not: a veil or deep shadow. In vision 2 the mask hides the face.
- Is there an animation for holding out the crown? If not, the figure sits still and tilts its head.
- Does the suit switch on cleanly behind the player?

## Afterwards: strange things (owner's idea)
**Other strange things happen in the suit, or with the suit nearby. After you have sat on the throne, something hidden eventually drops notes, scraps of paper, drawings or books around you (owner).** The rest is proposed and not discussed yet.
- **A fixed set, about 12, in order, each once.** One every few game days, near where you wake up or in a room you come back to; never in combat, never while you look. They weigh nothing, and one you leave behind goes away by itself.
- **The handwriting changes:** first H. Castaigne's, then nobody's, and the last ones are yours. "I don't remember writing this."
- **Drawings:** scraps lying face up with the Sign, a chair, a figure with too many shadows.
- **A book:** the play. Act 1 is there from the start. Act 2 is blank, until it is not.
- **The suit nearby:** left alone, he faces another way when you come back; a chair has been set in front of him; a scrap lies at his feet. Settlers and the settlement are never harmed.
- **The last three (agreed 2026-12-31; "nice and weird"). Not from Pax (owner):**
  1. A stranger's note, in a hand you have never seen: "You can take it off now, Your Majesty." Under it, in yours: "I'm not wearing it." (In the old play a stranger is told to unmask, and says he wears no mask.)
  2. Act 2 of the book fills in, every line in your handwriting.
  3. Your spouse's words in your handwriting: **"There you are. I saved you a seat."** The same words for Nate or Nora.
- **Then nothing, ever again,** so it stays a story and not litter. The suit stops moving, and the last chair stays where it is, empty and facing him.
- Why: the mask shows someone you lost, and the chair has been there all along (the Sign, the throne, the drawings). It never says whether they are out there or you wrote it yourself.
- **An off switch** on the master tape, for those who have had enough.
- To test: turning a parked suit while the player is away.

### He follows you, with your spouse's voice: A STRONG MAYBE (owner)
**A maybe, not part of the plan. Do not build it without asking the owner.**
- **The owner's idea:** not unlike the Sentinel, whose abilities are too strange; he just follows you, and uses Nate and Nora voice lines.
- **The voice:** the one you do not play as. Every player line is recorded for both, so theirs are in the game, unheard. Other mods have made a spouse companion from reused player lines *(web)*.
- **Following (proposed): he is just there.** You never see him move: across the street when you come out, by the door when you wake. Moved only while you are not looking. A truly walking suit is possible (the Creation Club Sentinel does it), but players report it goes down fast and sometimes turns hostile *(web)*, and he would have to change back and forth between a suit and a person.
- **When he speaks (proposed):** rarely and quietly, from where he stands, never in a fight, never while you wear him. Ordinary lines: a hello, a worried question, half a thought.
- Playing a base game voice line from a script is the same open question as Codsworth's and Big Brother's.

**What each stretch falls back to:**

| Idea | If it fails |
|---|---|
| All six pieces at A, never breaking | Only the mask, with very high health |
| No core needed | He has a core, but it never drains |
| Following you | He faces another way when you come back |
| The voice | The notes do the talking |

### Who calls you King (owner's idea)
- **"Your Majesty" is the first choice (owner):** nice, and it fits anyone in the suit. Majesty is not among Codsworth's recorded names *(web)*, so:
  - **Written, always (agreed 2026-12-31):** everyone who writes to you starts using it. A scrap at your feet: "Your Majesty dropped this." On your bed in a settlement: "We moved the chair, Your Majesty, as you asked." You never asked.
  - **Not in the very last note:** your spouse would not call you that.
  - **Spoken, if the game has it:** any voice will do, played as a whisper from nowhere. See 3 below; **do that one first.**
  - No AI copy of an actor's voice (proposed, agreed).
- **"Mister King" is the backup,** if no spoken "majesty" turns up.
- **Codsworth says "Mister King" (owner).** King and Queen are both among his recorded names *(web)*: https://fallout.fandom.com/wiki/Codsworth/recognized_names . He seems to be the only one in the game who says the player's name *(web)*.
- Proposed, agreed 2026-12-31: only after the throne, while you wear the suit or he is near it, and only once or twice. He has no idea he did it.
- **Everyone else is silent (proposed, agreed):** settlers stop talking when you walk in wearing him, or turn to face you.
- **For the Deck to check (owner is asking it):**
  1. Codsworth's King and Queen recordings: where the files are, and which title goes in front for a man and for a woman (**answered 2026-12-31:** "Mister" or "Miss", with either name).
  2. Making him say one when it is not the player's own name. The game picks it from the name typed at the start. Playing a base game voice file from a script is the same open question as Big Brother's lines ([`../sets/notes.md`](../sets/notes.md), "Disguise voice lines").
  3. Search the game's dialogue text for "my king", "my queen", "my lord", "my lady" and "majesty", said to the player. A web search found none in Fallout 4.
  4. Quieting settlers' small talk and turning them to face the player, only while the suit is on, and undone cleanly after.
- Game audio is never committed.

## A line to plant in 1.0
On the terminal at Pax's Place, with no explanation:

> PROJECT: YELLOW. Status: STOPPED. TOO CRAZY. DO NOT PURSUE.

- The owner likes it as a dead end and a hint (2026-12-31). Not in `../tapes/text.md`, whose words the owner is writing.
- To check: the terminal there is a base game one (`000F616A` in `build/paxsplace.py`). It may need a terminal of our own to hold our words.

## Cloth: tabards and cloaks to look at (owner's idea)
- **Moving cloth is probably out:** two mods say power armor takes no cloth physics from a crafted part, so their capes are tied by hand to the armor's own bones *(web)*. That is also how the Whisperer's drapes are made.
- **Strength in Steel, Brotherhood T60 Overhaul** (owner's find; *(web)*, not opened): the closest to what he needs. Tabards, a cloth sash, a cape on the back, a hood. https://www.nexusmods.com/fallout4/mods/99283
  - **Look at, if installed:** which bones the tabard and back cape are tied to; whether the hood is part of the helmet; crouch, sprint, getting in and out; first person.
  - **First person:** pieces float there; a separate mod fixes it for this one and for Flag Capes V2: https://www.nexusmods.com/fallout4/mods/110715 . So check first person from the start.
  - **Its models are not ours to use** without asking the author, PrincessAries (from a patch's page; the mod's own permissions were not seen in full).
  - **Frame (proposed; asked again 2026-12-31, still the lean):** a T-60. Broad shoulders for cloth to hang from, big flat plates that can pass for carved blocks, the cape and tabard mods to learn from are made for it, and only Bulwark and Berserker use it. The runner-up is a T-51, rounder and more like a sculpture, but four suits have it and one of them is Pharos.
- **Power Armor Flag Capes V2** *(web)*: capes for the left and right arms of every vanilla frame, in the arm's Misc slot. Its page says they go rigid and lift when the suit is opened. https://www.nexusmods.com/fallout4/mods/101931 . The first version was left arm only, because each frame needs its own weights: https://www.nexusmods.com/fallout4/mods/86169
- **T-60 Shoulder Cape,** right arm version *(web)*: https://www.nexusmods.com/fallout4/mods/71589
- **A cape model in the base game's own files,** which a modder thinks is unused *(web)*: https://www.nexusmods.com/fallout4/mods/3629 . Textures under `Armor/KnightUnderArmor`. Ours to use, unlike the mods' models.
- Learn how they behave; make our own models.
- **From the Whisperer** ([`../whisperer/notes.md`](../whisperer/notes.md)): its hood was tried many ways and parked, and vines tied to the wrong bone moved with the hips. Hang cloth from the shoulders, back and waist, tied to the chest and spine.
- **To try first (proposed):** one tattered yellow tabard, front and back, on a plain suit: walk, crouch, sprint, get in and out, and look in first person.
