Scriptname PAX:BlanketCover extends ActiveMagicEffect
{On a friend for as long as the spell lasts: they have the perk that halves blast damage (build/test/build_blanket.py). It goes when the spell runs out.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	akTarget.AddPerk(Game.GetFormFromFile(0x000009FB, "PAX.esp") as Perk)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	akTarget.RemovePerk(Game.GetFormFromFile(0x000009FB, "PAX.esp") as Perk)
EndEvent
