Scriptname PAX:BashTest extends ActiveMagicEffect
{Test only: which signals does a bash give a script? Shows one line per attack: the animation events that arrived, then any hit and whether the game
calls it a bash. Not part of a release build: build/test/bash.sh adds it to PAX. Console: cgf "PAX:BashTest.Toggle"}

float Property Gather = 0.8 AutoReadOnly       ; seconds to collect signals into one line
float Property Rescan = 2.0 AutoReadOnly       ; seconds between looks for actors to listen to
float Property Radius = 700.0 AutoReadOnly
int Property ShowTimer = 1 AutoReadOnly
int Property ScanTimer = 2 AutoReadOnly

Actor wearer
string line
int shown
bool collecting
bool inSuit
Actor[] watched

Function Toggle() global
	Actor player = Game.GetPlayer()
	Spell ability = Game.GetFormFromFile(0x000009DF, "PAX.esp") as Spell
	If !ability
		Debug.Notification("Bash test: not in this build of PAX")
	ElseIf player.HasSpell(ability)
		player.RemoveSpell(ability)
		Debug.Notification("Bash test off")
	Else
		player.AddSpell(ability, false)
	EndIf
EndFunction

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	watched = new Actor[0]
	Listen()
	Debug.Notification("Bash test on")
	StartTimer(0.1, ScanTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	CancelTimer(ShowTimer)
	CancelTimer(ScanTimer)
	wearer = None
EndEvent

Function Listen()
	inSuit = wearer.IsInPowerArmor()
	string[] names = new string[0]
	names.Add("meleeAttackBashStart")
	names.Add("meleeAttackGun")
	names.Add("meleeAttackPowerGun")
	names.Add("meleeAttackBayonet")
	names.Add("BeginMeleeAttack")
	names.Add("weaponSwing")
	names.Add("preHitFrame")
	names.Add("HitFrame")
	int i = 0
	While i < names.Length
		UnregisterForAnimationEvent(wearer, names[i])
		RegisterForAnimationEvent(wearer, names[i])
		i += 1
	EndWhile
EndFunction

Function Note(string asWhat)
	If !collecting
		collecting = true
		line = "gun"
		int held = wearer.GetEquippedItemType(0)      ; 0 bare fists, 1 to 6 melee, 9 a gun
		If held == 0
			line = "fists"
		ElseIf held < 7
			line = "melee"
		EndIf
		If wearer.GetAnimationVariableBool("IsBlocking")
			line += ", blocking"
		EndIf
		line += ":"
		StartTimer(Gather, ShowTimer)
	EndIf
	line += " " + asWhat
EndFunction

Event OnAnimationEvent(ObjectReference akSource, string asEventName)
	If wearer
		Note(asEventName)
	EndIf
EndEvent

Event OnHit(ObjectReference akTarget, ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked, string asMaterialName)
	If !wearer
		Return
	EndIf
	If abBashAttack
		Note("[HIT: BASH]")
	ElseIf akProjectile
		Note("[hit: shot]")
	Else
		Note("[hit: not a bash]")
	EndIf
	RegisterForHitEvent(akTarget, wearer)      ; one registration is one event
EndEvent

Function Scan(int aiKeyword)
	Keyword kw = Game.GetFormFromFile(aiKeyword, "Fallout4.esm") as Keyword
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Radius)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && !who.IsDead() && watched.Find(who) < 0 && watched.Length < 100
			watched.Add(who)
			RegisterForHitEvent(who, wearer)
		EndIf
		i += 1
	EndWhile
EndFunction

Event OnTimer(int aiTimerID)
	If !wearer
		Return
	EndIf
	If aiTimerID == ShowTimer
		shown += 1
		collecting = false
		Debug.Notification(shown + " " + line)
	ElseIf aiTimerID == ScanTimer
		If wearer.IsInPowerArmor() != inSuit      ; the suit has its own animation graph: listen again
			Listen()
		EndIf
		Scan(0x00013794)      ; ActorTypeNPC
		Scan(0x00013795)      ; ActorTypeCreature
		Scan(0x0002CB73)      ; ActorTypeRobot
		Scan(0x0006D7B6)      ; ActorTypeSuperMutant
		Scan(0x000EAFB7)      ; ActorTypeGhoul
		StartTimer(Rescan, ScanTimer)
	EndIf
EndEvent
