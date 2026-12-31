Scriptname HatMan_Quest extends Quest
{The Hat Man. One potion cures common disease. Several do not cure it any harder.}

; ---------- things ----------
Actor Property PlayerRef Auto
Activator Property HatMan_Watching Auto
Activator Property HatMan_Reaching Auto
Activator Property HatMan_Unhinged Auto
Light Property HatMan_ColdLight Auto
Potion Property HatMan_CureCommonDisease Auto
Book Property HatMan_Handbill Auto
LeveledItem[] Property LootLists Auto

; ---------- settings ----------
GlobalVariable Property HatMan_Threshold Auto
{Doses before he arrives. Default 5.}
GlobalVariable Property HatMan_HoursPerDose Auto
{Game hours for one dose to wear off. Default 6.}
GlobalVariable Property HatMan_HauntHours Auto
{Game hours he stays if you do not sleep. Default 12.}
GlobalVariable Property HatMan_Doses Auto
GlobalVariable Property GameHour Auto

; ---------- picture and sound ----------
ImageSpaceModifier Property HatMan_ImodUneasy Auto
ImageSpaceModifier Property HatMan_ImodHaunt Auto
ImageSpaceModifier Property HatMan_ImodFlash Auto
ImageSpaceModifier Property FadeToBlackImod Auto
ImageSpaceModifier Property FadeToBlackHoldImod Auto
ImageSpaceModifier Property FadeToBlackBackImod Auto
Sound Property HatMan_SndArrive Auto
Sound Property HatMan_SndCatch Auto
Sound Property HatMan_SndWhisper Auto
Sound Property HatMan_SndHaunt Auto
Sound Property HatMan_SndStep Auto
Sound Property HatMan_SndLeave Auto

; ---------- words ----------
Message[] Property MsgDose Auto
{Index = doses still to go before he arrives, 0 unused.}
Message[] Property MsgStalk Auto
Message[] Property MsgReply Auto
{Replies to the four answers in MsgArrive.}
Message Property MsgWelcome Auto
Message Property MsgArrive Auto
Message Property MsgCaught Auto
Message Property MsgCaughtAgain Auto
Message Property MsgBedside Auto
Message Property MsgLeaves Auto
Message Property MsgSleptItOff Auto
Message Property MsgAnother Auto

; ---------- the shout ----------
Shout Property HatMan_Shout Auto
WordOfPower[] Property ShoutWords Auto
Message Property MsgLearned Auto
Message Property MsgSummoned Auto
Message Property MsgSummonedAlone Auto
Message Property MsgSummonedAfter Auto

; ---------- the Dispensary ----------
Activator Property HatMan_NarrowDoor Auto
Static Property XMarker Auto
ReferenceAlias Property DoorAlias Auto
ObjectReference Property WhereTheDoorStands Auto
{A vanilla marker at the Guardian Stones. The door is placed there at runtime, so no world cell is edited.}
ObjectReference Property DispensaryEntry Auto
Message Property MsgWay Auto
Message Property MsgEnter Auto

; ---------- state ----------
bool bLearned = false
bool bSummoned = false
bool bHaunting = false
bool bBusy = false
bool bControlsHeld = false
bool bStarted = false
int iPending = 0
int iCaught = 0
int iExtras = 0
int iStalkLine = 0
int iTick = 0
int iUnseen = 0
int iHauntInstance = 0
float fHauntEnds = 0.0
float fLastDecay = 0.0
float fCalmUntil = 0.0

ObjectReference rWatch
ObjectReference rReach
ObjectReference rLoom
ObjectReference rLight
ObjectReference rHim
ObjectReference rCalled
ObjectReference rCalledLight
ObjectReference rDoor
ObjectReference rReturn
ObjectReference[] rExtra

; where the player has actually stood. He uses these spots, so he is always on solid ground.
float[] fTrailX
float[] fTrailY
float[] fTrailZ
int iTrail = 0
int iTrailLen = 0
Cell cTrail

Event OnInit()
	; start-game-enabled quests can fire this before they are really running, so check, and check again
	If IsRunning()
		Begin()
	Else
		RegisterForSingleUpdate(2.0)
	EndIf
EndEvent

Function Begin()
	If bStarted
		Return
	EndIf
	bStarted = true
	fTrailX = new float[16]
	fTrailY = new float[16]
	fTrailZ = new float[16]
	rExtra = new ObjectReference[4]
	fLastDecay = Utility.GetCurrentGameTime()
	StockTheShelves()
	RegisterForSleep()
	RegisterForSingleUpdateGameTime(1.0)
	Utility.Wait(8.0)
	PlayerRef.AddItem(HatMan_Handbill, 1, true)
	PlayerRef.AddItem(HatMan_CureCommonDisease, 6, true)
	MsgWelcome.Show()
EndFunction

Function Maintenance()
{Runs on every load. Never leaves the player stuck or the sound missing.}
	If !bStarted
		Begin()
		Return
	EndIf
	If bControlsHeld && !bBusy
		ReleasePlayer()
	EndIf
	RegisterForSleep()
	RegisterForSingleUpdateGameTime(1.0)
	If bHaunting
		HatMan_ImodHaunt.ApplyCrossFade(2.0)
		iHauntInstance = HatMan_SndHaunt.Play(PlayerRef)
		RegisterForSingleUpdate(1.0)
	EndIf
EndFunction

Function StockTheShelves()
{Makes Cure Common Disease the most common potion in Skyrim. Added at runtime, so no list is overwritten and no patch is needed.}
	int i = 0
	While i < LootLists.Length
		If LootLists[i] != None
			int j = 0
			While j < 8
				LootLists[i].AddForm(HatMan_CureCommonDisease, 1, 1 + (j / 3))
				j += 1
			EndWhile
		EndIf
		i += 1
	EndWhile
EndFunction

; =============================================================
;  Doses
; =============================================================
Function Drink()
{Called once per potion. Menus pause updates, so ten bottles drunk in the inventory all land when it closes.}
	iPending += 1
	RegisterForSingleUpdate(0.2)
EndFunction

Event OnUpdateGameTime()
	WearOff()
	RegisterForSingleUpdateGameTime(1.0)
EndEvent

Function WearOff()
	float fNow = Utility.GetCurrentGameTime()
	float fStep = HatMan_HoursPerDose.GetValue() / 24.0
	If fStep < 0.01
		fStep = 0.01
	EndIf
	While fNow - fLastDecay >= fStep && HatMan_Doses.GetValue() > 0.0
		HatMan_Doses.SetValue(HatMan_Doses.GetValue() - 1.0)
		fLastDecay += fStep
		If !bHaunting && HatMan_Doses.GetValue() < 1.0
			ImageSpaceModifier.RemoveCrossFade(4.0)
		EndIf
	EndWhile
	If HatMan_Doses.GetValue() <= 0.0
		fLastDecay = fNow
	EndIf
EndFunction

Function TakeDoses()
	WearOff()
	int iNew = iPending
	iPending = 0
	HatMan_Doses.SetValue(HatMan_Doses.GetValue() + iNew)
	fLastDecay = Utility.GetCurrentGameTime()
	If bHaunting
		fHauntEnds += (iNew * 2.0) / 24.0
		int i = 0
		While i < iNew && iExtras < 4
			AddAnother()
			i += 1
		EndWhile
		Return
	EndIf
	int iLeft = (HatMan_Threshold.GetValue() - HatMan_Doses.GetValue()) as int
	If iLeft <= 0
		Arrive()
	Else
		If iLeft > 4
			iLeft = 4
		EndIf
		MsgDose[iLeft].Show()
		If iLeft == 2
			HatMan_ImodUneasy.ApplyCrossFade(3.0)
			HatMan_SndWhisper.Play(PlayerRef)
		ElseIf iLeft == 1
			HatMan_ImodUneasy.ApplyCrossFade(1.0)
			Glimpse()
		EndIf
	EndIf
EndFunction

; =============================================================
;  The loop
; =============================================================
Event OnUpdate()
	If !bStarted
		Begin()
		Return
	EndIf
	If bBusy
		RegisterForSingleUpdate(1.0)
		Return
	EndIf
	bBusy = true
	If PlayerRef.IsDead()
		EndHaunt()
		bBusy = false
		Return
	EndIf
	If iPending > 0
		TakeDoses()
	ElseIf bHaunting
		Stalk()
	EndIf
	bBusy = false
	If iPending > 0
		RegisterForSingleUpdate(0.2)
	ElseIf bHaunting
		RegisterForSingleUpdate(0.8)
	EndIf
EndEvent

Function MakeBodies()
	If rWatch == None
		rWatch = PlayerRef.PlaceAtMe(HatMan_Watching, 1, true, true)
	EndIf
	If rReach == None
		rReach = PlayerRef.PlaceAtMe(HatMan_Reaching, 1, true, true)
	EndIf
	If rLoom == None
		rLoom = PlayerRef.PlaceAtMe(HatMan_Unhinged, 1, true, true)
	EndIf
	If rLight == None
		rLight = PlayerRef.PlaceAtMe(HatMan_ColdLight, 1, true, true)
	EndIf
EndFunction

Function Stand(ObjectReference akWho, float fDX, float fDY, float fDZ)
{Puts a body at an offset from the player, looking at the player.}
	akWho.StopTranslation()
	akWho.MoveTo(PlayerRef, fDX, fDY, fDZ, false)
	akWho.SetAngle(0.0, 0.0, akWho.GetAngleZ() + akWho.GetHeadingAngle(PlayerRef))
EndFunction

Function StandAhead(ObjectReference akWho, float fDistance, float fOffAngle = 0.0)
	float fA = PlayerRef.GetAngleZ() + fOffAngle
	Stand(akWho, fDistance * Math.sin(fA), fDistance * Math.cos(fA), 0.0)
EndFunction

Function LightBehind()
{Skyrim nights are dark and so is he. A cold light at his back keeps the silhouette readable.}
	If rLight != None && rHim != None
		float fA = rHim.GetAngleZ()
		rLight.MoveTo(rHim, -85.0 * Math.sin(fA), -85.0 * Math.cos(fA), 150.0, false)
		If rLight.IsDisabled()
			rLight.EnableNoWait()
		EndIf
	EndIf
EndFunction

bool Function PlayerFacing(ObjectReference akWho)
	float fA = PlayerRef.GetHeadingAngle(akWho)
	Return fA < 58.0 && fA > -58.0
EndFunction

Function HoldPlayer()
	bControlsHeld = true
	Game.DisablePlayerControls(true, true, true, true, true, true, true, true)
	Game.ForceFirstPerson()
	PlayerRef.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ()) ; eyes level, in case the player was looking at the floor
EndFunction

Function ReleasePlayer()
	Game.EnablePlayerControls()
	bControlsHeld = false
EndFunction

Function Swap(ObjectReference akTo)
{He changes posture only while nobody is looking.}
	If rHim != akTo
		ObjectReference rOld = rHim
		rHim = akTo
		If rOld != None
			rOld.StopTranslation()
			rOld.DisableNoWait()
		EndIf
	EndIf
	If rHim.IsDisabled()
		rHim.EnableNoWait()
	EndIf
EndFunction

; =============================================================
;  One dose too close: seen, then not
; =============================================================
Function Glimpse()
	MakeBodies()
	StandAhead(rWatch, 520.0, 24.0)
	rWatch.Enable(false)
	HatMan_SndWhisper.Play(PlayerRef)
	Utility.Wait(1.6)
	HatMan_ImodFlash.Apply()
	rWatch.Disable(false)
	HatMan_SndStep.Play(PlayerRef)
EndFunction

; =============================================================
;  He is here
; =============================================================
Function Arrive()
	bHaunting = true
	iUnseen = 0
	iStalkLine = 0
	fHauntEnds = Utility.GetCurrentGameTime() + HatMan_HauntHours.GetValue() / 24.0
	MakeBodies()
	HoldPlayer()
	HatMan_SndWhisper.Play(PlayerRef)
	FadeToBlackImod.Apply()
	Utility.Wait(2.6)
	FadeToBlackImod.PopTo(FadeToBlackHoldImod)
	; the screen is black. If there is a wall in front of the player, turn the player until there is not.
	int iTry = 0
	bool bClear = false
	While iTry < 4 && !bClear
		StandAhead(rWatch, 165.0)
		Swap(rWatch)
		Utility.Wait(0.3)
		bClear = PlayerRef.HasLOS(rWatch)
		If !bClear
			PlayerRef.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ() + 90.0) ; four misses is a full circle, back where we began
		EndIf
		iTry += 1
	EndWhile
	StandAhead(rWatch, 165.0)
	LightBehind()
	HatMan_ImodHaunt.ApplyCrossFade(0.5)
	Utility.Wait(0.8)
	FadeToBlackHoldImod.PopTo(FadeToBlackBackImod)
	HatMan_SndArrive.Play(PlayerRef)
	Game.ShakeCamera(None, 0.9, 2.5)
	Game.ShakeController(0.8, 1.0, 2.0)
	HatMan_ImodFlash.Apply()
	Utility.Wait(4.5)
	int iAnswer = MsgArrive.Show()
	If iAnswer >= 0 && iAnswer < MsgReply.Length
		MsgReply[iAnswer].Show()
	EndIf
	If iAnswer == 3
		fHauntEnds -= (HatMan_HauntHours.GetValue() * 0.25) / 24.0 ; he appreciated that
	EndIf
	iHauntInstance = HatMan_SndHaunt.Play(PlayerRef)
	fCalmUntil = 6.0
	HatMan_ImodFlash.Apply()
	If iAnswer == 0
		StandAhead(rReach, 330.0, 180.0) ; you looked away, so now he is behind you
		Swap(rReach)
		fCalmUntil = 3.0
	Else
		StandAhead(rWatch, 470.0) ; further off, still looking. The rest is up to you.
	EndIf
	LightBehind()
	ReleasePlayer()
	ShowTheWay()
EndFunction

Function AddAnother()
	If rExtra[iExtras] == None
		rExtra[iExtras] = PlayerRef.PlaceAtMe(HatMan_Watching, 1, true, true)
	EndIf
	PlaceExtra(iExtras)
	rExtra[iExtras].EnableNoWait(true)
	iExtras += 1
	HatMan_SndStep.Play(PlayerRef)
	MsgAnother.Show(iExtras + 1)
EndFunction

Function PlaceExtra(int i)
	StandAhead(rExtra[i], Utility.RandomFloat(380.0, 640.0), 60.0 + i * 80.0 + Utility.RandomFloat(-20.0, 20.0))
EndFunction

; =============================================================
;  Don't look away
; =============================================================
Function Stalk()
	iTick += 1
	If Utility.GetCurrentGameTime() >= fHauntEnds
		Leave()
		Return
	EndIf
	DropBreadcrumb()
	If fCalmUntil > 0.0
		fCalmUntil -= 1.0
	EndIf
	If rHim == None
		Reappear()
		Return
	EndIf
	If rHim.GetParentCell() != PlayerRef.GetParentCell() && FarOrGone()
		Reappear()
		Return
	EndIf
	float fDist = PlayerRef.GetDistance(rHim)
	If fDist > 2600.0
		Reappear()
		Return
	EndIf
	If fDist < 118.0 && fCalmUntil <= 0.0
		Catch()
		Return
	EndIf
	float fDX = rHim.GetPositionX() - PlayerRef.GetPositionX()
	float fDY = rHim.GetPositionY() - PlayerRef.GetPositionY()
	float fDZ = rHim.GetPositionZ() - PlayerRef.GetPositionZ()
	If PlayerFacing(rHim)
		iUnseen = 0
		; watched, he does not step. He leans in, slower than you can be sure of.
		float fK = 100.0 / fDist
		If fK < 1.0
			rHim.TranslateTo(PlayerRef.GetPositionX() + fDX * fK, PlayerRef.GetPositionY() + fDY * fK, PlayerRef.GetPositionZ() + fDZ * fK, 0.0, 0.0, rHim.GetAngleZ() + rHim.GetHeadingAngle(PlayerRef), 6.0, 50.0)
		EndIf
		PlayerRef.DamageActorValue("Magicka", 4.0)
		PlayerRef.DamageActorValue("Stamina", 4.0)
	Else
		iUnseen += 1
		If fCalmUntil <= 0.0 && iUnseen >= 2
			float fKeep = 0.66
			If fDist * fKeep < 112.0
				fKeep = 112.0 / fDist
			EndIf
			If fDist < 700.0
				Stand(rReach, fDX * fKeep, fDY * fKeep, fDZ * fKeep)
				Swap(rReach)
			Else
				Stand(rWatch, fDX * fKeep, fDY * fKeep, fDZ * fKeep)
				Swap(rWatch)
			EndIf
			LightBehind()
			HatMan_SndStep.Play(rHim)
			iUnseen = 0
		EndIf
	EndIf
	TendExtras()
	float fVol = 1.15 - fDist / 1400.0
	If fVol < 0.25
		fVol = 0.25
	ElseIf fVol > 1.0
		fVol = 1.0
	EndIf
	If iHauntInstance > 0
		Sound.SetInstanceVolume(iHauntInstance, fVol)
	EndIf
	If iTick % 45 == 0 && iStalkLine < MsgStalk.Length
		MsgStalk[iStalkLine].Show()
		iStalkLine += 1
	EndIf
EndFunction

bool Function FarOrGone()
{Different cell outdoors is normal at a border. Different cell and unloaded or distant means the player used a door.}
	If !rHim.Is3DLoaded()
		Return true
	EndIf
	Cell cHere = PlayerRef.GetParentCell()
	Return cHere != None && cHere.IsInterior()
EndFunction

Function DropBreadcrumb()
	Cell cHere = PlayerRef.GetParentCell()
	bool bInside = cHere != None && cHere.IsInterior()
	If cHere != cTrail && (bInside || (cTrail != None && cTrail.IsInterior()))
		iTrailLen = 0
		iTrail = 0
	EndIf
	cTrail = cHere
	float fX = PlayerRef.GetPositionX()
	float fY = PlayerRef.GetPositionY()
	If iTrailLen > 0
		int iLast = (iTrail + 15) % 16
		float fMX = fX - fTrailX[iLast]
		float fMY = fY - fTrailY[iLast]
		If fMX * fMX + fMY * fMY < 14400.0
			Return
		EndIf
	EndIf
	fTrailX[iTrail] = fX
	fTrailY[iTrail] = fY
	fTrailZ[iTrail] = PlayerRef.GetPositionZ()
	iTrail = (iTrail + 1) % 16
	If iTrailLen < 16
		iTrailLen += 1
	EndIf
EndFunction

Function Reappear()
{Behind the player, on a spot the player has walked over if there is one far enough back.}
	MakeBodies()
	float fPX = PlayerRef.GetPositionX()
	float fPY = PlayerRef.GetPositionY()
	float fPZ = PlayerRef.GetPositionZ()
	float fSin = Math.sin(PlayerRef.GetAngleZ())
	float fCos = Math.cos(PlayerRef.GetAngleZ())
	int i = 0
	bool bPlaced = false
	While i < iTrailLen && !bPlaced
		int n = (iTrail + 15 - i + 16) % 16
		float fDX = fTrailX[n] - fPX
		float fDY = fTrailY[n] - fPY
		float fD2 = fDX * fDX + fDY * fDY
		If fD2 > 160000.0 && fD2 < 1440000.0 && (fDX * fSin + fDY * fCos) < 0.0
			Stand(rWatch, fDX, fDY, fTrailZ[n] - fPZ)
			bPlaced = true
		EndIf
		i += 1
	EndWhile
	If !bPlaced
		StandAhead(rWatch, 420.0, 180.0)
	EndIf
	Swap(rWatch)
	LightBehind()
	iUnseen = 0
	If fCalmUntil < 4.0
		fCalmUntil = 4.0
	EndIf
EndFunction

Function TendExtras()
{One per tick keeps the cost flat however many there are.}
	If iExtras <= 0
		Return
	EndIf
	int i = iTick % iExtras
	ObjectReference r = rExtra[i]
	If !r.Is3DLoaded() || PlayerRef.GetDistance(r) > 1600.0
		PlaceExtra(i)
	ElseIf !PlayerFacing(r)
		r.SetAngle(0.0, 0.0, r.GetAngleZ() + r.GetHeadingAngle(PlayerRef))
	EndIf
EndFunction

; =============================================================
;  He takes the last step
; =============================================================
Function Catch()
	iCaught += 1
	HoldPlayer()
	StandAhead(rLoom, 98.0)
	Swap(rLoom)
	LightBehind()
	HatMan_SndCatch.Play(PlayerRef)
	Game.ShakeCamera(None, 1.0, 2.6)
	Game.ShakeController(1.0, 1.0, 2.6)
	HatMan_ImodFlash.Apply()
	Utility.Wait(1.9)
	FadeToBlackImod.Apply()
	Utility.Wait(2.2)
	FadeToBlackImod.PopTo(FadeToBlackHoldImod)
	; he takes strength and time. He never kills.
	PlayerRef.DamageActorValue("Stamina", PlayerRef.GetActorValue("Stamina"))
	PlayerRef.DamageActorValue("Magicka", PlayerRef.GetActorValue("Magicka"))
	PlayerRef.DamageActorValue("Health", PlayerRef.GetActorValue("Health") * 0.4)
	GameHour.SetValue(GameHour.GetValue() + 3.0)
	If iCaught == 1
		MsgCaught.Show()
	Else
		MsgCaughtAgain.Show(iCaught)
	EndIf
	fCalmUntil = 14.0
	StandAhead(rWatch, 380.0, 12.0)
	Swap(rWatch)
	LightBehind()
	Utility.Wait(0.8)
	FadeToBlackHoldImod.PopTo(FadeToBlackBackImod)
	ReleasePlayer()
EndFunction

; =============================================================
;  Sleep
; =============================================================
Event OnSleepStop(bool abInterrupted)
	If abInterrupted
		Return
	EndIf
	If bHaunting
		int iGuard = 0
		While bBusy && iGuard < 40
			Utility.Wait(0.25)
			iGuard += 1
		EndWhile
		bBusy = true
		HoldPlayer()
		StandAhead(rWatch, 150.0)
		Swap(rWatch)
		LightBehind()
		HatMan_SndWhisper.Play(PlayerRef)
		Utility.Wait(4.0)
		MsgBedside.Show()
		Leave()
		ReleasePlayer()
		bBusy = false
	ElseIf HatMan_Doses.GetValue() >= 2.0
		HatMan_Doses.SetValue(0.0)
		ImageSpaceModifier.RemoveCrossFade(4.0)
		MsgSleptItOff.Show()
	EndIf
EndEvent

; =============================================================
;  Vul Mun Hat: the shout. He comes to your side. He is not on your side.
; =============================================================
bool Function HasLearned()
	Return bLearned
EndFunction

Function ShowTheWay()
{He has visited you. It is only polite to visit him.}
	If rDoor != None
		Return
	EndIf
	rDoor = WhereTheDoorStands.PlaceAtMe(HatMan_NarrowDoor, 1, true, false)
	DoorAlias.ForceRefTo(rDoor)
	SetObjectiveDisplayed(10)
	MsgWay.Show()
EndFunction

Function Enter()
{Through the Narrow Door. Remembers where the player was standing.}
	If bBusy
		Return
	EndIf
	bBusy = true
	If bHaunting
		EndHaunt() ; he goes on ahead
	EndIf
	If rReturn == None
		rReturn = PlayerRef.PlaceAtMe(XMarker, 1, true, false)
	Else
		rReturn.MoveTo(PlayerRef)
	EndIf
	HatMan_SndStep.Play(PlayerRef)
	FadeToBlackImod.Apply()
	Utility.Wait(1.6)
	FadeToBlackImod.PopTo(FadeToBlackHoldImod)
	PlayerRef.MoveTo(DispensaryEntry)
	Utility.Wait(0.5)
	FadeToBlackHoldImod.PopTo(FadeToBlackBackImod)
	MsgEnter.Show()
	bBusy = false
EndFunction

Function Exit()
	If rReturn == None
		rReturn = WhereTheDoorStands ; only if someone got in with the console
	EndIf
	FadeToBlackImod.Apply()
	Utility.Wait(1.6)
	FadeToBlackImod.PopTo(FadeToBlackHoldImod)
	PlayerRef.MoveTo(rReturn)
	Utility.Wait(0.5)
	FadeToBlackHoldImod.PopTo(FadeToBlackBackImod)
EndFunction

Function LearnHisName()
	If bLearned
		Return
	EndIf
	bLearned = true
	int i = 0
	While i < ShoutWords.Length
		Game.TeachWord(ShoutWords[i])
		Game.UnlockWord(ShoutWords[i])
		i += 1
	EndWhile
	PlayerRef.AddShout(HatMan_Shout)
	ShowTheWayDone()
	MsgLearned.Show()
EndFunction

Function ShowTheWayDone()
	If rDoor != None
		SetObjectiveCompleted(10)
	EndIf
EndFunction

Function Summon(int iWords)
{One blow per word. Each one lands on everybody nearby, including whoever called him.}
	If bSummoned
		Return
	EndIf
	bSummoned = true
	If rCalled == None
		rCalled = PlayerRef.PlaceAtMe(HatMan_Unhinged, 1, true, true)
		rCalledLight = PlayerRef.PlaceAtMe(HatMan_ColdLight, 1, true, true)
	EndIf
	float fFace = PlayerRef.GetAngleZ()
	StandAhead(rCalled, 150.0, 48.0)
	rCalled.SetAngle(0.0, 0.0, fFace)
	rCalledLight.MoveTo(rCalled, -85.0 * Math.sin(fFace), -85.0 * Math.cos(fFace), 150.0, false)
	rCalled.EnableNoWait()
	rCalledLight.EnableNoWait()
	HatMan_SndArrive.Play(PlayerRef)
	HatMan_ImodFlash.Apply()
	Utility.Wait(0.9)
	int iHits = 0
	int i = 1
	While i <= iWords
		If i == iWords && iWords > 1
			rCalled.SetAngle(0.0, 0.0, rCalled.GetAngleZ() + rCalled.GetHeadingAngle(PlayerRef)) ; the last one, he gives you his full attention
		EndIf
		HatMan_SndCatch.Play(rCalled)
		Game.ShakeCamera(None, 0.8, 0.9)
		Game.ShakeController(1.0, 1.0, 0.8)
		HatMan_ImodFlash.Apply()
		iHits = Strike(i == iWords)
		If i == 1
			If iHits > 0
				MsgSummoned.Show()
			Else
				MsgSummonedAlone.Show()
			EndIf
		EndIf
		Utility.Wait(1.5)
		i += 1
	EndWhile
	HatMan_SndLeave.Play(PlayerRef)
	rCalled.DisableNoWait(true)
	rCalledLight.DisableNoWait()
	If !PlayerRef.IsDead()
		MsgSummonedAfter.Show()
	EndIf
	bSummoned = false
EndFunction

int Function Strike(bool bLast)
{Hurts every living adult within reach. Friend, foe, guard, chicken. Children are left out of it.}
	Actor[] kHit = new Actor[16]
	int iHit = 0
	int iTry = 0
	float fX = PlayerRef.GetPositionX()
	float fY = PlayerRef.GetPositionY()
	float fZ = PlayerRef.GetPositionZ()
	While iTry < 36 && iHit < 16
		Actor kWho = Game.FindRandomActor(fX, fY, fZ, 1400.0)
		If kWho != None && kWho != PlayerRef
			If kHit.Find(kWho) < 0
				If !kWho.IsDead() && !kWho.IsChild()
					kHit[iHit] = kWho
					iHit += 1
					kWho.DamageActorValue("Health", 90.0 + 0.25 * kWho.GetBaseActorValue("Health"))
					If bLast
						rCalled.PushActorAway(kWho, 4.0)
					EndIf
				EndIf
			EndIf
		EndIf
		iTry += 1
	EndWhile
	PlayerRef.DamageActorValue("Health", 0.2 * PlayerRef.GetBaseActorValue("Health"))
	Return iHit
EndFunction

; =============================================================
;  Gone, for certain values of gone
; =============================================================
Function Leave()
	HatMan_SndLeave.Play(PlayerRef)
	EndHaunt()
	MsgLeaves.Show()
EndFunction

Function Banish()
{The way out, from the handbill.}
	iPending = 0
	EndHaunt()
	ReleasePlayer()
	bBusy = false
EndFunction

Function EndHaunt()
	bHaunting = false
	HatMan_Doses.SetValue(0.0)
	iUnseen = 0
	If iHauntInstance > 0
		Sound.StopInstance(iHauntInstance)
		iHauntInstance = 0
	EndIf
	ImageSpaceModifier.RemoveCrossFade(4.0)
	If rHim != None
		rHim.StopTranslation()
		rHim.DisableNoWait(true)
		rHim = None
	EndIf
	If rLight != None
		rLight.DisableNoWait()
	EndIf
	int i = 0
	While i < iExtras
		rExtra[i].DisableNoWait(true)
		i += 1
	EndWhile
	iExtras = 0
EndFunction
