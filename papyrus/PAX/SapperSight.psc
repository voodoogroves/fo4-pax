Scriptname PAX:SapperSight extends ActiveMagicEffect
{Sapper's helmet, the hazard sight: everything nearby that can blow up is lit up (armed mines, trap bombs, gas, oxygen and fuel tanks, cars). What counts is the list
PAXSapperHazards, which build/sapper.py reads from the game. Every Round seconds it looks again: new things are lit, and what is gone, blown up or out of range is put out.
Runs while the helmet is worn in power armor: an effect of its worn enchantment.
The look is the game's own red "hostile" glow from Detect Life, picked by the owner in game over two fainter ones (2026-12-26).}

bool Property Testing = false AutoReadOnly     ; says how many things are lit
float Property Radius = 2000.0 AutoReadOnly    ; game units: about 28 meters (proposed)
float Property Round = 2.0 AutoReadOnly        ; seconds
int Property Most = 40 AutoReadOnly            ; lit at once, for the frame rate
int Property RoundTimer = 1 AutoReadOnly

Actor wearer
FormList hazards
EffectShader glow
ObjectReference[] lit
bool active
int lastCount

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	hazards = Game.GetFormFromFile(0x000009F8, "PAX.esp") as FormList      ; PAXSapperHazards
	glow = Game.GetForm(0x0022517E) as EffectShader                        ; DetectLifeHostileFXS
	If !hazards || !glow
		Debug.Notification("Hazard sight: its list or its glow is missing")
		Return
	EndIf
	lit = new ObjectReference[0]
	lastCount = -1
	active = true
	RegisterForRemoteEvent(wearer, "OnPlayerLoadGame")
	StartTimer(1.0, RoundTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(RoundTimer)
	PutOut()
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	PutOut()                                    ; whatever a save kept lit; the next round lights them again
EndEvent

Function PutOut()
	If !lit || !glow
		Return
	EndIf
	int i = lit.Length - 1
	While i >= 0
		If lit[i]
			glow.Stop(lit[i])
		EndIf
		i -= 1
	EndWhile
	lit = new ObjectReference[0]
EndFunction

bool Function Live(ObjectReference akThing)
	Return akThing && !akThing.IsDeleted() && !akThing.IsDisabled() && !akThing.IsDestroyed() && akThing.Is3DLoaded()
EndFunction

Function Sweep()
	ObjectReference[] found = wearer.FindAllReferencesOfType(hazards, Radius)
	int i = lit.Length - 1
	While i >= 0
		If !Live(lit[i]) || found.Find(lit[i]) < 0
			If lit[i]
				glow.Stop(lit[i])
			EndIf
			lit.Remove(i)
		EndIf
		i -= 1
	EndWhile
	i = 0
	While i < found.Length && lit.Length < Most
		If lit.Find(found[i]) < 0 && Live(found[i])
			glow.Play(found[i])
			lit.Add(found[i])
		EndIf
		i += 1
	EndWhile
	If Testing && lit.Length != lastCount
		Debug.Notification("Hazard sight: " + lit.Length + " lit")
	EndIf
	lastCount = lit.Length
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID != RoundTimer || !active
		Return
	EndIf
	If wearer.IsInPowerArmor()
		Sweep()
	ElseIf lit.Length > 0
		PutOut()
	EndIf
	If active
		StartTimer(Round, RoundTimer)
	Else
		PutOut()                                ; the helmet came off during a sweep
	EndIf
EndEvent
