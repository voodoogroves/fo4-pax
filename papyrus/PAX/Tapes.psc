Scriptname PAX:Tapes
{The nine suit tapes, by number (build/tapes.py, SUITS). Console helpers: cgf "PAX:Tapes.Drop" 0, "PAX:Tapes.DropTraining", "PAX:Tapes.FindAll", "PAX:Tapes.Lock", "PAX:Tapes.Status".}

Form Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAX.esp")
EndFunction

Form Function Tape(int n) global
	return Ours(0xC42 + n)
EndFunction

GlobalVariable Function Found(int n) global
	return Ours(0xC19 + n) as GlobalVariable
EndFunction

Form Function TrainingTape() global
	return Ours(0xC50)
EndFunction

GlobalVariable Function FoundTraining() global
	return Ours(0xC4B) as GlobalVariable
EndFunction

string Function Name(int n) global
	if n == 0
		return "Bulwark"
	elseif n == 1
		return "Berserker"
	elseif n == 2
		return "Big Brother"
	elseif n == 3
		return "Cherry Bomb"
	elseif n == 4
		return "Pack Pouncer"
	elseif n == 5
		return "Dark Whisperer"
	elseif n == 6
		return "Scrappy Raider"
	elseif n == 7
		return "Sapper"
	endif
	return "Pharos"
EndFunction

; A tape taken, or "Unlock this set" in Spoilers: the suit's flag, and the master tape if there is none.
Function Unlock(int n) global
	if Found(n).GetValue() < 1.0
		Found(n).SetValue(1.0)
		Debug.Notification(Name(n) + " unlocked. Play the PAX Field Notes holotape.")
		PAX:Hunt.Told()
	endif
	GiveNotes()
EndFunction

; The training tape taken, or "Unlock the training" in Spoilers: Advanced Training opens.
Function UnlockTraining() global
	if FoundTraining().GetValue() < 1.0
		FoundTraining().SetValue(1.0)
		Debug.Notification("Advanced Training unlocked. Play the PAX Field Notes holotape.")
		PAX:Hunt.Told()
	endif
	GiveNotes()
EndFunction

Function GiveNotes() global
	Actor player = Game.GetPlayer()
	if player.GetItemCount(Ours(0xC0F)) == 0
		player.AddItem(Ours(0xC0F))
	endif
EndFunction

; Console: one tape at your feet, by number, 0 to 8.
Function Drop(int n) global
	Game.GetPlayer().PlaceAtMe(Tape(n))
EndFunction

; Console: the training tape at your feet.
Function DropTraining() global
	Game.GetPlayer().PlaceAtMe(TrainingTape())
EndFunction

; Console: every suit and the training unlocked.
Function FindAll() global
	int n = 0
	while n < 9
		Unlock(n)
		n += 1
	endwhile
	UnlockTraining()
	Status()
EndFunction

; Console: as if nothing was ever found. The master tape goes too; what you learned stays.
Function Lock() global
	int n = 0
	while n < 9
		Found(n).SetValue(0.0)
		n += 1
	endwhile
	FoundTraining().SetValue(0.0)
	Game.GetPlayer().RemoveItem(Ours(0xC0F), -1, true)
	Status()
EndFunction

Function Status() global
	string list = ""
	int n = 0
	while n < 9
		if Found(n).GetValue() >= 1.0
			list += Name(n) + ". "
		endif
		n += 1
	endwhile
	if FoundTraining().GetValue() >= 1.0
		list += "Training. "
	endif
	Debug.MessageBox("Found: " + list + "Master tapes held: " + Game.GetPlayer().GetItemCount(Ours(0xC0F)))
EndFunction
