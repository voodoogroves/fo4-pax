Scriptname PAX:SuperMeter extends ActiveMagicEffect
{Test readout for the Big Brother shield: reports each drop in the player's health, and whether they
were blocking, so damage can be compared with the shield perk on and off.}

int Property LookTimer = 1 AutoReadOnly

Actor wearer
bool active
float last

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	last = wearer.GetValue(Game.GetHealthAV())
	active = true
	StartTimer(0.2, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID != LookTimer || !active
		Return
	EndIf
	float now = wearer.GetValue(Game.GetHealthAV())
	If last - now >= 0.5
		If wearer.GetAnimationVariableBool("IsBlocking")
			Debug.Notification("PAX meter: lost " + (last - now) + " health, blocking")
		Else
			Debug.Notification("PAX meter: lost " + (last - now) + " health, not blocking")
		EndIf
	EndIf
	last = now
	StartTimer(0.2, LookTimer)
EndEvent
