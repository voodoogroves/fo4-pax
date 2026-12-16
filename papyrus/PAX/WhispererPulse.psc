Scriptname PAX:WhispererPulse extends ActiveMagicEffect
{The Dark Whisperer's left arm: when the wearer blocks, a Frenzy pulse (the Nuka-World frenzy grenade's explosion) goes off at them.
Runs while the arm is worn: the test plugin puts it on an effect of the arm's enchantment, beside the aura.
The arm also owns the aura: the shader plays on the wearer for AuraSeconds when the arm goes on, and a new play starts with each pulse.
Spike: the vanilla explosion is used as it is (its radius, its conditions on who can be turned).}

float Property Look = 0.1 AutoReadOnly         ; seconds between looks for a block
float Property Cooldown = 30.0 AutoReadOnly    ; seconds before the next pulse
float Property AuraSeconds = 300.0 AutoReadOnly ; how long the aura lasts before the next block renews it
int Property LookTimer = 1 AutoReadOnly

Actor wearer
Explosion pulse
EffectShader aura
bool active
bool wasBlocking
float lastPulse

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
	aura = Game.GetFormFromFile(0x00000832, "PAXWhispererTest.esp") as EffectShader      ; the torso look: motes and cloud
	active = true
	lastPulse = -100.0
	PlayAura()
	StartTimer(Look, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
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
	If aiTimerID == LookTimer && active
		bool blocking = wearer.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && wearer.IsInPowerArmor()
			float now = Utility.GetCurrentRealTime()
			If now - lastPulse >= Cooldown
				lastPulse = now
				wearer.PlaceAtMe(pulse, 1, false, false)
				PlayAura()
			EndIf
		EndIf
		wasBlocking = blocking
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
