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

Actor wearer
Keyword torsoMarker
bool active
bool wasBlocking
float lastTaunt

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

int Function Taunt(int aiKeyword)
	Keyword kw = Game.GetFormFromFile(aiKeyword, "Fallout4.esm") as Keyword
	If !kw
		Return 0
	EndIf
	int n = 0
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Radius)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && !who.IsDead() && who.IsInCombat() && who.IsHostileToActor(wearer)
			who.StartCombat(wearer, true)
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		bool blocking = wearer.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && wearer.IsInPowerArmor() && torsoMarker && wearer.WornHasKeyword(torsoMarker)
			float now = Utility.GetCurrentRealTime()
			If now - lastTaunt >= Cooldown
				lastTaunt = now
				Taunt(0x00013794)      ; ActorTypeNPC
				Taunt(0x00013795)      ; ActorTypeCreature
				Taunt(0x0002CB73)      ; ActorTypeRobot
				Taunt(0x0006D7B6)      ; ActorTypeSuperMutant
				Taunt(0x000EAFB7)      ; ActorTypeGhoul
			EndIf
		EndIf
		wasBlocking = blocking
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
