Scriptname PAX:GoatBreath extends ActiveMagicEffect
{Black Goat's torso: when the wearer drops under Low health, the enemies close by go mad and attack whoever is near, and time slows for 15 seconds (owner, 2026-12-30; a block or a bash set it off before).
Runs while the torso is worn: an effect of its worn enchantment (build/whisperer.py) carries this script; half damage is a vanilla effect beside it.
The slowed time is vanilla's SlowTime spell, cast from here: the legendary effect that casts it did nothing on this suit in play (owner, 2026-12-30).
Once each time the health falls under the line: it has to rise over it again first. No cooldown beyond that, as Emergency Protocols has none (owner, 2026-12-30).
A new script and effect record in place of PAX:WhispererPulse (2026-12-30), so a save made with the old torso cannot carry its state into this one.
The torso also owns the aura: the shader plays on the wearer for AuraSeconds when the torso goes on, and a new play starts with each madness.}

bool Property Testing = false AutoReadOnly      ; messages on screen. False for a release
float Property Low = 0.20 AutoReadOnly         ; the share of full health, as the slowed time and the half damage
float Property Look = 0.25 AutoReadOnly        ; seconds between looks at the health
float Property AuraSeconds = 300.0 AutoReadOnly ; how long the aura lasts before the next madness renews it
int Property LookTimer = 1 AutoReadOnly

Actor wearer
ActorValue health
Explosion madness
Spell slow
EffectShader aura
bool active
bool ready

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	madness = Game.GetFormFromFile(0x000009DB, "PAX.esp") as Explosion      ; PAXWhispSelfMadness
	If !madness
		Debug.Notification("Black Goat torso: the madness explosion is missing")
		Return
	EndIf
	If !health
		Debug.Notification("Black Goat torso: cannot read your health")
		Return
	EndIf
	slow = Game.GetForm(0x001D4AB4) as Spell  ; SlowTime: 15 seconds, as the legendary and Nerd Rage
	aura = Game.GetFormFromFile(0x0000097B, "PAX.esp") as EffectShader      ; the torso look: motes and cloud
	ready = false                              ; put on while already low: nothing until the health has been up
	active = true
	PlayAura()
	StartTimer(Look, LookTimer)
	If Testing
		Debug.Notification("Black Goat torso ready, health " + (wearer.GetValuePercentage(health) * 100.0) as int + "%")
	EndIf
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
		If wearer.GetValuePercentage(health) >= Low
			ready = true
		ElseIf ready && !wearer.IsDead()
			ready = false
			If Testing
				Debug.Notification("Black Goat torso: low health, madness")
			EndIf
			wearer.PlaceAtMe(madness, 1, false, false)
			If slow
				slow.Cast(wearer, wearer)
			EndIf
			PlayAura()
		EndIf
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
