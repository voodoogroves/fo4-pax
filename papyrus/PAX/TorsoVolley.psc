Scriptname PAX:TorsoVolley extends PAX:Defend
{The Scrappy torso's guns: when the wearer blocks, or bashes with a gun (PAX:Defend), each gun fires a fan of pellets, a split second apart,
for one shell each. With fewer shells than guns, only that many fire.
Runs while the torso is worn: PAX.esp puts it on an effect of the torso's enchantment.

A script's shot does not spread, so each pellet is fired from its own invisible point, turned at
random. Most script calls wait for a game frame, so the points are made beforehand and each pellet
runs on its own thread. Shots from the points give the wearer no XP, so one more pellet is fired by
the wearer, straight ahead.}

; Settings (script constants: changing them needs only a recompile).
int Property Guns = 2 AutoReadOnly             ; how many fire, left to right; each has points of its own
float Property Gap = 0.15 AutoReadOnly         ; seconds between one gun and the next
float Property Apart = 28.0 AutoReadOnly       ; between two guns, across the chest
int Property Pellets = 8 AutoReadOnly          ; in each fan, besides the wearer's own
float Property Arc = 30.0 AutoReadOnly         ; width of a fan in degrees
int Property NextTimer = 2 AutoReadOnly        ; 1 is PAX:Defend's

Actor wearer
Weapon gun
Ammo shell
Sound bang
ObjectReference[] points
bool active
int nextGun                                    ; the gun the timer will fire
int firing                                     ; how many guns have a shell this time

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()            ; others in this torso get nothing
		Return
	EndIf
	wearer = akTarget
	gun = Game.GetFormFromFile(0x000008B2, "PAX.esp") as Weapon
	shell = Game.GetForm(0x0001F673) as Ammo   ; AmmoShotgunShell
	; A script's Sound is the sound descriptor itself: WPNShotgunDoubleBarrelFirePlayer.
	bang = Game.GetForm(0x0016D542) as Sound
	Form marker = Game.GetForm(0x0000003B)     ; XMarker, invisible
	If !gun || !shell || !marker
		Debug.Notification("PAX torso guns: something is missing")
		Return
	EndIf
	active = true
	points = new ObjectReference[0]
	int i = 0
	While i < Guns * Pellets && active
		ObjectReference made = wearer.PlaceAtMe(marker, 1, false, false)
		If made
			points.Add(made)
		EndIf
		i += 1
	EndWhile
	If active
		Watch(wearer)
	Else
		RemovePoints()                         ; taken off while the points were being made
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(NextTimer)
	Unwatch()
	RemovePoints()
EndEvent

; One volley for each new block or bash. A new one starts over from the first gun.
Function Defended()
	firing = wearer.GetItemCount(shell)        ; counted once: the first gun's shell may leave after the second gun fires
	If firing < 1
		Debug.Notification("Insufficient shotgun shells to fire.")
		Return
	EndIf
	nextGun = 1
	If firing > 1 && Guns > 1
		StartTimer(Gap, NextTimer)
	EndIf
	Blast(0)
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID != NextTimer
		Parent.OnTimer(aiTimerID)
		Return
	EndIf
	int now = nextGun
	If !active || now >= Guns || now >= firing
		Return
	EndIf
	nextGun = now + 1
	If nextGun < Guns && nextGun < firing
		StartTimer(Gap, NextTimer)
	EndIf
	Blast(now)
EndEvent

Function Blast(int aiGun)
	float heading = wearer.GetAngleZ()
	float pitch = wearer.GetAngleX()
	float slice = Arc / Pellets
	float side = (aiGun - (Guns - 1) / 2.0) * Apart
	int first = aiGun * Pellets
	int i = 0
	While points && i < Pellets && first + i < points.Length
		Var[] args = new Var[9]
		args[0] = points[first + i]
		args[1] = wearer
		args[2] = gun
		args[3] = shell
		args[4] = heading
		args[5] = pitch
		args[6] = slice * i - Arc / 2.0        ; where this pellet's slice of the arc starts
		args[7] = slice
		args[8] = side
		Utility.CallGlobalFunctionNoWait("PAX:TorsoVolley", "Pellet", args)
		i += 1
	EndWhile
	gun.Fire(wearer, shell)                    ; the wearer's own pellet, for the credit
	If bang
		bang.Play(wearer)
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
Function Pellet(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, float afHeading, float afPitch, float afStart, float afSlice, float afSide) global
	float ahead = 60.0          ; clear of the wearer's own body
	float up = 110.0            ; about chest height in power armor
	float rise = 6.0            ; degrees a pellet may go up or down
	float side = afSide + Utility.RandomFloat(-5.0, 5.0)      ; across the chest
	float turn = afStart + Utility.RandomFloat(0.0, afSlice)
	akPoint.MoveTo(akWearer, ahead * Math.sin(afHeading) + side * Math.cos(afHeading), ahead * Math.cos(afHeading) - side * Math.sin(afHeading), up + Utility.RandomFloat(-12.0, 12.0), false)
	akPoint.SetAngle(afPitch + Utility.RandomFloat(-rise, rise), 0.0, afHeading + turn)
	akGun.Fire(akPoint, akShell)
EndFunction
