Scriptname PAX:AtEase extends PAX:Furnished
{Beds. See PAX:Furnished.}

int Function Gate()
	return 0xC82
EndFunction

bool Function Mine(ObjectReference piece)
	return Has(piece, 0xBC262) || Has(piece, 0x3ADA2) || Has(piece, 0x12A200)
EndFunction
