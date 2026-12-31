Scriptname HatMan_TributeScript extends ObjectReference
{The offering bowl. Runs the rite, and the statues in the gallery, which are only statues.}

HatMan_Quest Property HatMan Auto
Actor Property PlayerRef Auto
Potion Property HatMan_SacredSyrup Auto
Activator Property HatMan_Reaching Auto
ObjectReference Property Host Auto
ObjectReference Property BowlSyrup Auto
ObjectReference Property BackDoor Auto
ObjectReference[] Property Watchers Auto
Message Property MsgBowlDry Auto
Message Property MsgTribute Auto
Message Property MsgRite Auto
Message Property MsgBehindYou Auto
Message Property MsgPaid Auto
Sound Property HatMan_SndWhisper Auto
Sound Property HatMan_SndArrive Auto
Sound Property HatMan_SndStep Auto
Sound Property HatMan_SndLeave Auto
ImageSpaceModifier Property HatMan_ImodFlash Auto
ImageSpaceModifier Property HatMan_ImodHaunt Auto

; the gallery floor, in this cell's own coordinates
float Property fGalleryStart = 2640.0 Auto
float Property fGalleryEnd = 3390.0 Auto

int iTurn = 0
bool bRite = false
bool bGathered = false
ObjectReference rGuest

Event OnCellAttach()
	RegisterForSingleUpdate(1.0)
EndEvent

Event OnUpdate()
	If !Is3DLoaded()
		Return
	EndIf
	If !bRite && !bGathered
		Statues()
	EndIf
	RegisterForSingleUpdate(0.6)
EndEvent

bool Function Seen(ObjectReference akWho)
	float fA = PlayerRef.GetHeadingAngle(akWho)
	Return fA < 60.0 && fA > -60.0
EndFunction

Function Statues()
{One per tick. Anything out of sight turns to look. While the player is on the gallery floor, it also comes down for a closer one.}
	iTurn = (iTurn + 1) % Watchers.Length
	ObjectReference r = Watchers[iTurn]
	float fY = PlayerRef.GetPositionY()
	If fY < fGalleryStart - 200.0 || fY > fGalleryEnd + 100.0 || Seen(r)
		Return
	EndIf
	float fDist = PlayerRef.GetDistance(r)
	If fY > fGalleryStart && fY < fGalleryEnd && fDist > 230.0
		float fKeep = 0.68
		If fDist * fKeep < 160.0
			fKeep = 160.0 / fDist
		EndIf
		r.MoveTo(PlayerRef, (r.GetPositionX() - PlayerRef.GetPositionX()) * fKeep, (r.GetPositionY() - PlayerRef.GetPositionY()) * fKeep, 0.0, false)
		HatMan_SndStep.Play(r)
	EndIf
	r.SetAngle(0.0, 0.0, r.GetAngleZ() + r.GetHeadingAngle(PlayerRef))
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != PlayerRef || bRite
		Return
	EndIf
	bRite = true
	If HatMan.HasLearned()
		MsgPaid.Show()
	Else
		int iHave = PlayerRef.GetItemCount(HatMan_SacredSyrup)
		If iHave < 5
			MsgBowlDry.Show(iHave)
		ElseIf MsgTribute.Show() == 0
			Rite()
		EndIf
	EndIf
	bRite = false
EndEvent

Function Rite()
	PlayerRef.RemoveItem(HatMan_SacredSyrup, 5, true)
	HatMan.HoldPlayer()
	PlayerRef.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ() + PlayerRef.GetHeadingAngle(self))
	BowlSyrup.Enable(true)
	HatMan_SndWhisper.Play(PlayerRef)
	HatMan_ImodHaunt.ApplyCrossFade(2.0)
	Gather()
	Utility.Wait(3.0)
	HatMan_ImodFlash.Apply()
	Host.Disable(false)
	If rGuest == None
		rGuest = PlaceAtMe(HatMan_Reaching, 1, true, true)
	EndIf
	rGuest.MoveTo(self, 0.0, 52.0, -42.0, false) ; the bowl sits 42 above the dais
	rGuest.SetAngle(0.0, 0.0, rGuest.GetAngleZ() + rGuest.GetHeadingAngle(PlayerRef))
	rGuest.Enable(false)
	HatMan_SndArrive.Play(PlayerRef)
	Game.ShakeCamera(None, 0.7, 2.0)
	Game.ShakeController(0.8, 0.8, 1.5)
	Utility.Wait(4.0)
	MsgRite.Show()
	HatMan.LearnHisName()
	HatMan_ImodFlash.Apply()
	HatMan_SndLeave.Play(PlayerRef)
	rGuest.Disable(false)
	Host.Enable(false)
	BackDoor.Enable(false)
	ImageSpaceModifier.RemoveCrossFade(4.0)
	HatMan.ReleasePlayer()
	MsgBehindYou.Show()
EndFunction

Function Gather()
{Two rows, behind the player, who is looking at the bowl.}
	bGathered = true
	int i = 0
	While i < Watchers.Length
		float fRow = -330.0 - 110.0 * (i / 4)
		Watchers[i].MoveTo(self, -240.0 + 160.0 * (i % 4), fRow, -84.0, false)
		Watchers[i].SetAngle(0.0, 0.0, 0.0)
		i += 1
	EndWhile
EndFunction
