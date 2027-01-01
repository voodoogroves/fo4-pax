Scriptname PAX:SapperBlanket extends ActiveMagicEffect
{Sapper's right arm: everyone near the wearer who is not hostile takes half damage from explosions for as long as they stay near. Not the wearer: the left leg does that.
Every Round seconds each friend in range gets the blast blanket (build/sapper.py), which lasts a little longer than a round, so it runs out soon after they leave or the
arm comes off. The old one is taken off first, so it never adds up. Runs while the arm is worn in power armor: an effect of its worn enchantment. Follows PAX:PharosBeacon.}

bool Property Testing = true AutoReadOnly       ; messages, for the test
float Property Radius = 980.0 AutoReadOnly      ; game units: 14 meters at about 70 units a meter (proposed)
float Property Round = 5.0 AutoReadOnly         ; seconds; the spell lasts 8
int Property RoundTimer = 1 AutoReadOnly

Actor wearer
Spell blanket
bool active
int lastCount

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	blanket = Game.GetFormFromFile(0x000009FD, "PAX.esp") as Spell      ; PAXSapperBlanket
	If !blanket
		Debug.Notification("Sapper blanket: the spell is missing")
		Return
	EndIf
	active = true
	lastCount = -1
	StartTimer(1.0, RoundTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(RoundTimer)
EndEvent

Function Gather(int aiKeyword, Actor[] friends)
	Keyword kw = Game.GetForm(aiKeyword) as Keyword
	If !kw
		Return
	EndIf
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Radius)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && !who.IsDead() && !who.IsHostileToActor(wearer) && friends.Find(who) < 0
			friends.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

Function Cover()
	Actor[] friends = new Actor[0]
	Gather(0x00013794, friends)      ; ActorTypeNPC: people, synths, ghouls
	Gather(0x00013795, friends)      ; ActorTypeCreature: Dogmeat, brahmin
	Gather(0x0002CB73, friends)      ; ActorTypeRobot
	Gather(0x0006D7B6, friends)      ; ActorTypeSuperMutant
	int i = 0
	While i < friends.Length
		friends[i].DispelSpell(blanket)
		blanket.Cast(friends[i], friends[i])
		i += 1
	EndWhile
	If Testing && friends.Length != lastCount
		Debug.Notification("Blast blanket: " + friends.Length + " friends covered")
	EndIf
	lastCount = friends.Length
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID != RoundTimer || !active
		Return
	EndIf
	If wearer.IsInPowerArmor()
		Cover()
	EndIf
	If active
		StartTimer(Round, RoundTimer)
	EndIf
EndEvent
