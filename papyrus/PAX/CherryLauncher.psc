Scriptname PAX:CherryLauncher extends ActiveMagicEffect
{Cherry Bomb's torso: drinking a Nuka Cherry with a weapon or fists up fires both launchers, the Nuka-World sentry bot's cluster shell, forward.
The game itself uses up the bottle and gives its health and Action Points. With the weapon away it is only a drink. In power armor only.
The drink is seen by the event OnItemEquipped, as the game's own survival script does (HC_ManagerScript).
The shell bursts into five small missiles after 0.8 seconds or on impact; the scatter is the shell's own, so the shots need no spread.
Runs while the torso is worn: an effect of its worn enchantment (build/cherrybomb.py) carries this script.

The tubes stand upright, so each shell starts from an invisible point above its tube, clear of the helmet, and lobs forward.
Shots from the wearer came out behind them and hit them (played 2026-12-24), so everything starts from the points.
TEST BUILD (Testing): the Cherries are also counted, and a drink that did not fire says what was heard (remote, direct, removed) and whether the
weapon read as out. With the weapon away that is right.
Drinks take turns between two shots:
A, the sentry's shell lobbed high, so that it bursts in the air; B, five of its small missiles straight from each tube (our own weapon, PAXCherryMissile).
A message names the shot, then the largest sudden loss of health in the next 3 seconds.}

; Settings (script constants: changing them needs only a recompile).
bool Property Testing = true AutoReadOnly      ; false for the release build
float Property Gap = 0.5 AutoReadOnly          ; seconds before the next shot, against key mashing
int Property GapTimer = 1 AutoReadOnly
int Property CountTimer = 2 AutoReadOnly       ; test only

Actor wearer
Weapon launcher
Weapon missile
Ammo shell
Sound blast
Potion warmCherry
Potion coldCherry
ObjectReference[] points                       ; even ones over the left tube, odd over the right
bool active
bool waiting
bool missiles                                  ; test only: this drink fires B
int held                                       ; test only: Cherries at the last count
bool fired                                     ; test only: a shot since the last count
string heard                                   ; test only: the signals since the last count

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	launcher = Game.GetFormFromFile(0x000213A5, "DLCNukaWorld.esm") as Weapon     ; DLC04SentryBotRightShoulderClusterLauncher
	missile = Game.GetFormFromFile(0x00000A84, "PAX.esp") as Weapon
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo that weapon names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	warmCherry = Game.GetForm(0x00048360) as Potion                                ; NukaColaCherry
	coldCherry = Game.GetForm(0x00178B24) as Potion                                ; NukaColaCherry_Cold
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !launcher || !missile || !shell || !warmCherry || !coldCherry || !marker
		Debug.Notification("PAX launchers: something is missing")
		Return
	EndIf
	active = true
	waiting = false
	points = new ObjectReference[0]
	int i = 0
	While i < 10 && active
		ObjectReference made = wearer.PlaceAtMe(marker, 1, false, false)
		If made
			points.Add(made)
		EndIf
		i += 1
	EndWhile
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
	If akBaseObject != warmCherry && akBaseObject != coldCherry
		Return
	EndIf
	If Testing
		Hear("remote")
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
		Utility.Wait(0.5)                      ; let the signals and the shot come in
		string said = heard
		If said == ""
			said = "nothing"
		EndIf
		If !fired
			Debug.Notification("Cherry, no shot. Heard: " + said)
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

Function Launch()
	waiting = true
	fired = true
	StartTimer(Gap, GapTimer)
	If blast
		blast.Play(wearer)
	EndIf
	bool small = missiles
	Weapon gun = launcher
	int shots = 2
	If small
		gun = missile
		shots = 10
	EndIf
	int i = 0
	While points && i < points.Length && i < shots
		Var[] args = new Var[6]
		args[0] = points[i]
		args[1] = wearer
		args[2] = gun
		args[3] = shell
		args[4] = i % 2 == 1
		args[5] = small
		Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Tube", args)       ; each on its own thread: the calls wait for a frame
		i += 1
	EndWhile
	If Testing
		missiles = !missiles
		Var[] told = new Var[2]
		told[0] = wearer
		told[1] = small
		Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Report", told)
	EndIf
EndFunction

; Move one point above its tube, aim it and fire.
Function Tube(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, bool abRight, bool abSmall) global
	float up = 165.0            ; above the helmet, whose top is at about 157
	float lift = 35.0           ; A: degrees above where the wearer looks, enough to be in the air when it bursts
	float turn = 3.0            ; A: outward, so the two bursts land apart
	If abSmall                  ; B: a loose ripple instead of one bang
		Utility.Wait(Utility.RandomFloat(0.0, 0.35))
		lift = Utility.RandomFloat(20.0, 34.0)
		turn = Utility.RandomFloat(-4.0, 14.0)
	EndIf
	float side = 10.0
	If !abRight
		side = -side
		turn = -turn
	EndIf
	float heading = akWearer.GetAngleZ()
	akPoint.MoveTo(akWearer, side * Math.cos(heading), -side * Math.sin(heading), up, false)
	akPoint.SetAngle(akWearer.GetAngleX() - lift, 0.0, heading + turn)
	akGun.Fire(akPoint, akShell)
EndFunction

; Test only. The drink adds health a little at a time, so a blast shows as a sudden drop between two looks.
Function Report(Actor akWearer, bool abSmall) global
	ActorValue health = Game.GetForm(0x000002D4) as ActorValue
	string way = "A (big shells)"
	If abSmall
		way = "B (ten small)"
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
