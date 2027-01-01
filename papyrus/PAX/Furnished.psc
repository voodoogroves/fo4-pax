Scriptname PAX:Furnished extends ActiveMagicEffect
{At Ease and Fine Manipulation (PAX:AtEase, PAX:FineManipulation; build/furniture.py): while the training is learned the player has a keyword, and the power armor race has bed and bench entries that ask for it. Furniture leaves you in third person in power armor, which goes wrong under low ceilings, so you always step out in first (owner, 2026-12-31).}

bool busy = false

; Which keyword, and which furniture: the two trainings answer.
int Function Gate()
	return 0
EndFunction

bool Function Mine(ObjectReference piece)
	return false
EndFunction

bool Function Has(ObjectReference piece, int keywordId)
	return piece.HasKeyword(Game.GetForm(keywordId) as Keyword)
EndFunction

Event OnEffectStart(Actor akTarget, Actor akCaster)
	akTarget.AddKeyword(Game.GetFormFromFile(Gate(), "PAX.esp") as Keyword)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	akTarget.RemoveKeyword(Game.GetFormFromFile(Gate(), "PAX.esp") as Keyword)
EndEvent

Event OnPlayerUseWorkBench(ObjectReference akWorkBench)
	if Mine(akWorkBench)
		Utility.Wait(3.0)
		StepOut()
	endif
EndEvent

Event OnGetUp(ObjectReference akFurniture)
	if Mine(akFurniture)
		StepOut()
	endif
EndEvent

; Wait until the player stands, however long they craft, then first person; twice, in case the way out is still playing.
Function StepOut()
	Actor player = Game.GetPlayer()
	if busy || !player.IsInPowerArmor()
		return
	endif
	busy = true
	while player.GetSitState() != 0
		Utility.Wait(0.3)
	endwhile
	if player.IsInPowerArmor()
		Game.ForceFirstPerson()
		Utility.Wait(1.0)
		if player.GetSitState() == 0
			Game.ForceFirstPerson()
		endif
	endif
	busy = false
EndFunction
