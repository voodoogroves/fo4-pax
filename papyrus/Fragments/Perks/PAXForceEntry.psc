Scriptname Fragments:Perks:PAXForceEntry Extends Perk Hidden Const
{Force Entry's three prompts, each with its price in AP. build/forceentry.py checks them against its table.}

;BEGIN FRAGMENT Fragment_Entry_00
Function Fragment_Entry_00(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
PAX:ForceEntry.Force(akTargetRef, 40)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Entry_01
Function Fragment_Entry_01(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
PAX:ForceEntry.Force(akTargetRef, 40)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_Entry_02
Function Fragment_Entry_02(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
PAX:ForceEntry.Force(akTargetRef, 40)
;END CODE
EndFunction
;END FRAGMENT
