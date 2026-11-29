Scriptname PAX:VolleyProof Hidden
{Spike: a shotgun blast when the player blocks in power armor, using one shell. A script's shot
does not spread, so each pellet is fired from its own invisible point, turned at random. Most
script calls wait for a game frame, so the points are made beforehand and each pellet runs on its
own thread: fired one after another, a blast took seconds. Shots from the points give the wearer no
XP, so one more pellet is fired by the wearer, straight ahead.
Its gun is in PAXTest1.esp (the PAX Test 1 mod).
In the console: cgf "PAX:VolleyProof.Run" 60 8 35
(seconds, pellets, width of the arc in degrees; 0 pellets fires one shot from the player)}

Function Run(int aiSeconds, int aiPellets, float afArc) global
	Actor player = Game.GetPlayer()
	Weapon gun = Game.GetFormFromFile(0x000008B2, "PAXTest1.esp") as Weapon
	Ammo shell = Game.GetForm(0x0001F673) as Ammo       ; AmmoShotgunShell
	Form marker = Game.GetForm(0x0000003B)              ; XMarker, invisible
	; A script's Sound is the sound descriptor itself: WPNShotgunDoubleBarrelFirePlayer.
	Sound blast = Game.GetForm(0x0016D542) as Sound
	If !gun || !shell || !marker
		Debug.MessageBox("PAX volley: the gun, the shell or the marker was not found.")
		Return
	EndIf

	int blasts = 0
	int fired = 0
	; Make the firing points once, ahead of time.
	ObjectReference[] points = new ObjectReference[0]
	int n = 0
	While n < aiPellets
		ObjectReference made = player.PlaceAtMe(marker, 1, false, false)
		If made
			points.Add(made)
		EndIf
		n += 1
	EndWhile
	bool wasBlocking = false
	int startShells = player.GetItemCount(shell)
	; Real seconds: a counted loop runs much longer than its waits add up to.
	float stopAt = Utility.GetCurrentRealTime() + aiSeconds
	float readyAt = 0.0

	Debug.Notification("PAX volley ready, shells: " + startShells)
	While Utility.GetCurrentRealTime() < stopAt
		bool blocking = player.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && Utility.GetCurrentRealTime() >= readyAt && player.IsInPowerArmor()
			If player.GetItemCount(shell) > 0
				If aiPellets <= 0
					gun.Fire(player, shell)
				Else
					Spray(player, gun, shell, points, afArc)
					gun.Fire(player, shell)      ; the wearer's own pellet, for the credit
					fired += points.Length + 1
				EndIf
				If blast
					blast.Play(player)
				EndIf
				player.RemoveItem(shell, 1, true)
				blasts += 1
				readyAt = Utility.GetCurrentRealTime() + 3.0
			Else
				Debug.Notification("PAX volley: no shells")
			EndIf
		EndIf
		wasBlocking = blocking
		Utility.Wait(0.1)
	EndWhile

	Utility.Wait(1.0)          ; let the last pellets leave before their points go
	n = 0
	While n < points.Length
		points[n].Disable()
		points[n].Delete()
		n += 1
	EndWhile
	Debug.MessageBox("PAX volley done.\nBlasts: " + blasts + "   Pellets: " + fired + "\nShells: " + startShells + " to " + player.GetItemCount(shell))
EndFunction

; Start one pellet from each point, all at once, without waiting for any of them.
Function Spray(Actor player, Weapon gun, Ammo shell, ObjectReference[] akPoints, float afArc) global
	float heading = player.GetAngleZ()
	float pitch = player.GetAngleX()
	float slice = afArc / akPoints.Length
	int i = 0
	While i < akPoints.Length
		Var[] args = new Var[8]
		args[0] = akPoints[i]
		args[1] = player
		args[2] = gun
		args[3] = shell
		args[4] = heading
		args[5] = pitch
		args[6] = slice * i - afArc / 2.0      ; where this pellet's slice of the arc starts
		args[7] = slice
		Utility.CallGlobalFunctionNoWait("PAX:VolleyProof", "Pellet", args)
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
