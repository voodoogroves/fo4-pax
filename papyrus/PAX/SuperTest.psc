Scriptname PAX:SuperTest
{Console helpers for the Super T45 tests: cgf "PAX:SuperTest.Disguise" and so on.}

Form Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAXSuperTest.esp")
EndFunction

Function Toggle(Spell ability, string label) global
	Actor player = Game.GetPlayer()
	If player.HasSpell(ability)
		player.RemoveSpell(ability)
		Debug.Notification(label + " removed")
	Else
		player.AddSpell(ability, false)
		Debug.Notification(label + " added")
	EndIf
EndFunction

; On and off.
Function Disguise() global
	Toggle(Ours(0x805) as Spell, "PAX disguise")
EndFunction

Function Meter() global
	Toggle(Ours(0x806) as Spell, "PAX damage meter")
EndFunction

Function Shield() global
	Actor player = Game.GetPlayer()
	Perk ours = Ours(0x800) as Perk
	If player.HasPerk(ours)
		player.RemovePerk(ours)
		Debug.Notification("PAX shield OFF")
	Else
		player.AddPerk(ours)
		Debug.Notification("PAX shield ON")
	EndIf
EndFunction

; A frag grenade's explosion at the player's feet after five seconds.
Function Blast() global
	Debug.Notification("PAX blast in 5 seconds: close the console")
	Utility.Wait(5.0)
	Game.GetPlayer().PlaceAtMe(Game.GetForm(0x000E574F))
EndFunction
