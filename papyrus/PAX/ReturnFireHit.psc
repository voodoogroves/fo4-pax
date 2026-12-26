Scriptname PAX:ReturnFireHit extends ActiveMagicEffect
{Juggernaut's return fire: runs on each enemy a missile's blast catches (the blast's enchantment, build/juggernaut.py, lets only those hostile to the player through).
The player staggers and barely hurts them here; the blast itself does nothing to anyone. The effect has no duration, so nothing may lean on it after the start.}

bool Property Testing = true AutoReadOnly      ; messages, for the test

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = Game.GetPlayer()
	Spell answer = Game.GetFormFromFile(0x00000B27, "PAX.esp") as Spell            ; PAXJuggernautReturnSpell
	If !akTarget || !answer || akTarget == player || akTarget.IsDead()
		Return
	EndIf
	player.DoCombatSpellApply(answer, akTarget)
	If Testing
		Debug.Notification("Return fire: hit")
	EndIf
EndEvent
