Scriptname PAX:GoatBreath extends ActiveMagicEffect
{Black Goat's right leg (owner, 2027-01-01; the torso before): when the wearer drops under Low health, the enemies close by go mad and attack whoever is near.
Runs while the leg is worn, with any torso: an effect of its worn enchantment (build/whisperer.py) carries this script.
Once each time the health falls under the line: it has to rise over it again first. No cooldown beyond that, as Emergency Protocols has none (owner, 2026-12-30).
The aura is the torso's: GoatAura.psc.}

bool Property Testing = false AutoReadOnly      ; messages on screen. False for a release
float Property Low = 0.20 AutoReadOnly         ; the share of full health, as Emergency Protocols
float Property Look = 0.25 AutoReadOnly        ; seconds between looks at the health
int Property LookTimer = 1 AutoReadOnly

Actor wearer
ActorValue health
Explosion madness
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
		Debug.Notification("Black Goat right leg: the madness explosion is missing")
		Return
	EndIf
	If !health
		Debug.Notification("Black Goat right leg: cannot read your health")
		Return
	EndIf
	ready = false                              ; put on while already low: nothing until the health has been up
	active = true
	StartTimer(Look, LookTimer)
	If Testing
		Debug.Notification("Black Goat right leg ready, health " + (wearer.GetValuePercentage(health) * 100.0) as int + "%")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		If wearer.GetValuePercentage(health) >= Low
			ready = true
		ElseIf ready && !wearer.IsDead()
			ready = false
			If Testing
				Debug.Notification("Black Goat right leg: low health, madness")
			EndIf
			wearer.PlaceAtMe(madness, 1, false, false)
		EndIf
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
