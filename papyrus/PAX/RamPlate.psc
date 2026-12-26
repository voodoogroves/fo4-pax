Scriptname PAX:RamPlate extends PAX:Defend
{Juggernaut's left arm: every block with fists or a melee weapon (PAX:Defend) lets off one small sonic burst at the arm, and every enemy close in front takes a big stagger, which walks them
back. No damage. Not a throw: the first version knocked them down as the Pain Train does, and lying down and getting up kept two super mutants out of the fight for good.
Not on a gun bash: that made it an attack, and could lock a boss down. No cooldown (all owner, 2026-12-26).
Only those hostile to the wearer are touched, so never settlers or companions. Runs while the arm is worn: an effect of its worn enchantment (build/juggernaut.py).
People are found as in PAX:PharosBeacon.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter. How big the stagger is: STAGGER_POWER in build/juggernaut.py.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Reach = 220.0 AutoReadOnly      ; about 3 meters
float Property HalfAngle = 60.0 AutoReadOnly   ; degrees to each side of straight ahead
float Property Ahead = 50.0 AutoReadOnly       ; where the burst shows: this far ahead (90, and one on each enemy too, was too much: owner, 2026-12-26)
float Property Height = 65.0 AutoReadOnly      ; and this high; the model itself sits 32 higher

Actor wearer
Spell stagger
Explosion burst
Sound[] booms                                  ; the sound test (owner, 2026-12-26: maybe a bigger thunk): the next one with every block. Keep one, drop the rest
string[] boomNames
int nextBoom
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
	booms = new Sound[0]
	boomNames = new string[0]
	Sound boom = Game.GetFormFromFile(0x00000CBF, "ccSWKFO4001-AstronautPowerArmor.esm") as Sound      ; the Captain Cosmos sonic rifle, if installed (owner's pick)
	If !boom
		boom = Game.GetForm(0x00101672) as Sound                                   ; the mirelurk king's sonic blast
	EndIf
	Try(boom, "sonic (as before)")
	Try(Game.GetForm(0x002313ED) as Sound, "sledgehammer on metal")
	Try(Game.GetForm(0x000F4917) as Sound, "behemoth step")
	Try(Game.GetForm(0x001678FF) as Sound, "cryopod bang")
	Try(Game.GetForm(0x000D2AA0) as Sound, "Liberty Prime step")
	Try(Game.GetForm(0x001A7FEE) as Sound, "vault door shut")
	nextBoom = 0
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

Function Try(Sound akSound, string asName)
	If akSound
		booms.Add(akSound)
		boomNames.Add(asName)
	EndIf
EndFunction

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

Function Defended()
	If !active || busy || HoldsGun()           ; with a gun out it is a bash, not a block
		Return
	EndIf
	busy = true                                ; the search takes a few frames, and a second block must not start another
	If booms.Length > 0
		booms[nextBoom].Play(wearer)
		If Testing
			Debug.Notification("Sound " + (nextBoom + 1) + ": " + boomNames[nextBoom])
		EndIf
		nextBoom = (nextBoom + 1) % booms.Length
	EndIf
	Show()
	Actor[] caught = new Actor[0]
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
