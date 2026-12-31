Scriptname PAX:PharosFlash extends ActiveMagicEffect
{Pharos's torso: a hit that finds the wearer under Low health uses a Stimpak, and the lighthouse lamp flashes and staggers every enemy near. No Stimpak, no flash: they
are the only limit (owner, 2026-12-30). It takes the place of the Medic Pump and works as vanilla's does (PA_MedicPumpScript): a hit starts it, and it does not
look again until the Stimpak has had Pause seconds to work, or one bad moment would use up several.
Runs while the torso is worn: an effect of its worn enchantment (build/pharos.py). The stagger is Aegis's (PAX:Countermeasures); the blast is only a look.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Low = 0.40 AutoReadOnly         ; the share of full health; Medic Pump's is 0.5, Emergency Protocols' 0.2
float Property Pause = 5.0 AutoReadOnly        ; seconds, the Medic Pump's own
float Property Reach = 350.0 AutoReadOnly      ; the stagger: 5 meters all round (owner)
float Property LampOut = -13.3 AutoReadOnly    ; the lamp's flame on the suit: to the right, forward and up (models/mockup_pharoslamp.py --lantern)
float Property LampAhead = -15.4 AutoReadOnly
float Property LampUp = 186.5 AutoReadOnly
int Property PauseTimer = 1 AutoReadOnly

Actor wearer
ActorValue health
Potion stimpak
Spell stagger
Keyword noStagger
Explosion burst
ObjectReference point
bool active

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	stimpak = Game.GetForm(0x00023736) as Potion
	stagger = Game.GetFormFromFile(0x00000A27, "PAX.esp") as Spell                 ; PAXPharosStagger
	burst = Game.GetFormFromFile(0x00000A24, "PAX.esp") as Explosion               ; PAXPharosFlashBlast
	noStagger = Game.GetForm(0x001C5020) as Keyword                                ; those the game never staggers
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !health || !stimpak || !stagger || !burst || !noStagger || !marker
		Debug.Notification("Pharos flash: something is missing")
		Return
	EndIf
	active = true
	point = wearer.PlaceAtMe(marker, 1, false, false)
	If !active
		RemovePoint()                          ; taken off while the point was being made
		Return
	EndIf
	RegisterForHitEvent(wearer)
	If Testing
		Debug.Notification("Pharos flash ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	UnregisterForAllHitEvents()
	CancelTimer(PauseTimer)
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

Event OnHit(ObjectReference akTarget, ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked, string asMaterialName)
	If !active
		Return
	EndIf
	If !wearer.IsDead() && wearer.GetValuePercentage(health) < Low && wearer.GetItemCount(stimpak) > 0
		StartTimer(Pause, PauseTimer)
		wearer.EquipItem(stimpak, false, true)
		Show()
		Shake()
	Else
		RegisterForHitEvent(wearer)
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == PauseTimer && active
		RegisterForHitEvent(wearer)
	EndIf
EndEvent

; The look: an explosion cannot be moved, so the point goes to the lamp first
Function Show()
	float heading = wearer.GetAngleZ()
	If point
		point.MoveTo(wearer, LampOut * Math.Cos(heading) + LampAhead * Math.Sin(heading), LampAhead * Math.Cos(heading) - LampOut * Math.Sin(heading), LampUp, false)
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
		Debug.Notification("Pharos flash: Stimpak used, " + caught.Length + " enemies caught")
	EndIf
EndFunction
