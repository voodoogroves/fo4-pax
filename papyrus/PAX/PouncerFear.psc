Scriptname PAX:PouncerFear extends ActiveMagicEffect
{Pack Pouncer's helmet: when the wearer kills something, the enemies near it run. Friends and settlers are left alone.
Runs while the helmet is worn: an effect of its worn enchantment (build/bearowl.py, fear) carries this script.
The cooldown is a timer, as in PAX:WhispererRoar: the game's clock restarts at every launch.}

float Property Cooldown = 20.0 AutoReadOnly      ; seconds before the next one
float Property Reach = 600.0 AutoReadOnly        ; how near the kill, about 8.5 m, as Dark Whisperer's roar
int Property CoolTimer = 1 AutoReadOnly
bool Property Testing = true AutoReadOnly        ; say on screen how many were caught. False for the release build

Actor wearer
Spell fear
bool cooling

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	fear = Game.GetFormFromFile(0x00000AA0, "PAX.esp") as Spell
	If !fear
		Debug.Notification("PAX fear: the spell is missing")
		Return
	EndIf
	wearer = akTarget
	cooling = false
	RegisterForRemoteEvent(wearer, "OnKill")
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	CancelTimer(CoolTimer)
	If wearer
		UnregisterForRemoteEvent(wearer, "OnKill")
	EndIf
EndEvent

Function Gather(Actor akVictim, int aiKeyword, Actor[] caught)
	Keyword kw = Game.GetForm(aiKeyword) as Keyword
	If !kw
		Return
	EndIf
	ObjectReference[] found = akVictim.FindAllReferencesWithKeyword(kw, Reach)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && who != akVictim && caught.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(wearer)
			caught.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

Event Actor.OnKill(Actor akSender, Actor akVictim)
	If akSender != wearer || !akVictim || cooling
		Return
	EndIf
	cooling = true                               ; at once, so a second kill meanwhile does not start another
	Actor[] caught = new Actor[0]
	Gather(akVictim, 0x00013794, caught)         ; ActorTypeNPC: people, synths, ghouls
	Gather(akVictim, 0x0006D7B6, caught)         ; ActorTypeSuperMutant
	Gather(akVictim, 0x00013795, caught)         ; ActorTypeCreature
	Gather(akVictim, 0x00013798, caught)         ; ActorTypeAnimal
	Gather(akVictim, 0x0002CB73, caught)         ; ActorTypeRobot
	Gather(akVictim, 0x0006B4F2, caught)         ; ActorTypeFeralGhoul
	If caught.Length == 0                        ; nobody left to scare: keep it for the next kill
		cooling = false
		Return
	EndIf
	StartTimer(Cooldown, CoolTimer)
	int i = 0
	While i < caught.Length
		wearer.DoCombatSpellApply(fear, caught[i])
		i += 1
	EndWhile
	If Testing
		Debug.Notification("PAX fear: " + caught.Length + " enemies caught")
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == CoolTimer
		cooling = false
	EndIf
EndEvent
