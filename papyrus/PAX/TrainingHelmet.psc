Scriptname PAX:TrainingHelmet extends ObjectReference
{The training helmet: picking it up opens Advanced Training on the master tape. The helmet stays. Records: build/helmet.py.}

Event OnContainerChanged(ObjectReference akNewContainer, ObjectReference akOldContainer)
	if akNewContainer == Game.GetPlayer()
		PAX:Tapes.UnlockTraining()
	endif
EndEvent
