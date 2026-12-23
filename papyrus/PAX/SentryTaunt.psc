Scriptname PAX:SentryTaunt extends ActiveMagicEffect
{The Sentry's left arm (the shield arm): when the wearer blocks in power armor, every hostile actor already in combat within Radius is told to
attack the wearer (StartCombat with the preferred-target flag). It gives no resistance.
Tethered: it works only while the Bulwark torso is worn (its marker keyword, PAXSentryTorsoWorn), checked at each block. Without the torso nothing
happens and the cooldown does not start.
Runs while the arm is worn: the arm's worn enchantment holds an effect that is a copy of the Medic Pump effect carrying this script.
Block detection and cooldown are as PAX:WhispererPulse.}

float Property Look = 0.1 AutoReadOnly          ; seconds between looks for a block
float Property Cooldown = 30.0 AutoReadOnly    ; seconds before the next taunt
float Property Radius = 980.0 AutoReadOnly     ; game units: 14 meters at about 70 units a meter
int Property LookTimer = 1 AutoReadOnly
bool Property Testing = true AutoReadOnly      ; TEMPORARY: a message on every block. Turn off once the taunt is proven
float Property Settle = 2.0 AutoReadOnly       ; test only: seconds after the pull before looking at who switched

Actor wearer
Keyword torsoMarker
bool active
bool wasBlocking
float lastTaunt
Actor[] pulled          ; everyone told to attack at this block, each once
Actor[] elsewhere       ; test only: those of them who were fighting someone else just before

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	torsoMarker = Game.GetFormFromFile(0x00000A60, "PAX.esp") as Keyword      ; PAXSentryTorsoWorn
	active = true
	lastTaunt = -100.0
	StartTimer(Look, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
EndEvent

Function Gather(int aiKeyword)
	Keyword kw = Game.GetFormFromFile(aiKeyword, "Fallout4.esm") as Keyword
	If !kw
		Return
	EndIf
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Radius)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && !who.IsDead() && who.IsInCombat() && who.IsHostileToActor(wearer) && pulled.Find(who) < 0
			pulled.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

Function Pull()
	pulled = new Actor[0]
	elsewhere = new Actor[0]
	Gather(0x00013794)      ; ActorTypeNPC
	Gather(0x00013795)      ; ActorTypeCreature
	Gather(0x0002CB73)      ; ActorTypeRobot
	Gather(0x0006D7B6)      ; ActorTypeSuperMutant
	Gather(0x000EAFB7)      ; ActorTypeGhoul
	int i = 0
	While i < pulled.Length
		If Testing && pulled[i].GetCombatTarget() != wearer
			elsewhere.Add(pulled[i])
		EndIf
		pulled[i].StartCombat(wearer, true)
		i += 1
	EndWhile
	If Testing
		Utility.Wait(Settle)
		int switched = 0
		i = 0
		While i < elsewhere.Length
			If !elsewhere[i].IsDead() && elsewhere[i].GetCombatTarget() == wearer
				switched += 1
			EndIf
			i += 1
		EndWhile
		Debug.Notification("Taunt: " + pulled.Length + " in range, " + elsewhere.Length + " on others, " + switched + " switched to you")
	EndIf
	pulled = None           ; hold no one between blocks
	elsewhere = None
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		bool blocking = wearer.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && wearer.IsInPowerArmor()
			float now = Utility.GetCurrentRealTime()
			If !torsoMarker || !wearer.WornHasKeyword(torsoMarker)
				If Testing
					Debug.Notification("Taunt: no torso")
				EndIf
			ElseIf now - lastTaunt >= Cooldown
				lastTaunt = now
				Pull()
			ElseIf Testing
				Debug.Notification("Taunt: cooling down, " + Math.Ceiling(Cooldown - (now - lastTaunt)) + " s")
			EndIf
		EndIf
		wasBlocking = blocking
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
