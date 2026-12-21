Scriptname PAX:BerserkerRoar extends ActiveMagicEffect
{The Berserker helmet: when the wearer kills something in melee in power armor, every hostile actor already in combat within Radius is told
to attack the wearer (StartCombat with the preferred-target flag), the same yell as the Bulwark's block taunt (PAX:SentryTaunt), and a short
damage resistance and melee damage boost (our spell PAXBerserkerHide, build/berserker.py) goes on the wearer, to soak the hits that follow and keep the kills coming.
Runs while the helmet is worn: the helmet's worn enchantment holds an effect that is a copy of the Medic Pump effect carrying this script.}

float Property Cooldown = 3.0 AutoReadOnly     ; seconds before the next yell, so a swing through a crowd yells once
float Property Radius = 980.0 AutoReadOnly     ; game units: 14 meters at about 70 units a meter
float Property HideSeconds = 10.0 AutoReadOnly  ; keep equal to HIDE_SECONDS in build/berserker.py (only the test message uses it)
int Property HideTimer = 1 AutoReadOnly
bool Property Test = true AutoReadOnly         ; on-screen test messages; set false for release

Actor wearer
Spell hide
float lastYell

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	hide = Game.GetFormFromFile(0x000009CD, "PAX.esp") as Spell      ; PAXBerserkerHide
	If Test
		Debug.Notification("Berserker: war cry effect started")
	EndIf
	lastYell = -100.0
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	CancelTimer(HideTimer)
EndEvent

int Function Yell(int aiKeyword)
	Keyword kw = Game.GetFormFromFile(aiKeyword, "Fallout4.esm") as Keyword
	If !kw
		Return 0
	EndIf
	int n = 0
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Radius)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && !who.IsDead() && who.IsInCombat() && who.IsHostileToActor(wearer)
			who.StartCombat(wearer, true)
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == HideTimer && Test
		Debug.Notification("Berserker: resistance and melee boost OFF")
	EndIf
EndEvent

Event OnKill(Actor akVictim)
	If !wearer || !wearer.IsInPowerArmor()
		Return
	EndIf
	int held = wearer.GetEquippedItemType(0)      ; 0 is bare fists, 1 to 6 melee weapons; guns, grenades and mines are 9 to 11
	If Test
		Debug.Notification("Berserker: kill seen, weapon type " + held)
	EndIf
	If held < 0 || held > 6
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If now - lastYell < Cooldown
		Return
	EndIf
	lastYell = now
	Yell(0x00013794)      ; ActorTypeNPC
	Yell(0x00013795)      ; ActorTypeCreature
	Yell(0x0002CB73)      ; ActorTypeRobot
	Yell(0x0006D7B6)      ; ActorTypeSuperMutant
	Yell(0x000EAFB7)      ; ActorTypeGhoul
	If hide
		hide.Cast(wearer, wearer)      ; recasting while it runs restarts the count
		StartTimer(HideSeconds, HideTimer)
		If Test
			Debug.Notification("Berserker: melee kill, resistance and melee boost ON")
		EndIf
	EndIf
EndEvent
