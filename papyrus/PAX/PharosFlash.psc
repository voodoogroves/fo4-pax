Scriptname PAX:PharosFlash extends ActiveMagicEffect
{Pharos's helmet (owner, 2027-01-01; the torso before, tied to a Stimpak): when the wearer falls under Low health, the lighthouse lamp flashes and staggers every
enemy near. Once each time the health falls under the line: it has to rise over it again first. No cooldown beyond that, as Black Goat's madness (GoatBreath.psc).
The torso's Medic Pump works at 50%, so this is for when that was not enough, or there is no Stimpak left.
The flash comes from the lamp on the torso, or from the helmet when another torso is worn.
Runs while the helmet is worn: an effect of its worn enchantment (build/pharos.py). The stagger is Aegis's (PAX:Countermeasures); the blast is only a look.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Low = 0.30 AutoReadOnly         ; the share of full health (owner: 25 or 30); Medic Pump's is 0.5, Emergency Protocols' 0.2
float Property Look = 0.25 AutoReadOnly        ; seconds between looks at the health
float Property Reach = 350.0 AutoReadOnly      ; the stagger: 5 meters all round (owner)
float Property LampOut = -13.3 AutoReadOnly    ; the lamp's flame on the suit: to the right, forward and up (models/mockup_pharoslamp.py --lantern)
float Property LampAhead = -15.4 AutoReadOnly
float Property LampUp = 186.5 AutoReadOnly
float Property HeadUp = 140.0 AutoReadOnly      ; without the torso: about the helmet
int Property LookTimer = 1 AutoReadOnly

Actor wearer
ActorValue health
Spell stagger
Keyword noStagger
Keyword torsoWorn
Explosion burst
ObjectReference point
bool active
bool ready

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	stagger = Game.GetFormFromFile(0x00000A27, "PAX.esp") as Spell                 ; PAXPharosStagger
	burst = Game.GetFormFromFile(0x00000A24, "PAX.esp") as Explosion               ; PAXPharosFlashBlast
	noStagger = Game.GetForm(0x001C5020) as Keyword                                ; those the game never staggers
	torsoWorn = Game.GetFormFromFile(0x00000A4A, "PAX.esp") as Keyword             ; PAXPharosTorsoWorn
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !health || !torsoWorn || !stagger || !burst || !noStagger || !marker
		Debug.Notification("Pharos flash: something is missing")
		Return
	EndIf
	ready = false                              ; put on while already low: nothing until the health has been up
	active = true
	point = wearer.PlaceAtMe(marker, 1, false, false)
	If !active
		RemovePoint()                          ; taken off while the point was being made
		Return
	EndIf
	StartTimer(Look, LookTimer)
	If Testing
		Debug.Notification("Pharos flash ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
	RemovePoint()
EndEvent

Function RemovePoint()
	ObjectReference old = point
	point = None
	If old
		old.Disable()
		old.Delete()
	EndIf
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		If wearer.GetValuePercentage(health) >= Low
			ready = true
		ElseIf ready && !wearer.IsDead()
			ready = false
			Show()
			Shake()
		EndIf
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent

; The look: an explosion cannot be moved, so the point goes to the lamp first
Function Show()
	float heading = wearer.GetAngleZ()
	If point
		If wearer.WornHasKeyword(torsoWorn)
			point.MoveTo(wearer, LampOut * Math.Cos(heading) + LampAhead * Math.Sin(heading), LampAhead * Math.Cos(heading) - LampOut * Math.Sin(heading), LampUp, false)
		Else
			point.MoveTo(wearer, 0.0, 0.0, HeadUp, false)
		EndIf
	EndIf
	If point
		point.PlaceAtMe(burst, 1, false, false)
	EndIf
EndFunction

Function Gather(int aiKeyword, Actor[] caught)
	Keyword kw = Game.GetForm(aiKeyword) as Keyword
	If !kw
		Return
	EndIf
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Reach)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && caught.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(wearer)
			caught.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

Function Shake()
	Actor[] caught = new Actor[0]
	Gather(0x00013794, caught)                 ; ActorTypeNPC: people, synths, ghouls
	Gather(0x0006D7B6, caught)                 ; ActorTypeSuperMutant
	Gather(0x00013795, caught)                 ; ActorTypeCreature
	Gather(0x00013798, caught)                 ; ActorTypeAnimal
	Gather(0x0002CB73, caught)                 ; ActorTypeRobot
	Gather(0x0006B4F2, caught)                 ; ActorTypeFeralGhoul
	int i = 0
	While i < caught.Length
		If !caught[i].HasKeyword(noStagger)
			wearer.DoCombatSpellApply(stagger, caught[i])
		EndIf
		i += 1
	EndWhile
	If Testing
		Debug.Notification("Pharos flash: " + caught.Length + " enemies caught")
	EndIf
EndFunction
