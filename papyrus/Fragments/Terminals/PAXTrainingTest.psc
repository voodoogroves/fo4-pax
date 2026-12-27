Scriptname Fragments:Terminals:PAXTrainingTest Extends Terminal Hidden Const
{Test: the training page's Confirm item. The work is in PAX:TrainingTest.}

;BEGIN FRAGMENT Fragment_Terminal_01
Function Fragment_Terminal_01(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:TrainingTest.Train()
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Terminal_02
Function Fragment_Terminal_02(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:TrainingTest.TrainArmor()
;END CODE
EndFunction
;END FRAGMENT
