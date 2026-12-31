Scriptname PAX:SapperDrop extends ActiveMagicEffect
{Sapper's torso: a hit that finds the wearer under Low health uses a Stimpak, and one of their own frag grenades goes off at their feet Fuse seconds later. Each needs its
own item and works without the other (owner, 2026-12-31); the supplies are the only limit, as on Pharos (PAX:PharosFlash, which this follows). The fuse gives the Stimpak a head start on the blast, which hurts the wearer too.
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
Weapon frag
Explosion blast
bool active

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	stimpak = Game.GetForm(0x00023736) as Potion
	frag = Game.GetForm(0x000EEBED) as Weapon          ; fragGrenade
	blast = Game.GetForm(0x000E574F) as Explosion      ; fragGrenadeExplosion
	If !health || !stimpak || !frag || !blast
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
	bool heal = wearer.GetItemCount(stimpak) > 0
	bool drop = wearer.GetItemCount(frag) > 0
	If !wearer.IsDead() && wearer.GetValuePercentage(health) < Low && (heal || drop)
		StartTimer(Pause, PauseTimer)
		If heal
			wearer.EquipItem(stimpak, false, true)
		EndIf
		If drop
			StartTimer(Fuse, FuseTimer)
		EndIf
		If Testing
			Debug.Notification("Sapper drop: Stimpak " + heal + ", frag " + drop)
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
		If !wearer.IsDead() && wearer.GetItemCount(frag) > 0      ; still there: it may have been thrown since
			wearer.RemoveItem(frag, 1, true)
			wearer.PlaceAtMe(blast)
		EndIf
	ElseIf aiTimerID == PauseTimer
		RegisterForHitEvent(wearer)
	EndIf
EndEvent
