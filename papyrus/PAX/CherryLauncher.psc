Scriptname PAX:CherryLauncher extends ActiveMagicEffect
{Cherry Bomb's torso: drinking a Nuka Cherry with a weapon or fists up lights a fuse and says so on screen, because sprinting and picking a
favorite at once is hard. Sprint before it runs out and the flares go up at once; otherwise the line goes out ahead when it ends.
The line: ten small cherry missiles from the two tubes. They land in five
pairs that walk away from the wearer in a line, each pair a bit farther from the last and a bit wider, with some chance in it (Tube). The first pair
lands just far enough not to hurt the wearer, the last at about 19 m, and what is straight ahead gets hit on the way.
The flares: the same ten go nearly straight up instead, pair by pair like a plane's flares, and come down behind the wearer (Flare).
The game itself uses up the bottle and gives its health and Action Points. With the weapon away it is only a drink. In power armor only.
The drink is seen by the event OnItemEquipped, as the game's own survival script does (HC_ManagerScript).
Runs while the torso is worn: an effect of its worn enchantment (build/cherrybomb.py) carries this script.

The missiles are fired by our own weapon and projectile (PAXCherryMissile) from invisible points above the tubes: shots from the wearer came out
behind them and hit them (played 2026-12-24). Shots from points earn no XP, so each enemy in the line also takes 1 damage from the wearer (Tag).
Testing: messages for a launch, for the largest sudden loss of health after it, and for a drink that did not fire.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; false for the release build
int Property Shots = 10 AutoReadOnly           ; every other one from each tube
float Property Reach = 1380.0 AutoReadOnly     ; as far as the last pair can land: the cap (the places are in Tube)
float Property Gap = 1.0 AutoReadOnly          ; seconds before the next launch: the points have to be free again
float Property FlareGap = 2.0 AutoReadOnly     ; the same after flares, which take longer to leave
float Property Fuse = 2.5 AutoReadOnly         ; seconds to start sprinting after the drink
int Property FuseTimer = 3 AutoReadOnly
int Property GapTimer = 1 AutoReadOnly
int Property CountTimer = 2 AutoReadOnly       ; test only

Actor wearer
Weapon missile
Weapon flareGun
Ammo shell
Spell credit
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
	missile = Game.GetFormFromFile(0x00000A84, "PAX.esp") as Weapon                ; PAXCherryMissile
	flareGun = Game.GetFormFromFile(0x00000A87, "PAX.esp") as Weapon               ; PAXCherryFlare, slower, so that it comes down sooner
	credit = Game.GetFormFromFile(0x00000A86, "PAX.esp") as Spell                  ; PAXCherryCredit, 1 damage
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo the sentry's launcher names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	warmCherry = Game.GetForm(0x00048360) as Potion                                ; NukaColaCherry
	coldCherry = Game.GetForm(0x00178B24) as Potion                                ; NukaColaCherry_Cold
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !missile || !flareGun || !credit || !shell || !warmCherry || !coldCherry || !marker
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
	bool out = wearer.IsWeaponDrawn()
	If Testing
		heard = heard + "drink, weapon out " + out + ", waiting " + waiting + ". "
	EndIf
	If out && !waiting && wearer.IsInPowerArmor()
		waiting = true
		fired = true
		fuseLeft = Fuse
		Debug.Notification("Cherry launchers primed. Move!")      ; stays in the release build (owner)
		StartTimer(0.1, FuseTimer)
	EndIf
EndEvent

; Looks for a sprint every 0.1 seconds until the fuse is out.
Function Burn()
	fuseLeft -= 0.1
	If !wearer.IsInPowerArmor()
		waiting = false
	ElseIf wearer.IsSprinting()
		Launch(true)
	ElseIf fuseLeft <= 0.0
		Launch(false)
	Else
		StartTimer(0.1, FuseTimer)
	EndIf
EndFunction

Function Launch(bool flares)
	string how = "Tube"
	Weapon gun = missile
	If flares
		how = "Flare"
		gun = flareGun
		StartTimer(FlareGap, GapTimer)
	Else
		StartTimer(Gap, GapTimer)
	EndIf
	If blast
		blast.Play(wearer)
	EndIf
	float heading = wearer.GetAngleZ()
	int i = 0
	While points && i < points.Length
		Var[] args = new Var[6]
		args[0] = points[i]
		args[1] = wearer
		args[2] = gun
		args[3] = shell
		args[4] = i
		args[5] = heading
		Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", how, args)       ; each on its own thread: the calls wait for a frame
		i += 1
	EndWhile
	Var[] line = new Var[5]
	line[0] = wearer
	line[1] = credit
	line[2] = Reach
	line[3] = flares
	line[4] = Testing
	Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Tag", line)
EndFunction

; Move one point above its tube, aim it so the missile comes down in its place on level ground, and fire. Pairs land at 280, 480, 725, 1015 and 1350
; units (4 to 19 m), and 45 to 105 to each side. A blast reaches about 125, so the first pair's chance only goes away from the wearer.
Function Tube(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, int aiNumber, float afHeading) global
	float up = 170.0            ; above the helmet, whose top is at about 157
	float ahead = 20.0
	float side = 10.0
	float speed = 1400.0        ; the projectile's (build/cherrybomb.py)
	float pull = 1372.0         ; its gravity, 2.0, times the world's 686 a second (worked out, not measured). Lands short: raise it. Long: lower it
	int pair = aiNumber / 2
	float lands = 280.0 + 200.0 * pair + 22.5 * pair * (pair - 1)
	float wide = 45.0 + 15.0 * pair + Utility.RandomFloat(-20.0, 20.0)
	If pair == 0
		lands += Utility.RandomFloat(0.0, 30.0)
	Else
		lands += Utility.RandomFloat(-30.0, 30.0)
	EndIf
	If aiNumber % 2 == 0
		side = -side
		wide = -wide
	EndIf
	Utility.Wait(0.01 + 0.16 * pair + Utility.RandomFloat(0.0, 0.06))      ; pair by pair, so the line walks
	float far = lands - ahead
	float square = speed * speed
	float under = square * square - pull * (pull * far * far - 2.0 * up * square)
	float lift = 45.0           ; out of reach: as far as it goes
	If under > 0.0
		lift = Math.atan((square - Math.sqrt(under)) / (pull * far))
	EndIf
	float s = Math.sin(afHeading)
	float c = Math.cos(afHeading)
	akPoint.MoveTo(akWearer, ahead * s + side * c, ahead * c - side * s, up, false)
	akPoint.SetAngle(-lift, 0.0, afHeading - Math.atan((side - wide) / far))
	akGun.Fire(akPoint, akShell)
EndFunction

; Sprinting: a pair every 0.3 seconds from where the wearer is by then, up and a little back, so the blasts follow behind. A flare is in the air for
; about 1.3 seconds (worked out). If the wearer has stopped, the rest lean far back instead and still miss.
Function Flare(ObjectReference akPoint, Actor akWearer, Weapon akGun, Ammo akShell, int aiNumber, float afHeading) global
	int pair = aiNumber / 2
	float side = 10.0
	float out = Utility.RandomFloat(2.0, 12.0)     ; degrees to its own side
	Utility.Wait(0.25 + 0.3 * pair + Utility.RandomFloat(0.0, 0.08))
	float back = Utility.RandomFloat(6.0, 16.0)    ; degrees off straight up
	If !akWearer.IsSprinting()
		back = 35.0
	EndIf
	If aiNumber % 2 == 0
		side = -side
		out = -out
	EndIf
	float heading = akWearer.GetAngleZ()           ; the run may have turned since the drink
	float s = Math.sin(heading)
	float c = Math.cos(heading)
	akPoint.MoveTo(akWearer, side * c - 20.0 * s, -side * s - 20.0 * c, 170.0, false)
	float lean = Math.sqrt(back * back + out * out)
	akPoint.SetAngle(lean - 90.0, 0.0, heading + 180.0 - Math.atan(out / back))
	akGun.Fire(akPoint, akShell)
EndFunction

; Every enemy in view, in the line or beside it (behind, for flares: everyone after the wearer), takes 1 damage from the wearer, so that a kill counts as theirs. Then the test messages.
Function Tag(Actor akWearer, Spell akCredit, float afReach, bool abBehind, bool abTesting) global
	float wide = 260.0          ; to each side of the line: a little more than a blast reaches
	Actor[] done = new Actor[0]
	int[] kinds = new int[5]
	kinds[0] = 0x00013794       ; ActorTypeNPC
	kinds[1] = 0x00013795       ; ActorTypeCreature
	kinds[2] = 0x0002CB73       ; ActorTypeRobot
	kinds[3] = 0x0006D7B6       ; ActorTypeSuperMutant
	kinds[4] = 0x000EAFB7       ; ActorTypeGhoul
	int k = 0
	While k < kinds.Length
		ObjectReference[] found = akWearer.FindAllReferencesWithKeyword(Game.GetForm(kinds[k]), afReach + wide)
		int i = 0
		While found && i < found.Length
			Actor who = found[i] as Actor
			If who && who != akWearer && done.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(akWearer)
				float angle = akWearer.GetHeadingAngle(who)
				bool reached = false
				If abBehind                    ; HasDetectionLOS asks the camera, which looks ahead
					reached = Math.abs(angle) > 90.0 && akWearer.HasDirectLOS(who)
				Else
					reached = Math.abs(angle) < 90.0 && Math.abs(akWearer.GetDistance(who) * Math.sin(angle)) < wide && akWearer.HasDetectionLOS(who)
				EndIf
				If reached
					done.Add(who)
					akWearer.DoCombatSpellApply(akCredit, who)
				EndIf
			EndIf
			i += 1
		EndWhile
		k += 1
	EndWhile
	If !abTesting
		Return
	EndIf
	string what = "Cherry line: "
	If abBehind
		what = "Cherry flares: "
	EndIf
	Debug.Notification(what + done.Length + " enemies tagged")
	ActorValue health = Game.GetForm(0x000002D4) as ActorValue
	float last = akWearer.GetValue(health)
	float worst = 0.0
	int looks = 0
	While looks < 30            ; the drink adds health a little at a time, so a blast shows as a sudden drop between two looks
		Utility.Wait(0.1)
		float now = akWearer.GetValue(health)
		If last - now > worst
			worst = last - now
		EndIf
		last = now
		looks += 1
	EndWhile
	Debug.Notification(what + "biggest hit on you " + (worst as int))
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
	ElseIf aiTimerID == CountTimer && active
		CountCherries()
	EndIf
EndEvent
