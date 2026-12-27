Scriptname PAX:Training
{The advanced training's Confirm (Learn), and console helpers: cgf "PAX:Training.Give" and so on. Records: build/training.py.}

Form Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAX.esp")
EndFunction

; Confirm: one point of the stat for the perk. The page already hides Confirm when this would fail.
Function Learn(int perkId, int statId) global
	Actor player = Game.GetPlayer()
	Perk training = Ours(perkId) as Perk
	ActorValue stat = Game.GetForm(statId) as ActorValue
	float base = player.GetBaseValue(stat)
	if !training || player.HasPerk(training) || base <= 1.0
		return
	endif
	player.SetValue(stat, base - 1.0)
	player.AddPerk(training)
EndFunction

; Console: the tape, until it can be found in the world.
Function Give() global
	Game.GetPlayer().AddItem(Ours(0xC0F))
EndFunction

; Console, for testing: the five vanilla perks the trainings need.
Function GiveNeeds() global
	Need(0x4C92D)
	Need(0x65DF9)
	Need(0x4DDEE)
	Need(0x4C92A)
	Need(0xCA99D)
EndFunction

Function Need(int perkId) global
	Actor player = Game.GetPlayer()
	Perk needed = Game.GetForm(perkId) as Perk
	if !player.HasPerk(needed)
		player.AddPerk(needed)
	endif
EndFunction

; Console, for testing: take all five back and return the stats.
Function Reset() global
	Forget(0xC00, 0x2C7)
	Forget(0xC01, 0x2C3)
	Forget(0xC02, 0x2C4)
	Forget(0xC03, 0x2C7)
	Forget(0xC04, 0x2C8)
	Status()
EndFunction

Function Forget(int perkId, int statId) global
	Actor player = Game.GetPlayer()
	Perk training = Ours(perkId) as Perk
	ActorValue stat = Game.GetForm(statId) as ActorValue
	if player.HasPerk(training)
		player.RemovePerk(training)
		player.SetValue(stat, player.GetBaseValue(stat) + 1.0)
	endif
EndFunction

; Console: what is learned, and the block stat right now.
Function Status() global
	Actor player = Game.GetPlayer()
	Debug.MessageBox("Stability " + player.HasPerk(Ours(0xC00) as Perk) + ", Crushing " + player.HasPerk(Ours(0xC01) as Perk) + ", Guard " + player.HasPerk(Ours(0xC02) as Perk) + ", Servo " + player.HasPerk(Ours(0xC03) as Perk) + ", Fire " + player.HasPerk(Ours(0xC04) as Perk) + ". Block " + player.GetValue(Game.GetForm(0x18330E) as ActorValue) + ". In power armor " + player.IsInPowerArmor())
EndFunction
