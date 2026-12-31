# one source of truth for every word in the mod: (text, is_box, buttons, title)
N=lambda t:(t,False,[], '');BX=lambda t,b=('Continue',),ti='':(t,True,list(b),ti)
MSG={
'HatMan_MsgWelcome':N('Someone has left medicine in your pack. And a handbill.'),
'HatMan_MsgDose1':N('Someone tall just stepped out of sight.'),
'HatMan_MsgDose2':N('Your mouth is dry. The shadows in here are the wrong length.'),
'HatMan_MsgDose3':N('You were already cured. You are now very cured.'),
'HatMan_MsgDose4':N('It tastes of cherries and pennies. You are cured.'),
'HatMan_MsgArrive':BX('Every sound in Skyrim stops at once.\n\nHe is standing in front of you. He is too tall, and he is wearing a hat, and he has been here for some time.\n\nHe is waiting to see what you will do.',['Look away.','Do not look away.','Say hello.','Compliment the hat.'],'The Hat Man'),
'HatMan_MsgReply0':BX('You look away.\n\nHe was hoping you would do that.'),
'HatMan_MsgReply1':BX('You hold his gaze for as long as you can.\n\nHe does not need to blink. You do.'),
'HatMan_MsgReply2':BX('"Hello," you say.\n\nBehind the stitching, something tries to shape the word back. It has not had much practice.'),
'HatMan_MsgReply3':BX('He touches the brim, once.\n\nIt is the worst thing that has ever happened to you.\n\nHe will remember that you were polite.'),
'HatMan_MsgStalk0':N('He only moves when you are not looking.'),
'HatMan_MsgStalk1':N('You can hear someone counting your breaths.'),
'HatMan_MsgStalk2':N('The bottle said one.'),
'HatMan_MsgStalk3':N('No one else seems to see him. They will not stand near you, either.'),
'HatMan_MsgStalk4':N('You could sleep. He would like it if you slept.'),
'HatMan_MsgStalk5':N('There is no one there. He is very good at it.'),
'HatMan_MsgAnother':N('There are %.0f of them now.'),
'HatMan_MsgCaught':BX('You do not remember sitting down.\n\nThree hours are gone. Your throat hurts from a sound you have no memory of making.\n\nHe is across the way, straightening his hat.'),
'HatMan_MsgCaughtAgain':BX('That is %.0f times now.\n\nHe has started to fold your sleeves down for you afterward. You wish he would stop.'),
'HatMan_MsgBedside':BX('You wake.\n\nHe is at the foot of the bed. From the marks on the floor, he did not move all night.\n\nHe pulls the blanket straight.'),
'HatMan_MsgLeaves':BX('He tips his hat and steps backward into a corner that is not deep enough to hold him.\n\nThe room is only a room again. You are cured of common disease.'),
'HatMan_MsgSleptItOff':N('You sleep it off. The corner is only a corner.'),
'HatMan_MsgLearned':BX('His name is three words long, and now you know all of them.\n\nThe dragon tongue has no word for "hat". It does now.\n\nShout learned: Vul Mun Hat. He will come to your side in battle. He will not be on your side.',ti='Dark, Man, Hat'),
'HatMan_MsgSummoned':N('He hurts everyone. He is very even-handed about it.'),
'HatMan_MsgSummonedAlone':N('He looks around for someone else. There is only you.'),
'HatMan_MsgSummonedAfter':N('He is gone. Your ears are ringing in a language.'),
'HatMan_MsgWay':BX('Before he goes, he presses a card into your hand. It is damp, and it is pink.\n\nTHE DISPENSARY\nBy the Guardian Stones, below Riverwood.\nLook for the door with nothing behind it.',ti='A Calling Card'),
'HatMan_MsgEnter':N('It smells of cherries. Someone has been expecting you.'),
'HatMan_MsgBowlDry':BX('An offering bowl, dry.\n\nRound the rim, in small careful letters: FIVE, FOR HIM.\n\nYou are carrying %.0f bottles of Sacred Syrup.',ti='The Offering'),
'HatMan_MsgTribute':BX('The bowl is dry. The rim says FIVE, FOR HIM.\n\nYou have enough. Above the font, he has stopped pretending to be a statue.',['Pour five bottles.','Not yet.'],'The Offering'),
'HatMan_MsgRite':BX('He bends until the brim of his hat touches your forehead.\n\nIn all the years they poured syrup for him, nobody asked what he was called.\n\nThe stitches part. He tells you.',ti='The Hat Man'),
'HatMan_MsgBehindYou':N('The congregation is standing behind you.'),
'HatMan_MsgPaid':N('The bowl is full. He has everything he wanted.'),
'HatMan_MsgSettings':BX('He arrives after %.0f doses. You have taken %.0f.\n\nHow much company would you like?',['Never mind.','Three doses.','Five doses.','Eight doses.','Make him leave.','Where does he live?','Take me there.'],'We Do Not Discuss Five'),

}
HANDBILL='''<p align="center"><font face="$HandwrittenFont" size="30">Common Disease?</font></p>

<p align="center">Cured, by the crate.</p>

Rockjoint. Ataxia. Witbane. The Rattles. One bottle, and you are well before the cork stops rolling.

One dose cures. Two doses cure nothing further. This has been tested. It was tested on Olfrid, who was warned.

By the third he said the light was wrong. By the fourth he kept greeting someone behind me. I looked. I should like to be clear that I looked, and there was no one there, and Olfrid held the door for him.

If you take five:

Do not turn your back on him.

Do not let him get close. Watching slows him down. It does not stop him.

He will leave after a night's sleep. You will not enjoy the waking.

He likes to be told that it is a good hat. It is a good hat.

[pagebreak]

<p align="center">Brewed at any cooking pot from lavender, juniper and salt. Sold by every apothecary in Skyrim, whether they remember ordering it or not.</p>


<font face="$HandwrittenFont">There used to be more on this side. Someone very tall has asked me to stop.</font>
'''
LOAD={
'HatMan_Load01':'Drinking too many Cure Common Disease potions will cause phantoms to appear nearby.',
'HatMan_Load02':'One bottle of Cure Common Disease cures common disease. A fifth bottle cures nothing, but it does introduce you to someone.',
'HatMan_Load03':'The Hat Man moves only when he is not being watched. If you are watching him, he moves slowly.',
'HatMan_Load04':'Sleeping will make the Hat Man go away. He waits until you wake up to do it.',
'HatMan_Load05':'The shout Vul Mun Hat calls the Hat Man to your side in battle. He harms everyone nearby. You are nearby.',
}

NOTES={
1:('Notice to Customers','THE DISPENSARY\n\nWelcome. Sacred Syrup is free to all who suffer from common disease.\n\nPlease take one.\n\nPlease take ONE.\n\n(added below, in another hand)\n\nIf you have taken one you may go home. If you have taken more than one you had better come through to the back.\n\n- Olfrid, Apothecary'),
2:('Ward Book, Second Dose','They are all quite well. That is the difficulty. There is nothing left to cure them of, and they keep asking for the spoon.\n\nBed four says there is a tall man in the corner. There is no one in the corner. I moved the bed to be kind, and now bed six says it.\n\nThis morning there was a hat on every pillow. I did not order any hats.\n\n- O.'),
3:('Cloakroom Ledger','Hats received: 214.\nHats collected: 0.\n\nNone of them has a name inside. They are all the same size. They are all a little warm.\n\nI have stopped calling it medicine. The others already call it sacred. I only sign for the barrels.\n\n- O.'),
4:("Olfrid's Last Page",'The statues in the gallery are only statues. I carved eight. I know that I carved eight, because I count them every time I turn round.\n\nHe is past the last door. He does not want prayers. He wants five bottles in the bowl, poured slowly, and he wants to be asked his name. In all this time nobody has asked.\n\nI would do it myself, but I have been told I would look very good in a hat.'),
}
LOAD['HatMan_Load06']='The Dispensary gave its Sacred Syrup away for free. It was popular. It was, eventually, a religion.'
