Scriptname PAX:SuperTest
{Console helpers for the Big Brother tests: cgf "PAX:SuperTest.Disguise" and so on.}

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

; A frag grenade's explosion at the player's feet after five seconds, then a box that stays up with
; the health it took. Health is filled before and after, so each blast starts the same.
Function Blast() global
	Actor player = Game.GetPlayer()
	ActorValue health = Game.GetHealthAV()
	Debug.Notification("PAX blast in 5 seconds: close the console")
	Utility.Wait(4.0)
	player.RestoreValue(health, 100000.0)
	Utility.Wait(1.0)
	float before = player.GetValue(health)
	bool blocking = player.GetAnimationVariableBool("IsBlocking")
	bool shield = player.HasPerk(Ours(0x800) as Perk)
	player.PlaceAtMe(Game.GetForm(0x000E574F))
	Utility.Wait(1.5)
	float after = player.GetValue(health)
	string setup = "Shield OFF"
	If shield
		setup = "Shield ON"
	EndIf
	If blocking
		setup += ", blocking"
	Else
		setup += ", not blocking"
	EndIf
	Debug.MessageBox(setup + ": lost " + (before - after) + " health (" + before + " to " + after + ")")
	player.RestoreValue(health, 100000.0)
EndFunction
