Scriptname PAX:PharosFlash extends PAX:Defend
{Pharos's torso: a block, or a bash with a gun (PAX:Defend), sends a shell from each launcher tube. They burst ahead, one to the left and one to the right,
in a white flash. PharosFlashHit staggers the enemies caught. Runs while the torso is worn: an effect of its worn enchantment (build/pharos.py).
As with Cherry Bomb, our own weapon fires from invisible points above the tubes: shots from the wearer came out behind them and hit them.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Rest = 10.0 AutoReadOnly        ; seconds from one flash to the next (proposed)
int Property RestTimer = 2 AutoReadOnly        ; id 1 is Defend's

Actor wearer
Weapon gun
Ammo shell
Sound blast
ObjectReference leftPoint
ObjectReference rightPoint
bool active
bool resting

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	gun = Game.GetFormFromFile(0x00000A22, "PAX.esp") as Weapon                    ; PAXPharosFlash
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo the sentry's launcher names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !gun || !shell || !marker
		Debug.Notification("Pharos flash: something is missing")
		Return
	EndIf
	active = true
	leftPoint = wearer.PlaceAtMe(marker, 1, false, false)
	rightPoint = wearer.PlaceAtMe(marker, 1, false, false)
	If !active
		RemovePoints()                         ; taken off while the points were being made
		Return
	EndIf
	Watch(wearer)
	If Testing
		Debug.Notification("Pharos flash ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	Unwatch()
	CancelTimer(RestTimer)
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
	If !active || resting || !leftPoint || !rightPoint
		Return
	EndIf
	resting = true
	StartTimer(Rest, RestTimer)
	If blast
		blast.Play(wearer)
	EndIf
	Send(leftPoint, -1.0)
	Send(rightPoint, 1.0)
EndFunction

Function Send(ObjectReference akPoint, float afSide)
	Var[] args = new Var[5]
	args[0] = akPoint
	args[1] = wearer
	args[2] = gun
	args[3] = shell
	args[4] = afSide
	Utility.CallGlobalFunctionNoWait("PAX:PharosFlash", "Shoot", args)             ; each on its own thread: the calls wait for a frame
EndFunction

; Move one point over its tube and fire. The burst is meant for a spot 350 units out, 30 degrees to that side, at chest height (90). From a point 25 to
; the side, 20 back and 180 up that is 24.9 degrees outward and 14.2 down, 367 units away; the shell's fuse (build/pharos.py) runs out there.
Function Shoot(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, float afSide) global
	float side = 25.0 * afSide
	float heading = akWearer.GetAngleZ()
	akPoint.MoveTo(akWearer, side * Math.cos(heading) - 20.0 * Math.sin(heading), -side * Math.sin(heading) - 20.0 * Math.cos(heading), 180.0, false)
	akPoint.SetAngle(14.2, 0.0, heading + 24.9 * afSide)
	akGun.Fire(akPoint, akShell)
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == RestTimer
		resting = false
		If Testing && active
			Debug.Notification("Pharos flash ready")
		EndIf
	Else
		Parent.OnTimer(aiTimerID)
	EndIf
EndEvent
