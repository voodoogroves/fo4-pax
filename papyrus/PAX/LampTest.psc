Scriptname PAX:LampTest extends ActiveMagicEffect
{Lamp toggle test: listens on the player for the Pip-Boy light's animation events (the power armor helmet lamp is the Pip-Boy light with an override light) and shows a message for each.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	Bool a = RegisterForAnimationEvent(akTarget, "pipboyLightOn")
	Bool b = RegisterForAnimationEvent(akTarget, "pipboyLightOff")
	Debug.Notification("PAX lamp test: listening (on " + a + ", off " + b + ")")
EndEvent

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	Debug.Notification("PAX lamp test: " + asEventName)
	Debug.Trace("PAX lamp test: " + asEventName)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	UnregisterForAnimationEvent(akTarget, "pipboyLightOn")
	UnregisterForAnimationEvent(akTarget, "pipboyLightOff")
EndEvent
