Scriptname PAX:MercuryTest
{Test only (build/test/build_mercury.py): Mercury's Recall, by hand. The beacon is an invisible marker kept in a form list, so it is still known in another
cell and after a reload. Both test items give themselves back.}

FormList Function Beacons() global
	Return Game.GetFormFromFile(0x848, "PAX2.esp") as FormList
EndFunction

; Marks where the player stands. Only the newest beacon counts.
Function SetBeacon() global
	Actor player = Game.GetPlayer()
	FormList kept = Beacons()
	ObjectReference old = kept.GetAt(0) as ObjectReference
	kept.Revert()
	If old
		old.Delete()
	EndIf
	ObjectReference marker = player.PlaceAtMe(Game.GetFormFromFile(0x3B, "Fallout4.esm"), 1, true, false, false)      ; XMarker, persistent
	kept.AddForm(marker)
	If kept.GetAt(0) as ObjectReference
		Debug.Notification("Mercury: beacon set")
	Else
		Debug.Notification("Mercury: FAIL, the beacon was not kept")
	EndIf
	player.AddItem(Game.GetFormFromFile(0x849, "PAX2.esp"), 1, true)
EndFunction

Function Recall() global
	Actor player = Game.GetPlayer()
	player.AddItem(Game.GetFormFromFile(0x84A, "PAX2.esp"), 1, true)
	ObjectReference marker = Beacons().GetAt(0) as ObjectReference
	If !marker
		Debug.Notification("Mercury: no beacon set")
		Return
	EndIf
	string before = Doing(player)
	player.MoveTo(marker, 0.0, 0.0, 0.0, false)
	Utility.Wait(2.0)
	Debug.Notification("Recall. Before: " + before + ". After: " + Doing(player))
EndFunction

string Function Doing(Actor who) global
	string said = "no suit"
	If who.IsInPowerArmor()
		said = "in suit"
	EndIf
	If who.IsInCombat()
		said += ", in combat"
	EndIf
	Return said
EndFunction
