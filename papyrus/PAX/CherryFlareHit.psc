Scriptname PAX:CherryFlareHit extends ActiveMagicEffect
{Cherry Bomb's flares: runs on each enemy a blast catches (the blast's enchantment, build/cherrybomb.py, lets only those hostile to the player
through). The player deals the damage here, not the blast, so that a kill counts as theirs: blasts from the script's points earned no XP (played 2026-12-25).
The effect has no duration, so nothing here may lean on the effect itself after the start.}

bool Property Testing = true AutoReadOnly      ; false for the release build

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = Game.GetPlayer()
	Spell hurt = Game.GetFormFromFile(0x00000A86, "PAX.esp") as Spell              ; PAXCherryCredit, 20 damage
	If !akTarget || !hurt || akTarget == player || akTarget.IsDead()
		Return
	EndIf
	player.DoCombatSpellApply(hurt, akTarget)
	If Testing
		Utility.Wait(0.5)
		If akTarget.IsDead()
			Debug.Notification("Cherry kill, yours: " + (akTarget.GetKiller() == player))
		EndIf
	EndIf
EndEvent
