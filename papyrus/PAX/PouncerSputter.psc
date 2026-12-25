Scriptname PAX:PouncerSputter extends ActiveMagicEffect
{Pack Pouncer's torso, for looks only: at each jump the jetpack coughs a few short flames and gives up. The leap itself is
another effect (JumpHeightMult). The flames are the vanilla jetpack's own (JetpackFXve): they hang on the wearer unlit, and
their model starts on the event "jetpackStart" and stops on "jumpFall" (read from UniqueBehaviors\JetpackFX).
Runs while the torso is worn, on an effect of its worn enchantment. Jumps are seen as PAX:SentryTaunt sees blocks.}

float Property Look = 0.1 AutoReadOnly           ; seconds between looks for a jump
int Property LookTimer = 1 AutoReadOnly
bool Property TestMessages = true AutoReadOnly   ; say on screen that a jump was seen. False for the release build

Actor wearer
VisualEffect flames
Sound cough
Sound hiss
bool active
bool wasJumping

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	flames = Game.GetForm(0x0006563C) as VisualEffect      ; JetpackFXve
	cough = Game.GetForm(0x000516A8) as Sound              ; NPCRobotMrHandyThrusterBurst
	hiss = Game.GetForm(0x000E7C57) as Sound               ; FXSteamGenericAOneShot
	If !flames
		Debug.Notification("PAX sputter: the flames are missing")
		Return
	EndIf
	active = true
	flames.Play(wearer)
	RegisterForRemoteEvent(wearer, "OnPlayerLoadGame")
	StartTimer(Look, LookTimer)
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
	If active                                    ; hang them again: a loaded game may have dropped them
		flames.Stop(wearer)
		flames.Play(wearer)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If active
		active = false
		CancelTimer(LookTimer)
		flames.Stop(akTarget)
	EndIf
EndEvent

Function Burst(float lit, float dark)
	If !active
		Return
	EndIf
	wearer.PlaySubGraphAnimation("jetpackStart")
	If cough
		cough.Play(wearer)
	EndIf
	Utility.Wait(lit)
	wearer.PlaySubGraphAnimation("jumpFall")
	Utility.Wait(dark)
EndFunction

Function Sputter()
	If TestMessages
		Debug.Notification("PAX sputter: jump seen")
	EndIf
	Burst(0.30, 0.15)
	Burst(0.15, 0.25)
	Burst(0.10, 0.10)
	If active && hiss
		hiss.Play(wearer)
	EndIf
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID == LookTimer && active
		bool jumping = wearer.GetAnimationVariableBool("bInJumpState") || wearer.GetAnimationVariableBool("isJumping")
		If jumping && !wasJumping && wearer.IsInPowerArmor()
			Sputter()
		EndIf
		wasJumping = jumping
		If active
			StartTimer(Look, LookTimer)
		EndIf
	EndIf
EndEvent
