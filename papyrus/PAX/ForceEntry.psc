Scriptname PAX:ForceEntry
{The training Force Entry: in power armor, bash a lock open. The perk's prompts (build/forceentry.py) show only on a lock your Basher rank covers and your Locksmith rank does not; each calls Force with its price. No dice roll.}

Function Force(ObjectReference akLocked, int cost) global
	Actor player = Game.GetPlayer()
	if !akLocked || !akLocked.IsLocked() || akLocked.GetLockLevel() > 100 || !player.IsInPowerArmor()
		return
	endif
	ActorValue points = Game.GetForm(0x2D5) as ActorValue
	if player.GetValue(points) < cost
		Debug.Notification("Not enough Action Points. This lock takes " + cost + ".")
		return
	endif
	player.DamageValue(points, cost)
	Punch(player)
	(Game.GetForm(0x1FE31E) as Sound).Play(akLocked)             ; NPCHumanDoorKickKelloggA
	Game.ShakeCamera(akLocked, 0.6, 0.3)
	Game.ShakeController(0.7, 0.9, 0.3)
	akLocked.CreateDetectionEvent(player, 100)
	akLocked.SendStealAlarm(player)                              ; only matters on someone's property, and if they notice
	akLocked.Unlock()
	Utility.Wait(0.4)
	akLocked.Activate(player)
EndFunction

; A real swing with fists or a melee weapon, a gun bash with a gun, so it never fires. Returns about when it lands.
Function Punch(Actor player) global
	if !player.IsWeaponDrawn()
		player.DrawWeapon()
		int tries = 0
		while !player.IsWeaponDrawn() && tries < 10
			Utility.Wait(0.1)
			tries += 1
		endwhile
		Utility.Wait(0.5)
	endif
	int held = player.GetEquippedItemType(0)
	int move = 0x4A59                                            ; ActionMelee
	if held <= 6
		move = 0x13005                                           ; ActionRightAttack
	endif
	player.PlayIdleAction(Game.GetForm(move) as Action)
	Utility.Wait(0.35)
EndFunction

; Console, for testing: a locked safe where you stand. 50 is Advanced, 75 Expert, 100 Master.
Function Safe(int level) global
	ObjectReference made = Game.GetPlayer().PlaceAtMe(Game.GetForm(0x8CD00))
	made.SetLockLevel(level)
	made.Lock()
EndFunction
