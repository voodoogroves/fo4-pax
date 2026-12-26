Scriptname PAX:ReturnFire extends ActiveMagicEffect
{Juggernaut's helmet: get shot, and the shoulder launchers answer. For Listen seconds it notes who is hitting the wearer from a distance, picks the farthest of them
that is in front, and sends Shots small missiles, one every Gap seconds, to keep that one busy: a stagger each and very little damage (PAX:ReturnFireHit).
It stops if they die and takes no new target; the next volley is Rest seconds after the last missile. Whoever is close is left to the ram plate and the Reactive
Plates, and a shooter behind the wearer is not answered, so flanking still works.
Our own weapon fires from an invisible point beside the wearer, turned at the target, as in PAX:CherryLauncher: shots from the wearer came out behind them.
Runs while the helmet is worn: an effect of its worn enchantment (build/juggernaut.py).}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Listen = 1.0 AutoReadOnly       ; seconds
int Property Shots = 4 AutoReadOnly            ; the owner's number
float Property Gap = 1.5 AutoReadOnly          ; seconds
float Property Rest = 20.0 AutoReadOnly        ; seconds, from the last missile
float Property Nearest = 400.0 AutoReadOnly    ; about 6 meters: closer is not "shot from a distance"
float Property Farthest = 6000.0 AutoReadOnly  ; about 85 meters
float Property HalfAngle = 90.0 AutoReadOnly   ; degrees to each side of straight ahead
float Property MissileSpeed = 2500.0 AutoReadOnly ; units a second, as the projectile record has it
int Property ListenTimer = 1 AutoReadOnly
int Property ShotTimer = 2 AutoReadOnly
int Property RestTimer = 3 AutoReadOnly

Actor wearer
Weapon launcher
Ammo shell
Sound blast
ObjectReference point
Actor[] shooters
Actor target
int left
bool active
bool listening
bool resting                                   ; from the choice of a target until the next volley may start

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	launcher = Game.GetFormFromFile(0x00000B22, "PAX.esp") as Weapon               ; PAXJuggernautReturn
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo the sentry's launcher names
	blast = Game.GetForm(0x0022D0F9) as Sound                                      ; WPNRobotSentryBotClusterLauncherFire
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !launcher || !shell || !marker
		Debug.Notification("Return fire: something is missing")
		Return
	EndIf
	active = true
	shooters = new Actor[0]
	point = wearer.PlaceAtMe(marker, 1, false, false)
	If !active
		RemovePoint()                          ; taken off while the point was being made
		Return
	EndIf
	RegisterForHitEvent(wearer)
	If Testing
		Debug.Notification("Return fire ready")
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	UnregisterForAllHitEvents()
	CancelTimer(ListenTimer)
	CancelTimer(ShotTimer)
	CancelTimer(RestTimer)
	target = None
	shooters = None
	RemovePoint()
EndEvent

Function RemovePoint()
	ObjectReference old = point
	point = None
	If old
		old.Disable()
		old.Delete()
	EndIf
EndFunction

bool Function InReach(Actor akWho)
	float far = wearer.GetDistance(akWho)
	Return far >= Nearest && far <= Farthest && Math.Abs(wearer.GetHeadingAngle(akWho)) <= HalfAngle
EndFunction

Event OnHit(ObjectReference akTarget, ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked, string asMaterialName)
	If !active || resting
		Return                                 ; heard again once the rest is over
	EndIf
	Actor who = akAggressor as Actor
	If who && who != wearer && shooters.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(wearer) && wearer.IsInPowerArmor() && InReach(who)
		shooters.Add(who)
		If !listening
			listening = true
			StartTimer(Listen, ListenTimer)
		EndIf
	EndIf
	If active && !resting
		RegisterForHitEvent(wearer)            ; one registration is one event
	EndIf
EndEvent

; The farthest of those heard that is still a target
Function Choose()
	listening = false
	resting = true
	target = None
	float best = 0.0
	int i = 0
	While i < shooters.Length
		float far = wearer.GetDistance(shooters[i])
		If !shooters[i].IsDead() && far > best && InReach(shooters[i])
			best = far
			target = shooters[i]
		EndIf
		i += 1
	EndWhile
	If Testing && target
		Debug.Notification("Return fire: farthest of " + shooters.Length + ", " + (best / 70.0) as int + " m")
	EndIf
	shooters.Clear()
	left = Shots
	If target
		Shoot()
	Else
		Ready()
	EndIf
EndFunction

Function Ready()
	resting = false
	If active
		RegisterForHitEvent(wearer)
	EndIf
EndFunction

; Degrees clockwise from north, for a step of afX east and afY north
float Function Heading(float afX, float afY)
	If Math.Abs(afY) < 0.01
		If afX < 0.0
			Return 270.0
		EndIf
		Return 90.0
	EndIf
	float way = Math.atan(afX / afY)
	If afY < 0.0
		way += 180.0
	EndIf
	Return way
EndFunction

; One missile from one shoulder, aimed at where the target will be when it gets there
Function Shoot()
	If !active || !target || target.IsDead() || !target.Is3DLoaded() || left < 1 || !wearer.IsInPowerArmor()
		target = None
		StartTimer(Rest, RestTimer)
		Return
	EndIf
	left -= 1
	float oldX = target.GetPositionX()
	float oldY = target.GetPositionY()
	float then = Utility.GetCurrentRealTime()
	Utility.Wait(0.1)
	If !active || !target || !point
		Return
	EndIf
	float x = target.GetPositionX()
	float y = target.GetPositionY()
	float passed = Utility.GetCurrentRealTime() - then
	If passed > 0.02
		float speedX = (x - oldX) / passed
		float speedY = (y - oldY) / passed
		float overX = x - wearer.GetPositionX()
		float overY = y - wearer.GetPositionY()
		float overZ = target.GetPositionZ() - wearer.GetPositionZ()
		float flight = 0.0
		int i = 0
		While i < 4                            ; the way there changes how long it takes, which changes the way there
			float aheadX = overX + speedX * flight
			float aheadY = overY + speedY * flight
			flight = Math.sqrt(aheadX * aheadX + aheadY * aheadY + overZ * overZ) / MissileSpeed
			i += 1
		EndWhile
		x += speedX * flight
		y += speedY * flight
	EndIf
	float z = target.GetPositionZ() + target.GetHeight() * 0.6
	; the launcher: 28 to one side of the wearer, 140 up, and clear of them toward the target
	float side = 28.0
	If left % 2 == 0
		side = -28.0
	EndIf
	float way = Heading(x - wearer.GetPositionX(), y - wearer.GetPositionY())
	float offX = 60.0 * Math.sin(way) + side * Math.cos(way)
	float offY = 60.0 * Math.cos(way) - side * Math.sin(way)
	float fromX = wearer.GetPositionX() + offX
	float fromY = wearer.GetPositionY() + offY
	float fromZ = wearer.GetPositionZ() + 140.0
	float flat = Math.sqrt((x - fromX) * (x - fromX) + (y - fromY) * (y - fromY))
	point.MoveTo(wearer, offX, offY, 140.0, false)
	If !active || !point
		Return
	EndIf
	If flat > 1.0
		point.SetAngle(Math.atan((fromZ - z) / flat), 0.0, Heading(x - fromX, y - fromY))      ; up is a negative angle
	EndIf
	launcher.Fire(point, shell)
	If blast
		blast.Play(wearer)
	EndIf
	If active
		StartTimer(Gap, ShotTimer)
	EndIf
EndFunction

Event OnTimer(int aiTimerID)
	If !active
		Return
	EndIf
	If aiTimerID == ListenTimer
		Choose()
	ElseIf aiTimerID == ShotTimer
		Shoot()
	ElseIf aiTimerID == RestTimer
		Ready()
		If Testing
			Debug.Notification("Return fire ready")
		EndIf
	EndIf
EndEvent
