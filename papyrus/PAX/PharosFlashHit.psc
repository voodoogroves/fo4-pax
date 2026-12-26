Scriptname PAX:PharosFlashHit extends ActiveMagicEffect
{Pharos's flash: runs on each enemy a blast catches (the blast's enchantment, build/pharos.py, lets only those hostile to the player through).
The player staggers them here; the blast itself does nothing to anyone. The effect has no duration, so nothing may lean on it after the start.}

bool Property Testing = true AutoReadOnly      ; messages, for the test

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = Game.GetPlayer()
	Spell shove = Game.GetFormFromFile(0x00000A27, "PAX.esp") as Spell             ; PAXPharosStagger
	If !akTarget || !shove || akTarget == player || akTarget.IsDead()
		Return
	EndIf
	player.DoCombatSpellApply(shove, akTarget)
	If Testing
		Debug.Notification("Flash caught an enemy")
	EndIf
EndEvent
