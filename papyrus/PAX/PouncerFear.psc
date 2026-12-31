Scriptname PAX:PouncerFear extends ActiveMagicEffect
{Pack Pouncer's helmet: when the wearer kills something, the enemies near the wearer run. Friends and settlers are left alone.
Runs while the helmet is worn: an effect of its worn enchantment (build/bearowl.py, fear) carries this script.
Speed matters (owner, 2026-12-30: the first version was late). Looking for enemies takes many script calls and most wait for a game frame, so
they are listed beforehand, every Look seconds of a fight, and each is watched for OnDying, "begins to die". OnKill is the spare, for a kill
that was not on the list.
The look and sound are the Yao Guai roar's own (owner): its screen effect sits on an explosion with no damage, and the roar is one of two sounds.
The cooldown is a timer, as in PAX:WhispererRoar: the game's clock restarts at every launch.}

float Property Cooldown = 20.0 AutoReadOnly      ; seconds before the next one
float Property Reach = 700.0 AutoReadOnly        ; how near the wearer, 10 m; the list is up to Look seconds old
float Property Look = 1.5 AutoReadOnly           ; seconds between two looks round, only in a fight
int Property CoolTimer = 1 AutoReadOnly
int Property LookTimer = 2 AutoReadOnly
bool Property Testing = false AutoReadOnly        ; say on screen how many were caught and how fast. False for the release build

Actor wearer
Spell fear
Actor[] near                                     ; the enemies of the last look, each watched for OnDying
bool active
bool cooling
Explosion jolt
Sound[] roars

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	fear = Game.GetFormFromFile(0x00000AA0, "PAX.esp") as Spell
	If !fear
		Debug.Notification("PAX fear: the spell is missing")
		Return
	EndIf
	jolt = Game.GetForm(0x001073CC) as Explosion    ; YaoGuaiRoarFearImodExplosion
	roars = new Sound[0]
	roars.Add(Game.GetForm(0x00101AF7) as Sound)    ; NPCYaoGuaiTauntWarnA
	roars.Add(Game.GetForm(0x0010222A) as Sound)    ; NPCYaoGuaiTauntWarnB
	wearer = akTarget
	near = new Actor[0]
	cooling = false
	active = true
	RegisterForRemoteEvent(wearer, "OnKill")
	StartTimer(Look, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(CoolTimer)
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

Function Scare(Actor akVictim)
	If cooling || !active
		Return
	EndIf
	cooling = true                               ; at once, so a second kill meanwhile does not start another
	float began = Utility.GetCurrentRealTime()
	Actor[] herd = near
	int others = herd.Length
	If herd.Find(akVictim) >= 0
		others -= 1
	EndIf
	If others <= 0                               ; nobody left to scare: keep it for the next kill
		cooling = false
		Return
	EndIf
	StartTimer(Cooldown, CoolTimer)
	int pick = Utility.RandomInt(0, 1)
	If roars[pick]
		roars[pick].Play(wearer)
	EndIf
	If jolt
		wearer.PlaceAtMe(jolt, 1, false, false)
	EndIf
	int i = 0
	While i < herd.Length
		If herd[i] && herd[i] != akVictim
			wearer.DoCombatSpellApply(fear, herd[i])
		EndIf
		i += 1
	EndWhile
	If Testing
		Debug.Notification("PAX fear: roar " + (pick + 1) + ", " + others + " caught in " + (Utility.GetCurrentRealTime() - began) + " s")
	EndIf
EndFunction

Event Actor.OnDying(Actor akSender, Actor akKiller)
	If akKiller == wearer
		Scare(akSender)
	EndIf
EndEvent

Event Actor.OnKill(Actor akSender, Actor akVictim)
	If akSender != wearer || !akVictim
		Return
	EndIf
	Scare(akVictim)
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == CoolTimer
		cooling = false
	ElseIf aiTimerID == LookTimer && active
		LookRound()
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
