Scriptname PAX:SentryGuardian extends ActiveMagicEffect
{Bulwark's left arm, Guardian: when the wearer blocks in power armor while in combat, everyone within Radius who is not hostile to the wearer heals
Share of their own full health. The wearer is not healed. No cooldown: every block heals (owner, 2026-12-24).
Runs while the arm is worn (the torso until 2026-12-31): its worn enchantment holds an effect that is a copy of the Medic Pump effect carrying this script.
Block detection is as PAX:SentryTaunt.}

float Property Look = 0.1 AutoReadOnly          ; seconds between looks for a block
float Property Radius = 980.0 AutoReadOnly      ; game units: 14 meters at about 70 units a meter
float Property Share = 0.1 AutoReadOnly         ; of each one's full health, a block (owner, 2026-12-24)
int Property LookTimer = 1 AutoReadOnly
bool Property TestMessages = true AutoReadOnly  ; say on screen what a block did. False for the release build

Actor wearer
bool active
bool wasBlocking

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	active = true
	StartTimer(Look, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
EndEvent

Function Gather(int aiKeyword, Actor[] friends)
	Keyword kw = Game.GetFormFromFile(aiKeyword, "Fallout4.esm") as Keyword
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

Function Mend()
	Actor[] friends = new Actor[0]      ; everyone near who is not hostile, each once
	Gather(0x00013794, friends)      ; ActorTypeNPC: people, synths, ghouls
	Gather(0x00013795, friends)      ; ActorTypeCreature: Dogmeat, brahmin
	Gather(0x0002CB73, friends)      ; ActorTypeRobot
	Gather(0x0006D7B6, friends)      ; ActorTypeSuperMutant
	ActorValue health = Game.GetHealthAV()
	int healed = 0
	string report = ""
	int i = 0
	While i < friends.Length
		float part = friends[i].GetValuePercentage(health)      ; 0 to 1
		If part > 0.0 && part < 1.0
			friends[i].RestoreValue(health, friends[i].GetValue(health) / part * Share)
			healed += 1
			If TestMessages && healed <= 4
				report += " " + (part * 100.0) as int + "% to " + (friends[i].GetValuePercentage(health) * 100.0) as int + "%."
			EndIf
		EndIf
		i += 1
	EndWhile
	If TestMessages
		Debug.Notification("Guardian: " + friends.Length + " friends near, healed " + healed + "." + report)
	EndIf
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		bool blocking = wearer.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking && wearer.IsInPowerArmor() && wearer.IsInCombat()
			Mend()
		EndIf
		wasBlocking = blocking
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
