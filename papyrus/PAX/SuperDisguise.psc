Scriptname PAX:SuperDisguise extends ActiveMagicEffect
{The Big Brother disguise. While the ability is on the player, they join the super mutant
faction when out of combat. The first hit that they or a companion land on a super mutant or mutant
hound ends it, until they have been out of combat for a while.}

; Settings (script constants).
int Property Quiet = 60 AutoReadOnly           ; seconds out of combat before cover returns (owner, 2026-12-31; was 20)
float Property Reach = 6000.0 AutoReadOnly     ; how far to watch for mutants, in game units
int Property LookTimer = 1 AutoReadOnly
bool Property TestMessages = true AutoReadOnly ; the "PAX disguise" messages; false for the release build

Actor wearer
Faction mutants
Keyword mutantKind
Keyword behemothKind
Keyword animalKind
Race houndRace
bool active
bool covered
bool blown
int calm

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	mutants = Game.GetForm(0x00058305) as Faction          ; SuperMutantFaction
	mutantKind = Game.GetForm(0x0006D7B6) as Keyword       ; ActorTypeSuperMutant
	behemothKind = Game.GetForm(0x0014F6A5) as Keyword     ; ActorTypeSuperMutantBehemoth
	animalKind = Game.GetForm(0x00013798) as Keyword       ; ActorTypeAnimal
	houndRace = Game.GetForm(0x00090C33) as Race           ; FEVHoundRace
	If !mutants || !mutantKind || !behemothKind || !animalKind || !houndRace
		Debug.Notification("PAX disguise: something is missing")
		Return
	EndIf
	active = true
	Tell("PAX disguise: on")
	StartTimer(1.0, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If active
		active = false
		CancelTimer(LookTimer)
		UnregisterForAllHitEvents()
		wearer.RemoveFromFaction(mutants)
		Tell("PAX disguise: off")
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID != LookTimer || !active
		Return
	EndIf
	If blown
		If wearer.IsInCombat()
			calm = 0
		Else
			calm += 1
			If calm >= Quiet
				blown = false
			EndIf
		EndIf
	EndIf
	If !blown && !covered && !wearer.IsInCombat()
		wearer.AddToFaction(mutants)
		covered = true
		Tell("PAX disguise: you pass for one of them")
	EndIf
	If covered
		Watch(wearer.FindAllReferencesWithKeyword(mutantKind, Reach), false)
		Watch(wearer.FindAllReferencesWithKeyword(behemothKind, Reach), false)
		Watch(wearer.FindAllReferencesWithKeyword(animalKind, Reach), true)
	EndIf
	If active
		StartTimer(1.0, LookTimer)
	EndIf
EndEvent

Function Tell(string words)
	If TestMessages
		Debug.Notification(words)
	EndIf
EndFunction

Function Watch(ObjectReference[] near, bool houndsOnly)
	int i = 0
	While near && i < near.Length
		Actor one = near[i] as Actor
		If one && !one.IsDead() && (!houndsOnly || one.GetRace() == houndRace)
			RegisterForHitEvent(one)
		EndIf
		i += 1
	EndWhile
EndFunction

Event OnHit(ObjectReference akTarget, ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked, string asMaterialName)
	If !active || !covered
		Return
	EndIf
	Actor attacker = akAggressor as Actor
	If attacker && (attacker == wearer || attacker.IsPlayerTeammate())
		covered = false
		blown = true
		calm = 0
		UnregisterForAllHitEvents()
		wearer.RemoveFromFaction(mutants)
		Tell("PAX disguise: your cover is blown")
	Else
		RegisterForHitEvent(akTarget)          ; someone else's hit: keep watching this one
	EndIf
EndEvent
