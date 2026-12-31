Scriptname PAX:AtEaseTest
{Test of At Ease and Fine Manipulation, console only: cgf "PAX:AtEaseTest.Learn", Forget, Status. Records: build/test/build_atease.py.}

Keyword Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAXAtEase.esp") as Keyword
EndFunction

Function Learn() global
	Actor player = Game.GetPlayer()
	player.AddKeyword(Ours(0x800))
	player.AddKeyword(Ours(0x801))
	Status()
EndFunction

Function Forget() global
	Actor player = Game.GetPlayer()
	player.RemoveKeyword(Ours(0x800))
	player.RemoveKeyword(Ours(0x801))
	Status()
EndFunction

Function Status() global
	Actor player = Game.GetPlayer()
	Debug.MessageBox("Beds and chairs " + player.HasKeyword(Ours(0x800)) + ", benches " + player.HasKeyword(Ours(0x801)) + ". In power armor " + player.IsInPowerArmor())
EndFunction
