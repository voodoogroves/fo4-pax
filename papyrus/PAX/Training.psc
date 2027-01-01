Scriptname PAX:Training
{The advanced training's Confirm (Learn), Peace Dividends (Invest, Refund), and console helpers: cgf "PAX:Training.Give" and so on. Records: build/training.py.}

Form Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAX.esp")
EndFunction

; Peace Dividends held. Our own count: no script can read the game's unspent perk points.
GlobalVariable Function Dividends() global
	return Ours(0xC60) as GlobalVariable
EndFunction

; Confirm: the price in dividends for the perk. The page already hides Confirm when this would fail. Paid first, so a second press finds nothing to spend.
Function Learn(int perkId, int price) global
	Actor player = Game.GetPlayer()
	Perk training = Ours(perkId) as Perk
	GlobalVariable held = Dividends()
	if !training || player.HasPerk(training) || held.GetValue() < price
		return
	endif
	held.SetValue(held.GetValue() - price)
	player.AddPerk(training)
EndFunction

; Whether the top point of a stat holds up a perk you have. The lists are the perk chart, ten for each stat (build/perkchart.py).
bool Function Holds(int statId, int level) global
	Actor player = Game.GetPlayer()
	int at = (statId - 0x2C2) * 10 + level - 1
	Perk men = (Ours(0xC64) as FormList).GetAt(at) as Perk
	Perk women = (Ours(0xC65) as FormList).GetAt(at) as Perk
	return player.HasPerk(men) || player.HasPerk(women)
EndFunction

; One point of a stat for one dividend, never one that holds up a perk. Above 10 the perk chart could not sell it back.
Function Invest(int statId) global
	Actor player = Game.GetPlayer()
	ActorValue stat = Game.GetForm(statId) as ActorValue
	float base = player.GetBaseValue(stat)
	if base <= 1.0 || base > 10.0
		return
	endif
	if Holds(statId, base as int)
		return
	endif
	player.SetValue(stat, base - 1.0)
	Dividends().SetValue(Dividends().GetValue() + 1.0)
EndFunction

; One unspent dividend for one perk point.
Function Refund() global
	GlobalVariable held = Dividends()
	if held.GetValue() < 1.0
		return
	endif
	held.SetValue(held.GetValue() - 1.0)
	Game.AddPerkPoints(1)
	Debug.Notification("Perk point refunded.")
EndFunction

; Console: the tape, until it can be found in the world.
Function Give() global
	Game.GetPlayer().AddItem(Ours(0xC0F))
EndFunction

; Console, for testing: the eight vanilla perks the trainings need.
Function GiveNeeds() global
	Need(0x4C92D)
	Need(0x65DF9)
	Need(0x4C923)
	Need(0x4C92A)
	Need(0xCA99D)
	Need(0x4A0D6)
	Need(0x4B24E)
	Need(0x4B254)
EndFunction

Function Need(int perkId) global
	Actor player = Game.GetPlayer()
	Perk needed = Game.GetForm(perkId) as Perk
	if !player.HasPerk(needed)
		player.AddPerk(needed)
	endif
EndFunction

; Console, for testing: take all nine back, for their full price (build/training.py, PRICE).
Function Reset() global
	Forget(0xC00, 1)
	Forget(0xC01, 1)
	Forget(0xC3F, 1)
	Forget(0xC03, 1)
	Forget(0xC04, 1)
	Forget(0xC40, 2)
	Forget(0xC7E, 1)
	Forget(0xC7F, 1)
	Forget(0xC88, 2)
	Status()
EndFunction

Function Forget(int perkId, int price) global
	Actor player = Game.GetPlayer()
	Perk training = Ours(perkId) as Perk
	if player.HasPerk(training)
		player.RemovePerk(training)
		Dividends().SetValue(Dividends().GetValue() + price)
	endif
EndFunction

; Console: what is learned.
Function Status() global
	Actor player = Game.GetPlayer()
	Debug.MessageBox("Dividends " + Dividends().GetValueInt() + ". Stability " + player.HasPerk(Ours(0xC00) as Perk) + ", Crushing " + player.HasPerk(Ours(0xC01) as Perk) + ", Blast " + player.HasPerk(Ours(0xC3F) as Perk) + ", Servo " + player.HasPerk(Ours(0xC03) as Perk) + ", Fire " + player.HasPerk(Ours(0xC04) as Perk) + ", Looming " + player.HasPerk(Ours(0xC40) as Perk) + ", At Ease " + player.HasPerk(Ours(0xC7E) as Perk) + ", Fine " + player.HasPerk(Ours(0xC7F) as Perk) + ", Force " + player.HasPerk(Ours(0xC88) as Perk) + ". In power armor " + player.IsInPowerArmor())
EndFunction
