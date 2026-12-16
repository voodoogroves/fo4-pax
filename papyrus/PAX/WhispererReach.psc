Scriptname PAX:WhispererReach extends ActiveMagicEffect
{The Dark Whisperer's right arm (the aiming arm): while it is worn, the vanilla pacify perks (Intimidation, Wasteland Whisperer) succeed more often.
Nothing is copied or edited: the pacify roll reads holdupPacifyChanceGlobal (vanilla 40), so the arm remembers the value on equip, adds PacifyChanceAdd,
and puts the remembered value back on unequip. That keeps another mod's value (Perfect Pacify sets 50). A mod that replaces the roll's script
(Pacify Overhaul) ignores the global, so the arm then does nothing. It grants no perk: the wearer still needs a vanilla rank, and the vanilla
conditions (aiming, range, target level) still apply. Spike: the test message comes off before release.}

float Property PacifyChanceAdd = 10.0 AutoReadOnly       ; the arm's bonus (played: the global moves the roll; 0 never worked, 50 did)

bool applied
float saved

GlobalVariable Function Chance()
	Return Game.GetFormFromFile(0x00249AD9, "Fallout4.esm") as GlobalVariable      ; holdupPacifyChanceGlobal
EndFunction

Function Heal(float afValue = 40.0) global
	; test only, from the console: cgf "PAX:WhispererReach.Heal" 40 (the console's "set" cannot name a vanilla global)
	GlobalVariable chance = Game.GetFormFromFile(0x00249AD9, "Fallout4.esm") as GlobalVariable
	chance.SetValue(afValue)
	Debug.Notification("PAX reach: pacify chance set to " + chance.GetValue() as int)
EndFunction

Event OnEffectStart(Actor akTarget, Actor akCaster)
	GlobalVariable chance = Chance()
	If akTarget != Game.GetPlayer() || applied || !chance
		Return
	EndIf
	applied = true
	saved = chance.GetValue()
	chance.SetValue(saved + PacifyChanceAdd)
	Debug.Notification("PAX reach: pacify chance " + saved as int + " -> " + chance.GetValue() as int)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	GlobalVariable chance = Chance()
	If applied && chance
		applied = false
		chance.SetValue(saved)
		Debug.Notification("PAX reach: pacify chance back to " + chance.GetValue() as int)
	EndIf
EndEvent
