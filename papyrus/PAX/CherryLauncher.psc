Scriptname PAX:CherryLauncher extends ActiveMagicEffect
{Cherry Bomb's torso: drinking a Nuka Cherry with a weapon or fists up fires both launchers, the Nuka-World sentry bot's cluster shell, forward.
The game itself uses up the bottle and gives its health and Action Points. With the weapon away it is only a drink. In power armor only.
The drink is seen by the event OnItemEquipped, as the game's own survival script does (HC_ManagerScript).
The shell bursts into five small missiles after 0.8 seconds or on impact; the scatter is the shell's own, so the shots need no spread.
Runs while the torso is worn: an effect of its worn enchantment (build/cherrybomb.py) carries this script.

The tubes stand upright, so each shell starts from an invisible point above its tube, clear of the helmet, and lobs forward.
TEST BUILD (Testing): drinks take turns between two ways of firing, because it is not known which one is safe for the wearer and gives XP:
and it is not known which signal of the drink arrives, so the Cherries are also counted: one fewer always fires, weapon out or not, and a message
lists the signals heard (remote, direct, removed) and whether the weapon read as out.
A, from the points above the tubes; B, from the wearer. A message names the way, then the largest sudden loss of health in the next 3 seconds.}

; Settings (script constants: changing them needs only a recompile).
bool Property Testing = true AutoReadOnly      ; false for the release build
float Property Gap = 0.5 AutoReadOnly          ; seconds before the next shot, against key mashing
int Property GapTimer = 1 AutoReadOnly
int Property CountTimer = 2 AutoReadOnly       ; test only

Actor wearer
Weapon launcher
Ammo shell
Sound blast
Potion warmCherry
Potion coldCherry
ObjectReference leftPoint
ObjectReference rightPoint
bool active
bool waiting
bool fromWearer
int held                                       ; test only: Cherries at the last count
string heard                                   ; test only: the signals since the last count

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	launcher = Game.GetFormFromFile(0x000213A5, "DLCNukaWorld.esm") as Weapon     ; DLC04SentryBotRightShoulderClusterLauncher
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo that weapon names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	warmCherry = Game.GetForm(0x00048360) as Potion                                ; NukaColaCherry
	coldCherry = Game.GetForm(0x00178B24) as Potion                                ; NukaColaCherry_Cold
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !launcher || !shell || !warmCherry || !coldCherry || !marker
		Debug.Notification("PAX launchers: something is missing")
		Return
	EndIf
	active = true
	waiting = false
	leftPoint = wearer.PlaceAtMe(marker, 1, false, false)
	rightPoint = wearer.PlaceAtMe(marker, 1, false, false)
	If active
		RegisterForRemoteEvent(wearer, "OnItemEquipped")
		If Testing
			AddInventoryEventFilter(warmCherry)
			AddInventoryEventFilter(coldCherry)
			held = Cherries()
			heard = ""
			Debug.Notification("Cherry launchers ready")
			StartTimer(0.3, CountTimer)
		EndIf
	Else
		RemovePoints()                         ; taken off while the points were being made
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	UnregisterForRemoteEvent(akTarget, "OnItemEquipped")
	CancelTimer(GapTimer)
	CancelTimer(CountTimer)
	RemoveAllInventoryEventFilters()
	RemovePoints()
EndEvent

Function RemovePoints()
	ObjectReference left = leftPoint
	ObjectReference right = rightPoint
	leftPoint = None
	rightPoint = None
	If left
		left.Disable()
		left.Delete()
	EndIf
	If right
		right.Disable()
		right.Delete()
	EndIf
EndFunction

Event Actor.OnItemEquipped(Actor akSender, Form akBaseObject, ObjectReference akReference)
	If akBaseObject != warmCherry && akBaseObject != coldCherry
		Return
	EndIf
	If Testing
		Hear("remote")
		Return
	EndIf
	If active && !waiting && wearer.IsInPowerArmor() && wearer.IsWeaponDrawn()
		Launch()
	EndIf
EndEvent

; Test only, from here to Launch.
Event OnItemEquipped(Form akBaseObject, ObjectReference akReference)
	If Testing && (akBaseObject == warmCherry || akBaseObject == coldCherry)
		Hear("direct")
	EndIf
EndEvent

Event OnItemRemoved(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)
	If Testing && (akBaseItem == warmCherry || akBaseItem == coldCherry)
		Hear("removed")
	EndIf
EndEvent

Function Hear(string asSignal)
	string out = "-away "
	If wearer && wearer.IsWeaponDrawn()
		out = "-out "
	EndIf
	heard = heard + asSignal + out
EndFunction

int Function Cherries()
	Return wearer.GetItemCount(warmCherry) + wearer.GetItemCount(coldCherry)
EndFunction

Function CountCherries()
	int now = Cherries()
	If now < held && wearer.IsInPowerArmor()
		string said = heard
		If said == ""
			said = "nothing"
		EndIf
		Debug.Notification("Cherry heard: " + said)
		Launch()
	EndIf
	If now != held
		heard = ""
	EndIf
	held = now
	If active
		StartTimer(0.3, CountTimer)
	EndIf
EndFunction

Function Launch()
	waiting = true
	StartTimer(Gap, GapTimer)
	If blast
		blast.Play(wearer)
	EndIf
	bool own = Testing && fromWearer
	If own
		launcher.Fire(wearer, shell)
		launcher.Fire(wearer, shell)
	Else
		FireTube(leftPoint, -10.0)
		FireTube(rightPoint, 10.0)
	EndIf
	If Testing
		fromWearer = !fromWearer
		Var[] args = new Var[2]
		args[0] = wearer
		args[1] = own
		Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Report", args)
	EndIf
EndFunction

; Each tube on its own thread: the calls wait for a frame, and one after the other the shots would come apart.
Function FireTube(ObjectReference akPoint, float afSide)
	If !akPoint
		Return
	EndIf
	Var[] args = new Var[5]
	args[0] = akPoint
	args[1] = wearer
	args[2] = launcher
	args[3] = shell
	args[4] = afSide
	Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Tube", args)
EndFunction

Function Tube(ObjectReference akPoint, Actor akWearer, Weapon akLauncher, Ammo akShell, float afSide) global
	float up = 165.0            ; above the helmet, whose top is at about 157
	float lift = 15.0           ; degrees above where the wearer looks: the shell drops fast
	float heading = akWearer.GetAngleZ()
	akPoint.MoveTo(akWearer, afSide * Math.cos(heading), -afSide * Math.sin(heading), up, false)
	akPoint.SetAngle(akWearer.GetAngleX() - lift, 0.0, heading)
	akLauncher.Fire(akPoint, akShell)
EndFunction

; Test only. The drink adds health a little at a time, so a blast shows as a sudden drop between two looks.
Function Report(Actor akWearer, bool abOwn) global
	ActorValue health = Game.GetForm(0x000002D4) as ActorValue
	string way = "A (tubes)"
	If abOwn
		way = "B (you)"
	EndIf
	Debug.Notification("Cherry " + way)
	float last = akWearer.GetValue(health)
	float worst = 0.0
	int looks = 0
	While looks < 30
		Utility.Wait(0.1)
		float now = akWearer.GetValue(health)
		If last - now > worst
			worst = last - now
		EndIf
		last = now
		looks += 1
	EndWhile
	Debug.Notification("Cherry " + way + ": biggest hit on you " + (worst as int))
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == GapTimer
		waiting = false
	ElseIf aiTimerID == CountTimer && active
		CountCherries()
	EndIf
EndEvent
