Scriptname PAX:RamPlate extends PAX:Defend
{Juggernaut's left arm: every block with fists or a melee weapon (PAX:Defend) knocks back every enemy close in front, the way the game's Pain Train does it. No damage of its own.
Giants are too heavy: they stagger. Only those hostile to the wearer are touched, so never settlers or companions. Not on a gun bash: that made it an attack, and could
lock a boss down (owner, 2026-12-26). No cooldown (owner, same day).
Runs while the arm is worn: an effect of its worn enchantment (build/juggernaut.py). People are found as in PAX:PharosBeacon.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Reach = 220.0 AutoReadOnly      ; about 3 meters
float Property HalfAngle = 60.0 AutoReadOnly   ; degrees to each side of straight ahead
float Property Force = 5.5 AutoReadOnly        ; 8 threw them too far (owner, 2026-12-26); meant for about half the distance. Pain Train's is 9

Actor wearer
Spell stagger
Sound clang
Keyword noStagger
Keyword behemoth
Keyword queen
bool active
bool busy

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	stagger = Game.GetFormFromFile(0x00000B1A, "PAX.esp") as Spell                 ; PAXJuggernautRamStagger
	clang = Game.GetForm(0x0024995D) as Sound                                      ; UIPerkPainTrainImpact
	noStagger = Game.GetForm(0x001C5020) as Keyword                                ; what Pain Train leaves alone
	behemoth = Game.GetForm(0x0014F6A5) as Keyword
	queen = Game.GetForm(0x00108178) as Keyword
	If !stagger || !noStagger || !behemoth || !queen
		Debug.Notification("Ram plate: something is missing")
		Return
	EndIf
	active = true
	Watch(wearer)
	If Testing
		Debug.Notification("Ram plate ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	Unwatch()
EndEvent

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

Function Defended()
	If !active || busy || HoldsGun()           ; with a gun out it is a bash, not a block
		Return
	EndIf
	busy = true                                ; the search takes a few frames, and a second block must not start another
	Actor[] caught = new Actor[0]
	Gather(0x00013794, caught)                 ; ActorTypeNPC: people, synths, ghouls
	Gather(0x0006D7B6, caught)                 ; ActorTypeSuperMutant
	Gather(0x00013795, caught)                 ; ActorTypeCreature
	Gather(0x00013798, caught)                 ; ActorTypeAnimal
	Gather(0x0002CB73, caught)                 ; ActorTypeRobot
	Gather(0x0006B4F2, caught)                 ; ActorTypeFeralGhoul
	If !active || caught.Length == 0
		busy = false
		Return
	EndIf
	If clang
		clang.Play(wearer)
	EndIf
	int i = 0
	While i < caught.Length
		Actor who = caught[i]
		If who.HasKeyword(noStagger) || who.HasKeyword(behemoth) || who.HasKeyword(queen)
			wearer.DoCombatSpellApply(stagger, who)
		Else
			wearer.PushActorAway(who, Force)
		EndIf
		i += 1
	EndWhile
	If Testing
		Debug.Notification("Ram plate: " + caught.Length + " shoved")
	EndIf
	busy = false
EndFunction
