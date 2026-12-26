Scriptname PAX:ReturnFire extends ActiveMagicEffect
{Juggernaut's helmet: get shot, and the shoulder launchers answer. For Listen seconds it notes who is hitting the wearer from a distance, picks the farthest of them
that is in front, and sends Volleys pairs of small missiles, one from each side, outer launchers first, to keep that one busy: a stagger each and very little damage
(PAX:ReturnFireHit). They go for the feet: aimed at the chest, one at a time, nearly all flew past and burst far behind (played 2026-12-26).
They are lobbed like shells from a tube (owner, 2026-12-26). A projectile's speed is fixed in its record, so there are Bands launchers from slow to fast, and the slowest
that reaches is used: it needs the highest arc. Indoors the fastest, nearly flat, for the ceilings. Each leaves smoke where it lands, which is cleared here. One of a pair goes where
the target is, the other where they will be if they keep moving.
It stops if they die and takes no new target; the next volley is Rest seconds after the last pair. Whoever is close is left to the ram plate and the Reactive
Plates, and a shooter behind the wearer is not answered, so flanking still works.
Our own weapon fires from invisible points beside the wearer, turned at the target, as in PAX:CherryLauncher: shots from the wearer came out behind them.
Runs while the helmet is worn: an effect of its worn enchantment (build/juggernaut.py).}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
bool Property Testing = true AutoReadOnly      ; messages, for the test
float Property Listen = 1.0 AutoReadOnly       ; seconds
int Property Volleys = 3 AutoReadOnly          ; one for each launcher on a shoulder
float Property Gap = 0.75 AutoReadOnly         ; seconds from one pair to the next
float Property Rest = 20.0 AutoReadOnly        ; seconds, from the last pair
float Property Nearest = 400.0 AutoReadOnly    ; about 6 meters: closer is not "shot from a distance"
float Property Farthest = 6000.0 AutoReadOnly  ; about 85 meters
float Property HalfAngle = 90.0 AutoReadOnly   ; degrees to each side of straight ahead
int Property Bands = 11 AutoReadOnly           ; launchers from slow to fast; these four as build/juggernaut.py has them
int Property Looks = 2 AutoReadOnly            ; ways to burst, one a volley, for the owner to pick from
float Property Slowest = 700.0 AutoReadOnly    ; units a second
float Property Faster = 1.15 AutoReadOnly      ; from one to the next
float Property Steepest = 47.0 AutoReadOnly    ; degrees up
float Property SmokeTime = 5.0 AutoReadOnly    ; seconds the smoke stays
int Property ListenTimer = 1 AutoReadOnly
int Property ShotTimer = 2 AutoReadOnly
int Property RestTimer = 3 AutoReadOnly
int Property SmokeTimer = 4 AutoReadOnly

Actor wearer
Weapon[] launchers
Form smoke
Ammo shell
Sound blast
ObjectReference leftPoint
ObjectReference rightPoint
Actor[] shooters
Actor target
int left
bool active
bool listening
int look = -1
float pull = 1373.0                            ; how fast a missile falls, units a second squared: 2.0 (its record) x 9.81 m x 70. A guess until measured (Measure)
float up                                       ; what Solve found: degrees up,
int band                                       ; which launcher,
float flight                                   ; and seconds in the air
ObjectReference[] landed                       ; smoke, and when it was first seen
float[] landedAt
float lastLanding                              ; no smoke is looked for after this
float[] shots                                  ; for Measure, six numbers a missile: start x, y, z, speed, degrees up, 1 once it has landed
bool resting                                   ; from the choice of a target until the next volley may start

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	launchers = new Weapon[0]
	int i = 0
	While i < Bands * Looks
		launchers.Add(Game.GetFormFromFile(0x00000B30 + i, "PAX.esp") as Weapon)   ; PAXJuggernautReturn, look by look, slow to fast
		i += 1
	EndWhile
	smoke = Game.GetFormFromFile(0x00000B28, "PAX.esp")                            ; PAXJuggernautReturnSmoke
	shell = Game.GetForm(0x000CABA3) as Ammo                                       ; the ammo the sentry's launcher names
	blast = Game.GetForm(0x00047E17) as Sound                                      ; WPNLauncherGrenadeFire2D, a tube's thump
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If launchers.Find(None) >= 0 || !smoke || !shell || !marker
		Debug.Notification("Return fire: something is missing")
		Return
	EndIf
	active = true
	shooters = new Actor[0]
	landed = new ObjectReference[0]
	landedAt = new float[0]
	shots = new float[0]
	leftPoint = wearer.PlaceAtMe(marker, 1, false, false)
	rightPoint = wearer.PlaceAtMe(marker, 1, false, false)
	If !active
		RemovePoints()                         ; taken off while the points were being made
		Return
	EndIf
	ClearSmoke(true)                           ; any left from before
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
	CancelTimer(SmokeTimer)
	ClearSmoke(true)
	target = None
	shooters = None
	RemovePoints()
EndEvent

Function RemovePoints()
	ObjectReference left_ = leftPoint
	ObjectReference right_ = rightPoint
	leftPoint = None
	rightPoint = None
	If left_
		left_.Disable()
		left_.Delete()
	EndIf
	If right_
		right_.Disable()
		right_.Delete()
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
	left = Volleys
	If target
		look = (look + 1) % Looks
		shots.Clear()
		If Testing
			Debug.Notification("Return fire: look " + (look + 1))
		EndIf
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

; One pair: both points are turned first, then both fire
Function Shoot()
	If !active || !target || target.IsDead() || !target.Is3DLoaded() || left < 1 || !wearer.IsInPowerArmor()
		target = None
		StartTimer(Rest, RestTimer)
		Return
	EndIf
	float side = 22.0 + 7.0 * (left - 1)       ; the three launchers on a shoulder stand 36, 29 and 22 from the middle
	left -= 1
	float oldX = target.GetPositionX()
	float oldY = target.GetPositionY()
	float then = Utility.GetCurrentRealTime()
	Utility.Wait(0.15)
	If !active || !target
		Return
	EndIf
	float x = target.GetPositionX()
	float y = target.GetPositionY()
	float z = target.GetPositionZ() + 15.0     ; the feet
	float passed = Utility.GetCurrentRealTime() - then
	float nextX = x
	float nextY = y
	If passed > 0.02
		float speedX = (x - oldX) / passed
		float speedY = (y - oldY) / passed
		int i = 0
		While i < 4                            ; the way there changes how long it takes, which changes the way there
			Solve(nextX - wearer.GetPositionX(), nextY - wearer.GetPositionY(), z - wearer.GetPositionZ() - 140.0)
			nextX = x + speedX * flight
			nextY = y + speedY * flight
			i += 1
		EndWhile
	EndIf
	int leftBand
	int rightBand
	If left % 2 == 0                           ; the side that leads changes from pair to pair
		leftBand = Turn(leftPoint, -side, x, y, z)
		rightBand = Turn(rightPoint, side, nextX, nextY, z)
	Else
		leftBand = Turn(leftPoint, -side, nextX, nextY, z)
		rightBand = Turn(rightPoint, side, x, y, z)
	EndIf
	If !active || !leftPoint || !rightPoint
		Return
	EndIf
	launchers[look * Bands + leftBand].Fire(leftPoint, shell)
	launchers[look * Bands + rightBand].Fire(rightPoint, shell)
	lastLanding = Utility.GetCurrentRealTime() + flight + 2.0
	StartTimer(0.5, SmokeTimer)
	If blast
		blast.Play(wearer)
	EndIf
	If active
		StartTimer(Gap, ShotTimer)
	EndIf
EndFunction

; How to lob one at a spot afFar away and afHigh above the launcher: sets up, band and flight
Function Solve(float afX, float afY, float afHigh)
	float far = Math.sqrt(afX * afX + afY * afY)
	If far < 1.0
		far = 1.0
	EndIf
	float speed = Slowest
	band = 0
	up = 90.0
	If wearer.IsInInterior()
		While band < Bands - 1
			band += 1
			speed *= Faster
		EndWhile
	EndIf
	bool found = false
	While !found
		float square = speed * speed
		float under = square * square - pull * (pull * far * far + 2.0 * afHigh * square)
		If under >= 0.0
			up = Math.atan((square - Math.sqrt(under)) / (pull * far))
		EndIf
		If up <= Steepest
			found = true
		ElseIf band == Bands - 1
			up = 45.0                          ; out of reach: as far as it goes
			found = true
		Else
			band += 1
			speed *= Faster
		EndIf
	EndWhile
	flight = far / (speed * Math.cos(up))
EndFunction

float Function SpeedOf(int aiBand)
	float speed = Slowest
	While aiBand > 0
		speed *= Faster
		aiBand -= 1
	EndWhile
	Return speed
EndFunction

; Put a point at a launcher (afSide from the wearer's middle, 140 up, and clear of them toward the target) and turn it to lob at a spot. Gives the launcher to use
int Function Turn(ObjectReference akPoint, float afSide, float afX, float afY, float afZ)
	If !akPoint
		Return 0
	EndIf
	float way = Heading(afX - wearer.GetPositionX(), afY - wearer.GetPositionY())
	float offX = 60.0 * Math.sin(way) + afSide * Math.cos(way)
	float offY = 60.0 * Math.cos(way) - afSide * Math.sin(way)
	float startX = wearer.GetPositionX() + offX
	float startY = wearer.GetPositionY() + offY
	float startZ = wearer.GetPositionZ() + 140.0
	akPoint.MoveTo(wearer, offX, offY, 140.0, false)
	Solve(afX - startX, afY - startY, afZ - startZ)
	akPoint.SetAngle(0.0 - up, 0.0, Heading(afX - startX, afY - startY))            ; up is a negative angle
	If Testing
		shots.Add(startX)
		shots.Add(startY)
		shots.Add(startZ)
		shots.Add(SpeedOf(band))
		shots.Add(up)
		shots.Add(0.0)
	EndIf
	Return band
EndFunction

; Smoke that has come up since the last look is noted; what has stood SmokeTime goes, or all of it
Function ClearSmoke(bool abAll)
	If !smoke || !landed
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	ObjectReference[] all = wearer.FindAllReferencesOfType(smoke, Farthest + 2000.0)
	int i = 0
	While all && i < all.Length
		If landed.Find(all[i]) < 0
			landed.Add(all[i])
			landedAt.Add(now)
			If Testing && !abAll
				Measure(all[i])
			EndIf
		EndIf
		i += 1
	EndWhile
	i = landed.Length - 1
	While i >= 0
		If abAll || now - landedAt[i] > SmokeTime || now < landedAt[i]              ; the clock starts again with the game
			If landed[i]
				landed[i].DisableNoWait(!abAll)
				landed[i].Delete()
			EndIf
			landed.Remove(i)
			landedAt.Remove(i)
		EndIf
		i -= 1
	EndWhile
EndFunction

; For the test: a missile started there, at that angle and speed, and came down here, so this is how fast it fell. The next ones are aimed with it
Function Measure(ObjectReference akSmoke)
	int i = 0
	While i + 5 < shots.Length
		If shots[i + 5] == 0.0                 ; they land about in the order they went
			shots[i + 5] = 1.0
			float overX = akSmoke.GetPositionX() - shots[i]
			float overY = akSmoke.GetPositionY() - shots[i + 1]
			float far = Math.sqrt(overX * overX + overY * overY)
			If far < 200.0
				Return
			EndIf
			float flat = shots[i + 3] * Math.cos(shots[i + 4])
			float fell = 2.0 * flat * flat * (far * Math.tan(shots[i + 4]) - akSmoke.GetPositionZ() + shots[i + 2]) / (far * far)
			Debug.Trace("PAX return fire: pull " + fell + ", " + far + " away, " + shots[i + 4] + " up, speed " + shots[i + 3])
			If fell > 300.0 && fell < 5000.0
				pull = pull + (fell - pull) * 0.5
			EndIf
			Debug.Notification("Return fire: pull " + (fell as int) + ", now " + (pull as int))
			Return
		EndIf
		i += 6
	EndWhile
EndFunction

Event OnTimer(int aiTimerID)
	If !active
		Return
	EndIf
	If aiTimerID == ListenTimer
		Choose()
	ElseIf aiTimerID == ShotTimer
		Shoot()
	ElseIf aiTimerID == SmokeTimer
		ClearSmoke(false)
		If active && (landed.Length > 0 || Utility.GetCurrentRealTime() < lastLanding)
			StartTimer(0.5, SmokeTimer)
		EndIf
	ElseIf aiTimerID == RestTimer
		Ready()
		If Testing
			Debug.Notification("Return fire ready")
		EndIf
	EndIf
EndEvent
