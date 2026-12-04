Scriptname Fragments:Terminals:PAXTrainingTest Extends Terminal Hidden Const
{Test: the training page's Confirm item. The work is in PAX:TrainingTest.}

;BEGIN FRAGMENT Fragment_Terminal_01
Function Fragment_Terminal_01(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:TrainingTest.Train()
;END CODE
EndFunction
;END FRAGMENT
