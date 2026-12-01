Scriptname PAX:DiscoveryTest
{Console helpers for the discovery test: cgf "PAX:DiscoveryTest.Tape" and so on.}

Form Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAXDiscovery.esp")
EndFunction

; A tape lying at the player's feet.
Function Tape() global
	Game.GetPlayer().PlaceAtMe(Ours(0x807))
EndFunction

; A box in front of the player that holds one tape.
Function Box() global
	Actor player = Game.GetPlayer()
	float angle = player.GetAngleZ()
	ObjectReference made = player.PlaceAtMe(Ours(0x808), 1, true, true)
	made.MoveTo(player, 120.0 * Math.Sin(angle), 120.0 * Math.Cos(angle), 0.0, false)
	made.Enable()
EndFunction

Function Stage() global
	(Ours(0x801) as Quest).SetStage(10)
	Status()
EndFunction

Function Token() global
	Game.GetPlayer().AddItem(Ours(0x802))
	Status()
EndFunction

Function Reset() global
	(Ours(0x800) as GlobalVariable).SetValue(0.0)
	Quest ours = Ours(0x801) as Quest
	ours.Reset()
	ours.Stop()
	Actor player = Game.GetPlayer()
	player.RemoveItem(Ours(0x802), -1, true)
	player.RemoveItem(Ours(0x807), -1, true)
	Status()
EndFunction

Function Status() global
	Actor player = Game.GetPlayer()
	float flag = (Ours(0x800) as GlobalVariable).GetValue()
	bool done = (Ours(0x801) as Quest).GetStageDone(10)
	Debug.MessageBox("Global " + flag + ", stage done " + done + ", tokens " + player.GetItemCount(Ours(0x802)) + ", tapes " + player.GetItemCount(Ours(0x807)))
EndFunction
