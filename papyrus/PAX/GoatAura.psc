Scriptname PAX:GoatAura extends ActiveMagicEffect
{Black Goat's torso: the purple aura. The shader plays on the wearer for AuraSeconds when the torso goes on, and again each time the health falls
under Low, as Emergency Protocols starts (and the right leg's madness, GoatBreath.psc). Runs while the torso is worn: an effect of its worn
enchantment (build/whisperer.py) carries this script. Looks only. Out of GoatBreath.psc when the madness went to the leg (2027-01-01).}

float Property Low = 0.20 AutoReadOnly         ; the share of full health, as Emergency Protocols
float Property Look = 0.25 AutoReadOnly        ; seconds between looks at the health
float Property AuraSeconds = 300.0 AutoReadOnly ; how long the aura lasts before the next fall under Low renews it
int Property LookTimer = 1 AutoReadOnly

Actor wearer
ActorValue health
EffectShader aura
bool active
bool ready

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	aura = Game.GetFormFromFile(0x0000097B, "PAX.esp") as EffectShader      ; the torso look: motes and cloud
	If !aura || !health
		Debug.Notification("Black Goat torso: the aura is missing")
		Return
	EndIf
	active = true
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
	aura.Stop(wearer)
	aura.Play(wearer, AuraSeconds)
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		If wearer.GetValuePercentage(health) >= Low
			ready = true
		ElseIf ready && !wearer.IsDead()
			ready = false
			PlayAura()
		EndIf
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
