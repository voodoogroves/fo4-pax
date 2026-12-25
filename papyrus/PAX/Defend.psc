Scriptname PAX:Defend extends ActiveMagicEffect
{The shared trigger for "when you defend yourself": a new block with fists or a melee weapon, or a bash with a gun (hit or miss). Guns cannot block and
melee cannot bash, so one attack never gives both. A suit's script extends this one, calls Watch when its piece goes on and Unwatch when it comes off,
and puts what should happen in Defended. In power armor only.
Bash, seen in game 2026-12-24: the animation event HitFrame reaches a script with a gun out, with or without a target (weaponSwing and preHitFrame come
just before it). OnHit's abBashAttack is not to be trusted: it said both yes and no for gun bashes.
Timer id 1 is this script's; a child uses other ids and passes the rest on with Parent.OnTimer.}

float Property Look = 0.1 AutoReadOnly         ; seconds between looks for a block
int Property LookTimer = 1 AutoReadOnly
int Property Relisten = 50 AutoReadOnly        ; looks between fresh registrations: the suit swaps the animations the events come from
int Property BashGap = 6 AutoReadOnly          ; looks before another bash counts, so one swing never counts twice

Actor watching
bool wasBlocking
int untilListen
int untilBash

; What the piece does. Overridden by each suit's script.
Function Defended()
EndFunction

Function Watch(Actor akWearer)
	watching = akWearer
	wasBlocking = false
	untilListen = 0
	untilBash = 0
	StartTimer(Look, LookTimer)
EndFunction

Function Unwatch()
	CancelTimer(LookTimer)
	If watching
		UnregisterForAnimationEvent(watching, "HitFrame")
	EndIf
	watching = None
EndFunction

bool Function HoldsGun()
	Return watching.GetEquippedItemType(0) > 6      ; 0 is bare fists, 1 to 6 melee weapons
EndFunction

Event OnAnimationEvent(ObjectReference akSource, string asEventName)
	If watching && asEventName == "HitFrame" && untilBash <= 0 && watching.IsInPowerArmor() && HoldsGun()
		untilBash = BashGap
		Defended()
	EndIf
EndEvent

Event OnTimer(int aiTimerID)
	If aiTimerID != LookTimer || !watching
		Return
	EndIf
	If untilBash > 0
		untilBash -= 1
	EndIf
	untilListen -= 1
	If untilListen <= 0
		untilListen = Relisten
		UnregisterForAnimationEvent(watching, "HitFrame")
		RegisterForAnimationEvent(watching, "HitFrame")
	EndIf
	bool blocking = watching.GetAnimationVariableBool("IsBlocking") && !HoldsGun()
	bool fresh = blocking && !wasBlocking
	wasBlocking = blocking
	If fresh && watching.IsInPowerArmor()
		Defended()
	EndIf
	If watching
		StartTimer(Look, LookTimer)
	EndIf
EndEvent
