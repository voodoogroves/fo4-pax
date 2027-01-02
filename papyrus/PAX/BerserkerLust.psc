Scriptname PAX:BerserkerLust extends ActiveMagicEffect
{Berserker's left leg, Bloodlust (owner, 2027-01-01): a melee kill gives the wearer Action Points back, to sprint or power attack into the next one. The kill is the limit, so no cooldown.
Runs while the leg is worn: an effect of its worn enchantment (build/berserker.py) carries this script.
As in PAX:PouncerFear, the enemies near are listed beforehand and each is watched for OnDying, since OnKill comes seconds late; OnKill is the spare,
and nobody is paid for twice.}

; Settings (script constants: changing them needs only a recompile)
bool Property Testing = true AutoReadOnly        ; messages, for the test
float Property Gain = 30.0 AutoReadOnly          ; Action Points a kill
float Property Reach = 700.0 AutoReadOnly        ; how near the wearer, 10 m; the list is up to Look seconds old
float Property Look = 1.5 AutoReadOnly           ; seconds between two looks round, only in a fight
int Property LookTimer = 1 AutoReadOnly

Actor wearer
ActorValue actionPoints
Actor[] near                                     ; the enemies of the last look, each watched for OnDying
Actor[] paid                                     ; the last few kills
bool active

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	actionPoints = Game.GetForm(0x000002D5) as ActorValue       ; as in PAX:CherryLauncher
	If !actionPoints
		Debug.Notification("Bloodlust: cannot read your Action Points")
		Return
	EndIf
	wearer = akTarget
	near = new Actor[0]
	paid = new Actor[0]
	active = true
	RegisterForRemoteEvent(wearer, "OnKill")
	StartTimer(Look, LookTimer)
	If Testing
		Debug.Notification("Bloodlust ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
	If wearer
		UnregisterForRemoteEvent(wearer, "OnKill")
		Watch(new Actor[0])
	EndIf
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
		If who && who != wearer && caught.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(wearer)
			caught.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

; The new list: watch who joined it, let go of who left
Function Watch(Actor[] now)
	Actor[] old = near
	near = now
	int i = 0
	While i < now.Length
		If old.Find(now[i]) < 0
			RegisterForRemoteEvent(now[i], "OnDying")
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < old.Length
		If old[i] && now.Find(old[i]) < 0
			UnregisterForRemoteEvent(old[i], "OnDying")
		EndIf
		i += 1
	EndWhile
EndFunction

Function LookRound()
	Actor[] now = new Actor[0]
	If wearer.IsInCombat()
		Gather(0x00013794, now)                  ; ActorTypeNPC: people, synths, ghouls
		Gather(0x0006D7B6, now)                  ; ActorTypeSuperMutant
		Gather(0x00013795, now)                  ; ActorTypeCreature
		Gather(0x00013798, now)                  ; ActorTypeAnimal
		Gather(0x0002CB73, now)                  ; ActorTypeRobot
		Gather(0x0006B4F2, now)                  ; ActorTypeFeralGhoul
	EndIf
	If active
		Watch(now)
	EndIf
EndFunction

Function Feed(Actor akVictim)
	If !active || paid.Find(akVictim) >= 0
		Return
	EndIf
	paid.Add(akVictim)                           ; at once: the spare event for the same kill may already be on its way
	If paid.Length > 10
		paid.Remove(0)
	EndIf
	int held = wearer.GetEquippedItemType(0)     ; 0 is bare fists, 1 to 6 melee weapons, as in PAX:BerserkerRoar
	If held < 0 || held > 6 || !wearer.IsInPowerArmor()
		Return
	EndIf
	wearer.RestoreValue(actionPoints, Gain)
	If Testing
		Debug.Notification("Bloodlust: +" + (Gain as int) + " AP")
	EndIf
EndFunction

Event Actor.OnDying(Actor akSender, Actor akKiller)
	If akKiller == wearer
		Feed(akSender)
	EndIf
EndEvent

Event Actor.OnKill(Actor akSender, Actor akVictim)
	If akSender == wearer && akVictim
		Feed(akVictim)
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		LookRound()
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
