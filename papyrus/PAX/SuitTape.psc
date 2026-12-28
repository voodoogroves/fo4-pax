Scriptname PAX:SuitTape extends ObjectReference
{A suit's tape or the training tape, which only looks like a holotape: taken by the player, it unlocks the suit or the training and removes itself. Which suit: its place in PAX:Tapes.}

; Pinned where the plugin puts it, as the game's DefaultDisableHavokOnLoad does: it never drops and no explosion can throw it out of reach. It can still be taken.
; One made in play (the console's Drop, id FFxxxxxx) has no such place and stays loose.
Event OnLoad()
	int id = GetFormID()
	if Is3DLoaded() && (id >= 0 || id < -16777216)
		SetMotionType(Motion_Keyframed)
		MoveToMyEditorLocation()
	endif
EndEvent

Event OnContainerChanged(ObjectReference akNewContainer, ObjectReference akOldContainer)
	Actor player = Game.GetPlayer()
	if akNewContainer != player
		return
	endif
	Form tape = GetBaseObject()
	if tape == PAX:Tapes.TrainingTape()
		PAX:Tapes.UnlockTraining()
	endif
	int n = 0
	while n < 9
		if tape == PAX:Tapes.Tape(n)
			PAX:Tapes.Unlock(n)
		endif
		n += 1
	endwhile
	player.RemoveItem(Self, 1, true)
	if player.GetItemCount(tape) > 0
		player.RemoveItem(tape, -1, true)
	endif
EndEvent
