Scriptname PAX:PharosBeacon extends ActiveMagicEffect
{Pharos's helmet, the beacon: everyone near the wearer who is not hostile gets more damage and energy resistance for as long as they stay near. Not the wearer.
Every Round seconds each friend in range gets the shelter spell (build/pharos.py), which lasts a little longer than a round, so it runs out soon after they leave
or the helmet comes off. The old one is taken off first, so it never adds up. Runs while the helmet is worn in power armor: an effect of its worn enchantment.
Friends are found as in PAX:SentryGuardian.}

bool Property Testing = true AutoReadOnly       ; messages, for the test
float Property Radius = 980.0 AutoReadOnly      ; game units: 14 meters at about 70 units a meter (proposed)
float Property Round = 5.0 AutoReadOnly         ; seconds; the spell lasts 8
int Property RoundTimer = 1 AutoReadOnly

Actor wearer
Spell shelter
bool active
int lastCount

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	shelter = Game.GetFormFromFile(0x00000A47, "PAX.esp") as Spell      ; PAXPharosShelter
	If !shelter
		Debug.Notification("Pharos beacon: the spell is missing")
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

Function Shine()
	Actor[] friends = new Actor[0]
	Gather(0x00013794, friends)      ; ActorTypeNPC: people, synths, ghouls
	Gather(0x00013795, friends)      ; ActorTypeCreature: Dogmeat, brahmin
	Gather(0x0002CB73, friends)      ; ActorTypeRobot
	Gather(0x0006D7B6, friends)      ; ActorTypeSuperMutant
	ActorValue resist = Game.GetForm(0x000002E3) as ActorValue      ; DamageResist
	string report = ""
	int i = 0
	While i < friends.Length
		float before = friends[i].GetValue(resist)
		friends[i].DispelSpell(shelter)
		shelter.Cast(friends[i], friends[i])
		If Testing && i == 0 && friends.Length != lastCount
			Utility.Wait(0.5)
			report = " First one's damage resistance: " + before as int + " before, " + friends[i].GetValue(resist) as int + " now."
		EndIf
		i += 1
	EndWhile
	If Testing && friends.Length != lastCount
		Debug.Notification("Beacon: " + friends.Length + " friends in the light." + report)
	EndIf
	lastCount = friends.Length
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID != RoundTimer || !active
		Return
	EndIf
	If wearer.IsInPowerArmor()
		Shine()
	EndIf
	If active
		StartTimer(Round, RoundTimer)
	EndIf
EndEvent
