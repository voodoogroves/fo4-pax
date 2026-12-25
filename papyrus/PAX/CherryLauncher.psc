Scriptname PAX:CherryLauncher extends PAX:Defend
{Cherry Bomb's torso: when the wearer blocks, or bashes with a gun (PAX:Defend), one Nuka Cherry is used up, both launchers fire the Nuka-World
sentry bot's cluster shell forward, and the wearer gets the health and Action Points that drinking it would give (no rads). No Cherry, no shot.
The shell bursts into five small missiles after 0.8 seconds or on impact; the scatter is the shell's own, so the shots need no spread.
Runs while the torso is worn: an effect of its worn enchantment (build/cherrybomb.py) carries this script.

The tubes stand upright, so each shell starts from an invisible point above its tube, clear of the helmet, and lobs forward.
TEST BUILD (Testing): blocks take turns between two ways of firing, because it is not known which one is safe for the wearer and gives XP:
A, from the points above the tubes; B, from the wearer. A message names the way, then the largest sudden loss of health in the next 3 seconds.}

; Settings (script constants: changing them needs only a recompile).
bool Property Testing = true AutoReadOnly      ; false for the release build
float Property Gap = 0.5 AutoReadOnly          ; seconds before the next shot, against key mashing
int Property GapTimer = 2 AutoReadOnly         ; Defend owns timer 1

Actor wearer
Weapon launcher
Ammo shell
Sound blast
Potion warmCherry
Potion coldCherry
Spell warmDrink
Spell coldDrink
ObjectReference leftPoint
ObjectReference rightPoint
bool active
bool waiting
bool fromWearer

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
	warmDrink = Game.GetFormFromFile(0x00000A82, "PAX.esp") as Spell
	coldDrink = Game.GetFormFromFile(0x00000A83, "PAX.esp") as Spell
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !launcher || !shell || !warmCherry || !coldCherry || !warmDrink || !coldDrink || !marker
		Debug.Notification("PAX launchers: something is missing")
		Return
	EndIf
	active = true
	waiting = false
	leftPoint = wearer.PlaceAtMe(marker, 1, false, false)
	rightPoint = wearer.PlaceAtMe(marker, 1, false, false)
	If active
		Watch(wearer)
	Else
		RemovePoints()                         ; taken off while the points were being made
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	Unwatch()
	CancelTimer(GapTimer)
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

Function Defended()
	If waiting || !active
		Return
	EndIf
	Potion cherry = warmCherry                 ; the room-temperature one goes first: a cold one is worth more
	Spell drink = warmDrink
	If wearer.GetItemCount(warmCherry) < 1
		cherry = coldCherry
		drink = coldDrink
	EndIf
	If wearer.GetItemCount(cherry) < 1
		Debug.Notification("No Nuka Cherry for the launchers.")
		Return
	EndIf
	waiting = true
	StartTimer(Gap, GapTimer)
	wearer.RemoveItem(cherry, 1, true)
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
	drink.Cast(wearer, wearer)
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
	Else
		Parent.OnTimer(aiTimerID)
	EndIf
EndEvent
