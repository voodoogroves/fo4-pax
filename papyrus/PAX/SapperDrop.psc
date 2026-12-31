Scriptname PAX:SapperDrop extends ActiveMagicEffect
{Sapper's torso: a hit that finds the wearer under Low health uses a Stimpak, and a frag drops at their feet and goes off Fuse seconds later. No Stimpak, no frag: they are
the only limit, as on Pharos (PAX:PharosFlash, which this follows). The fuse gives the Stimpak a head start on the blast, which hurts the wearer too.
Runs while the torso is worn: an effect of its worn enchantment (build/sapper.py).}

; Settings (script constants: changing them needs only a recompile)
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Low = 0.40 AutoReadOnly         ; the share of full health
float Property Fuse = 1.5 AutoReadOnly         ; seconds from the Stimpak to the blast
float Property Pause = 5.0 AutoReadOnly        ; seconds before it looks again, the Medic Pump's own
int Property FuseTimer = 1 AutoReadOnly
int Property PauseTimer = 2 AutoReadOnly

Actor wearer
ActorValue health
Potion stimpak
Explosion blast
bool active

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	stimpak = Game.GetForm(0x00023736) as Potion
	blast = Game.GetForm(0x000E574F) as Explosion      ; fragGrenadeExplosion
	If !health || !stimpak || !blast
		Debug.Notification("Sapper drop: something is missing")
		Return
	EndIf
	active = true
	RegisterForHitEvent(wearer)
	If Testing
		Debug.Notification("Sapper drop ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	UnregisterForAllHitEvents()
	CancelTimer(FuseTimer)
	CancelTimer(PauseTimer)
EndEvent

Event OnHit(ObjectReference akTarget, ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked, string asMaterialName)
	If !active
		Return
	EndIf
	If !wearer.IsDead() && wearer.GetValuePercentage(health) < Low && wearer.GetItemCount(stimpak) > 0
		StartTimer(Pause, PauseTimer)
		wearer.EquipItem(stimpak, false, true)
		StartTimer(Fuse, FuseTimer)
		If Testing
			Debug.Notification("Sapper drop: Stimpak used, frag out")
		EndIf
	Else
		RegisterForHitEvent(wearer)
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If !active
		Return
	EndIf
	If aiTimerID == FuseTimer
		If !wearer.IsDead()
			wearer.PlaceAtMe(blast)
		EndIf
	ElseIf aiTimerID == PauseTimer
		RegisterForHitEvent(wearer)
	EndIf
EndEvent
