Scriptname PAX:WhispererRoar extends ActiveMagicEffect
{The Dark Whisperer's helmet: when the wearer kills something, a fear roar goes off where it fell (a copy of the Yao Guai roar's Demoralize effect on our own explosion).
Runs while the helmet is worn: the test plugin puts it on an effect of the helmet's enchantment.
Spike: every kill, one shared cooldown. The Frenzy pulse (left arm, on block) is separate and keeps its own cooldown.}

float Property Cooldown = 20.0 AutoReadOnly    ; seconds before the next roar

Actor wearer
Explosion roar
float lastRoar

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	roar = Game.GetFormFromFile(0x0000083C, "PAXWhispererTest.esp") as Explosion
	If !roar
		Debug.Notification("PAX roar: the explosion is missing")
		Return
	EndIf
	lastRoar = -100.0
	RegisterForRemoteEvent(wearer, "OnKill")
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If wearer
		UnregisterForRemoteEvent(wearer, "OnKill")
	EndIf
EndEvent

Event Actor.OnKill(Actor akSender, Actor akVictim)
	If akSender != wearer || !akVictim || !roar
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If now - lastRoar >= Cooldown
		lastRoar = now
		akVictim.PlaceAtMe(roar, 1, false, false)
		Debug.Notification("PAX roar: fired")
	EndIf
EndEvent
