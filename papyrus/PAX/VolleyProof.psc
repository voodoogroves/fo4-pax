Scriptname PAX:VolleyProof Hidden
{Spike: one shotgun blast when the player blocks in power armor, using one shell.
Needs no plugin.
In the console: cgf "PAX:VolleyProof.Run" 60
Then close the console and block with at least a few shotgun shells carried.}

Function Run(int aiSeconds) global
	Actor player = Game.GetPlayer()
	Weapon gun = Game.GetForm(0x00092217) as Weapon     ; DoubleBarrelShotgun
	Ammo shell = Game.GetForm(0x0001F673) as Ammo       ; AmmoShotgunShell
	; A script's Sound is the sound descriptor itself: WPNShotgunDoubleBarrelFirePlayer.
	Sound blast = Game.GetForm(0x0016D542) as Sound
	If !gun || !shell
		Debug.MessageBox("PAX volley: the shotgun or the shell was not found.")
		Return
	EndIf

	int blasts = 0
	int takenByFire = 0        ; shells that went missing during Fire itself
	int takenByScript = 0
	bool wasBlocking = false
	int startShells = player.GetItemCount(shell)
	; Real seconds: a counted loop runs much longer than its waits add up to.
	float stopAt = Utility.GetCurrentRealTime() + aiSeconds
	float readyAt = 0.0

	Debug.Notification("PAX volley ready, shells: " + startShells)
	While Utility.GetCurrentRealTime() < stopAt
		bool blocking = player.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && Utility.GetCurrentRealTime() >= readyAt && player.IsInPowerArmor()
			int before = player.GetItemCount(shell)
			If before > 0
				If blast
					blast.Play(player)
				EndIf
				gun.Fire(player, shell)
				Utility.Wait(0.15)
				int spent = before - player.GetItemCount(shell)
				If spent > 0
					takenByFire += spent
				Else
					player.RemoveItem(shell, 1, true)
					takenByScript += 1
				EndIf
				blasts += 1
				readyAt = Utility.GetCurrentRealTime() + 3.0
			Else
				Debug.Notification("PAX volley: no shells")
			EndIf
		EndIf
		wasBlocking = blocking
		Utility.Wait(0.1)
	EndWhile

	string heard = "found"
	If !blast
		heard = "MISSING"
	EndIf
	Debug.MessageBox("PAX volley done.\nBlasts: " + blasts + "   Sound: " + heard + "\nShells: " + startShells + " to " + player.GetItemCount(shell) + "\nTaken by firing: " + takenByFire + "\nTaken by script: " + takenByScript)
EndFunction
