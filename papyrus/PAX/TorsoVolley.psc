Scriptname PAX:TorsoVolley extends ActiveMagicEffect
{The Scrappy torso's guns: when the wearer blocks, one shell is used and a fan of pellets goes off.
Runs while the torso is worn: PAXTest1.esp puts it on an effect of the torso's enchantment.

A script's shot does not spread, so each pellet is fired from its own invisible point, turned at
random. Most script calls wait for a game frame, so the points are made beforehand and each pellet
runs on its own thread. Shots from the points give the wearer no XP, so one more pellet is fired by
the wearer, straight ahead.}

; Settings (script constants: changing them needs only a recompile).
int Property Pellets = 8 AutoReadOnly          ; in the fan, besides the wearer's own
float Property Arc = 35.0 AutoReadOnly         ; width of the fan in degrees
float Property Look = 0.1 AutoReadOnly         ; seconds between looks for a block

int Property LookTimer = 1 AutoReadOnly

Actor wearer
Weapon gun
Ammo shell
Sound blast
ObjectReference[] points
bool active
bool wasBlocking              ; one volley for each new block, with no other delay

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()            ; others in this torso get nothing
		Return
	EndIf
	wearer = akTarget
	gun = Game.GetFormFromFile(0x000008B2, "PAXTest1.esp") as Weapon
	shell = Game.GetForm(0x0001F673) as Ammo   ; AmmoShotgunShell
	; A script's Sound is the sound descriptor itself: WPNShotgunDoubleBarrelFirePlayer.
	blast = Game.GetForm(0x0016D542) as Sound
	Form marker = Game.GetForm(0x0000003B)     ; XMarker, invisible
	If !gun || !shell || !marker
		Debug.Notification("PAX torso guns: something is missing")
		Return
	EndIf
	active = true
	points = new ObjectReference[0]
	int i = 0
	While i < Pellets && active
		ObjectReference made = wearer.PlaceAtMe(marker, 1, false, false)
		If made
			points.Add(made)
		EndIf
		i += 1
	EndWhile
	If active
		StartTimer(Look, LookTimer)
	Else
		RemovePoints()                         ; taken off while the points were being made
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
	RemovePoints()
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		bool blocking = wearer.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && wearer.IsInPowerArmor()
			Volley()
		EndIf
		wasBlocking = blocking
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent

Function Volley()
	If wearer.GetItemCount(shell) < 1
		Debug.Notification("PAX torso guns: no shells")
		Return
	EndIf
	float heading = wearer.GetAngleZ()
	float pitch = wearer.GetAngleX()
	float slice = Arc / Pellets
	int i = 0
	While points && i < points.Length
		Var[] args = new Var[8]
		args[0] = points[i]
		args[1] = wearer
		args[2] = gun
		args[3] = shell
		args[4] = heading
		args[5] = pitch
		args[6] = slice * i - Arc / 2.0        ; where this pellet's slice of the arc starts
		args[7] = slice
		Utility.CallGlobalFunctionNoWait("PAX:TorsoVolley", "Pellet", args)
		i += 1
	EndWhile
	gun.Fire(wearer, shell)                    ; the wearer's own pellet, for the credit
	If blast
		blast.Play(wearer)
	EndIf
	wearer.RemoveItem(shell, 1, true)
EndFunction

Function RemovePoints()
	ObjectReference[] old = points
	points = None
	int i = 0
	While old && i < old.Length
		old[i].Disable()
		old[i].Delete()
		i += 1
	EndWhile
EndFunction

; Move one point ahead of the chest, turn it somewhere in its slice of the arc and fire.
Function Pellet(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, float afHeading, float afPitch, float afStart, float afSlice) global
	float ahead = 60.0          ; clear of the wearer's own body
	float up = 110.0            ; about chest height in power armor
	float rise = 6.0            ; degrees a pellet may go up or down
	float side = Utility.RandomFloat(-18.0, 18.0)      ; across the chest
	float turn = afStart + Utility.RandomFloat(0.0, afSlice)
	akPoint.MoveTo(akWearer, ahead * Math.sin(afHeading) + side * Math.cos(afHeading), ahead * Math.cos(afHeading) - side * Math.sin(afHeading), up + Utility.RandomFloat(-12.0, 12.0), false)
	akPoint.SetAngle(afPitch + Utility.RandomFloat(-rise, rise), 0.0, afHeading + turn)
	akGun.Fire(akPoint, akShell)
EndFunction
