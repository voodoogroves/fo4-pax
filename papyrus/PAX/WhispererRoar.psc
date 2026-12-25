Scriptname PAX:WhispererRoar extends ActiveMagicEffect
{The Dark Whisperer's helmet: when the wearer kills something, a fear roar goes off where it fell (a copy of the Yao Guai roar's Demoralize effect on our own explosion).
Runs while the helmet is worn: an effect of its worn enchantment (build/whisperer.py) carries this script.
Every kill counts, with one shared cooldown. The Frenzy pulse (torso, on block) is separate and keeps its own.
The cooldown is a timer, not a stored clock time: the game's clock restarts at every launch, which left the old one stuck.}

float Property Cooldown = 20.0 AutoReadOnly    ; seconds before the next roar
int Property CoolTimer = 1 AutoReadOnly
float Property BurstSeconds = 3.0 AutoReadOnly ; how long the dark cloud and motes play on the one who fell

Actor wearer
Explosion roar
EffectShader burst
bool cooling

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	roar = Game.GetFormFromFile(0x00000985, "PAX.esp") as Explosion
	If !roar
		Debug.Notification("PAX roar: the explosion is missing")
		Return
	EndIf
	burst = Game.GetFormFromFile(0x0000098E, "PAX.esp") as EffectShader      ; the death cloud: dark grey cloud and motes
	cooling = false
	RegisterForRemoteEvent(wearer, "OnKill")
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	CancelTimer(CoolTimer)
	If wearer
		UnregisterForRemoteEvent(wearer, "OnKill")
	EndIf
EndEvent

Event Actor.OnKill(Actor akSender, Actor akVictim)
	If akSender != wearer || !akVictim || !roar || cooling
		Return
	EndIf
	cooling = true
	StartTimer(Cooldown, CoolTimer)
	akVictim.PlaceAtMe(roar, 1, false, false)
	If burst
		burst.Play(akVictim, BurstSeconds)
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == CoolTimer
		cooling = false
	EndIf
EndEvent
