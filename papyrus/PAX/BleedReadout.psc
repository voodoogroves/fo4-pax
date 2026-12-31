Scriptname PAX:BleedReadout extends ActiveMagicEffect
{For testing only: what the enemy you are punching loses each second, so a bleed can be read off the screen.
Follows the nearest living enemy that has lost health. When it stops losing any, one line shows its last seconds, oldest first:
"PAX bleed: 61 8 8 8". One line at the end, not one a second, because the game queues messages and they would lag behind.
"MAD" after "PAX bleed" means the enemy had the frenzy on it when the line began.
On the right arm of Pack Pouncer (build/bearowl.py, READOUT) or Black Goat (build/whisperer.py, READOUT). Leave it out of a release.}

float Property Reach = 1000.0 AutoReadOnly       ; how far to look for enemies, about 14 m
int Property Keep = 8 AutoReadOnly               ; how many seconds the line shows
int Property LookTimer = 1 AutoReadOnly

Actor wearer
Actor enemy
ActorValue health
float before
float beforeTime
float[] losses
MagicEffect frenzy
bool mad
bool active

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	health = Game.GetHealthAV()
	losses = new float[0]
	frenzy = Game.GetForm(0x000E98E2) as MagicEffect      ; the HalluciGen grenade's, which Black Goat uses
	active = true
	Debug.Notification("PAX bleed: readout on")
	StartTimer(1.0, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
EndEvent

; The nearest living enemy, by the game's own keyword for each kind of actor
Actor Function Nearest()
	Actor best = None
	float bestFar = Reach
	int[] kinds = new int[0]
	kinds.Add(0x00013794)                        ; ActorTypeNPC
	kinds.Add(0x00013795)                        ; ActorTypeCreature
	kinds.Add(0x0002CB73)                        ; ActorTypeRobot
	kinds.Add(0x0006D7B6)                        ; ActorTypeSuperMutant
	kinds.Add(0x00013798)                        ; ActorTypeAnimal
	kinds.Add(0x0006B4F2)                        ; ActorTypeFeralGhoul
	int k = 0
	While k < kinds.Length
		Keyword kind = Game.GetForm(kinds[k]) as Keyword
		If kind
			ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kind, Reach)
			int i = 0
			While i < found.Length
				Actor who = found[i] as Actor
				If who && who != wearer && !who.IsDead() && who.IsHostileToActor(wearer) && who.GetDistance(wearer) < bestFar
					best = who
					bestFar = who.GetDistance(wearer)
				EndIf
				i += 1
			EndWhile
		EndIf
		k += 1
	EndWhile
	Return best
EndFunction

Function Say(string end)
	string line = "PAX bleed:"
	If mad
		line = "PAX bleed MAD:"
	EndIf
	int i = 0
	If losses.Length > Keep
		i = losses.Length - Keep
	EndIf
	While i < losses.Length
		line += " " + Math.Floor(losses[i] + 0.5)
		i += 1
	EndWhile
	Debug.Notification(line + end)
	losses.Clear()
EndFunction

Function Look()
	If enemy && losses.Length > 0
		; keep to this one until its bleed is over
	Else
		Actor now = Nearest()
		If now != enemy
			enemy = now
			If enemy
				before = enemy.GetValue(health)
				beforeTime = Utility.GetCurrentRealTime()
			EndIf
			Return
		EndIf
	EndIf
	If !enemy
		Return
	EndIf
	float value = enemy.GetValue(health)
	float time = Utility.GetCurrentRealTime()
	float loss = 0.0
	If time > beforeTime
		loss = (before - value) / (time - beforeTime)    ; a second each, however late the timer was
	EndIf
	before = value
	beforeTime = time
	If enemy.IsDead()
		If losses.Length > 0
			Say(" (dead)")
		EndIf
		enemy = None
	ElseIf loss > 0.5
		If losses.Length == 0
			mad = frenzy && enemy.HasMagicEffect(frenzy)
		EndIf
		losses.Add(loss)
	ElseIf losses.Length > 0
		Say("")
	EndIf
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		Look()
		If active
			StartTimer(1.0, LookTimer)
		EndIf
	EndIf
EndEvent
