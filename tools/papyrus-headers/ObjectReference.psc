Scriptname ObjectReference extends Form Hidden
float Function GetPositionX() native
float Function GetPositionY() native
float Function GetPositionZ() native
float Function GetAngleX() native
float Function GetAngleY() native
float Function GetAngleZ() native
float Function GetDistance(ObjectReference akOther) native
float Function GetHeadingAngle(ObjectReference akOther) native
Cell Function GetParentCell() native
bool Function Is3DLoaded() native
bool Function IsDisabled() native
Function Enable(bool abFadeIn = false) native
Function EnableNoWait(bool abFadeIn = false) native
Function Disable(bool abFadeOut = false) native
Function DisableNoWait(bool abFadeOut = false) native
Function Delete() native
Function MoveTo(ObjectReference akTarget, float afXOffset = 0.0, float afYOffset = 0.0, float afZOffset = 0.0, bool abMatchRotation = true) native
Function SetAngle(float afXAngle, float afYAngle, float afZAngle) native
Function StopTranslation() native
Function TranslateTo(float afX, float afY, float afZ, float afXAngle, float afYAngle, float afZAngle, float afSpeed, float afMaxRotationSpeed = 0.0) native
ObjectReference Function PlaceAtMe(Form akFormToPlace, int aiCount = 1, bool abForcePersist = false, bool abInitiallyDisabled = false) native
Function AddItem(Form akItemToAdd, int aiCount = 1, bool abSilent = false) native
Event OnRead()
EndEvent
Function PushActorAway(Actor akActorToPush, float aiKnockbackForce) native
int Function GetItemCount(Form akItem) native
Function RemoveItem(Form akItemToRemove, int aiCount = 1, bool abSilent = false, ObjectReference akOtherContainer = None) native
Event OnActivate(ObjectReference akActionRef)
EndEvent
Event OnCellAttach()
EndEvent
