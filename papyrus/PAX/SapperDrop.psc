Scriptname PAX:SapperDrop extends ActiveMagicEffect
{Sapper's left leg (owner, 2027-01-01; on the torso, together with a Stimpak, before): when the wearer falls under Low health, one of their own frag grenades goes off at
their feet Fuse seconds later. No frag, nothing happens. Once each time the health falls under the line: it has to rise over it again first, as Black Goat's madness (GoatBreath.psc).
The torso's Medic Pump works at 50%, so its Stimpak is already at work when the blast, which hurts the wearer too, goes off.
Runs while the leg is worn: an effect of its worn enchantment (build/sapper.py).}

; Settings (script constants: changing them needs only a recompile)
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Low = 0.40 AutoReadOnly         ; the share of full health
float Property Look = 0.25 AutoReadOnly        ; seconds between looks at the health
float Property Fuse = 1.5 AutoReadOnly         ; seconds from the fall to the blast
int Property FuseTimer = 1 AutoReadOnly
int Property LookTimer = 2 AutoReadOnly

Actor wearer
ActorValue health
Weapon frag
Explosion blast
bool active
bool ready

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	frag = Game.GetForm(0x000EEBED) as Weapon          ; fragGrenade
	blast = Game.GetForm(0x000E574F) as Explosion      ; fragGrenadeExplosion
	If !health || !frag || !blast
		Debug.Notification("Sapper drop: something is missing")
		Return
	EndIf
	ready = false                                      ; put on while already low: nothing until the health has been up
	active = true
	StartTimer(Look, LookTimer)
	If Testing
		Debug.Notification("Sapper drop ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(FuseTimer)
	CancelTimer(LookTimer)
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
	ElseIf aiTimerID == LookTimer
		If wearer.GetValuePercentage(health) >= Low
			ready = true
		ElseIf ready && !wearer.IsDead()
			ready = false
			bool drop = wearer.GetItemCount(frag) > 0
			If drop
				StartTimer(Fuse, FuseTimer)
			EndIf
			If Testing
				Debug.Notification("Sapper drop: frag " + drop)
			EndIf
		EndIf
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
