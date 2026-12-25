Scriptname PAX:CherryLauncher extends ActiveMagicEffect
{Cherry Bomb's torso: drinking a Nuka Cherry with a weapon or fists up lights a fuse and says so on screen, because sprinting and picking a
favorite at once is hard. Then ten small cherry missiles go nearly straight up from the two tubes, pair by pair like a plane's flares. They start as
soon as the wearer sprints, or when the fuse runs out. Running, they come down behind the wearer; standing, in a ring around them (Flare).
The game itself uses up the bottle and gives its health and Action Points. Out of combat with the weapon away it is only a drink. In power armor only.
In combat the torso also drinks one by itself, like the Medic Pump, on low health or low Action Points (Pump).
The drink is seen by the event OnItemEquipped, as the game's own survival script does (HC_ManagerScript).
Runs while the torso is worn: an effect of its worn enchantment (build/cherrybomb.py) carries this script.

The missiles are fired by our own weapon and projectile (PAXCherryFlare) from invisible points above the tubes: shots from the wearer came out
behind them and hit them (played 2026-12-24). The blasts' damage is dealt by CherryFlareHit.
Testing: messages for a drink by the torso and for a drink that did not fire.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; false for the release build
int Property Shots = 10 AutoReadOnly           ; every other one from each tube
float Property Gap = 2.0 AutoReadOnly          ; seconds from a launch to the next drink that counts: the points have to be free again
float Property Fuse = 1.0 AutoReadOnly         ; seconds to start sprinting after the drink
float Property LowHealth = 0.35 AutoReadOnly   ; the torso drinks below this part of full health (owner, 2026-12-25)
float Property LowPoints = 0.10 AutoReadOnly   ; or below this part of full Action Points (owner, 2026-12-25)
float Property PumpRest = 15.0 AutoReadOnly    ; seconds between two drinks by the torso
int Property FuseTimer = 3 AutoReadOnly
int Property PumpTimer = 4 AutoReadOnly
int Property GapTimer = 1 AutoReadOnly
int Property CountTimer = 2 AutoReadOnly       ; test only

Actor wearer
Weapon flareGun
Ammo shell
ActorValue health
ActorValue actionPoints
Sound blast
Potion warmCherry
Potion coldCherry
ObjectReference[] points
bool active
bool waiting                                   ; from the drink until the points are free again
float fuseLeft
int held                                       ; test only: Cherries at the last count
bool fired                                     ; test only: a launch since the last count
string heard                                   ; test only: what the drinks since the last count looked like

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	flareGun = Game.GetFormFromFile(0x00000A87, "PAX.esp") as Weapon               ; PAXCherryFlare, slower, so that it comes down sooner
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo the sentry's launcher names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	warmCherry = Game.GetForm(0x00048360) as Potion                                ; NukaColaCherry
	coldCherry = Game.GetForm(0x00178B24) as Potion                                ; NukaColaCherry_Cold
	health = Game.GetForm(0x000002D4) as ActorValue
	actionPoints = Game.GetForm(0x000002D5) as ActorValue
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !flareGun || !shell || !warmCherry || !coldCherry || !health || !actionPoints || !marker
		Debug.Notification("PAX launchers: something is missing")
		Return
	EndIf
	active = true
	waiting = false
	points = new ObjectReference[0]
	int i = 0
	While i < Shots && active
		ObjectReference made = wearer.PlaceAtMe(marker, 1, false, false)
		If made
			points.Add(made)
		EndIf
		i += 1
	EndWhile
	If !active
		RemovePoints()                         ; taken off while the points were being made
		Return
	EndIf
	RegisterForRemoteEvent(wearer, "OnItemEquipped")
	StartTimer(0.5, PumpTimer)
	If Testing
		held = Cherries()
		Debug.Notification("Cherry launchers ready")
		StartTimer(0.3, CountTimer)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	UnregisterForRemoteEvent(akTarget, "OnItemEquipped")
	CancelTimer(FuseTimer)
	CancelTimer(GapTimer)
	CancelTimer(PumpTimer)
	CancelTimer(CountTimer)
	RemovePoints()
EndEvent

Function RemovePoints()
	ObjectReference[] old = points
	points = None
	int i = 0
	While old && i < old.Length
		old[i].Disable()
		old[i].Delete()
		i += 1
	EndWhile
EndFunction

Event Actor.OnItemEquipped(Actor akSender, Form akBaseObject, ObjectReference akReference)
	If !active || (akBaseObject != warmCherry && akBaseObject != coldCherry)
		Return
	EndIf
	bool ready = wearer.IsWeaponDrawn() || wearer.IsInCombat()
	If Testing
		heard = heard + "drink, ready " + ready + ", waiting " + waiting + ". "
	EndIf
	If ready
		Prime()
	EndIf
EndEvent

Function Prime()
	If !wearer.IsInPowerArmor() || waiting         ; waiting is read last: the call before it lets other threads in
		Return
	EndIf
	waiting = true
	fired = true
	fuseLeft = Fuse
	Debug.Notification("Cherry launchers primed. Move!")          ; stays in the release build (owner)
	StartTimer(0.1, FuseTimer)
EndFunction

; Twice a second: in combat, on low health or low Action Points, drink a Cherry (warm ones first) and light the fuse. Weapon out or not (owner).
Function Pump()
	float next = 0.5
	If !waiting && wearer.IsInCombat() && wearer.IsInPowerArmor() && !wearer.IsDead()
		float healthLeft = wearer.GetValuePercentage(health)
		float pointsLeft = wearer.GetValuePercentage(actionPoints)
		If healthLeft < LowHealth || pointsLeft < LowPoints
			Potion bottle = warmCherry
			If wearer.GetItemCount(warmCherry) < 1
				bottle = coldCherry
			EndIf
			If wearer.GetItemCount(bottle) > 0
				next = PumpRest
				wearer.EquipItem(bottle, false, true)
				If Testing
					Debug.Notification("Torso drank: health " + ((healthLeft * 100.0) as int) + "%, AP " + ((pointsLeft * 100.0) as int) + "%")
				EndIf
				Prime()                        ; the drink's own signal does this too; whichever comes second does nothing
			EndIf
		EndIf
	EndIf
	If active
		StartTimer(next, PumpTimer)
	EndIf
EndFunction

; Looks for a sprint every 0.1 seconds until the fuse is out.
Function Burn()
	fuseLeft -= 0.1
	If !wearer.IsInPowerArmor()
		waiting = false
	ElseIf wearer.IsSprinting() || fuseLeft <= 0.0
		Launch()
	Else
		StartTimer(0.1, FuseTimer)
	EndIf
EndFunction

Function Launch()
	StartTimer(Gap, GapTimer)
	If blast
		blast.Play(wearer)
	EndIf
	int i = 0
	While points && i < points.Length
		Var[] args = new Var[5]
		args[0] = points[i]
		args[1] = wearer
		args[2] = flareGun
		args[3] = shell
		args[4] = i
		Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Flare", args)       ; each on its own thread: the calls wait for a frame
		i += 1
	EndWhile
EndFunction

; Move one point above its tube and fire it nearly straight up. A pair goes every 0.3 seconds from where the wearer is by then, and is in the air for
; about 1.3 seconds (worked out). Sprinting: a little back and to its own side, so the blasts follow behind. Not sprinting: out from the wearer, each
; pair to opposite sides and turned from the last, so the ten make a ring about 3 to 4 meters out; a blast reaches about 2.
Function Flare(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, int aiNumber) global
	int pair = aiNumber / 2
	float side = 10.0
	If aiNumber % 2 == 0
		side = -side
	EndIf
	Utility.Wait(0.25 + 0.3 * pair + Utility.RandomFloat(0.0, 0.08))
	float lean                                     ; degrees off straight up
	float toward                                   ; which way it leans, clockwise from where the wearer faces
	If akWearer.IsSprinting()
		float back = Utility.RandomFloat(6.0, 16.0)
		float out = Utility.RandomFloat(2.0, 12.0)
		lean = Math.sqrt(back * back + out * out)
		toward = 180.0 - Math.atan(out / back) * side / 10.0
	Else
		lean = Utility.RandomFloat(11.0, 16.0)
		toward = 90.0 * side / 10.0 + 36.0 * pair + Utility.RandomFloat(-12.0, 12.0)
	EndIf
	float heading = akWearer.GetAngleZ()
	akPoint.MoveTo(akWearer, side * Math.cos(heading) - 20.0 * Math.sin(heading), -side * Math.sin(heading) - 20.0 * Math.cos(heading), 170.0, false)
	akPoint.SetAngle(lean - 90.0, 0.0, heading + toward)
	akGun.Fire(akPoint, akShell)
EndFunction

int Function Cherries()
	Return wearer.GetItemCount(warmCherry) + wearer.GetItemCount(coldCherry)
EndFunction

; Test only: a Cherry went and nothing fired. With the weapon away that is right.
Function CountCherries()
	int now = Cherries()
	If now < held && wearer.IsInPowerArmor()
		Utility.Wait(0.5)                      ; let the drink and the launch come in
		If !fired
			Debug.Notification("Cherry, no shot. Heard: " + heard)
		EndIf
	EndIf
	If now != held
		heard = ""
		fired = false
	EndIf
	held = now
	If active
		StartTimer(0.3, CountTimer)
	EndIf
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == FuseTimer
		If active
			Burn()
		EndIf
	ElseIf aiTimerID == GapTimer
		waiting = false
	ElseIf aiTimerID == PumpTimer
		If active
			Pump()
		EndIf
	ElseIf aiTimerID == CountTimer && active
		CountCherries()
	EndIf
EndEvent
