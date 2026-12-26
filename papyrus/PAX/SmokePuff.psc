Scriptname PAX:SmokePuff extends ObjectReference
{The smoke a return fire canister leaves where it lands (its explosion places it, build/juggernaut.py): it takes itself away after Stay seconds. The helmet's script
cannot: it looked for the smoke with FindAllReferencesOfType, found none, and 20 were left in the owner's save (2026-12-26).}

float Property Stay = 5.0 AutoReadOnly         ; seconds

Event OnInit()
	StartTimer(Stay)
EndEvent

Event OnLoad()                                 ; also for one that was left in a save
	StartTimer(Stay)
EndEvent

Event OnTimer(int aiTimerID)
	Disable(true)
	Delete()
EndEvent
