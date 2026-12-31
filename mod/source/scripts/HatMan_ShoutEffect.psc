Scriptname HatMan_ShoutEffect extends ActiveMagicEffect
{Vul Mun Hat. One of these per word count.}

HatMan_Quest Property HatMan Auto
int Property iWords = 1 Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	HatMan.Summon(iWords)
EndEvent
