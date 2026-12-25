Scriptname PAX:WhispererPulse extends ActiveMagicEffect
{The Dark Whisperer's torso: when the wearer blocks, a Frenzy pulse (the Nuka-World frenzy grenade's explosion) goes off at them.
Runs while the torso is worn: an effect of its worn enchantment (build/whisperer.py) carries this script.
The torso also owns the aura: the shader plays on the wearer for AuraSeconds when the torso goes on, and a new play starts with each pulse.
The vanilla explosion is used as it is (its radius, its conditions on who can be turned).
The cooldown is a timer, not a stored clock time: the game's clock restarts at every launch, which left the old one stuck.}

float Property Look = 0.1 AutoReadOnly         ; seconds between looks for a block
float Property Cooldown = 30.0 AutoReadOnly    ; seconds before the next pulse
float Property AuraSeconds = 300.0 AutoReadOnly ; how long the aura lasts before the next block renews it
int Property LookTimer = 1 AutoReadOnly
int Property CoolTimer = 2 AutoReadOnly

Actor wearer
Explosion pulse
EffectShader aura
bool active
bool wasBlocking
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
	active = true
	cooling = false
	PlayAura()
	StartTimer(Look, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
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

Event OnTimer(int aiTimerID)
	If aiTimerID == CoolTimer
		cooling = false
	ElseIf aiTimerID == LookTimer && active
		bool blocking = wearer.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && !cooling && wearer.IsInPowerArmor()
			cooling = true
			StartTimer(Cooldown, CoolTimer)
			wearer.PlaceAtMe(pulse, 1, false, false)
			PlayAura()
		EndIf
		wasBlocking = blocking
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
