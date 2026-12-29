Scriptname PAX:HuntTest extends Quest
{The scavenger hunt's marker test (build/test/hunt.py, in PAX2.esp). Any find: go to Pax's Place. The training tape: the closest suit still missing. All nine: done.
Console: cgf "PAX:HuntTest.Restart", "PAX:HuntTest.Where".}

int phase                 ; 0 nothing found, 1 to Pax's Place, 2 hunting, 3 done
int seen                  ; how many suits were found when the marker was last set
int shown                 ; the suit it points to, -1 for none
int hereLand              ; the land the marker was set for
ObjectReference[] areas   ; each suit's own area: its alias may hold the way there instead

Quest Function Hunt() global
	return Game.GetFormFromFile(0x8B0, "PAX2.esp") as Quest
EndFunction

Event OnQuestInit()
	phase = 0
	seen = -1
	shown = -1
	areas = new ObjectReference[9]
	(GetAlias(0) as ReferenceAlias).ForceRefTo(Game.GetFormFromFile(0x821, "PAX2.esp") as ObjectReference)
	int n = 0
	while n < 9
		areas[n] = Place(n)
		if areas[n]
			Area(n).ForceRefTo(areas[n])
		endif
		n += 1
	endwhile
	StartTimer(2.0)
EndEvent

Event OnTimer(int aiTimerID)
	Check()
	if phase < 3
		StartTimer(2.0)
	endif
EndEvent

ReferenceAlias Function Area(int n)
	return GetAlias(1 + n) as ReferenceAlias
EndFunction

; Every area. The aliases' own targets in the plugin came up empty after a restart (played 2026-12-29), so the script fills them all.
ObjectReference Function Place(int n)
	if n == 0
		return Game.GetFormFromFile(0x024F9A, "Fallout4.esm") as ObjectReference
	elseif n == 1
		return Game.GetFormFromFile(0x02BDEB, "Fallout4.esm") as ObjectReference
	elseif n == 2
		return Game.GetFormFromFile(0x10985E, "Fallout4.esm") as ObjectReference
	elseif n == 3
		return Game.GetFormFromFile(0x02C71D, "Fallout4.esm") as ObjectReference
	elseif n == 4
		return Game.GetFormFromFile(0x02446D, "DLCNukaWorld.esm") as ObjectReference
	elseif n == 5
		return Game.GetFormFromFile(0x04C76A, "DLCNukaWorld.esm") as ObjectReference
	elseif n == 6
		return Game.GetFormFromFile(0x02495A, "Fallout4.esm") as ObjectReference
	elseif n == 7
		return Game.GetFormFromFile(0x000820, "PAX2.esp") as ObjectReference
	endif
	return Game.GetFormFromFile(0x005C7A, "DLCCoast.esm") as ObjectReference
EndFunction

; The way from one land to another: out of the Commonwealth, or back to it. The game's own map markers.
ObjectReference Function Way(int fromLand, int toLand)
	int nuka = Land(Place(4))
	if fromLand == 0 && toLand == nuka
		return Game.GetFormFromFile(0x00ADB6, "DLCNukaWorld.esm") as ObjectReference
	elseif fromLand == 0
		return Game.GetFormFromFile(0x0034F6, "DLCCoast.esm") as ObjectReference
	elseif fromLand == nuka
		return Game.GetFormFromFile(0x025517, "DLCNukaWorld.esm") as ObjectReference
	endif
	return Game.GetFormFromFile(0x03FEE3, "DLCCoast.esm") as ObjectReference
EndFunction

int Function Count()
	int found = 0
	int n = 0
	while n < 9
		if PAX:Tapes.Found(n).GetValue() >= 1.0
			found += 1
		endif
		n += 1
	endwhile
	return found
EndFunction

Function Check()
	int found = Count()
	bool trained = PAX:Tapes.FoundTraining().GetValue() >= 1.0
	if phase == 0 && (found > 0 || trained)
		phase = 1
		SetStage(10)
		SetActive()
		if !trained
			SetObjectiveDisplayed(10)
		endif
	endif
	if phase == 1 && trained
		phase = 2
		SetStage(20)
		if IsObjectiveDisplayed(10)
			SetObjectiveCompleted(10)
		endif
	endif
	if phase == 2 && found != seen
		seen = found
		Point()
	elseif phase == 2 && shown >= 0 && !Game.GetPlayer().IsInInterior() && Land(Game.GetPlayer()) != hereLand
		Aim(shown)                                       ; arrived in another land: its own area, or the way on
	endif
EndFunction

; Only after a find, so the marker never jumps while you walk.
Function Point()
	if shown >= 0 && PAX:Tapes.Found(shown).GetValue() >= 1.0
		SetObjectiveCompleted(20 + shown)
		shown = -1
	endif
	int next = Closest()
	if shown >= 0 && next != shown
		SetObjectiveDisplayed(20 + shown, false)
	endif
	shown = next
	if next >= 0
		Aim(next)
	else
		phase = 3
		SetStage(100)
		CompleteQuest()
		Debug.Notification("Pax's Scavenger Hunt: every suit found.")
	endif
EndFunction

; Show a suit's objective, its marker on its area or on the way to its land.
Function Aim(int n)
	hereLand = Land(From())
	ObjectReference target = areas[n]
	if Land(target) != hereLand
		target = Way(hereLand, Land(target))
	endif
	Area(n).ForceRefTo(target)
	SetObjectiveDisplayed(20 + n, true, true)
EndFunction

ObjectReference Function From()
	if Game.GetPlayer().IsInInterior()
		return (GetAlias(0) as ReferenceAlias).GetReference()
	endif
	return Game.GetPlayer()
EndFunction

; Same land first, then distance on the map: distances between two lands mean nothing. Indoors has no land and no place on the map, so it is measured from Pax's Place.
int Function Closest()
	ObjectReference from = From()
	int land = Land(from)
	int best = -1
	float least = 0.0
	int n = 0
	while n < 9
		if PAX:Tapes.Found(n).GetValue() < 1.0
			ObjectReference there = areas[n]
			if there
				float x = (there.GetPositionX() - from.GetPositionX()) / 1000.0
				float y = (there.GetPositionY() - from.GetPositionY()) / 1000.0
				float far = x * x + y * y
				if Land(there) != land
					far += 1000000.0
				endif
				if best < 0 || far < least
					best = n
					least = far
				endif
			endif
		endif
		n += 1
	endwhile
	return best
EndFunction

; Which game file the outdoors belongs to: Nuka-World's small maps count as Nuka-World.
int Function Land(ObjectReference what)
	WorldSpace outdoors = what.GetWorldSpace()
	if !outdoors
		return 0
	endif
	return outdoors.GetFormID() / 16777216
EndFunction

; Console: as if nothing was ever found, and the hunt from the start.
Function Restart() global
	Quest hunt = Hunt()
	hunt.Stop()
	int tries = 0
	while !hunt.IsStopped() && tries < 50
		Utility.WaitMenuMode(0.1)
		tries += 1
	endwhile
	PAX:Tapes.Lock()
	hunt.Reset()
	bool started = hunt.Start()
	Debug.Notification("Hunt restarted: " + started)
EndFunction

; Console: what the script thinks.
Function Where() global
	(Hunt() as PAX:HuntTest).Report()
EndFunction

Function Report()
	string text = "Phase " + phase + ", found " + Count() + ", pointing to " + shown
	text += ". Game: running " + IsRunning() + ", stage " + GetStage() + ", tracked " + IsActive() + ", Pax's Place shown " + IsObjectiveDisplayed(10) + ", its marker " + ((GetAlias(0) as ReferenceAlias).GetReference() != None)
	if shown >= 0
		text += ", suit shown " + IsObjectiveDisplayed(20 + shown)
	endif
	int n = 0
	while n < 9
		ObjectReference there = areas[n]
		text += ". " + PAX:Tapes.Name(n)
		if !there
			text += " HAS NO AREA"
		elseif Land(there) != Land(Game.GetPlayer())
			text += " elsewhere"
		else
			text += " " + (Math.sqrt(Math.pow(there.GetPositionX() - Game.GetPlayer().GetPositionX(), 2.0) + Math.pow(there.GetPositionY() - Game.GetPlayer().GetPositionY(), 2.0)) / 70.0) as int + " m"
		endif
		n += 1
	endwhile
	Debug.MessageBox(text)
EndFunction
