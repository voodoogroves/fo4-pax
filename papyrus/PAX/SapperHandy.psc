Scriptname PAX:SapperHandy extends ActiveMagicEffect
{Sapper's torso, Handy: the perk does the work (build/sapper.py). This only adds the Creation Club grenade pack's two tools to the perk's list, if the pack is there,
so that the pack is not required. Runs once each time the torso goes on.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	FormList tools = Game.GetFormFromFile(0x000009F5, "PAX.esp") as FormList      ; PAXSapperMoreTools
	If !tools
		Debug.Notification("Handy: the tool list is missing")
		Return
	EndIf
	Add(tools, 0x00000204)      ; ccSBJFO4004_Nailgun
	Add(tools, 0x0000004B)      ; ccSBJFO4003_SawBladeLauncherFIX
EndEvent

Function Add(FormList akTools, int aiForm)
	If !Game.IsPluginInstalled("ccsbjfo4003-grenade.esl")
		Return
	EndIf
	Form tool = Game.GetFormFromFile(aiForm, "ccsbjfo4003-grenade.esl")
	If tool && !akTools.HasForm(tool)
		akTools.AddForm(tool)
	EndIf
EndFunction
