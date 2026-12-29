"""The Yoga Nidrā scripts, written for Hatha Yogashale. The order of the stages is the traditional one of the modern practice;
the words are our own. No recording or book by another teacher was copied or translated.
A session is a list of stages; a line is (text, seconds of silence after it)."""
import sys
def session(M):
    L=lambda *x:M in x
    S=[];cur=[]
    def stage(id,title): cur.clear if 0 else S.append(dict(id=id,title=title,lines=[]))
    def say(t,p): S[-1]['lines'].append((t,p))
    def on(sets,*lines):
        if M in sets: [say(*l) for l in lines]
    A=(15,30,45,60);B=(30,45,60);C=(45,60);D=(60,)
    # ---------------------------------------------------------------- settling
    stage('settle','Settling');say('@bell',2)
    on(A,('Welcome to yoga nidra, the yoga of conscious rest.',4),('Lie down on your back, and make yourself comfortable.',6),('Let your feet fall open. Rest your arms a little away from your body, with the palms facing up.',7),('If lying on your back is not comfortable, lie on your side.',6))
    on(B,('Make sure that you are warm enough. The body cools down when it rests.',6),('Move anything that still wants to move. Then let the body become still.',9))
    on(A,('Close your eyes, or keep them softly open.',6),('For the rest of this practice there is nothing you need to do. Only listen, and follow my voice.',7),('If you miss something, let it go. Simply come back to the next words you hear.',7),('You can move, open your eyes, or stop at any time.',6))
    on(B,('Try to stay awake, as if you were resting at the very edge of sleep.',8))
    on(A,('Now take a slow breath in.',4),('And let it go, with a long, soft breath out.',6),('Once more, breathe in.',4),('And breathe out, and let the floor carry your weight.',8))
    on(B,('Listen to the sounds around you. Begin with the sounds that are far away.',14),('Let your hearing move from one sound to another, without naming them.',16),('Now bring your hearing closer. The sounds in this building.',12),('The sounds in this room.',12),('And the quiet sound of your own breath.',14))
    on(C,('Without opening your eyes, picture the room around you. The four walls. The ceiling. The floor.',12),('Picture your own body, lying on the floor. Your clothes, your hair, your face.',14),('Feel the places where the body meets the floor. The heels.',7),('The calves, and the thighs.',7),('The hips, and the back.',7),('The shoulders, the arms, and the backs of the hands.',8),('The back of the head.',8),('Feel all these places together, and let them become soft.',14))
    on(D,('With every breath out, let the body sink a little deeper.',16),('Nothing to hold. Nothing to reach.',18),('Let the forehead become smooth.',9),('Let the tongue rest, and let the teeth part.',9),('Let the belly be round and soft.',12))
    # ---------------------------------------------------------------- resolve
    stage('resolve','Saṅkalpa, the resolve')
    on(A,('Now comes your resolve. In Sanskrit it is called sankalpa.',5),('It is a short and simple sentence about what matters most to you.',6),('Say it in the present, as if it were already true.',6))
    on(B,('Do not search for it with effort. Let it rise from the heart.',16),('If no words come, choose this one. I am at peace.',9))
    on((15,),('If no words come, choose this one. I am at peace.',8))
    on(A,('Say your resolve silently, three times, slowly and with feeling.',22))
    on(C,('Now let the words go. The seed is planted, and it can rest in the earth.',10))
    # ---------------------------------------------------------------- rotation
    hand=['Thumb.','First finger.','Second finger.','Third finger.','Little finger.','Palm of the hand.','Back of the hand.','Wrist.','Forearm.','Elbow.','Upper arm.','Shoulder.','Armpit.','Side of the chest.','Waist.']
    leg=['Hip.','Thigh.','Kneecap.','Calf.','Ankle.','Heel.','Sole of the foot.','Top of the foot.','Big toe.','Second toe.','Third toe.','Fourth toe.','Little toe.']
    back=['Back of the head.','Back of the neck.','Right shoulder blade.','Left shoulder blade.','The spine, from the neck to the waist.','Lower back.','Right hip.','Left hip.','Backs of the thighs.','Backs of the knees.','Both calves.','Both heels.']
    front=['Top of the head.','Forehead.','Right eyebrow.','Left eyebrow.','The space between the eyebrows.','Right eyelid.','Left eyelid.','Right eye.','Left eye.','Right ear.','Left ear.','Right cheek.','Left cheek.','The nose.','The tip of the nose.','Upper lip.','Lower lip.','Chin.','The jaw.','The throat.','Right collarbone.','Left collarbone.','Right side of the chest.','Left side of the chest.','The middle of the chest.','The navel.','The belly.','The lower belly.']
    whole=[('The whole right leg.',4),('The whole left leg.',4),('Both legs together.',5),('The whole right arm.',4),('The whole left arm.',4),('Both arms together.',5),('The whole of the back.',5),('The whole of the front.',5),('The whole of the head.',5),('Legs, arms, back, front and head, together.',7),('The whole body, together.',9),('The whole body, together.',11)]
    def round_(p,first,skip=()):
        say('The right side.' if not first else 'Begin with the right side. Bring your attention to the right hand.',3)
        for x in hand+leg:
            if x not in skip: say(x,p)
        say('Now the left side. Bring your attention to the left hand.',3)
        for x in hand+leg:
            if x not in skip: say(x,p)
        say('Now the back of the body.',3)
        for x in back:
            if x not in skip: say(x,p+.4)
        say('Now the front of the body.',3)
        for x in front:
            if x not in skip: say(x,p)
        say('And now the larger parts.',3)
        for t,q in (whole[2:3]+whole[5:] if M==15 else whole): say(t,q)
    stage('rotation','Rotation of awareness')
    on(A,('Now your attention will travel through the body.',4),('When you hear the name of a part, feel it, and then move on. There is no need to move it.',6))
    on(B,('Do not think about it, and do not try to relax. Only let your attention touch each part, like a drop of light.',8))
    short={'Armpit.','Side of the chest.','Top of the foot.','Second toe.','Third toe.','Fourth toe.','Little toe.','Forearm.','Right hip.','Left hip.','Backs of the knees.','Right eye.','Left eye.','The tip of the nose.','Right collarbone.','Left collarbone.','The jaw.','The lower belly.','Upper arm.','Right ear.','Left ear.'}
    round_({15:1.4,30:1.9,45:2.1,60:2.3}[M],True,short if M==15 else ())
    on(B,('Feel the whole body lying on the floor.',10),('See the whole body lying on the floor.',12))
    on(C,('Once more, from the beginning. Let it be even easier this time.',6))
    if M in C: round_({45:1.6,60:1.9}[M],False,short)
    on(C,('The body is resting. You are awake.',12))
    on(D,('Now let your attention rise slowly through the body, from the feet to the head.',7),('Both feet, filled with rest.',9),('The lower legs, filled with rest.',9),('The knees and the thighs.',9),('The hips and the lower belly.',9),('The waist and the navel.',9),('The chest, wide and quiet.',9),('The hands and the arms.',9),('The shoulders and the neck.',9),('The face, soft as water.',10),('The top of the head, open and clear.',12),('One body, resting. One awareness, awake.',20))
    # ---------------------------------------------------------------- breath
    num=['one','two','three','four','five','six','seven','eight','nine','ten','eleven']
    def count(a,b):
        for n in range(a,b-1,-1): say(f'Breathing in, {num[n-1]}.',1.7);say(f'Breathing out, {num[n-1]}.',2.3)
    stage('breath','Awareness of the breath')
    on(A,('Now become aware of your breath.',6),('Do not change it. It comes and goes by itself.',10),('Feel the belly rise a little as you breathe in, and fall as you breathe out.',14))
    on(B,('The breath in, rising to the navel.',9),('The breath out, sinking back.',12))
    on(B,('We will count the breaths backwards, from eleven to one.',4))
    on((15,),('We will count the breaths backwards, from seven to one.',4));count(7 if M==15 else 11,1)
    on((15,),('Stop counting, and stay with the quiet breath.',14))
    on(B,('Now go on by yourself, from twenty seven to one, in the same way. If you lose count, begin again at twenty seven.',50),('Go on counting, slowly, without any hurry.',45),('Stay awake, and keep counting.',45),('Now stop counting. It does not matter where you are.',10))
    on(C,('Move your attention to the chest. Feel it open, and feel it settle.',16),('With every breath in, a little more space. With every breath out, a little more quiet.',22),('Now feel the breath in the throat. A gentle stream, passing through.',22),('And now in the nostrils. Cool as it comes in. Warm as it goes out.',30))
    on(D,('Imagine that the breath comes in through the left nostril, and goes out through the right.',14),('In through the right, and out through the left.',14),('Go on like this, only in your imagination, from side to side.',50),('Let the two streams meet, at the point between the eyebrows.',25),('Now let go of this too, and feel the natural breath.',22))
    # ---------------------------------------------------------------- opposites
    stage('opposites','Opposite sensations')
    on(A,('Now wake up the feeling of heaviness.',5))
    on(B,('The feet are heavy. The legs are heavy.',7),('The hips, the back, the arms and the head are heavy.',8))
    on(A,('The whole body is so heavy that it sinks into the floor.',14))
    on(B,('Heavy as wet sand. Heavy as stone.',16))
    on(A,('Now let the heaviness go, and wake up the feeling of lightness.',6))
    on(B,('The feet are light. The legs are light.',7),('The arms, the back and the head are light.',8))
    on(A,('The whole body is so light that it could float up from the floor.',14))
    on(B,('Light as a feather. Light as a cloud.',16),('Now let the lightness go too. Feel the body as it is.',12))
    on(C,('Now remember the feeling of cold. A clear winter morning, with bare feet on a cool floor.',14),('Feel the cool air on your hands and your face.',16),('Let the cold fade away.',6),('Now remember the feeling of warmth. The summer sun on your skin.',14),('Warmth in the hands. Warmth in the belly. Warmth in the whole body.',18),('And let the warmth fade away.',10))
    on(D,('Now remember a time when you were restless. Only the feeling, without the story.',16),('Look at it from a distance, like weather over the sea.',14),('Let it pass.',8),('Now remember a time when you were deeply content.',16),('Let that feeling fill the chest, and spread through the whole body.',24),('Now let both of them go. The one who watches has not changed.',22))
    # ---------------------------------------------------------------- images
    stage('images','Inner images')
    on(A,('Bring your attention to the space behind your closed eyes.',7))
    on(B,('A dark and quiet space, wide as the night sky.',12),('Watch it without expecting anything. If there are colours or shapes, let them come and go.',24))
    on(A,('I will name some pictures. Let each one appear, and let it go again.',6))
    img=[('A burning candle.',15),('A calm lake at sunrise.',15),('A single tree on a hill.',30),('Rain on green leaves.',30),('A white lotus on dark water.',15),('Footprints in the sand.',45),('A temple bell.',30),('A bird high in the sky.',30),('Snow on a mountain.',15),('Moonlight on water.',30),('A child asleep.',45),('An open door.',45),('A river that reaches the sea.',30),('Incense smoke, rising.',60),('A field of golden rice.',60),('Your own face, smiling.',15),('A sky full of stars.',30)]
    for t,m in img:
        if M>=m: say(t,5.5)
    if M in C:
        [say(*l) for l in (('Now let the pictures become one place.',7),('It is early morning, before the sun has risen. You are walking on a soft path, through a forest.',12),('The air is fresh and cool. You can smell the earth and the leaves.',13),('Somewhere, a bird begins to sing.',12),('The path leads gently upwards, and your steps are light.',13),('Between the trees you see a small temple, very old and very simple.',13),('You leave your shoes by the steps. The stone is cool under your feet.',13),('Inside, one small lamp is burning. The flame does not move.',15),('You sit down in front of the lamp. No one asks anything of you.',18),('There is no yesterday here, and no tomorrow.',20),('Look at the flame, until you feel the same quiet light in the middle of your chest.',32))]
    on(D,('With every breath in, the light becomes clearer.',16),('With every breath out, it spreads. Into the chest. Into the arms and the hands.',18),('Into the belly, the legs and the feet.',16),('Into the throat, the face and the head.',16),('The whole body is filled with soft and even light.',28))
    on(C,('Now the first sun touches the trees outside. You stand up slowly, and carry the light with you.',16),('Let the temple fade. Let the forest fade. The quiet stays.',18))
    # ---------------------------------------------------------------- stillness
    stage('still','Resting in stillness')
    on((15,),('Let all the pictures go, and rest.',30))
    on(B,('Let all the pictures go. Now there is nothing to follow, and nothing to do.',12),('Rest in this quiet.',55),('Awake, and at rest.',35))
    on(C,('If a thought comes, let it pass, like a cloud in a wide sky.',60),('Only being. Only this.',60))
    on(D,('Rest.',65),('Still here. Still awake.',65),('The body is resting. The breath is moving. You are the one who knows it.',80))
    # ---------------------------------------------------------------- resolve again
    stage('resolve2','Saṅkalpa again')
    on(A,('Now remember your resolve. The same words, in the same way.',6),('Say it silently, three times, with your whole heart.',22))
    on(C,('Trust it. It will grow by itself.',12))
    # ---------------------------------------------------------------- return
    stage('return','Coming back')
    on(A,('Now it is time to come back, slowly.',5),('Feel your breath again. The breath in, and the breath out.',10),('Feel the weight of your body on the floor.',8),('Hear the sounds around you. Remember the room where you are.',9))
    on(B,('Remember the time of day, and what waits for you afterwards. There is no hurry.',10),('Let the breath become a little deeper.',10))
    on(A,('Begin to move your fingers and your toes.',9),('Turn your head gently from side to side.',8),('Stretch your body, in any way that feels good.',12),('When you are ready, roll onto one side, and rest there for a few breaths.',16),('Then use your hands to come up slowly, and sit.',12))
    on(B,('Keep your eyes closed for a moment longer. Notice how you feel now.',14))
    on(A,('Now open your eyes.',5),('The practice of yoga nidra is complete.',4),('Namaste.',3));say('@bell',6)
    return S
# Sounds for nidra, sankalpa and namaste were added to the voice model's word list: n ˈ ɪ d ɹ ə, s ə n k ˈ ʌ l p ə, n ˌ ʌ m ə s t ˈ A
def speech(t): return t
if __name__=='__main__':
    for M in(15,30,45,60):
        s=session(M);w=sum(len(t.split()) for x in s for t,_ in x['lines']);n=sum(len(x['lines']) for x in s);p=sum(q for x in s for _,q in x['lines']);print(M,'lines',n,'words',w,'est min',round((p+w*.55+n*.35)/60,1),{x['id']:round(sum(q+len(t.split())*.55+.35 for t,q in x['lines'])/60,1) for x in s})
