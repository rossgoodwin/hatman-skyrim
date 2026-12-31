Scriptname HatMan_DoorScript extends ObjectReference
{The Narrow Door, both sides of it.}

HatMan_Quest Property HatMan Auto
Actor Property PlayerRef Auto
bool Property bLeadsOut = false Auto

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != PlayerRef
		Return
	EndIf
	If bLeadsOut
		HatMan.Exit()
	Else
		HatMan.Enter()
	EndIf
EndEvent
