Scriptname Fragments:Terminals:PAXTraining Extends Terminal Hidden Const
{The training pages' Confirm items: the perk's number in PAX.esp and the stat it costs. build/training.py checks them against its table.}

;BEGIN FRAGMENT Fragment_Terminal_01
Function Fragment_Terminal_01(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:Training.Learn(0xC00, 0x2C7)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Terminal_02
Function Fragment_Terminal_02(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:Training.Learn(0xC01, 0x2C3)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Terminal_03
Function Fragment_Terminal_03(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:Training.Learn(0xC3F, 0x2C4)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Terminal_04
Function Fragment_Terminal_04(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:Training.Learn(0xC03, 0x2C7)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Terminal_05
Function Fragment_Terminal_05(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:Training.Learn(0xC04, 0x2C8)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Terminal_06
Function Fragment_Terminal_06(ObjectReference akTerminalRef)
;BEGIN CODE
PAX:Training.Learn(0xC40, 0x2C8)
;END CODE
EndFunction
;END FRAGMENT
