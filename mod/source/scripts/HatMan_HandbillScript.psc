Scriptname HatMan_HandbillScript extends ObjectReference
{Reading the handbill opens the settings.}

HatMan_Quest Property HatMan Auto
Message Property HatMan_MsgSettings Auto
GlobalVariable Property HatMan_Threshold Auto

Event OnRead()
	Utility.Wait(0.1) ; resumes once the page is closed
	int iChoice = HatMan_MsgSettings.Show(HatMan_Threshold.GetValue(), HatMan.HatMan_Doses.GetValue())
	If iChoice == 1
		HatMan_Threshold.SetValue(3.0)
	ElseIf iChoice == 2
		HatMan_Threshold.SetValue(5.0)
	ElseIf iChoice == 3
		HatMan_Threshold.SetValue(8.0)
	ElseIf iChoice == 4
		HatMan.Banish()
	ElseIf iChoice == 5
		HatMan.ShowTheWay()
	ElseIf iChoice == 6
		HatMan.Enter()
	EndIf
EndEvent
