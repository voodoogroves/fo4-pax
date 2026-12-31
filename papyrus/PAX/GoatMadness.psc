Scriptname PAX:GoatMadness extends ActiveMagicEffect
{Black Goat's helmet: when the wearer kills something, the enemies close to the one who fell go mad and attack whoever is near (owner, 2026-12-30; it was a fear roar).
Runs while the helmet is worn: an effect of its worn enchantment (build/whisperer.py) carries this script. The explosion (madness() there) does the rest:
its reach, how long the madness lasts, and that only enemies catch it.
It replaces PAX:WhispererRoar under a new name and effect record, for old saves' sake. No cooldown: the kill is the limit (owner, 2026-12-30).
Speed, as PAX:PouncerFear: the game's OnKill comes about 3 seconds late, so the enemies near the wearer are listed every Look seconds of a fight and each is
watched for OnDying, "begins to die" (about 0.3 seconds there). OnKill is the spare, for a kill that was not on the list; one death never counts twice.}

float Property BurstSeconds = 3.0 AutoReadOnly ; how long the dark cloud and motes play on the one who fell

float Property Reach = 2100.0 AutoReadOnly     ; how far from the wearer enemies are watched, 30 m
float Property Look = 1.5 AutoReadOnly         ; seconds between two looks round, only in a fight
int Property LookTimer = 1 AutoReadOnly
int Property Remember = 12 AutoReadOnly        ; the last deaths kept, so OnKill does not repeat what OnDying did

Actor wearer
Actor[] near                                   ; the enemies of the last look, each watched for OnDying
Actor[] fallen                                 ; the last ones who set it off
bool active
Explosion madness
EffectShader burst

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	madness = Game.GetFormFromFile(0x000009DA, "PAX.esp") as Explosion       ; PAXWhispKillMadness
	If !madness
		Debug.Notification("Black Goat's madness: the explosion is missing")
		Return
	EndIf
	burst = Game.GetFormFromFile(0x0000098E, "PAX.esp") as EffectShader      ; the death cloud: dark grey cloud and motes
	near = new Actor[0]
	fallen = new Actor[0]
	active = true
	RegisterForRemoteEvent(wearer, "OnKill")
	StartTimer(Look, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
	If wearer && near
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
		If who && who != wearer && caught.Find(who) < 0 && !who.IsDead() && (near.Find(who) >= 0 || who.IsHostileToActor(wearer))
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

Function Madden(Actor akVictim)
	If !active || fallen.Find(akVictim) >= 0
		Return
	EndIf
	fallen.Add(akVictim)                         ; at once, before anything that waits for a frame
	If fallen.Length > Remember
		fallen.Remove(0)
	EndIf
	akVictim.PlaceAtMe(madness, 1, false, false)
	If burst
		burst.Play(akVictim, BurstSeconds)
	EndIf
EndFunction

Event Actor.OnDying(Actor akSender, Actor akKiller)
	If akKiller == wearer
		Madden(akSender)
	EndIf
EndEvent

Event Actor.OnKill(Actor akSender, Actor akVictim)
	If akSender == wearer && akVictim
		Madden(akVictim)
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
