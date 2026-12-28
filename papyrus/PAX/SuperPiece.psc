Scriptname PAX:SuperPiece extends ActiveMagicEffect
{One Big Brother piece, worn. PAX.esp puts this on an effect of every piece's enchantment, so it runs
while the piece is worn. Each piece only counts itself in a global; the helmet (PAX:SuperHelmet) reads it.}

; The set: six pieces (left arm, right arm, torso, helmet, left leg, right leg).
int Property FullSet = 6 AutoReadOnly

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Count(akTarget, 1.0)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	Count(akTarget, -1.0)
EndEvent

Function Count(Actor akTarget, float change)
	If akTarget != Game.GetPlayer()            ; others in this armor get nothing
		Return
	EndIf
	GlobalVariable worn = Game.GetFormFromFile(0x000008EE, "PAX.esp") as GlobalVariable
	If !worn
		Debug.Notification("PAX: something is missing")
		Return
	EndIf
	float total = worn.GetValue() + change
	If total > FullSet                         ; never outside 0 to 6: keeps a stray start or finish from sticking
		total = FullSet
	ElseIf total < 0.0
		total = 0.0
	EndIf
	worn.SetValue(total)
EndFunction
