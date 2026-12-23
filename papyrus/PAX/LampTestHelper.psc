Scriptname PAX:LampTestHelper
{Console helper for the lamp test: cgf "PAX:LampTestHelper.Toggle"}

Function Toggle() global
	Actor player = Game.GetPlayer()
	Spell ability = Game.GetFormFromFile(0x800, "PAXLampTest.esp") as Spell
	If player.HasSpell(ability)
		player.RemoveSpell(ability)
		Debug.Notification("PAX lamp test removed")
	Else
		player.AddSpell(ability, false)
	EndIf
EndFunction
