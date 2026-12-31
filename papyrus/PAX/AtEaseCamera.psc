Scriptname PAX:AtEaseCamera extends ActiveMagicEffect
{Test: furniture puts you in third person and, in power armor, leaves you there. If you were in first person up to a few seconds before you sat down, this puts you back when you are out.}

bool wasFirst = false

Event OnSit(ObjectReference akFurniture)
	float went = PAX:AtEaseEye.When().GetValue()
	float ago = Utility.GetCurrentRealTime() - went
	; the view changes before this event comes; a time from an earlier launch can lie ahead of now
	wasFirst = Game.GetPlayer().IsInPowerArmor() && (went == -1.0 || (went > 0.0 && ago >= 0.0 && ago < 6.0))
EndEvent

Event OnGetUp(ObjectReference akFurniture)
	if !wasFirst
		return
	endif
	wasFirst = false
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
