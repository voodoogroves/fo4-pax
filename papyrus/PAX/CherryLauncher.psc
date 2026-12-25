Scriptname PAX:CherryLauncher extends ActiveMagicEffect
{Cherry Bomb's torso: drinking a Nuka Cherry with a weapon or fists up lights a fuse and says so on screen, because sprinting and picking a
favorite at once is hard. Then ten small cherry missiles go nearly straight up from the two tubes, pair by pair like a plane's flares. They start as
soon as the wearer sprints, or when the fuse runs out. Running, they come down behind the wearer; standing, in a ring around them (Flare).
The game itself uses up the bottle and gives its health and Action Points. With the weapon away it is only a drink. In power armor only.
The drink is seen by the event OnItemEquipped, as the game's own survival script does (HC_ManagerScript).
Runs while the torso is worn: an effect of its worn enchantment (build/cherrybomb.py) carries this script.

The missiles are fired by our own weapon and projectile (PAXCherryFlare) from invisible points above the tubes: shots from the wearer came out
behind them and hit them (played 2026-12-24). Shots from points earn no XP, so each enemy in reach also takes 1 damage from the wearer (Tag).
Testing: messages for a launch, for the largest sudden loss of health after it, and for a drink that did not fire.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; false for the release build
int Property Shots = 10 AutoReadOnly           ; every other one from each tube
float Property Trail = 1400.0 AutoReadOnly     ; how far behind a runner enemies are credited
float Property Ring = 500.0 AutoReadOnly       ; the same all around someone standing
float Property Gap = 2.0 AutoReadOnly          ; seconds from a launch to the next drink that counts: the points have to be free again
float Property Fuse = 1.0 AutoReadOnly         ; seconds to start sprinting after the drink
int Property FuseTimer = 3 AutoReadOnly
int Property GapTimer = 1 AutoReadOnly
int Property CountTimer = 2 AutoReadOnly       ; test only

Actor wearer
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
	flareGun = Game.GetFormFromFile(0x00000A87, "PAX.esp") as Weapon               ; PAXCherryFlare, slower, so that it comes down sooner
	credit = Game.GetFormFromFile(0x00000A86, "PAX.esp") as Spell                  ; PAXCherryCredit, 1 damage
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo the sentry's launcher names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	warmCherry = Game.GetForm(0x00048360) as Potion                                ; NukaColaCherry
	coldCherry = Game.GetForm(0x00178B24) as Potion                                ; NukaColaCherry_Cold
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !flareGun || !credit || !shell || !warmCherry || !coldCherry || !marker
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

Function Launch(bool running)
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
	Var[] line = new Var[5]
	line[0] = wearer
	line[1] = credit
	line[2] = Ring
	If running
		line[2] = Trail
	EndIf
	line[3] = running
	line[4] = Testing
	Utility.CallGlobalFunctionNoWait("PAX:CherryLauncher", "Tag", line)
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

; Every enemy within reach, all around or, for a runner, behind, takes 1 damage from the wearer, so that a kill counts as theirs. Then the test messages.
Function Tag(Actor akWearer, Spell akCredit, float afReach, bool abBehind, bool abTesting) global
	Actor[] done = new Actor[0]
	int[] kinds = new int[5]
	kinds[0] = 0x00013794       ; ActorTypeNPC
	kinds[1] = 0x00013795       ; ActorTypeCreature
	kinds[2] = 0x0002CB73       ; ActorTypeRobot
	kinds[3] = 0x0006D7B6       ; ActorTypeSuperMutant
	kinds[4] = 0x000EAFB7       ; ActorTypeGhoul
	int k = 0
	While k < kinds.Length
		ObjectReference[] found = akWearer.FindAllReferencesWithKeyword(Game.GetForm(kinds[k]), afReach)
		int i = 0
		While found && i < found.Length
			Actor who = found[i] as Actor
			If who && who != akWearer && done.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(akWearer)
				If (!abBehind || Math.abs(akWearer.GetHeadingAngle(who)) > 90.0) && akWearer.HasDirectLOS(who)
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
	string what = "Cherry ring: "
	If abBehind
		what = "Cherry trail: "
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
