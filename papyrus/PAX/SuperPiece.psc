Scriptname PAX:SuperPiece extends ActiveMagicEffect
{One Super T45 piece, worn. PAX.esp puts this on an effect of every piece's enchantment, so it runs
while the piece is worn. Each piece counts itself in a global; with all six worn the wearer gets the
disguise ability (PAX:SuperDisguise), and below six it is taken away.}

; The set: six pieces (left arm, right arm, torso, helmet, left leg, right leg).
int Property FullSet = 6 AutoReadOnly

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()            ; others in this armor get nothing
		Return
	EndIf
	GlobalVariable worn = Game.GetFormFromFile(0x000008EE, "PAX.esp") as GlobalVariable
	Spell cover = Game.GetFormFromFile(0x000008EC, "PAX.esp") as Spell
	If !worn || !cover
		Debug.Notification("PAX: something is missing")
		Return
	EndIf
	float count = worn.GetValue() + 1.0
	If count > FullSet                         ; never more than the set: keeps a stray start from sticking
		count = FullSet
	EndIf
	worn.SetValue(count)
	If count >= FullSet
		akTarget.AddSpell(cover, false)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	GlobalVariable worn = Game.GetFormFromFile(0x000008EE, "PAX.esp") as GlobalVariable
	Spell cover = Game.GetFormFromFile(0x000008EC, "PAX.esp") as Spell
	If !worn || !cover
		Return
	EndIf
	float count = worn.GetValue() - 1.0
	If count < 0.0
		count = 0.0
	EndIf
	worn.SetValue(count)
	If count < FullSet
		akTarget.RemoveSpell(cover)
	EndIf
EndEvent
