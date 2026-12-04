Scriptname PAX:TrainingTest
{Training menu test: Confirm calls Train. Console helpers: cgf "PAX:TrainingTest.Give" and so on.}

Form Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAXTraining.esp")
EndFunction

ActorValue Function Agility() global
	return Game.GetForm(0x2C7) as ActorValue
EndFunction

; Confirm: one Agility for the perk. The menu's conditions already hide Confirm when this would fail.
Function Train() global
	Actor player = Game.GetPlayer()
	Perk trained = Ours(0x800) as Perk
	float base = player.GetBaseValue(Agility())
	if player.HasPerk(trained) || base <= 1.0
		return
	endif
	player.SetValue(Agility(), base - 1.0)
	player.AddPerk(trained)
EndFunction

Function Give() global
	Game.GetPlayer().AddItem(Ours(0x803))
EndFunction

; Take the perk away and give the Agility back.
Function Reset() global
	Actor player = Game.GetPlayer()
	Perk trained = Ours(0x800) as Perk
	if player.HasPerk(trained)
		player.RemovePerk(trained)
		player.SetValue(Agility(), player.GetBaseValue(Agility()) + 1.0)
	endif
	Status()
EndFunction

Function Status() global
	Actor player = Game.GetPlayer()
	Debug.MessageBox("PAX training test: perk " + player.HasPerk(Ours(0x800) as Perk) + ", base Agility " + player.GetBaseValue(Agility()))
EndFunction
