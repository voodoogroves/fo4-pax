Scriptname PAX:WhispererPulse extends PAX:Defend
{The Dark Whisperer's torso: when the wearer blocks, or bashes with a gun (PAX:Defend), a Frenzy pulse (the Nuka-World frenzy grenade's explosion) goes off at them.
Runs while the torso is worn: an effect of its worn enchantment (build/whisperer.py) carries this script.
The torso also owns the aura: the shader plays on the wearer for AuraSeconds when the torso goes on, and a new play starts with each pulse.
The vanilla explosion is used as it is (its radius, its conditions on who can be turned).
The cooldown is a timer, not a stored clock time: the game's clock restarts at every launch, which left the old one stuck.}

float Property Cooldown = 30.0 AutoReadOnly    ; seconds before the next pulse
float Property AuraSeconds = 300.0 AutoReadOnly ; how long the aura lasts before the next block renews it
int Property CoolTimer = 2 AutoReadOnly

Actor wearer
Explosion pulse
EffectShader aura
bool cooling

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	pulse = Game.GetFormFromFile(0x0002618D, "DLCNukaWorld.esm") as Explosion      ; DLC04DisciplesFrenzyGrenadeExplosion
	If !pulse
		Debug.Notification("PAX pulse: the Nuka-World explosion is missing")
		Return
	EndIf
	aura = Game.GetFormFromFile(0x0000097B, "PAX.esp") as EffectShader      ; the torso look: motes and cloud
	cooling = false
	PlayAura()
	Watch(wearer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	Unwatch()
	CancelTimer(CoolTimer)
	If aura && wearer
		aura.Stop(wearer)
	EndIf
EndEvent

Function PlayAura()
	If aura
		aura.Stop(wearer)
		aura.Play(wearer, AuraSeconds)
	EndIf
EndFunction

Function Defended()
	If cooling
		Return
	EndIf
	cooling = true
	StartTimer(Cooldown, CoolTimer)
	wearer.PlaceAtMe(pulse, 1, false, false)
	PlayAura()
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == CoolTimer
		cooling = false
	Else
		Parent.OnTimer(aiTimerID)
	EndIf
EndEvent
