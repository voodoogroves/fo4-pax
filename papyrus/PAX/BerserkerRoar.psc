Scriptname PAX:BerserkerRoar extends ActiveMagicEffect
{The Berserker helmet's war cry: when the wearer kills something in melee in power armor, every hostile actor already in combat within Radius is
told to attack the wearer (StartCombat with the preferred-target flag), as the Bulwark's block taunt (PAX:SentryTaunt), and a short melee damage
boost (our spell PAXBerserkerHide, build/berserker.py) goes on the wearer. It gives no resistance.
Tethered: it works only while the Berserker torso is worn (its marker keyword, PAXBerserkerTorsoWorn), checked at each kill. Without the torso
nothing happens. No cooldown: every melee kill pulls (owner, 2026-12-23: taunts that pull enemies onto the wearer go without).
Runs while the helmet is worn: the helmet's worn enchantment holds an effect that is a copy of the Medic Pump effect carrying this script.}

float Property Radius = 980.0 AutoReadOnly     ; game units: 14 meters at about 70 units a meter

Actor wearer
Spell hide
Keyword torsoMarker

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	hide = Game.GetFormFromFile(0x000009CD, "PAX.esp") as Spell                ; PAXBerserkerHide
	torsoMarker = Game.GetFormFromFile(0x00000A63, "PAX.esp") as Keyword      ; PAXBerserkerTorsoWorn
EndEvent

Function Gather(int aiKeyword, Actor[] pulled)
	Keyword kw = Game.GetFormFromFile(aiKeyword, "Fallout4.esm") as Keyword
	If !kw
		Return
	EndIf
	ObjectReference[] found = wearer.FindAllReferencesWithKeyword(kw, Radius)
	int i = 0
	While i < found.Length
		Actor who = found[i] as Actor
		If who && who != wearer && !who.IsDead() && who.IsInCombat() && who.IsHostileToActor(wearer) && pulled.Find(who) < 0
			pulled.Add(who)
		EndIf
		i += 1
	EndWhile
EndFunction

Function Pull()
	Actor[] pulled = new Actor[0]      ; everyone told to attack at this kill, each once
	Gather(0x00013794, pulled)      ; ActorTypeNPC
	Gather(0x00013795, pulled)      ; ActorTypeCreature
	Gather(0x0002CB73, pulled)      ; ActorTypeRobot
	Gather(0x0006D7B6, pulled)      ; ActorTypeSuperMutant
	Gather(0x000EAFB7, pulled)      ; ActorTypeGhoul
	int i = 0
	While i < pulled.Length
		pulled[i].StartCombat(wearer, true)
		i += 1
	EndWhile
EndFunction

Event OnKill(Actor akVictim)
	If !wearer || !wearer.IsInPowerArmor()
		Return
	EndIf
	If !torsoMarker || !wearer.WornHasKeyword(torsoMarker)
		Return
	EndIf
	int held = wearer.GetEquippedItemType(0)      ; 0 is bare fists, 1 to 6 melee weapons; guns, grenades and mines are 9 to 11
	If held < 0 || held > 6
		Return
	EndIf
	If hide
		hide.Cast(wearer, wearer)      ; recasting while it runs restarts the count
	EndIf
	Pull()
EndEvent
