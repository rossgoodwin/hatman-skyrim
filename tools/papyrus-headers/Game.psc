Scriptname Game Hidden
Actor Function GetPlayer() global native
Function DisablePlayerControls(bool abMovement = true, bool abFighting = true, bool abCamSwitch = false, bool abLooking = false, bool abSneaking = false, bool abMenu = true, bool abActivate = true, bool abJournalTabs = false, int aiDisablePOVType = 0) global native
Function EnablePlayerControls(bool abMovement = true, bool abFighting = true, bool abCamSwitch = true, bool abLooking = true, bool abSneaking = true, bool abMenu = true, bool abActivate = true, bool abJournalTabs = true, int aiDisablePOVType = 0) global native
Function ForceFirstPerson() global native
Function ShakeCamera(ObjectReference akSource = None, float afStrength = 0.5, float afDuration = 0.0) global native
Function ShakeController(float afSmallMotorStrength, float afBigMotorStreangth, float afDuration) global native
Actor Function FindRandomActor(float afX, float afY, float afZ, float afRadius) global native
Function TeachWord(WordOfPower akWord) global native
Function UnlockWord(WordOfPower akWord) global native
