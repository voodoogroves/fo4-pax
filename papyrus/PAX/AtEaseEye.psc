Scriptname PAX:AtEaseEye extends ActiveMagicEffect
{Test: on only while the player is in first person (the effect's condition, IsPC1stPerson). PAXTestEye is -1 while it is on, else when it went off, in real seconds since the game was started. Records: build/test/build_atease.py.}

GlobalVariable Function When() global
	return Game.GetFormFromFile(0x802, "PAXAtEase.esp") as GlobalVariable
EndFunction

Event OnEffectStart(Actor akTarget, Actor akCaster)
	When().SetValue(-1.0)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	When().SetValue(Utility.GetCurrentRealTime())
EndEvent
