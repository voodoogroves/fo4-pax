Scriptname PAX:Tapes
{The nine suit tapes, by number (build/tapes.py, SUITS). Console helpers: cgf "PAX:Tapes.Drop" 0, "PAX:Tapes.FindAll", "PAX:Tapes.Lock", "PAX:Tapes.Status".}

Form Function Ours(int id) global
	return Game.GetFormFromFile(id, "PAX.esp")
EndFunction

Form Function Tape(int n) global
	return Ours(0xC10 + n)
EndFunction

GlobalVariable Function Found(int n) global
	return Ours(0xC19 + n) as GlobalVariable
EndFunction

string Function Name(int n) global
	if n == 0
		return "Bulwark"
	elseif n == 1
		return "Berserker"
	elseif n == 2
		return "Super T-45"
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
		Debug.Notification("PAX: " + Name(n) + " recipes unlocked at the chemistry station")
	endif
	Actor player = Game.GetPlayer()
	if player.GetItemCount(Ours(0xC0F)) == 0
		player.AddItem(Ours(0xC0F))
	endif
EndFunction

; Console: one tape at your feet, by number, 0 to 8.
Function Drop(int n) global
	Game.GetPlayer().PlaceAtMe(Tape(n))
EndFunction

; Console: every suit unlocked.
Function FindAll() global
	int n = 0
	while n < 9
		Unlock(n)
		n += 1
	endwhile
	Status()
EndFunction

; Console: as if no tape was ever found. The master tape goes too.
Function Lock() global
	int n = 0
	while n < 9
		Found(n).SetValue(0.0)
		n += 1
	endwhile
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
	Debug.MessageBox("Found: " + list + "Master tapes held: " + Game.GetPlayer().GetItemCount(Ours(0xC0F)))
EndFunction
