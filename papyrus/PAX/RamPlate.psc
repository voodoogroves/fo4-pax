Scriptname PAX:RamPlate extends PAX:Defend
{Juggernaut's left arm: every block with fists or a melee weapon (PAX:Defend) lets off a sonic burst, and every enemy close in front takes a big stagger, which walks them
back. No damage. Not a throw: the first version knocked them down as the Pain Train does, and lying down and getting up kept two super mutants out of the fight for good.
Not on a gun bash: that made it an attack, and could lock a boss down. No cooldown (all owner, 2026-12-26).
Only those hostile to the wearer are touched, so never settlers or companions. Runs while the arm is worn: an effect of its worn enchantment (build/juggernaut.py).
People are found as in PAX:PharosBeacon.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter. How big the stagger is: STAGGER_POWER in build/juggernaut.py.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Reach = 220.0 AutoReadOnly      ; about 3 meters
float Property HalfAngle = 60.0 AutoReadOnly   ; degrees to each side of straight ahead
float Property Ahead = 90.0 AutoReadOnly       ; where the wearer's own burst shows: this far ahead
float Property Height = 90.0 AutoReadOnly      ; and this high; the same height on those it hits

Actor wearer
Spell stagger
Explosion burst
Sound boom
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
	boom = Game.GetFormFromFile(0x00000CBF, "ccSWKFO4001-AstronautPowerArmor.esm") as Sound      ; the Captain Cosmos sonic rifle, if installed (owner's pick)
	If !boom
		boom = Game.GetForm(0x00101672) as Sound                                   ; the mirelurk king's sonic blast
	EndIf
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
	Watch(wearer)
	If Testing
		Debug.Notification("Ram plate ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	Unwatch()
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

; The look, at a spot beside someone: an explosion cannot be moved, so the point goes there first
Function Show(ObjectReference akAt, float afX, float afY)
	If point
		point.MoveTo(akAt, afX, afY, Height, false)
	EndIf
	If point
		point.PlaceAtMe(burst, 1, false, false)
	EndIf
EndFunction

Function Defended()
	If !active || busy || HoldsGun()           ; with a gun out it is a bash, not a block
		Return
	EndIf
	busy = true                                ; the search takes a few frames, and a second block must not start another
	If boom
		boom.Play(wearer)
	EndIf
	float heading = wearer.GetAngleZ()
	Show(wearer, Ahead * Math.Sin(heading), Ahead * Math.Cos(heading))
	Actor[] caught = new Actor[0]
	Gather(0x00013794, caught)                 ; ActorTypeNPC: people, synths, ghouls
	Gather(0x0006D7B6, caught)                 ; ActorTypeSuperMutant
	Gather(0x00013795, caught)                 ; ActorTypeCreature
	Gather(0x00013798, caught)                 ; ActorTypeAnimal
	Gather(0x0002CB73, caught)                 ; ActorTypeRobot
	Gather(0x0006B4F2, caught)                 ; ActorTypeFeralGhoul
	int i = 0
	While i < caught.Length && active          ; everyone first, then the looks: those take a frame each
		If !caught[i].HasKeyword(noStagger)
			wearer.DoCombatSpellApply(stagger, caught[i])
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < caught.Length && active
		Show(caught[i], 0.0, 0.0)
		i += 1
	EndWhile
	If Testing && caught.Length > 0
		Debug.Notification("Ram plate: " + caught.Length + " staggered")
	EndIf
	busy = false
EndFunction
