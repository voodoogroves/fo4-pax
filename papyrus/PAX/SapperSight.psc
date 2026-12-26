Scriptname PAX:SapperSight extends ActiveMagicEffect
{Sapper's helmet, the hazard sight: everything nearby that can blow up is lit up (armed mines, trap bombs, gas, oxygen and fuel tanks, cars). What counts is the list
PAXSapperHazards, which build/sapper.py reads from the game. Every Round seconds it looks again: new things are lit, and what is gone, blown up or out of range is put out.
Runs while the helmet is worn in power armor: an effect of its worn enchantment.
While Testing, each time the helmet goes on the next of three looks is used, and it says which, so they can be compared in one play.}

bool Property Testing = true AutoReadOnly      ; messages, and a new look each time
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
	GlobalVariable which = Game.GetFormFromFile(0x000009F9, "PAX.esp") as GlobalVariable      ; PAXSapperSightLook
	If !hazards || !which
		Debug.Notification("Hazard sight: its list is missing")
		Return
	EndIf
	int look = which.GetValueInt()
	glow = PickLook(look)
	If !glow
		Debug.Notification("Hazard sight: look " + (look + 1) + " is missing")
		Return
	EndIf
	If Testing
		which.SetValueInt((look + 1) % 3)
		Debug.Notification("Hazard sight: look " + (look + 1) + " of 3")
	EndIf
	lit = new ObjectReference[0]
	lastCount = -1
	active = true
	RegisterForRemoteEvent(wearer, "OnPlayerLoadGame")
	StartTimer(1.0, RoundTimer)
EndEvent

EffectShader Function PickLook(int aiLook)
	If aiLook == 1
		Return Game.GetForm(0x0022517E) as EffectShader      ; DetectLifeHostileFXS
	ElseIf aiLook == 2
		Return Game.GetForm(0x00247A3F) as EffectShader      ; DetectLifePATargetFXS
	EndIf
	Return Game.GetForm(0x001E077C) as EffectShader          ; PowerArmorTargetingHUDFXS
EndFunction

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
