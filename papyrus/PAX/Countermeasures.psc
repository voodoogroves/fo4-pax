Scriptname PAX:Countermeasures extends ActiveMagicEffect
{Juggernaut's torso: in a fight, when the wearer's health falls under Low, a ring of smoke goes up around them, every enemy near staggers once, they take half damage
for Lasts seconds (our own perk, build/juggernaut.py) and a Stimpak is used if they carry one. While they stay that low the Stimpaks keep coming, one every HealRest
seconds, sooner than the rest: gunners downed the wearer in between (owner, 2026-12-26). The sentry bot's overheat steam plays on the suit for as long as the
protection lasts. At most once every Rest seconds. A stagger and not a throw, for the same reason as in PAX:RamPlate.
Health is looked at a few times a second, not at each hit, so fire and poison count too. Runs while the torso is worn: an effect of its worn enchantment.}

; Settings (script constants: changing them needs only a recompile). 70 units are about a meter.
float Property Low = 0.35 AutoReadOnly         ; between Medic Pump (0.5) and Emergency Protocols (0.2)
float Property Lasts = 10.0 AutoReadOnly       ; seconds of protection, steam and smoke
float Property Rest = 20.0 AutoReadOnly        ; seconds from one to the next, counted from the start. 60 was "huge": Medic Pump waits 5, Emergency Protocols not at all
                                               ; (owner, 2026-12-26). Not none: it would stagger everyone near over and over
float Property HealRest = 10.0 AutoReadOnly    ; seconds from one Stimpak to the next; Medic Pump's is 5
float Property Reach = 350.0 AutoReadOnly      ; the stagger: about 5 meters all round
float Property Look = 0.25 AutoReadOnly        ; seconds between looks at the health
float Property Follow = 1.5 AutoReadOnly       ; seconds between looks whether the smoke is still around the wearer
int Property LookTimer = 1 AutoReadOnly
int Property EndTimer = 2 AutoReadOnly
int Property RestTimer = 3 AutoReadOnly
int Property FollowTimer = 4 AutoReadOnly
int Property HealTimer = 5 AutoReadOnly

Actor wearer
Perk shield
Spell stagger
Keyword noStagger
Potion stimpak
VisualEffect steam
ActorValue health
ObjectReference[] ring
float ringX
float ringY
bool active
bool protected
bool resting
bool healed

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	shield = Game.GetFormFromFile(0x00000B1E, "PAX.esp") as Perk                   ; PAXJuggernautCounterPerk
	stagger = Game.GetFormFromFile(0x00000B1A, "PAX.esp") as Spell                 ; PAXJuggernautRamStagger
	noStagger = Game.GetForm(0x001C5020) as Keyword                                ; those the game never staggers
	stimpak = Game.GetForm(0x00023736) as Potion
	steam = Game.GetForm(0x000B6EE8) as VisualEffect                               ; SentryBotOverHeatParticles
	health = Game.GetHealthAV()
	If !shield || !stagger || !noStagger || !stimpak || !health
		Debug.Notification("Countermeasures: something is missing")
		Return
	EndIf
	wearer.RemovePerk(shield)                  ; should one ever be left over
	active = true
	StartTimer(Look, LookTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(LookTimer)
	CancelTimer(RestTimer)
	CancelTimer(HealTimer)
	Drop()
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer
		If !active
			Return
		EndIf
		If (!resting || !healed) && wearer.GetValuePercentage(health) < Low && !wearer.IsDead() && wearer.IsInCombat() && wearer.IsInPowerArmor()
			bool launching = !resting
			If launching
				resting = true
				protected = true
				wearer.AddPerk(shield)         ; first: everything after this takes a few frames
			EndIf
			Heal()
			If launching
				Launch()
			EndIf
		EndIf
		If active
			StartTimer(Look, LookTimer)
		EndIf
	ElseIf aiTimerID == EndTimer
		Drop()
	ElseIf aiTimerID == HealTimer
		healed = false
	ElseIf aiTimerID == RestTimer
		resting = false
	ElseIf aiTimerID == FollowTimer && protected
		If Math.Abs(wearer.GetPositionX() - ringX) + Math.Abs(wearer.GetPositionY() - ringY) > 100.0
			ObjectReference[] old = ring
			Raise()
			Clear(old)
		EndIf
		If protected
			StartTimer(Follow, FollowTimer)
		EndIf
	EndIf
EndEvent

Function Heal()
	If !healed && wearer.GetItemCount(stimpak) > 0
		healed = true
		StartTimer(HealRest, HealTimer)
		wearer.EquipItem(stimpak, false, true)
	EndIf
EndFunction

Function Launch()
	StartTimer(Lasts, EndTimer)
	StartTimer(Rest, RestTimer)
	Hear(0x001C5016)                           ; NPCRobotSentryBotOverheatExit: the burst of steam, the cue that it went off
	If steam
		steam.Play(wearer)
	EndIf
	Shake()
	Raise()
	If protected && steam
		wearer.PlaySubGraphAnimation("stage3")      ; the full steam, as the bot's own script asks for it; not sooner, the effect has to be there first
	EndIf
	If protected
		StartTimer(Follow, FollowTimer)
	EndIf
EndFunction

; The protection ends: what shows and what works go together
Function Drop()
	CancelTimer(EndTimer)
	CancelTimer(FollowTimer)
	If !protected
		Return
	EndIf
	protected = false
	wearer.RemovePerk(shield)
	If steam
		steam.Stop(wearer)
	EndIf
	Hear(0x001C41BF)                           ; NPCRobotSentryBotOverheatEnter: machinery. Played the other way round first; the steam came too late (owner, 2026-12-26)
	ObjectReference[] old = ring
	ring = None
	Clear(old)
EndFunction

Function Hear(int aiSound)
	Sound what = Game.GetForm(aiSound) as Sound
	If what
		what.Play(wearer)
	EndIf
EndFunction

Function Raise()
	ringX = wearer.GetPositionX()
	ringY = wearer.GetPositionY()
	ObjectReference[] laid = Lay(wearer)
	If protected
		ring = laid
	Else
		Clear(laid)                            ; it ended while the smoke was being laid
	EndIf
EndFunction

Function Gather(int aiKeyword, Actor[] caught)
	Keyword kw = Game.GetForm(aiKeyword) as Keyword
	If !kw
		Return
	EndIf
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Reach)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && caught.Find(who) < 0 && !who.IsDead() && who.IsHostileToActor(wearer)
			caught.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

Function Shake()
	Actor[] caught = new Actor[0]
	Gather(0x00013794, caught)                 ; ActorTypeNPC: people, synths, ghouls
	Gather(0x0006D7B6, caught)                 ; ActorTypeSuperMutant
	Gather(0x00013795, caught)                 ; ActorTypeCreature
	Gather(0x00013798, caught)                 ; ActorTypeAnimal
	Gather(0x0002CB73, caught)                 ; ActorTypeRobot
	Gather(0x0006B4F2, caught)                 ; ActorTypeFeralGhoul
	int i = 0
	While i < caught.Length
		If !caught[i].HasKeyword(noStagger)
			wearer.DoCombatSpellApply(stagger, caught[i])
		EndIf
		i += 1
	EndWhile
EndFunction

; Eight around someone, made hidden and shown together. Low, so that it does not blind the wearer
ObjectReference[] Function Lay(Actor akAround) global
	ObjectReference[] laid = new ObjectReference[0]
	Form smoke = Game.GetFormFromFile(0x00000B1F, "PAX.esp")                       ; PAXJuggernautCounterSmoke (models/writesmoke.py)
	If !smoke
		Return laid
	EndIf
	int i = 0
	While i < 8
		float way = i * 45.0
		ObjectReference one = akAround.PlaceAtMe(smoke, 1, false, true, false)
		If one
			one.MoveTo(akAround, 120.0 * Math.Sin(way), 120.0 * Math.Cos(way), 5.0, false)
			one.SetAngle(0.0, 0.0, way - 90.0)
			one.SetScale(0.6)
			laid.Add(one)
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < laid.Length
		laid[i].EnableNoWait()
		i += 1
	EndWhile
	Return laid
EndFunction

Function Clear(ObjectReference[] akOld) global
	int i = 0
	While akOld && i < akOld.Length
		If akOld[i]
			akOld[i].DisableNoWait(true)
			akOld[i].Delete()
		EndIf
		i += 1
	EndWhile
EndFunction
