Scriptname PAX:MercuryBeaconItem extends ActiveMagicEffect
{Test only: the beacon item's effect. Waits for the Pip-Boy to close, then marks the spot.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget == Game.GetPlayer()
		Utility.Wait(0.1)
		PAX:MercuryTest.SetBeacon()
	EndIf
EndEvent
