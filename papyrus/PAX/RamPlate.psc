Scriptname PAX:RamPlate extends ActiveMagicEffect
{Juggernaut's left arm: a melee hit caught on a block, with fists or a melee weapon, lets off one small sonic burst at the arm, and the attacker and every enemy close
in front take a big stagger, which walks them back. No damage. Only a hit that was really blocked: raising the block alone staggered everyone, over and over
(owner, 2026-12-26), so this does not use PAX:Defend. Not a throw: the first version knocked them down as the Pain Train does, and lying down and getting up kept
two super mutants out of the fight for good. Not on a gun bash: that made it an attack, and could lock a boss down. No cooldown (all owner, 2026-12-26).
Only those hostile to the wearer are touched, so never settlers or companions. Runs while the arm is worn: an effect of its worn enchantment (build/juggernaut.py).
People are found as in PAX:PharosBeacon.
What counts as blocked: the game's own word (OnHit's abHitBlocked), or a weapon's hit without a projectile, from the front and close, while the block is up.
The two together work (owner, 2026-12-26); which of them does the work was not noted.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter. How big the stagger is: STAGGER_POWER in build/juggernaut.py.
float Property Reach = 220.0 AutoReadOnly      ; about 3 meters
float Property HalfAngle = 60.0 AutoReadOnly   ; degrees to each side of straight ahead
float Property Ahead = 50.0 AutoReadOnly       ; where the burst shows: this far ahead (90, and one on each enemy too, was too much: owner, 2026-12-26)
float Property Height = 65.0 AutoReadOnly      ; and this high; the model itself sits 32 higher

Actor wearer
Spell stagger
Explosion burst
Sound thunk
Keyword noStagger
ObjectReference point
bool active
bool busy

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	stagger = Game.GetFormFromFile(0x00000B1A, "PAX.esp") as Spell                 ; PAXJuggernautRamStagger
	burst = Game.GetFormFromFile(0x00000B1B, "PAX.esp") as Explosion               ; PAXJuggernautRamBurst: only a look
	noStagger = Game.GetForm(0x001C5020) as Keyword                                ; those the game never staggers
	thunk = Game.GetForm(0x000F4917) as Sound                                      ; a behemoth's step, the deep part (owner's pick out of six)
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !stagger || !burst || !noStagger || !marker
		Debug.Notification("Ram plate: something is missing")
		Return
	EndIf
	active = true
	point = wearer.PlaceAtMe(marker, 1, false, false)
	If !active
		RemovePoint()                          ; taken off while the point was being made
		Return
	EndIf
	RegisterForHitEvent(wearer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	UnregisterForAllHitEvents()
	RemovePoint()
EndEvent

Function RemovePoint()
	ObjectReference old = point
	point = None
	If old
		old.Disable()
		old.Delete()
	EndIf
EndFunction

Function Gather(int aiKeyword, Actor[] caught)
	Keyword kw = Game.GetForm(aiKeyword) as Keyword
	If !kw
		Return
	EndIf
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Reach)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && caught.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(wearer) && Math.Abs(wearer.GetHeadingAngle(who)) <= HalfAngle
			caught.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

; The look: an explosion cannot be moved, so the point goes there first
Function Show()
	float heading = wearer.GetAngleZ()
	If point
		point.MoveTo(wearer, Ahead * Math.Sin(heading), Ahead * Math.Cos(heading), Height, false)
	EndIf
	If point
		point.PlaceAtMe(burst, 1, false, false)
	EndIf
EndFunction

Event OnHit(ObjectReference akTarget, ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked, string asMaterialName)
	Actor attacker = akAggressor as Actor
	bool raised = wearer && wearer.GetAnimationVariableBool("IsBlocking")      ; asked first: the block may drop soon
	If active && attacker && attacker != wearer && !busy && wearer.IsInPowerArmor() && wearer.GetEquippedItemType(0) <= 6      ; 7 and up are guns: they cannot block
		bool caught = raised && !akProjectile && (akSource as Weapon) && wearer.GetDistance(attacker) < 400.0 && Math.Abs(wearer.GetHeadingAngle(attacker)) <= 90.0
		If abHitBlocked || caught
			Answer(attacker)
		EndIf
	EndIf
	If active
		RegisterForHitEvent(wearer)            ; one registration is one event
	EndIf
EndEvent

Function Answer(Actor akAttacker)
	busy = true
	If thunk
		thunk.Play(wearer)
	EndIf
	Show()
	Actor[] caught = new Actor[0]
	If !akAttacker.IsDead() && akAttacker.IsHostileToActor(wearer)
		caught.Add(akAttacker)                 ; also one with a longer reach than ours
	EndIf
	Gather(0x00013794, caught)                 ; ActorTypeNPC: people, synths, ghouls
	Gather(0x0006D7B6, caught)                 ; ActorTypeSuperMutant
	Gather(0x00013795, caught)                 ; ActorTypeCreature
	Gather(0x00013798, caught)                 ; ActorTypeAnimal
	Gather(0x0002CB73, caught)                 ; ActorTypeRobot
	Gather(0x0006B4F2, caught)                 ; ActorTypeFeralGhoul
	int i = 0
	While i < caught.Length && active
		If !caught[i].HasKeyword(noStagger)
			wearer.DoCombatSpellApply(stagger, caught[i])
		EndIf
		i += 1
	EndWhile
	busy = false
EndFunction
