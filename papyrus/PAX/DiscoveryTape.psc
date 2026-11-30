Scriptname PAX:DiscoveryTape extends ObjectReference
{Test: a tape that unlocks a recipe when the player picks it up, then removes itself.}

Event OnContainerChanged(ObjectReference akNewContainer, ObjectReference akOldContainer)
	Actor player = Game.GetPlayer()
	if akNewContainer != player
		return
	endif
	(Game.GetFormFromFile(0x800, "PAXDiscovery.esp") as GlobalVariable).SetValue(1.0)
	Form tape = Game.GetFormFromFile(0x807, "PAXDiscovery.esp")
	string from = "the world"
	if akOldContainer
		from = "a container"
	endif
	; First try removing this very tape; if one is still held, remove it by its base item.
	player.RemoveItem(Self, 1, true)
	string result = "removed itself"
	if player.GetItemCount(tape) > 0
		player.RemoveItem(tape, -1, true)
		result = "needed removal by item"
	endif
	Debug.MessageBox("PAX test tape, taken from " + from + ": Global recipe unlocked; the tape " + result + "; tapes still held: " + player.GetItemCount(tape))
EndEvent
