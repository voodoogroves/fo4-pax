Scriptname PAX:CatchTest
{Sapper's second look, test only (docs/second-look.md, "Catch"): can a script find a thrown frag grenade in the air, and take it away before it goes off?
Console: cgf "PAX:CatchTest.Go" and cgf "PAX:CatchTest.Blast". Needs no plugin. Installed and removed by build/test/catch.sh.}

string Function Tenths(float afNumber) global
	int all = (afNumber * 10.0 + 0.5) as int
	Return (all / 10) + "." + (all - (all / 10) * 10)
EndFunction

; Gives five frags, then watches for three throws. The first is left alone: how long it was seen, out of its 2.5 second fuse, says how soon it was found.
; The second is deleted, the third hidden and then deleted. A box at the end has the numbers.
Function Go() global
	Actor player = Game.GetPlayer()
	Form frag = Game.GetForm(0x000E574E)            ; fragGrenadeProjectile
	Form grenade = Game.GetForm(0x000EEBED)         ; fragGrenade, the one you carry
	player.AddItem(grenade, 5, true)
	player.EquipItem(grenade, false, true)
	Debug.Notification("Catch test: throw a frag, far away")
	string report = ""
	int throws = 0
	int looks = 0
	float begun = Utility.GetCurrentRealTime()
	While throws < 3 && Utility.GetCurrentRealTime() - begun < 120.0
		looks += 1
		ObjectReference[] found = player.FindAllReferencesOfType(frag, 3000.0)
		If found.Length > 0 && found[0]
			ObjectReference live = found[0]
			throws += 1
			float seen = Utility.GetCurrentRealTime()
			float away = player.GetDistance(live) / 70.0
			If throws == 1
				float last = seen
				float farthest = away
				int times = 1
				While found.Length > 0 && last - seen < 6.0
					Utility.Wait(0.05)
					found = player.FindAllReferencesOfType(frag, 3000.0)
					If found.Length > 0
						last = Utility.GetCurrentRealTime()
						times += 1
						If found[0] && player.GetDistance(found[0]) / 70.0 > farthest
							farthest = player.GetDistance(found[0]) / 70.0
						EndIf
					EndIf
				EndWhile
				report += "1, left alone: first seen " + Tenths(away) + " m away, for " + Tenths(last - seen) + " s of 2.5, " + times + " looks, to " + Tenths(farthest) + " m\n"
				Debug.Notification("1 seen. Throw another")
			Else
				If throws == 3
					live.DisableNoWait()
				EndIf
				live.Delete()
				float took = Utility.GetCurrentRealTime() - seen
				Utility.Wait(0.3)
				bool still = player.FindAllReferencesOfType(frag, 3000.0).Length > 0
				If throws == 2
					report += "2, deleted: "
				Else
					report += "3, hidden and deleted: "
				EndIf
				report += Tenths(away) + " m away, took " + Tenths(took) + " s, still found after: " + still + "\n"
				Utility.Wait(3.5)                       ; past the fuse, so a grenade that stayed is not counted twice
				If throws == 2
					Debug.Notification("2 removed. Did it go off? Throw the last one")
				EndIf
			EndIf
		Else
			Utility.Wait(0.05)
		EndIf
	EndWhile
	If throws == 0
		report = "No grenade seen in " + looks + " looks.\n"
	EndIf
	Debug.MessageBox("Catch test\n" + report)
EndFunction

; A real frag's explosion at the wearer's feet after five seconds, then a box with the health it took. As PAX:SuperTest.Blast. Nobody's grenade, so no perk
; of the player's makes it stronger.
Function Blast() global
	Actor player = Game.GetPlayer()
	ActorValue health = Game.GetHealthAV()
	Debug.Notification("Frag at your feet in 5 seconds")
	Utility.Wait(4.0)
	player.RestoreValue(health, 100000.0)
	Utility.Wait(1.0)
	float before = player.GetValue(health)
	player.PlaceAtMe(Game.GetForm(0x000E574F))      ; fragGrenadeExplosion
	Utility.Wait(1.5)
	float after = player.GetValue(health)
	player.RestoreValue(health, 100000.0)
	Debug.MessageBox("Frag at your feet: lost " + Tenths(before - after) + " health of " + Tenths(before))
EndFunction
