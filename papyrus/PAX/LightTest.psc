Scriptname PAX:LightTest extends ActiveMagicEffect
{Beacon test: places an amber light and pins it to the player's head, so it shines in first and third person.}

ObjectReference lamp

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	lamp = akTarget.PlaceAtMe(Game.GetFormFromFile(0x802, "PAXLightTest.esp"), 1, False, False, False)
	lamp.MoveToNode(akTarget, "HEAD")
	Debug.Notification("PAX light test: light placed")
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If lamp
		lamp.Disable()
		lamp.Delete()
		lamp = None
	EndIf
EndEvent
