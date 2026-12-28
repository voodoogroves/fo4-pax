Scriptname PAX:SuperHelmet extends ActiveMagicEffect
{The Big Brother helmet, worn. It gives the wearer the disguise ability (PAX:SuperDisguise) while all six
pieces are on (counted by PAX:SuperPiece), and takes it away when one comes off or the helmet does.
It looks once a second, since the last piece on may not be the helmet.}

int Property FullSet = 6 AutoReadOnly
int Property LookTimer = 1 AutoReadOnly

Actor wearer
GlobalVariable worn
Spell cover
bool active

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	worn = Game.GetFormFromFile(0x000008EE, "PAX.esp") as GlobalVariable
	cover = Game.GetFormFromFile(0x000008EC, "PAX.esp") as Spell
	If !worn || !cover
		Debug.Notification("PAX: something is missing")
		Return
	EndIf
	wearer = akTarget
	active = true
	StartTimer(1.0, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If active
		active = false
		CancelTimer(LookTimer)
		akTarget.RemoveSpell(cover)
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID != LookTimer || !active
		Return
	EndIf
	bool full = worn.GetValue() >= FullSet
	If full && !wearer.HasSpell(cover)
		wearer.AddSpell(cover, false)
	ElseIf !full && wearer.HasSpell(cover)
		wearer.RemoveSpell(cover)
	EndIf
	If active
		StartTimer(1.0, LookTimer)
	ElseIf wearer.HasSpell(cover)              ; the helmet came off during this look
		wearer.RemoveSpell(cover)
	EndIf
EndEvent
