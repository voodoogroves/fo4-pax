Scriptname PAX:FineManipulation extends PAX:Furnished
{Crafting benches: Workbench_General is on all of them. See PAX:Furnished.}

int Function Gate()
	return 0xC83
EndFunction

bool Function Mine(ObjectReference piece)
	return Has(piece, 0x91FD4)
EndFunction
