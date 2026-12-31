Scriptname Form Hidden
Int Function GetFormID() native
Function RegisterForSingleUpdate(float afInterval) native
Function RegisterForSingleUpdateGameTime(float afInterval) native
Function UnregisterForUpdate() native
Function UnregisterForUpdateGameTime() native
Function RegisterForSleep() native
Function UnregisterForSleep() native
Event OnInit()
EndEvent
Event OnUpdate()
EndEvent
Event OnUpdateGameTime()
EndEvent
Event OnSleepStart(float afSleepStartTime, float afDesiredSleepEndTime)
EndEvent
Event OnSleepStop(bool abInterrupted)
EndEvent
