Scriptname PAX:CherryLauncher extends ActiveMagicEffect
{Cherry Bomb's torso: drinking a Nuka Cherry in power armor lights a short fuse and says so on screen. The launch comes as soon
as the wearer sprints or when the fuse runs out. Sprinting, ten small cherry missiles go nearly straight up, pair by pair like a plane's flares, and come
down behind the wearer; otherwise each tube sends a shell straight up that bursts into eight, and they fizz down (Flare). Weapon out or not, in combat or not (owner).
The game itself uses up the bottle and gives its health and Action Points.
The torso also drinks one by itself, like the Medic Pump, on low health or low Action Points, in combat or not: a sports car guzzles fuel (Pump).
The drink is seen by the event OnItemEquipped, as the game's own survival script does (HC_ManagerScript).
Runs while the torso is worn: an effect of its worn enchantment (build/cherrybomb.py) carries this script.

The missiles are fired by our own weapon and projectile (PAXCherryFlare) from invisible points above the tubes: shots from the wearer came out
behind them and hit them (played 2026-12-24). The blasts' damage is dealt by CherryFlareHit.
Testing: messages for a drink by the torso and for a drink that did not fire.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = false AutoReadOnly     ; false for the release build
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
Weapon shellGun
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
	If !FindForms()
		Debug.Notification("PAX launchers: something is missing")
		Return
	EndIf
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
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
	RegisterForRemoteEvent(wearer, "OnPlayerLoadGame")
	StartTimer(0.5, PumpTimer)
	If Testing
		held = Cherries()
		Debug.Notification("Cherry launchers ready")
		StartTimer(0.3, CountTimer)
	EndIf
EndEvent

bool Function FindForms()
	flareGun = Game.GetFormFromFile(0x00000A87, "PAX.esp") as Weapon               ; PAXCherryFlare, slower, so that it comes down sooner
	shellGun = Game.GetFormFromFile(0x00000A8C, "PAX.esp") as Weapon               ; PAXCherryShell, bursts into eight that float down
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo the sentry's launcher names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	warmCherry = Game.GetForm(0x00048360) as Potion                                ; NukaColaCherry
	coldCherry = Game.GetForm(0x00178B24) as Potion                                ; NukaColaCherry_Cold
	health = Game.GetForm(0x000002D4) as ActorValue
	actionPoints = Game.GetForm(0x000002D5) as ActorValue
	Return flareGun && shellGun && shell && warmCherry && coldCherry && health && actionPoints
EndFunction

; A torso that was already on when the mod was updated keeps running with the old version's variables: whatever is new would be empty, and the watch on
; health and Action Points never started (found in the owner's save, 2026-12-25). So look everything up again and restart the watch.
Function Refresh()
	If active && FindForms()
		StartTimer(0.5, PumpTimer)
	EndIf
EndFunction

Event Actor.OnPlayerLoadGame(Actor akSender)
	Refresh()
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	UnregisterForRemoteEvent(akTarget, "OnItemEquipped")
	UnregisterForRemoteEvent(akTarget, "OnPlayerLoadGame")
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
	If Testing
		heard = heard + "drink, waiting " + waiting + ". "
	EndIf
	Prime()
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

; Twice a second: on low health or low Action Points, drink a Cherry (warm ones first) and light the fuse.
Function Pump()
	float next = 0.5
	If !waiting && wearer.IsInPowerArmor() && !wearer.IsDead()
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
	Debug.Notification("Cherry Bomb!")         ; stays in the release build (owner)
	StartTimer(Gap, GapTimer)
	If blast
		blast.Play(wearer)
	EndIf
	bool up = !wearer.IsSprinting()
	Weapon gun = flareGun
	int count = Shots
	If up
		gun = shellGun
		count = 2
	EndIf
	int i = 0
	While points && i < points.Length && i < count
		Var[] args = new Var[6]
		args[0] = points[i]
		args[1] = wearer
		args[2] = gun
		args[3] = shell
		args[4] = i
		args[5] = up
		Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Flare", args)       ; each on its own thread: the calls wait for a frame
		i += 1
	EndWhile
EndFunction

; Move one point above its tube and fire it. Flares (sprinting): nearly straight up, a pair every 0.3 seconds from where the wearer is by then, a little
; back and to its own side, so the blasts follow behind. Shells: straight up, a touch to their own side; each bursts into eight small bombs that
; float down around the wearer.
Function Flare(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, int aiNumber, bool abShell) global
	float side = 10.0
	If aiNumber % 2 == 0
		side = -side
	EndIf
	float lean                                     ; degrees off straight up
	float toward                                   ; which way it leans, clockwise from where the wearer faces
	If abShell
		Utility.Wait(Utility.RandomFloat(0.01, 0.2))
		lean = Utility.RandomFloat(2.0, 7.0)
		toward = 90.0 * side / 10.0
	Else
		Utility.Wait(0.25 + 0.3 * (aiNumber / 2) + Utility.RandomFloat(0.0, 0.08))
		float back = Utility.RandomFloat(6.0, 16.0)
		float out = Utility.RandomFloat(2.0, 12.0)
		lean = Math.sqrt(back * back + out * out)
		toward = 180.0 - Math.atan(out / back) * side / 10.0
	EndIf
	float heading = akWearer.GetAngleZ()
	akPoint.MoveTo(akWearer, side * Math.cos(heading) - 20.0 * Math.sin(heading), -side * Math.sin(heading) - 20.0 * Math.cos(heading), 170.0, false)
	akPoint.SetAngle(lean - 90.0, 0.0, heading + toward)
	akGun.Fire(akPoint, akShell)
EndFunction

int Function Cherries()
	Return wearer.GetItemCount(warmCherry) + wearer.GetItemCount(coldCherry)
EndFunction

; Test only: a Cherry went and nothing fired.
Function CountCherries()
	If !shellGun || !health                    ; from before this version, and not yet listening for a load
		RegisterForRemoteEvent(wearer, "OnPlayerLoadGame")
		Refresh()
		Debug.Notification("Cherry launchers updated")
	EndIf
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
	ElseIf aiTimerID == CountTimer && active && Testing
		CountCherries()
	EndIf
EndEvent
