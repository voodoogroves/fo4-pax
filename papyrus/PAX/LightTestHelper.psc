Scriptname PAX:LightTestHelper
{Console helper for the light test: cgf "PAX:LightTestHelper.Toggle"}

Function Toggle() global
	Actor player = Game.GetPlayer()
	Spell ability = Game.GetFormFromFile(0x800, "PAXLightTest.esp") as Spell
	If player.HasSpell(ability)
		player.RemoveSpell(ability)
		Debug.Notification("PAX light test removed")
	Else
		player.AddSpell(ability, false)
	EndIf
EndFunction
