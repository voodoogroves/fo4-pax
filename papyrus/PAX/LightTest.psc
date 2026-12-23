Scriptname PAX:LightTest extends ActiveMagicEffect
{Beacon test: places an amber light and moves it to the player ten times a second, so it shines in first and third person.}

ObjectReference lamp

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	lamp = akTarget.PlaceAtMe(Game.GetFormFromFile(0x802, "PAXLightTest.esp"), 1, False, False, False)
	StartTimer(0.1)
	Debug.Notification("PAX light test: light placed")
EndEvent

Event OnTimer(Int aiTimerID)
	If lamp
		lamp.MoveTo(Game.GetPlayer(), 0.0, 0.0, 150.0)
		StartTimer(0.1)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	CancelTimer()
	If lamp
		lamp.Disable()
		lamp.Delete()
		lamp = None
	EndIf
EndEvent
