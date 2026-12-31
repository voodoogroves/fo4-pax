Scriptname PAX:BlanketTest
{Sapper's second look, test only (docs/second-look.md): does a friend take half damage from an explosion when we give them a perk like Dense's?
Console: cgf "PAX:BlanketTest.Go". Records: build/test/build_blanket.py. Installed and removed by build/test/blanket.sh.}

string Function Tenths(float afNumber) global
	int all = (afNumber * 10.0 + 0.5) as int
	Return (all / 10) + "." + (all - (all / 10) * 10)
EndFunction

; A frag's explosion at his feet; the health it took, and whether he had the perk when it went off.
string Function Blast(Actor akWho, Perk akPerk, string asLabel) global
	ActorValue health = Game.GetHealthAV()
	akWho.RestoreValue(health, 100000.0)
	Utility.Wait(0.5)
	float before = akWho.GetValue(health)
	bool had = akWho.HasPerk(akPerk)
	akWho.PlaceAtMe(Game.GetForm(0x000E574F))       ; fragGrenadeExplosion
	Utility.Wait(1.5)
	string line = asLabel + ": lost " + Tenths(before - akWho.GetValue(health)) + ", perk " + had
	If akWho.IsDead()
		line += ", DEAD"
	EndIf
	line += "\n"
	Utility.Wait(5.0)                               ; back on his feet
	Return line
EndFunction

Function Go() global
	Actor player = Game.GetPlayer()
	Perk blanket = Game.GetFormFromFile(0x000009FB, "PAX.esp") as Perk
	Spell cover = Game.GetFormFromFile(0x000009FD, "PAX.esp") as Spell
	ActorBase settler = Game.GetForm(0x0017AB92) as ActorBase      ; CaptiveSettler_MaleRough
	Spell scripted = Game.GetFormFromFile(0x000009FF, "PAX.esp") as Spell
	If !blanket || !cover || !scripted || !settler
		Debug.MessageBox("Blanket test: a record is missing")
		Return
	EndIf
	Debug.Notification("Blanket test: four blasts, about 45 seconds. Stay back")
	Actor who = player.PlaceActorAtMe(settler)
	float angle = player.GetAngleZ()
	who.MoveTo(player, 900.0 * Math.Sin(angle), 900.0 * Math.Cos(angle), 20.0)      ; 13 m ahead: the blast reaches 7
	who.SetRestrained(true)
	who.SetEssential(true)
	Utility.Wait(3.0)
	ActorValue health = Game.GetHealthAV()          ; set after he has loaded: set at once, it did not hold and the first blast killed him (2026-12-31)
	who.SetValue(health, 1000.0)
	Utility.Wait(0.5)
	who.RestoreValue(health, 100000.0)
	If who.GetValue(health) < 700.0
		who.ModValue(health, 1000.0)
		Utility.Wait(0.5)
	EndIf
	string report = "His health: " + Tenths(who.GetValue(health)) + "\n"
	If who.GetValue(health) >= 400.0
		report += Blast(who, blanket, "1, nothing")
		cover.Cast(who, who)
		Utility.Wait(1.0)
		report += Blast(who, blanket, "2, plain spell")
		who.DispelSpell(cover)
		scripted.Cast(who, who)
		Utility.Wait(1.0)
		report += Blast(who, blanket, "3, scripted spell")
		Utility.Wait(4.0)                           ; it lasts 8 seconds
		report += Blast(who, blanket, "4, run out by itself")
	Else
		report += "Too low, no blasts\n"
	EndIf
	who.SetEssential(false)
	who.DisableNoWait()
	who.Delete()
	Debug.MessageBox("Blanket test\n" + report)
EndFunction
