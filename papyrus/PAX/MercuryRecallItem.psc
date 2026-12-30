Scriptname PAX:MercuryRecallItem extends ActiveMagicEffect
{Test only: the recall item's effect. Waits for the Pip-Boy to close, then goes to the beacon.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget == Game.GetPlayer()
		Utility.Wait(0.1)
		PAX:MercuryTest.Recall()
	EndIf
EndEvent
