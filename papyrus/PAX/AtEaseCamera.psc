Scriptname PAX:AtEaseCamera extends ActiveMagicEffect
{Test: furniture puts you in third person and, in power armor, leaves you there, which is bad under low ceilings. This always puts you in first person once you are out (owner, 2026-12-31). The messages say how far it got.}

bool busy = false

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Debug.Notification("Camera: on")
EndEvent

Event OnPlayerUseWorkBench(ObjectReference akWorkBench)
	Debug.Notification("Camera: bench")
	Utility.Wait(3.0)
	Back("bench")
EndEvent

Event OnGetUp(ObjectReference akFurniture)
	Back("got up")
EndEvent

; Wait until the player stands, however long they craft, then first person; twice, in case the way out is still playing. Waits stop while a menu is open.
Function Back(string why)
	if busy
		return
	endif
	busy = true
	Actor player = Game.GetPlayer()
	while player.GetSitState() != 0
		Utility.Wait(0.3)
	endwhile
	if player.IsInPowerArmor()
		Debug.Notification("Camera: first person (" + why + ")")
		Game.ForceFirstPerson()
		Utility.Wait(1.0)
		if player.GetSitState() == 0
			Game.ForceFirstPerson()
		endif
	endif
	busy = false
EndFunction
