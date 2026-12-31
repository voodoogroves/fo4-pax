# The King in Yellow: a suit and a quest, ideas

From the phone, 2026-12-30. **For 2.5 or 3.0 (owner). Nothing is built, checked or settled.** **(owner)** the owner said it or agreed; **(proposed)** the assistant's; *(web)* read on a mod page.

The partner of the black goat ([`../whisperer/black-goat.md`](../whisperer/black-goat.md)). From the old stories of Robert W. Chambers (1895), where a play drives whoever reads it mad.

## The hook (owner)
**Pax started the research, then stopped. TOO CRAZY. DO NOT PURSUE. And of course the player will.**

## The suit
- **Fear, frenzy and stagger, all of it, of everything (owner).** He is a late suit, so he can be crazier (owner).
- **How (proposed):** the fight is a play, and it gets worse. Act 1, at the start: enemies stagger. Act 2, about 15 s in: each breaks its own way, one runs, one attacks its friends, one stands and stares. Act 3, about 30 s in or when you are nearly dead: everything, on everyone, once; then it starts over.
- **Parts we have:** Pack Pouncer's fear, the Whisperer's frenzy, the staggers of Aegis and Pharos. New: a script that deals them out and keeps time. At most about 10 people at once.
- **The price (proposed):** thin armor, no damage bonus, and your own screen goes yellow and sways by Act 3.
- **One job a piece (proposed, not discussed yet):** helmet runs the acts; torso jumps to Act 3 at low health; left arm, a bash skips to the next act; right arm, a kill in Act 3 makes it last longer; legs, enemies who stare or run lose track of you.
- **Open:** does it reach friends? Proposed: they may stagger and run, never frenzy, because that could wreck a settlement or a save.
- **Look (proposed):** a blank pale mask, a tall ragged crown, tattered yellow cloth over plain dark armor.

## The quest: "Do Not Pursue" (proposed)
- The notes are warnings, not hints, and each one gives away the next place by accident.
- The objectives argue: "Stop." "Leave it alone." "(Optional) Go home." "Fine."
- The tape: Pax never recorded a second act, and there is one on it.
- **A real way out:** burn the notes, and the quest is done, with a thank-you and something small. The choice comes on the steps of the last chapel, before you look. Once you have looked, he is yours.
- The place is now a chapel, not a ruined theater (see the trail). Apart from War and Peace: that story is three suits and three answers.
- For Pax: there they cannot choose; here they chose, at once, and were right.

## The mask and Pax
- **Pax makes or finds a mask (owner)** while visiting places tied to rituals, witchcraft and the occult, looking for spooky things. It gets out of control, and Pax abandons it somewhere (owner). Proposed: finds, not makes.
- **Being a synth protected Pax, but also made it hard for Pax to understand (owner, "maybe").**
- **The mask's rule (proposed):** everyone who looks sees someone they lost. Pax lost no one, so Pax sees only a mask. Never explained: it hints at the secret.
- **Pax's notes (proposed words):**
  - "Tested on myself. No effect. Possibly broken."
  - "Fourth helper gone. All four drew the same symbol. I've measured it. It's only a symbol."
  - "Everyone sees something when they look at it. I see a mask. Why do I only see a mask?"
  - The last one, at Lonely Chapel: "They all say there's someone in the chair. I've looked for hours. It's a chair."

## The trail (proposed; the owner agreed to save it)
Places are from wikis and general knowledge, not checked in the game.
1. **Museum of Witchcraft:** Pax goes looking for costume ideas; all of it is fake. A quest with a deathclaw lives there.
2. **Pickman Gallery, the North End Graveyard, Cabot House:** close together *(web)*. The helpers start acting strangely, and there is one fresh grave.
3. **Dunwich Borers:** Pax finds the mask. Its altar is under water, and a suit sinks there with no way out *(web)*, so put our note somewhere dry.
4. **Nahant Chapel:** Pax's last test, and the first vision. Balconies and a steeple *(web)*; near the Aegis barge.
5. **Lonely Chapel,** in the northwest: where Pax left it. The second vision, and the suit. Skeletons, brain fungus and a hatch to an army stockpile *(web)*; check what uses it.

- Also looked at: the Forgotten Church (Glowing Sea), Charles View Amphitheater (a cult, used by a Cabot quest), the Combat Zone (once the Orpheum Theatre), Wildwood Cemetery, Old Granary.
- **A tease (proposed):** a scrap of yellow cloth on Lonely Chapel's door, long before 2.5.

## The visions
**The owner's idea:** you follow the trail and look, there is a cutscene like the ones at Dunwich Borers, and the armor appears behind you. In it, Nate or Nora in prewar dress sits on a throne of bone and scrap wood, wearing a crown. Your spouse or yourself: either, both are spooky (owner). The staging below is proposed.

- **Vision 1, Nahant: your spouse.** Look, flash, the chapel is whole and candlelit. They sit on the throne in clean prewar clothes and the crown, smiling. Flash, an empty chapel. No suit yet: a scrap of yellow cloth and Pax's note.
- **Vision 2, Lonely Chapel: you.** The same throne and candles, but the figure has your build, prewar clothes and the pale mask. It takes off the crown and holds it out to you. Flash. The throne is empty; you turn around, and the King stands in the doorway, open.
- About 10 seconds each. No dialogue, no music. The objective says "Fine." only once you turn around.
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

## A line to plant in 1.0
On the terminal at Pax's Place, with no explanation:

> PROJECT: YELLOW. Status: STOPPED. TOO CRAZY. DO NOT PURSUE.

- The owner said yes to noting it. Not in `../tapes/text.md`, whose words the owner is writing.
- To check: the terminal there is a base game one (`000F616A` in `build/paxsplace.py`). It may need a terminal of our own to hold our words.

## Cloth: tabards and cloaks to look at (owner's idea)
- **Moving cloth is probably out:** two mods say power armor takes no cloth physics from a crafted part, so their capes are tied by hand to the armor's own bones *(web)*. That is also how the Whisperer's drapes are made.
- **Strength in Steel, Brotherhood T60 Overhaul** (owner's find; *(web)*, not opened): the closest to what he needs. Tabards, a cloth sash, a cape on the back, a hood. https://www.nexusmods.com/fallout4/mods/99283
  - **Look at, if installed:** which bones the tabard and back cape are tied to; whether the hood is part of the helmet; crouch, sprint, getting in and out; first person.
  - **First person:** pieces float there; a separate mod fixes it for this one and for Flag Capes V2: https://www.nexusmods.com/fallout4/mods/110715 . So check first person from the start.
  - **Its models are not ours to use** without asking the author, PrincessAries (from a patch's page; the mod's own permissions were not seen in full).
  - **Frame (proposed):** a T-60 for the King too: broad shoulders for cloth to hang from.
- **Power Armor Flag Capes V2** *(web)*: capes for the left and right arms of every vanilla frame, in the arm's Misc slot. Its page says they go rigid and lift when the suit is opened. https://www.nexusmods.com/fallout4/mods/101931 . The first version was left arm only, because each frame needs its own weights: https://www.nexusmods.com/fallout4/mods/86169
- **T-60 Shoulder Cape,** right arm version *(web)*: https://www.nexusmods.com/fallout4/mods/71589
- **A cape model in the base game's own files,** which a modder thinks is unused *(web)*: https://www.nexusmods.com/fallout4/mods/3629 . Textures under `Armor/KnightUnderArmor`. Ours to use, unlike the mods' models.
- Learn how they behave; make our own models.
- **From the Whisperer** ([`../whisperer/notes.md`](../whisperer/notes.md)): its hood was tried many ways and parked, and vines tied to the wrong bone moved with the hips. Hang cloth from the shoulders, back and waist, tied to the chest and spine.
- **To try first (proposed):** one tattered yellow tabard, front and back, on a plain suit: walk, crouch, sprint, get in and out, and look in first person.
