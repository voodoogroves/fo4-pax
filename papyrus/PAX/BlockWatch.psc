Scriptname PAX:BlockWatch Hidden
{Spike: can a script tell when the player blocks, in and out of power armor?
Needs no plugin. In the console: cgf "PAX:BlockWatch.Run" 60
Then close the console and block. A summary box appears after about that many seconds.}

Function Run(int aiSeconds) global
	Actor player = Game.GetPlayer()
	int samples = aiSeconds * 5
	int i = 0
	int armorBlocks = 0
	int plainBlocks = 0
	int sneakSamples = 0
	bool wasBlocking = false

	Debug.Notification("PAX block watch started")
	While i < samples
		bool blocking = player.GetAnimationVariableBool("IsBlocking")
		If blocking && !wasBlocking
			If player.IsInPowerArmor()
				armorBlocks += 1
				Debug.Notification("PAX block " + armorBlocks + " in power armor")
			Else
				plainBlocks += 1
				Debug.Notification("PAX block " + plainBlocks + " outside armor")
			EndIf
		EndIf
		wasBlocking = blocking
		; Control reading: shows that animation variables can be read at all.
		If player.GetAnimationVariableBool("IsSneaking")
			sneakSamples += 1
		EndIf
		Utility.Wait(0.2)
		i += 1
	EndWhile

	Debug.MessageBox("PAX block watch done.\nBlocks in power armor: " + armorBlocks + "\nBlocks outside: " + plainBlocks + "\nSneak samples (control): " + sneakSamples)
EndFunction
