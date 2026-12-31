Scriptname HatMan_PlayerAlias extends ReferenceAlias
{Watches what the player drinks. Does as little as possible and hands off to the quest.}

HatMan_Quest Property HatMan Auto
FormList Property HatMan_CuresList Auto
{Anything in this list counts as a dose. Vanilla Cure Disease is already in it.}

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
	If akBaseObject != None && HatMan_CuresList.HasForm(akBaseObject)
		HatMan.Drink()
	EndIf
EndEvent

Event OnPlayerLoadGame()
	HatMan.Maintenance()
EndEvent
