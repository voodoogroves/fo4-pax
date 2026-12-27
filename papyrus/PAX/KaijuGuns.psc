Scriptname PAX:KaijuGuns extends ActiveMagicEffect
{Kaiju's helmet: the pipe guns on his shoulders fire at marked enemies, both at once. The right one takes the closest, the left one the second closest, or the
same one when there is only one (owner, 2026-12-27). Closer than Nearest is left to the fists.
Marked means the game's own list: the collection ReconTargets of ReconScopeQuest, filled by a recon scope, by Recon Sensors and by his left arm's punch.
A script's shot does not spread, so it is done here the way a turret does it: a cone that starts at Cone degrees and opens by Opens a shot, round an aim that is
off by up to Off degrees for the whole burst. Cone is a pipe gun's own.
The player's Perception steadies all three (owner, 2026-12-27), between the accuracy of two raider combat styles: 1 shoots like csRaiderRangedAuto, 10 or more like
csRaiderRangedGood. How the game turns that number into a cone is not known; here the cone shrinks as it grows.
Shots are due at set times, so slow script calls do not slow the guns: checking the targets before every shot did (played 2026-12-27).
Each shot moves, turns and fires its own invisible point on its own thread, as in PAX:TorsoVolley, and looks where the target is just before.
Runs while the helmet is worn: its worn enchantment (build/test/build_kaiju.py).}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
int Property Shots = 20 AutoReadOnly           ; a gun, in one burst
float Property Gap = 0.08 AutoReadOnly         ; seconds between shots: 750 a minute
int Property Batch = 4 AutoReadOnly            ; shots a gun sent off together, each with its own time to fire; the targets are checked between batches
float Property Rest = 6.0 AutoReadOnly         ; seconds from the end of a burst
float Property Look = 1.0 AutoReadOnly         ; seconds between looks when there is nothing to shoot
float Property Nearest = 350.0 AutoReadOnly    ; 5 meters
float Property Farthest = 3500.0 AutoReadOnly  ; 50 meters: past that hardly anything hits
float Property HalfAngle = 90.0 AutoReadOnly   ; degrees to each side of straight ahead
float Property Cone = 4.0 AutoReadOnly         ; degrees off the aim, at the first shot, with Perception 1; 2.2 with 10
float Property Opens = 0.15 AutoReadOnly       ; degrees more a shot: 6.9 at the last
float Property Off = 1.0 AutoReadOnly          ; degrees the whole burst may be off
float Property LowAim = 0.40 AutoReadOnly      ; the two raiders' accuracy
float Property HighAim = 0.74 AutoReadOnly
int Property PointsEach = 10 AutoReadOnly      ; a gun: each is used again ten shots (0.8 s) later, long after it fired
int Property LookTimer = 1 AutoReadOnly
bool Property Testing = true AutoReadOnly      ; messages, for the test

Actor wearer
Weapon gun
Ammo round
Sound bang
RefCollectionAlias marked
ObjectReference[] points
Actor closest
Actor second
bool active

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	gun = Game.GetFormFromFile(0x00000864, "PAXKaijuTest.esp") as Weapon           ; PAXKaijuTestGun
	round = Game.GetForm(0x0004CE87) as Ammo                                       ; .38
	bang = Game.GetForm(0x0003ADB5) as Sound                                       ; WPNRifleHandmadePipeAFirePlayer, one shot; the automatic ones are loops
	Quest recon = Game.GetForm(0x000A07F3) as Quest                                ; ReconScopeQuest
	If recon
		marked = recon.GetAlias(2) as RefCollectionAlias                           ; ReconTargets
	EndIf
	Form marker = Game.GetForm(0x0000003B)                                         ; XMarker, invisible
	If !gun || !round || !marked || !marker
		Debug.Notification("Kaiju guns: something is missing")
		Return
	EndIf
	active = true
	points = new ObjectReference[0]
	int i = 0
	While i < PointsEach * 2 && active
		ObjectReference made = wearer.PlaceAtMe(marker, 1, false, false)
		If made
			points.Add(made)
		EndIf
		i += 1
	EndWhile
	If active && points.Length == PointsEach * 2
		StartTimer(Look, LookTimer)
	Else
		active = false                         ; taken off while the points were being made
		RemovePoints()
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
	closest = None
	second = None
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

Event OnTimer(int aiTimerID)
	If !active || aiTimerID != LookTimer
		Return
	EndIf
	float next = Look
	If wearer.IsInPowerArmor() && !wearer.IsSneaking() && !wearer.IsDead()         ; sneaking: mark a whole camp first
		Choose()
		If closest
			Burst()
			next = Rest
		EndIf
	EndIf
	closest = None
	second = None
	If active
		StartTimer(next, LookTimer)
	EndIf
EndEvent

bool Function Good(Actor akWho)
	Return akWho && !akWho.IsDead() && akWho.Is3DLoaded() && akWho.IsHostileToActor(wearer)
EndFunction

; The closest and the second closest of the marked ones that can be shot
Function Choose()
	closest = None
	second = None
	float near = Farthest
	float nextNear = Farthest
	int i = marked.GetCount() - 1
	While i >= 0
		Actor who = marked.GetAt(i) as Actor
		If Good(who)
			float far = wearer.GetDistance(who)
			If far >= Nearest && far < nextNear && Math.Abs(wearer.GetHeadingAngle(who)) <= HalfAngle && wearer.HasDetectionLOS(who)
				If far < near
					second = closest
					nextNear = near
					closest = who
					near = far
				Else
					second = who
					nextNear = far
				EndIf
			EndIf
		EndIf
		i -= 1
	EndWhile
EndFunction

Function Burst()
	Actor[] at = new Actor[2]                  ; 0 the right gun, 1 the left
	at[0] = closest
	at[1] = second
	If !second
		at[1] = closest
	EndIf
	float sees = wearer.GetValue(Game.GetPerceptionAV())
	If sees < 1.0
		sees = 1.0
	ElseIf sees > 10.0
		sees = 10.0
	EndIf
	float loose = LowAim / (LowAim + (HighAim - LowAim) * (sees - 1.0) / 9.0)      ; 1 down to 0.54
	float[] offTurn = new float[2]
	float[] offPitch = new float[2]
	int g = 0
	While g < 2
		offTurn[g] = Utility.RandomFloat(-Off, Off) * loose
		offPitch[g] = Utility.RandomFloat(-Off, Off) * loose
		g += 1
	EndWhile
	If Testing
		If second
			Debug.Notification("Kaiju guns: two targets, Perception " + (sees as int))
		Else
			Debug.Notification("Kaiju guns: one target, Perception " + (sees as int))
		EndIf
	EndIf
	float began = Utility.GetCurrentRealTime() + 0.1
	int shot = 0
	bool firing = true
	While firing && active && shot < Shots
		g = 0
		While g < 2
			If !Good(at[g])
				at[g] = at[1 - g]              ; this one is down: help the other gun
			EndIf
			g += 1
		EndWhile
		firing = Good(at[0])                   ; none left if the right gun has none: it was offered the left one's
		If firing && !Good(at[1])
			at[1] = at[0]
		EndIf
		int upTo = shot + Batch
		While firing && active && points && shot < upTo && shot < Shots
			g = 0
			While g < 2 && points
				float wide = loose * (Cone + Opens * shot) * Math.sqrt(Utility.RandomFloat(0.0, 1.0))          ; even over the whole cone
				float way = Utility.RandomFloat(0.0, 360.0)
				Var[] args = new Var[11]
				args[0] = points[g * PointsEach + shot % PointsEach]
				args[1] = wearer
				args[2] = at[g]
				args[3] = gun
				args[4] = round
				args[5] = offTurn[g] + wide * Math.cos(way)
				args[6] = offPitch[g] + wide * Math.sin(way)
				args[7] = 24.0 - 48.0 * g      ; right, left
				args[8] = began + Gap * shot
				args[9] = bang
				args[10] = 0.0
				If Testing && g == 0 && shot == Shots - 1
					args[10] = began
				EndIf
				Utility.CallGlobalFunctionNoWait("PAX:KaijuGuns", "Shoot", args)
				g += 1
			EndWhile
			shot += 1
		EndWhile
		float early = began + Gap * (shot - 2) - Utility.GetCurrentRealTime()     ; the next batch is made ready while the last two shots go
		If firing && early > 0.0
			Utility.Wait(early)
		EndIf
	EndWhile
EndFunction

; Degrees clockwise from north, for a step of afX east and afY north
float Function Heading(float afX, float afY) global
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

; Wait until afDue, then put a point at a gun's muzzle (afSide from the wearer's middle, 140 up, 60 toward the target), turn it at the target's middle and a little off, and fire
Function Shoot(ObjectReference akPoint, Actor akWearer, Actor akTarget, Weapon akGun, Ammo akRound, float afTurn, float afPitch, float afSide, float afDue, Sound akBang, float afBegan) global
	float early = afDue - Utility.GetCurrentRealTime()
	If early > 0.0
		Utility.Wait(early)
	EndIf
	If !akPoint || !akTarget
		Return
	EndIf
	float x = akTarget.GetPositionX()
	float y = akTarget.GetPositionY()
	float z = akTarget.GetPositionZ() + akTarget.GetHeight() * 0.6
	float way = Heading(x - akWearer.GetPositionX(), y - akWearer.GetPositionY())
	float offX = 60.0 * Math.sin(way) + afSide * Math.cos(way)
	float offY = 60.0 * Math.cos(way) - afSide * Math.sin(way)
	float stepX = x - akWearer.GetPositionX() - offX
	float stepY = y - akWearer.GetPositionY() - offY
	float flat = Math.sqrt(stepX * stepX + stepY * stepY)
	If flat < 1.0
		flat = 1.0
	EndIf
	float up = Math.atan((z - akWearer.GetPositionZ() - 140.0) / flat)
	akPoint.MoveTo(akWearer, offX, offY, 140.0, false)
	akPoint.SetAngle(afPitch - up, 0.0, Heading(stepX, stepY) + afTurn)            ; up is a negative angle
	akGun.Fire(akPoint, akRound)
	If akBang && afSide > 0.0                  ; one bang for the two: the right gun's
		akBang.Play(akWearer)
	EndIf
	If afBegan > 0.0                           ; the last shot of a test burst
		Debug.Notification("Kaiju guns: burst took " + (Utility.GetCurrentRealTime() - afBegan) + " s")
	EndIf
EndFunction
