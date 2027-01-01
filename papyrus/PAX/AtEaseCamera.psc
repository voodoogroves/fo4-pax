Scriptname PAX:AtEaseCamera extends ActiveMagicEffect
{Test: furniture puts you in third person and, in power armor, leaves you there, which is bad under low ceilings. This always puts you in first person once you are out (owner, 2026-12-31).}

Event OnGetUp(ObjectReference akFurniture)
	Actor player = Game.GetPlayer()
	int tries = 0
	while player.GetSitState() != 0 && tries < 25
		Utility.Wait(0.2)
		tries += 1
	endwhile
	if player.IsInPowerArmor() && player.GetSitState() == 0
		Game.ForceFirstPerson()
	endif
EndEvent
