"""Writes the practice pages of the Hatha Yoga Pradipika section. Run from the repository: python3 scripts/hatha/practices.py
Steps, breathing, care and spoken guidance are our own words, made from the Sanskrit verses and from ordinary safe practice."""
import yaml,glob,os
OUT='src/content/practices/en/';b,i,a='beginner','intermediate','advanced';N=[0]
REF=[dict(text='Pancham Sinh (trans.), The Hatha Yoga Pradipika. Allahabad: Panini Office, 1914. Public domain.'),dict(text='James Mallinson & Mark Singleton, Roots of Yoga. Penguin Classics, 2017.'),dict(text='Swami Muktibodhananda, Hatha Yoga Pradipika. Munger: Bihar School of Yoga. For further study.')]
NOTEACH='Leave it out in pregnancy, and with high blood pressure, heart disease, glaucoma or a hernia, unless your doctor agrees.'
def p(slug,title,sa,dev,say,group,level,mins,verses,summary,about,position,steps,breathing,align,care,mods,mist,keys,setup,cues,exit,br=5,sides=False,loop=None,ben=(),yaw=.0,air='both',strength=1,jaw=False,lessons=(),pr=(),dur=None,quiz=None,exitpose=None,obj=None,spoken=None,flip=False):
  N[0]+=1;d=dict(title=title,sanskrit=sa,devanagari=dev,category='hatha-pradipika',group=group,level=level,order=300+N[0],minutes=mins,summary=summary,position=position,steps=list(steps),breathing=breathing,alignment=list(align),precautions=list(care),modifications=list(mods),mistakes=list(mist),pronunciation=say,verses=list(verses),benefits=list(ben),practices=list(pr),lessons=list(lessons),
    objectives=obj or ['Understand what the verse asks for','Practise it calmly, in a form that suits your body'],yogi=dict(keys=keys,yaw=yaw,air=air,breath=strength,jaw=jaw,flip=flip),references=REF,draft=False)
  if dur: d['duration']=dur
  if quiz: d['quiz']=quiz
  g=dict(care=spoken or care[0],setup=[dict(say=s,wait=w,**({'pose':k} if k else {})) for s,w,k in setup],cues=list(cues),exit=list(exit),breaths=br,sides=sides,exitPose=exitpose or keys[0])
  if loop: g['loop']=[dict(label=l,seconds=s,**x) for l,s,x in loop]
  d['guide']=g;open(OUT+'hp-'+slug+'.md','w').write('---\n'+yaml.safe_dump(d,allow_unicode=True,sort_keys=False,width=4000)+'---\n\n'+about.strip()+'\n')
for f in glob.glob(OUT+'hp-*.md'): os.remove(f)
A,P,M='Āsana: chapter 1','Prāṇāyāma: chapter 2','Mudrā and bandha: chapters 3 and 4'
SIT='Straighten your legs, and give them a gentle shake.'
KNEE='If a knee hurts, come out at once.'

# ------------------------------------------------------------ the fifteen postures
p('svastikasana','Auspicious Seat','Svastikāsana','स्वस्तिकासन','svus-ti-KAA-sa-na',A,b,5,['1.21'],
 'The first posture of the text: legs crossed, feet tucked between thigh and calf, back straight.',
 '''The *Haṭha Pradīpikā* begins its postures with a seat that most people can learn. *Svasti* means well-being. The verse gives only two instructions: place both soles between the thighs and the knees, and sit with an even, upright body.

In the 1914 translation the hands are placed under the thighs. The Sanskrit speaks of the soles of the feet, and this is how the posture is taught today.''',
 'Seated on a cushion, legs long.',
 ['Bend the right knee and place the right sole against the inside of the left thigh.','Bend the left knee and slide the left foot between the right thigh and calf.','Draw the toes of the right foot up between the left thigh and calf.','Rest the hands on the knees. Thumb and index finger make a ring, and the other three fingers stay long and together.','Lengthen the back and let the shoulders sink.'],
 'Breathe quietly through the nose. The belly widens on the in-breath and settles on the out-breath.',
 ['Both sitting bones carry the same weight','Ear, shoulder and hip stand in one line','The hands rest on the knees and do not reach past them'],
 [KNEE,'Support the knees with cushions if they do not reach the floor.'],['Sit in a simple cross-legged seat.','Sit higher, on a firm cushion or a folded blanket.','Sit on a chair with both feet on the floor.'],['Forcing the toes into place','Rounding the lower back'],
 ['svastika-1','svastika'],[('Sit on your cushion. Bend your {r} knee, and place the sole against the inside of your other thigh.',6,'svastika-1'),('Bend your {l} knee, and slide the foot between the thigh and the calf.',7,'svastika'),('Rest your hands on your knees. Thumb and index finger make a ring.',4,None),('Grow tall through the crown of your head.',3,None)],
 ['Let your shoulders grow heavy.','Feel your belly widen as you breathe in.','Sit tall, without stiffness.'],['Open your eyes. '+SIT],br=8,ben=['A steady seat for breathing and meditation','Traditionally called auspicious'],lessons=['hatha-pradipika-1-17'],pr=['hp-siddhasana','hp-nadi-shodhana'])
p('gomukhasana','Cow Face Pose','Gomukhāsana','गोमुखासन','go-mu-KHAA-sa-na',A,i,5,['1.22'],
 'One knee above the other, each ankle beside the opposite hip. The verse compares the shape to the face of a cow.',
 '''*Go* means cow and *mukha* means face. The verse describes only the legs: the right ankle goes beside the left hip, and the left ankle beside the right hip. Seen from the front, the two knees form the narrow face, and the feet stand out like horns or ears.

Modern classes often add an arm position with the hands clasped behind the back. The verse does not mention it. Here the hands simply rest on the upper knee.''',
 'Seated, legs long.',
 ['Bend the left leg along the floor and bring the left heel beside the right hip.','Cross the right leg over it, until the right knee lies above the left knee.','Bring the right foot beside the left hip.','Settle both sitting bones as evenly as you can.','Place the hands on the upper knee, one on the other, and sit tall.','Come out slowly and change the legs.'],
 'Breathe evenly. With each out-breath let the outer hips soften.',
 ['The knees lie one above the other','The weight is shared by both sides of the seat','The back stays long'],
 ['Do not press the upper knee down. '+KNEE,'With a hip replacement, ask your surgeon or physiotherapist first.'],['Sit on a folded blanket or a block.','Keep the lower leg straight and cross only the upper leg.'],['Leaning to one side','Pushing on the knee'],
 ['staff','gomukha-1','gomukha'],[('Sit with your legs long in front of you.',3,'staff'),('Bend your {l} leg along the floor, and bring the heel beside the other hip.',7,'gomukha-1'),('Cross your {r} leg over it, until one knee lies above the other.',7,'gomukha'),('Rest your hands on the upper knee, and sit tall.',4,None)],
 ['Let the outer hips soften.','Share your weight between both sides.','Keep your face relaxed.'],['Lift the upper leg away, and stretch both legs.'],sides=True,ben=['Stretches the outer hips and the buttocks'],pr=['hp-virasana','hp-svastikasana'],lessons=['hatha-pradipika-1-17'])
p('virasana','Hero’s Seat','Vīrāsana','वीरासन','vee-RAA-sa-na',A,b,5,['1.23'],
 'One foot on the opposite thigh, the other leg folded back under its own thigh. The text’s hero does not kneel between the heels.',
 '''The name *vīrāsana*, the hero’s posture, is used today for kneeling between the heels. The *Haṭha Pradīpikā* means something else by it. One foot rests on the opposite thigh, and the other foot lies under the thigh.

Teachers read the second half of the verse in more than one way. Here the lower leg is folded back, with the foot beside the hip, and the knees are wide. If that is hard for your knee, slide the foot under the opposite thigh instead, as in half lotus.

It is a good example of why old names have to be read together with their verses.''',
 'Seated, legs long.',
 ['Bend the left leg and fold it back, so that the left foot lies beside the left hip.','Hold the right foot with both hands and lay it high on the left thigh, sole turned up.','Keep the knees wide, and let the right knee sink by its own weight.','Rest the hands on the knees with thumb and index finger joined.','Stay, then change the legs.'],
 'Slow and natural, through the nose.',
 ['The turn comes from the hip, not from the knee','The upper foot lies high on the thigh','The back is long'],
 ['Never pull the foot against resistance. '+KNEE],['Slide the lower foot under the opposite thigh instead of folding the leg back.','Leave the upper foot on the floor.','Put a cushion under the lifted knee.'],['Twisting the knee to lift the foot','Letting the chest sink'],
 ['staff','vira-1','vira'],[('Sit with your legs long in front of you.',3,'staff'),('Fold your {l} leg back, so that the foot lies beside your hip.',7,'vira-1'),('Lift your {r} foot with both hands, and lay it high on the other thigh, or leave it on the floor.',8,'vira'),('Rest your hands on your knees, and sit tall.',4,None)],
 ['Let the knee sink by its own weight.','Breathe into your lower ribs.','Rest your eyes.'],['Lower the foot with your hands, and stretch your legs.'],sides=True,yaw=.5,ben=['Prepares the hips for the lotus seat'],pr=['hp-padmasana','hp-gomukhasana'],lessons=['hatha-pradipika-1-17'])
p('kurmasana','Tortoise Seat','Kūrmāsana','कूर्मासन','koor-MAA-sa-na',A,i,4,['1.24'],
 'A kneeling seat on the heels, with the feet turned outward. The tortoise of this text sits upright.',
 '''Many people know *kūrmāsana* as a deep forward bend with the arms under the legs. That posture belongs to later teaching. The verse in the *Haṭha Pradīpikā* asks for something quieter: the ankles are placed under the pelvis in opposite directions, and the yogin sits on them, collected like a tortoise.

Some teachers cross the ankles. Here the heels stay together under the seat and the toes point out to the sides.

Because the ankles carry weight, a folded blanket under the seat makes a large difference.''',
 'Kneeling.',
 ['Kneel with the knees together.','Lift the hips and turn the feet outward, heels close together, toes to the sides.','Lower the seat slowly onto the heels, or onto a folded blanket laid over them.','Rest the palms on the knees.','Sit upright and still. Come out slowly.'],
 'Quiet and even. Let the breath be smaller than usual if the seat is new to you.',
 ['The knees are together and rest on the floor','The weight is spread, not dropped onto one ankle','The head balances over the pelvis'],
 ['Leave this posture out with an injury of the ankle or the knee. '+KNEE],['Sit on a block or a cushion between the feet.','Kneel with the feet pointing straight back.','Let the heels lie further apart.'],['Dropping the weight suddenly','Staying when the feet go numb'],
 ['kneel-text','kurma-text'],[('Kneel, with your knees together.',4,'kneel-text'),('Lift your hips, and turn your feet outward, with the heels close together.',7,None),('Lower your seat slowly. Use a folded blanket if you need it.',6,'kurma-text'),('Rest your palms on your knees, and be still.',4,None)],
 ['Gather your attention inward.','Let your breath be small and quiet.'],['Lift your hips, bring your feet back, and stretch your legs.'],ben=['A compact, collected seat'],pr=['hp-uttana-kurmasana','hp-simhasana'],lessons=['hatha-pradipika-1-17'])
p('kukkutasana','Cockerel Pose','Kukkuṭāsana','कुक्कुटासन','kuk-ku-TAA-sa-na',A,a,4,['1.25'],
 'From lotus the hands pass between thighs and calves, and the arms lift the whole body.',
 '''*Kukkuṭa* means cockerel. The verse starts from *padmāsana*. The hands are pushed through between the thighs and the calves, planted on the ground, and the yogin stands in the air.

This is a strength posture for people whose lotus is already easy. The preparation, with the legs simply crossed, is useful for everyone.''',
 'Seated in lotus, or with the legs crossed.',
 ['Sit in lotus only if it is free of pain.','Slide the hands down between the thighs and the calves, as far as they go easily.','Spread the fingers and press both palms into the floor.','Lean forward a little and look at one point on the floor.','Breathe out, straighten the arms and lift the seat.','Stay for a few breaths, lower with control, and change the crossing of the legs.'],
 'Breathe out as you lift. Keep breathing while you are up.',
 ['The palms are flat and the fingers point forward','The shoulders move away from the ears','The gaze stays on one point'],
 ['Do not practise this with an injury of the wrist, shoulder or knee, or during pregnancy.','Do not force the arms through the legs.'],['Cross the legs simply, place the hands beside the hips and make the body light without lifting.','Use a block under each hand.'],['Holding the breath','Jumping up instead of lifting'],
 ['padma','kukkuta'],[('Sit in lotus, or simply cross your legs.',6,'padma'),('Place your hands on the floor. In lotus they pass between the thigh and the calf.',7,None),('Lean forward a little, and look at one point.',3,None),('Breathe out, press down, and lift. If you do not lift, just make your body light.',4,'kukkuta')],
 ['Keep breathing.','Look at one point.'],['Lower down slowly, and release your legs.','Shake out your hands.'],br=3,ben=['Strengthens the arms, shoulders and belly'],yaw=.35,pr=['hp-padmasana','hp-uttana-kurmasana','ast-garbha-pindasana'],lessons=['hatha-pradipika-1-17'],spoken='This is a strong posture. Leave it out with an injured wrist, shoulder or knee, or during pregnancy.')
p('uttana-kurmasana','Upturned Tortoise','Uttāna Kūrmāsana','उत्तानकूर्मासन','ut-TAA-na koor-MAA-sa-na',A,a,4,['1.26'],
 'The cockerel’s legs, the hands at the back of the neck, and the back on the floor like a tortoise turned over.',
 '''The verse continues from the cockerel. The arms stay between the thighs and the calves, the hands take hold of the neck, and the yogin lies stretched like a tortoise on its back.

The full form asks for very open hips and shoulders. The picture shows the shape with the arms outside the legs, which is how you can prepare for it safely.''',
 'Lying on the back.',
 ['Lie on the back and draw the knees towards the chest.','Cross the legs, or bring them into lotus if it is free of pain.','Let the thighs rest towards the belly.','Bring the hands behind the neck and join the fingers.','Round the back softly and rest on it. Those who are prepared pass the arms between the thighs and calves first.','Release the hands, then the legs, and lie flat.'],
 'Short and soft at first, because the belly is folded. Never hold it.',
 ['The back of the neck stays long','The hands support the head and do not pull it'],
 ['Do not practise this with neck or back problems, or during pregnancy.','Never pull on the head.'],['Lie on the back, hug the knees, and rest the head on the floor.'],['Pulling the head forward','Forcing the arms through'],
 ['lie','uttana-1','uttana-kurma'],[('Lie on your back.',3,'lie'),('Draw your knees in, and cross your legs.',7,'uttana-1'),('Bring your hands behind your neck, and round your back softly.',6,'uttana-kurma')],
 ['Let your back spread on the floor.','Keep your breath soft.'],['Release your hands, uncross your legs, and lie flat.'],br=5,yaw=.9,ben=['Stretches the back and the hips'],pr=['hp-kukkutasana','ast-garbha-pindasana'],lessons=['hatha-pradipika-1-17'],spoken='Leave this out with neck or back problems, or during pregnancy. Never pull on your head.')
p('dhanurasana','Bow Pose','Dhanurāsana','धनुरासन','dha-nu-RAA-sa-na',A,i,5,['1.27'],
 'The hands hold the feet and the body bends like a drawn bow.',
 '''*Dhanus* means bow. The verse says: take the toes with both hands and draw them to the ears, as one draws a bow. It does not say whether the yogin sits or lies.

Today *dhanurāsana* is practised lying on the belly, and that form is shown here. The seated version, in which one foot is drawn to the ear, is now called *ākarṇa dhanurāsana*.''',
 'Lying on the belly.',
 ['Lie on the belly, forehead or chin on the floor.','Bend the knees and hold the ankles or the feet from outside.','Keep the knees about hip-width apart.','Breathe in, press the feet back into the hands, and let that lift the chest and the thighs.','Look forward and stay for a few breaths.','Breathe out, lower slowly, and rest with the head to one side.'],
 'The body rocks a little with the breath. Let it happen.',
 ['The legs lift the chest, the arms are like the string','The knees do not drift wide','The neck follows the line of the spine'],
 ['Do not practise this during pregnancy, after recent abdominal surgery, or with a hernia, a slipped disc or high blood pressure.'],['Hold a strap around the ankles.','Lift one side at a time.','Practise Sphinx or Cobra instead.'],['Pulling with bent arms','Throwing the head back'],
 ['prone-text','dhanur-1','dhanur'],[('Lie on your belly.',4,'prone-text'),('Bend your knees, and hold your ankles from outside.',7,'dhanur-1'),('Breathe in, press your feet back, and lift your chest and thighs.',5,'dhanur')],
 ['Press your feet back into your hands.','Breathe into your chest.'],['Breathe out, and lower down slowly. Turn your head to one side and rest.'],yaw=.9,ben=['Strengthens the back of the body','Opens the chest and the front of the thighs'],pr=['bhujangasana','hp-paschimottanasana'],lessons=['hatha-pradipika-1-17'],spoken='Leave this out during pregnancy, after abdominal surgery, or with a hernia, a slipped disc or high blood pressure.')
p('matsyendrasana','Lord of the Fishes Twist','Matsyendrāsana','मत्स्येन्द्रासन','mut-syen-DRAA-sa-na',A,i,6,['1.28','1.29'],
 'A deep seated twist named after Matsyendra, one of the first teachers of haṭha yoga.',
 '''The posture carries the name of Matsyendranātha, whom the text honours among the first masters. The verse describes a deep form: the right foot lies at the root of the left thigh, the left foot stands outside the right knee, the arms hold the feet, and the body turns.

The next verse praises it: it feeds the fire of digestion, and regular practice is said to awaken Kuṇḍalinī. The picture shows the half form, *ardha matsyendrāsana*, in which the lower foot rests on the floor.''',
 'Seated, legs long.',
 ['Bend the left leg and lay the left foot beside the right hip.','Set the right foot on the floor outside the left knee.','Grow tall on the in-breath.','Turn to the right on the out-breath. The left arm passes outside the right knee, and the hand holds the foot or the shin.','Bring the right arm behind your back, and rest the back of the hand against the waist.','Turn the head last. Stay, come back to the centre, and change sides.'],
 'Lengthen as you breathe in. Turn a little more, or simply stay, as you breathe out.',
 ['Both sitting bones stay heavy','The turn begins at the waist and ends at the neck','The raised knee points up'],
 ['Do not twist with a slipped disc or after abdominal or spinal surgery. In pregnancy turn gently, and away from the raised leg.'],['Keep the lower leg straight.','Hug the raised knee instead of passing the arm outside it.','Place the back hand on the floor behind you.','Sit on a folded blanket.'],['Pulling hard with the arm','Rounding the back to reach the foot'],
 ['staff','matsyendra-1','matsyendra'],[('Sit with your legs long.',3,'staff'),('Bend your {l} leg along the floor. Set your {r} foot on the floor, outside the other knee.',9,'matsyendra-1'),('Breathe in, and grow tall.',3,None),('Breathe out, and turn to the {r}. Bring your {l} arm around, or outside, the raised knee.',7,'matsyendra')],
 ['Grow tall as you breathe in.','Soften your belly as you breathe out.','Keep both sides of your seat heavy.'],['Turn back to the centre, and stretch your legs.'],sides=True,yaw=.25,ben=['Moves the spine and the hips','Traditionally said to strengthen digestion'],pr=['hp-paschimottanasana','ast-marichyasana'],lessons=['hatha-pradipika-1-17'],spoken='Do not twist with a slipped disc, or after abdominal or spinal surgery.')
p('paschimottanasana','Stretch of the Back','Paścimottānāsana','पश्चिमोत्तानासन','push-chi-mot-TAA-naa-sa-na',A,b,6,['1.30','1.31'],
 'Legs like a stick, hands to the toes, forehead towards the knees. The text calls it the foremost of postures.',
 '''*Paścima* means west, and also the back of the body. The verse is clear and simple: stretch both legs along the ground like a stick, take hold of the toes with the hands, and rest the forehead on the knees.

The following verse calls it the best of postures. It is said to lead the breath along the back path, to kindle the fire of digestion, and to make the belly slim. These are the claims of the text, not medical results.''',
 'Seated, legs long.',
 ['Sit with the legs together and long, the toes pointing up.','Breathe in and grow tall.','Breathe out and fold from the hips.','Hold the toes, the ankles or the shins, whichever you reach with a long back.','Let the head follow last.','Stay and breathe. Rise on an in-breath.'],
 'Lengthen a little on each in-breath, and soften on each out-breath.',
 ['The fold begins at the hips','The backs of the knees stay soft','The shoulders stay away from the ears'],
 ['Bend the knees if your back rounds. Do not fold deeply with a slipped disc, sciatica or during pregnancy.'],['Bend the knees and rest the belly on the thighs.','Hold a strap around the feet.','Sit on a folded blanket.'],['Pulling the head to the knees','Locking the knees'],
 ['staff','fold-text'],[('Sit with your legs together, and long.',4,'staff'),('Breathe in, and grow tall.',3,None),('Breathe out, and fold from your hips. Hold your shins, your ankles or your toes.',7,'fold-text')],
 ['Grow long as you breathe in.','Let go as you breathe out.','Let your neck be heavy.'],['Breathe in, and come up slowly.'],yaw=1.2,ben=['Stretches the whole back of the body','Traditionally said to kindle digestion'],pr=['paschimottanasana','hp-dhanurasana'],lessons=['hatha-pradipika-1-17'])
p('mayurasana','Peacock Pose','Mayūrāsana','मयूरासन','ma-yoo-RAA-sa-na',A,a,4,['1.32','1.33'],
 'The body balances like a stick on two bent arms. A posture of strength and patience.',
 '''*Mayūra* means peacock. Both palms are set on the ground, the elbows are placed at the sides of the navel, and the body rises in the air, straight as a staff.

The text claims that it destroys many diseases of the belly and even makes poison harmless. We report this as tradition. It is not medical advice.''',
 'Kneeling.',
 ['Kneel with the knees apart and place the palms on the floor, fingers pointing back towards the feet.','Bend the elbows and bring them close together against the belly.','Lean forward until the belly rests on the upper arms and the forehead comes near the floor.','Stretch the legs back, toes on the floor. This is already the preparation.','Lean a little further forward until the feet become light and lift.','Stay for one to three breaths. Lower the knees, then sit back and rest the wrists.'],
 'The belly is pressed, so the breath is short. Do not hold it.',
 ['The elbows stay close together','The body leans forward, it does not jump','The whole back of the body works'],
 ['Do not practise this during pregnancy or menstruation, with a wrist or elbow injury, a hernia, high blood pressure or heart disease.'],['Stay in the preparation with the toes on the floor.','Place a cushion under the forehead.','Rest the feet on a block.'],['Letting the elbows slide apart','Kicking the legs up'],
 ['kneel-text','mayura-1','mayura'],[('Kneel, and place your palms on the floor, fingers pointing to your feet.',7,'kneel-text'),('Bring your elbows together against your belly, and lean forward.',7,'mayura-1'),('Stretch your legs back. Stay here, or lean forward until your feet lift.',5,'mayura')],
 ['Lean forward.','Keep breathing.'],['Lower your knees, sit back, and rest your wrists.'],br=3,yaw=.9,ben=['Strengthens the arms, the back and the belly'],pr=['hp-dhanurasana','hp-savasana'],lessons=['hatha-pradipika-1-17'],spoken='This is a strong posture. Leave it out during pregnancy, with an injured wrist, a hernia, high blood pressure or heart disease.',exitpose='kneel-text')
p('savasana','Corpse Pose','Śavāsana','शवासन','shu-VAA-sa-na',A,b,8,['1.34'],
 'Lying on the back like a dead body. The text says that it removes tiredness and rests the mind.',
 '''This is one of the oldest descriptions of *śavāsana*. It is a single verse: lie on the back on the ground like a corpse. It takes away tiredness and gives rest to the mind.

It is the only posture in the list whose purpose is rest, and the claim is modest enough for anyone to check.''',
 'Lying on the back.',
 ['Lie on the back with the legs a little apart and let the feet fall outward.','Place the arms beside the body, palms up.','Lengthen the back of the neck. Use a thin cushion if the chin points up.','Close the eyes and let the weight of the body go into the floor.','Do nothing about the breath. Notice it.','To finish, move the fingers and toes, turn onto the right side, and sit up slowly.'],
 'Natural. Do not lead it.',
 ['Head, chest and pelvis in one line','Shoulders and hips feel wide'],
 ['In later pregnancy lie on your left side.','If the lower back aches, put a rolled blanket under the knees.'],['Bend the knees and set the feet on the floor.','Place a rolled blanket under the knees.'],['Fidgeting','Getting up quickly'],
 ['lie','sava'],[('Lie on your back, with your legs a little apart.',5,'lie'),('Let your feet fall outward. Turn your palms up.',5,'sava'),('Close your eyes, and let the floor carry you.',5,None)],
 ['Let your arms be heavy.','Let your legs be heavy.','Let your face be soft.','Nothing to do now.'],['Move your fingers and your toes.','Turn onto your side, and sit up slowly.'],br=30,yaw=1.1,ben=['Rests the body after practice'],pr=['savasana','yoga-nidra-15'],lessons=['hatha-pradipika-1-17'],exitpose='lie')
p('siddhasana','Seat of the Accomplished','Siddhāsana','सिद्धासन','sid-DHAA-sa-na',A,i,8,['1.37','1.38','1.39','1.40','1.41','1.44','1.45'],
 'The seat that the text places above all others: heels in line at the centre of the body.',
 '''Śiva is said to have taught eighty-four postures, and four of them are the essence. Among these four the author praises *siddhāsana* most of all. It is compared to moderate food among the restraints and non-harming among the observances.

One heel is set at the perineum, the other above it. The body is straight, the senses are quiet, and the gaze rests between the eyebrows. The text adds that the chin rests on the chest. Leave that out until you have learned the throat lock.''',
 'Seated on a cushion, legs long.',
 ['Bend the left leg and bring the heel close to the pelvic floor.','Bend the right leg and set the right ankle in front of or on top of the left one, heel towards the pubic bone.','Slip the toes between thigh and calf if they go there easily.','Rest the hands on the knees with thumb and index finger joined.','Sit straight and quiet. Close the eyes and let the attention rest between the eyebrows.','Change the legs from day to day.'],
 'Slow and soundless. After some minutes let it do as it likes.',
 ['The two heels lie in one line in the middle of the body','The seat is higher than the knees','The hands rest on the knees'],
 ['There must be no pressure that hurts or numbs. '+KNEE],['Place one shin in front of the other on the floor.','Sit on a chair.'],['Pressing hard with the heel','Staring upward with tense eyes'],
 ['siddha-1','siddha'],[('Sit on your cushion. Bend your {l} leg, and bring the heel close to the centre of your body.',7,'siddha-1'),('Bend your {r} leg, and lay the ankle in front of the other one.',7,'siddha'),('Rest your hands on your knees. Thumb and index finger make a ring.',4,None),('Close your eyes. Let your attention rest between your eyebrows.',4,None)],
 ['Sit straight and at ease.','Let the breath become quiet.','When you wander, come back gently.'],['Let your breath deepen, and open your eyes.',SIT],br=15,ben=['A stable seat for breathing and meditation','Traditionally the chief of the seats'],pr=['hp-padmasana','hp-shambhavi','hp-nada'],lessons=['hatha-pradipika-1-17','nadis'])
p('padmasana','Lotus Seat','Padmāsana','पद्मासन','pud-MAA-sa-na',A,a,6,['1.46','1.47','1.48','1.49','1.50','1.51'],
 'Both feet on the opposite thighs, soles up. The text gives two forms and admits that not everyone can do them.',
 '''*Padma* means lotus. The text gives two forms. In the first the arms cross behind the back and hold the toes. In the second the hands lie in the lap, the tongue touches the root of the teeth and the gaze rests at the tip of the nose.

The author adds a remark that is easy to miss: this seat is hard for ordinary people, and only some learn it. Do not make it a goal. Nothing in the later chapters depends on it.''',
 'Seated, legs long.',
 ['Prepare the hips first, for example with the Hero’s Seat of this text.','Turn the right thigh outward and lay the right foot high on the left thigh, sole up.','Lay the left foot on the right thigh in the same way.','Rest the hands on the knees with thumb and index finger joined.','Let both knees sink by their own weight.','Stay only as long as it is easy. Change the legs next time.'],
 'Even and quiet.',
 ['Both soles look up','The turn comes from the hips','The knees rest on the floor or on a cushion'],
 ['Never force a knee. '+KNEE,'Leave it out with knee or ankle injuries.'],['Stay in half lotus or in the Auspicious Seat.','Put cushions under the knees.'],['Pulling the second foot up against resistance','Using lotus to prove something'],
 ['staff','lotus-1','padma'],[('Sit with your legs long.',3,'staff'),('Turn your {r} thigh outward, and lay the foot high on the other thigh.',8,'lotus-1'),('Lay the other foot on the opposite thigh, or leave it on the floor.',8,'padma'),('Rest your hands on your knees, and sit tall.',4,None)],
 ['Let your knees sink by themselves.','Soften your face.','Breathe quietly.'],['Lower one foot, and then the other.',SIT],br=8,ben=['A closed, stable seat for those whose hips allow it'],pr=['hp-virasana','ast-padmasana','ast-baddha-padmasana'],lessons=['hatha-pradipika-1-17'])
p('simhasana','Lion Pose','Siṃhāsana','सिंहासन','sing-HAA-sa-na',A,b,4,['1.52','1.53','1.54'],
 'Kneeling on crossed ankles, fingers spread, mouth wide open, gaze at the tip of the nose.',
 '''*Siṃha* means lion. The ankles are crossed under the body, right to the left side and left to the right side. The hands lie on the knees with the fingers spread like claws, the mouth opens wide, and the gaze rests at the tip of the nose.

The text says that this posture brings the three *bandhas* together. In class it is also simply a cheerful way to free the jaw and the face. The long breath out with the tongue stretched is a modern addition.''',
 'Kneeling.',
 ['Kneel with the knees apart. Cross the ankles under the seat, or leave them uncrossed.','Place the palms on the knees and spread the fingers.','Straighten the arms and lift the chest.','Breathe in through the nose.','Open the mouth wide, stretch out the tongue, and breathe out slowly with a soft “haa”.','Close the mouth and breathe in through the nose. Repeat a few times, then rest.'],
 'In through the nose, out through the wide open mouth. Let the sound be soft.',
 ['The fingers are wide and alive','The chest is lifted and the shoulders are low','The neck stays long'],
 ['Open the mouth only halfway if your jaw clicks or hurts. '+KNEE],['Sit on a chair with the hands on the knees.','Keep the tongue inside.'],['Shouting until the throat is sore','Tensing the neck'],
 ['kneel-text','simha'],[('Kneel, with your knees apart.',4,'kneel-text'),('Cross your ankles and sit down on them, or on a cushion.',6,'simha'),('Spread your fingers on your knees, and lift your chest.',4,None)],
 [],['Close your mouth. Relax your face, and rest your hands.'],br=5,loop=[('Breathe in through your nose',4,{'breath':'in','air':'both'}),('Open your mouth wide, tongue out, and breathe out',6,{'breath':'out','air':'mouth','jaw':1})],yaw=.35,jaw=True,ben=['Stretches the jaw, the face and the throat'],pr=['hp-kurmasana','hp-bhramari'],lessons=['hatha-pradipika-1-17'])
p('bhadrasana','Gracious Seat','Bhadrāsana','भद्रासन','bhu-DRAA-sa-na',A,b,5,['1.55','1.56','1.57'],
 'Soles together near the body, the hands holding the feet. The fourth of the four chief seats.',
 '''*Bhadra* means kind, blessed, gracious. The ankles are placed at the two sides of the pelvic floor and the hands hold the feet firmly together. The author notes that the adepts also call it *gorakṣāsana*.

The verse after it sums up the section: with such seats the yogin overcomes tiredness, and can turn to the cleansing of the channels.''',
 'Seated, legs long.',
 ['Bend both knees and bring the soles of the feet together.','Draw the feet towards the body, only as near as is comfortable.','Let the knees open to the sides.','Hold the feet with both hands.','Lift the chest and sit still.'],
 'Breathe down into the hips and the lower belly.',
 ['The outer edges of the feet rest on the floor','The back is long, the shoulders are low','The knees are not pushed down'],
 ['Do not bounce or press the knees. '+KNEE,'With pain at the pubic bone in pregnancy, leave it out.'],['Move the feet further from the body.','Sit on a cushion and support the knees.'],['Flapping the knees','Rounding forward to hold the feet'],
 ['staff','bhadra'],[('Sit with your legs long.',3,'staff'),('Bend your knees, and bring the soles of your feet together.',6,'bhadra'),('Hold your feet with both hands, and lift your chest.',4,None)],
 ['Let your knees be heavy.','Breathe down into your hips.'],['Lift your knees with your hands, and stretch your legs.'],br=8,ben=['Opens the inner thighs and the hips'],pr=['ast-baddha-konasana-series','hp-siddhasana'],lessons=['hatha-pradipika-1-17'])

# ------------------------------------------------------------ breath
STOP='Stop and breathe normally if you feel dizzy or short of breath.'
NOHOLD='The verses add retention of the breath. It is left out here. Do not add it without a teacher.'
SEATED='Seated on a cushion or a chair, spine upright.'
def br(*r,**k): p(*r,**k)
I_={'breath':'in'};O_={'breath':'out'}
br('nadi-shodhana','Cleansing of the Channels','Nāḍī Śodhana','नाडीशोधन','NAA-dee SHOH-dha-na',P,b,8,['2.7','2.8','2.9','2.10','2.11'],
 'In through one nostril, out through the other. The text places this before all other breathing.',
 '''The second chapter begins with a problem: while the channels are unclean, the breath does not enter the middle path. The answer is this practice. The yogin fills by the moon, on the left, empties by the sun, on the right, and then does the reverse.

The verses promise that the channels are clean after three months. They also ask for retention up to eighty times, four times a day. That is a programme for a full-time student beside a teacher. What remains without it is a very good practice for everybody.''',
 SEATED,['Sit upright. The left hand rests on the left knee.','Rest the index and middle finger of the right hand between the eyebrows.','Close the right nostril lightly with the thumb and breathe in through the left.','Close the left nostril with the ring finger, open the right one, and breathe out.','Breathe in through the right nostril.','Close it, open the left one, and breathe out. This is one round.','After the last round lower the hand and sit quietly for a minute.'],
 'Silent and slow. The breath out is a little longer than the breath in.',['The head stays upright','The elbow hangs, the shoulder is soft','The fingers touch the nostrils lightly'],
 [STOP,NOHOLD,'Wait if your nose is blocked.'],['Support the right elbow with the left hand.','Shorten the count to three.','Follow the pattern in the mind, without the hand.'],['Pressing the nose','Making the breath so long that the next one is a gasp'],
 ['seat','nadi-right','nadi-left'],[('Sit upright, and rest your left hand on your left knee.',4,'seat'),('Bring your right hand to your nose. Thumb at the right nostril, ring finger at the left.',6,'nadi-right'),('Breathe out completely.',4,None)],[],['Lower your hand. Sit quietly, and feel the breath in both nostrils.'],br=8,
 loop=[('In through the left',4,{**I_,'pose':'nadi-right','air':'left'}),('Out through the right',6,{**O_,'pose':'nadi-left','air':'right'}),('In through the right',4,{**I_,'pose':'nadi-left','air':'right'}),('Out through the left',6,{**O_,'pose':'nadi-right','air':'left'})],air='left',ben=['Slows and evens the breath','Traditionally said to cleanse the channels'],pr=['nadi-shodhana','hp-siddhasana'],lessons=['hatha-pradipika-2-2','nadis','hatha-pradipika-2-15'],spoken=STOP,quiz='pranayama')
br('kapalabhati','Skull-Shining Breath','Kapālabhāti','कपालभाति','ka-PAA-la-BHAA-ti',P,i,5,['2.35','2.36'],
 'Short, quick breaths out, like the bellows of a smith. The text counts it among the six cleansing acts.',
 '''*Kapāla* means skull and *bhāti* means shining. The verse compares the breath to the bellows of a blacksmith, and says that it dries up the disorders caused by phlegm. In this text it is a cleansing act, a *kriyā*, and not one of the eight *kumbhakas*.

In the form taught today the belly draws in quickly to push the air out, and the breath in comes by itself.''',
 SEATED,['Sit tall and place the hands on the knees.','Take two or three ordinary breaths.','Draw the lower belly in quickly, so that a short breath leaves through the nose.','Let the belly go. The air comes back by itself.','Continue at about one breath per second.','After fifteen breaths, stop and breathe naturally until the breath is quiet again.','Repeat two or three times.'],
 'Active out, passive in. Rest between the rounds for as long as you like.',['Only the belly moves','The shoulders and the face stay still'],
 ['Do not practise this during pregnancy, or with high blood pressure, heart disease, epilepsy, glaucoma, a hernia, or after recent abdominal surgery.',STOP,'Practise on an empty stomach.'],['Go slower, one breath every two seconds.','Do ten breaths in a round.','Practise Diaphragmatic Breathing instead.'],['Pumping the shoulders','Going faster than you can keep even'],
 ['seat'],[('Sit tall, hands on your knees.',4,'seat'),('Take a full breath in, and let it go.',6,None)],[],['Let your breath become quiet by itself.'],br=3,
 loop=[('Short, quick breaths out',15,{'quick':1}),('Rest, and breathe naturally',20,{'breath':'easy'})],strength=.9,ben=['Exercises the belly and the breathing muscles'],pr=['hp-bhastrika','diaphragmatic-breathing'],lessons=['hatha-pradipika-2-15'],spoken='Leave this out during pregnancy, or with high blood pressure, heart disease, epilepsy, glaucoma or a hernia.',quiz='pranayama')
br('suryabheda','Piercing the Sun','Sūryabheda','सूर्यभेद','SOOR-ya BHAY-da',P,i,6,['2.48','2.49','2.50'],
 'In through the right nostril, out through the left. The first of the eight kumbhakas.',
 '''*Sūrya* is the sun, and stands for the right-hand channel, *piṅgalā*. The yogin draws the outer air in slowly through the right nostril and lets it out slowly through the left. The text says that it cleans the skull and removes disorders of wind.

The verse asks for the breath to be held until it is felt from the hair to the tips of the nails. We leave that part out.''',
 SEATED,['Sit in a comfortable, stable seat.','Bring the right hand to the nose.','Close the left nostril with the ring finger and breathe in slowly through the right.','Close the right nostril with the thumb and breathe out slowly through the left.','Continue in the same direction, always in on the right and out on the left.','Lower the hand and rest.'],
 'Slow, without sound at the nostrils.',['The head stays straight','The hand is light'],
 [STOP,NOHOLD,'With high blood pressure or heart disease choose Cleansing of the Channels instead.'],['Practise it in the mind, without the hand.','Shorten the count to three.'],['Changing the direction by habit','Pressing the nose shut hard'],
 ['seat','nadi-left','nadi-right'],[('Sit upright, and rest your left hand on your left knee.',4,'seat'),('Bring your right hand to your nose, and breathe out.',6,'nadi-left')],[],['Lower your hand, and rest.'],br=8,
 loop=[('In through the right',4,{**I_,'pose':'nadi-left','air':'right'}),('Out through the left',6,{**O_,'pose':'nadi-right','air':'left'})],air='right',ben=['Trains slow, controlled breathing','Traditionally called warming'],pr=['hp-nadi-shodhana'],lessons=['nadis','hatha-pradipika-2-15'],spoken=STOP,quiz='pranayama')
br('ujjayi','Victorious Breath of the Text','Ujjāyī Kumbhaka','उज्जायीकुम्भक','ooj-JAA-yee KOOM-bha-ka',P,i,6,['2.51','2.52','2.53'],
 'The breath is drawn in so that it touches the throat and is felt down to the heart, and leaves through the left nostril.',
 '''With the mouth closed, the breath is drawn in slowly through both nostrils, so that it sounds between the throat and the heart. It leaves through the left side, *iḍā*. The author adds something unusual: this one may be practised while walking or standing.

The *ujjāyī* of modern classes keeps the soft sound in the throat and breathes out through both nostrils. Both ways are fine for learning.''',
 SEATED,['Sit upright with the mouth closed.','Narrow the throat a little, as if you whispered “ha” with closed lips.','Breathe in slowly and listen to the soft sound.','Close the right nostril with the thumb and breathe out through the left. Or simply breathe out through both.','Continue for eight to ten breaths.','Let the throat go and rest.'],
 'The sound is soft. Only you can hear it.',['The jaw is loose','The breath is felt from the throat to the chest'],
 ['Stop if your throat feels sore or tight.',STOP,NOHOLD],['Make the sound on the out-breath only.','Leave the hand out and breathe out through both nostrils.'],['Breathing loudly','Tightening the neck'],
 ['seat','nadi-right'],[('Sit upright, with your mouth closed.',4,'seat'),('Narrow your throat a little, so that your breath makes a soft sound.',6,None)],[],['Let your throat go, and breathe naturally.'],br=8,
 loop=[('Breathe in, with a soft sound',5,{**I_,'pose':'seat','air':'both'}),('Out through the left',6,{**O_,'pose':'nadi-right','air':'left'})],ben=['The sound shows you whether the breath is even','Slows the breath'],pr=['ujjayi','hp-suryabheda'],lessons=['hatha-pradipika-2-2'],quiz='pranayama')
br('sitkari','Hissing Breath','Sītkārī','सीत्कारी','SEET-kaa-ree',P,b,5,['2.54','2.55','2.56'],
 'In through the teeth with a soft hiss, out through the nose. A cooling breath.',
 '''The name imitates the sound: *sīt*. The air is drawn in through the mouth with a hiss and leaves only through the nose. The verses promise freedom from hunger, thirst, sleep and laziness, and even the beauty of a god of love.

What you can expect is simple: the moving air cools the tongue.''',
 SEATED,['Sit upright and close the teeth gently.','Part the lips and place the tongue behind the teeth.','Breathe in slowly between the teeth with a soft hissing sound.','Close the lips.','Breathe out slowly through the nose.','Continue for eight to ten breaths.'],
 'In through the mouth, out through the nose.',['The jaw is relaxed','The shoulders do not rise'],
 [STOP,'Leave it out with sensitive teeth, a cold, asthma, or in very cold or polluted air.',NOHOLD],['Use the Cooling Breath instead.','Breathe in through the nose only.'],['Hissing sharply','Hurrying'],
 ['siddha'],[('Sit upright. Bring your teeth together, and part your lips.',5,'siddha')],[],['Close your mouth, and breathe through your nose.'],br=8,
 loop=[('In between your teeth',4,{**I_,'air':'mouth','jaw':.25}),('Close your lips, and out through your nose',6,{**O_,'air':'both'})],air='mouth',ben=['Cools the mouth and slows the breath'],pr=['hp-sitali'],lessons=['hatha-pradipika-2-15'],spoken=STOP,quiz='pranayama')
br('sitali','Cooling Breath','Śītalī','शीतली','SHEE-ta-lee',P,b,5,['2.57','2.58'],
 'In through the curled tongue, out through the nose.',
 '''*Śītala* means cool. The tongue draws the air in, as in the hissing breath, and the breath leaves through the nose. The text says that it removes swelling of the spleen, fever, bile, hunger, thirst and poisons. These are old claims, not treatments.

Not everyone can curl the tongue. It depends on the body, not on practice. The hissing breath does the same work.''',
 SEATED,['Sit upright.','Put the tongue out a little and curl its edges into a tube. If it does not curl, use the Hissing Breath.','Breathe in slowly through the tube.','Draw the tongue in and close the lips.','Breathe out slowly through the nose.','Continue for eight to ten breaths.'],
 'In through the tongue, out through the nose.',['The neck stays long','The face is soft'],
 [STOP,'Leave it out with a cold, asthma, or in very cold or polluted air.',NOHOLD],['Use the Hissing Breath.'],['Pushing the head forward','Forcing the tongue'],
 ['siddha'],[('Sit upright. Put your tongue out a little, and curl it.',5,'siddha')],[],['Draw your tongue in, and rest.'],br=8,
 loop=[('In through your tongue',4,{**I_,'air':'mouth','jaw':.65}),('Close your lips, and out through your nose',6,{**O_,'air':'both'})],air='mouth',ben=['Cools the mouth and slows the breath'],pr=['hp-sitkari'],lessons=['hatha-pradipika-2-15'],spoken=STOP,quiz='pranayama')
br('bhastrika','Bellows Breath, gently','Bhastrikā','भस्त्रिका','BHUS-tri-kaa',P,a,5,['2.59','2.60','2.61','2.62','2.63','2.64','2.65','2.66','2.67'],
 'Full breaths in and out, both with a little force, like a smith’s bellows. Here at a calm pace.',
 '''The text gives nine verses to this breath, more than to any other. The yogin sits in lotus, breathes out with force through the nose, draws the air in quickly down to the heart, and goes on like a smith who works the bellows. When the body tires, he breathes in through the right nostril, holds, and breathes out through the left.

The author says that it should be practised often, because it breaks the three knots. It is also the breath that most easily makes people dizzy. We teach it slowly, in short rounds, and without the hold.''',
 SEATED,['Sit upright with the mouth closed.','Breathe in fully through the nose. The ribs widen.','Breathe out with the same strength.','Keep an even rhythm, about one breath in three seconds.','Stop after ten breaths and rest until the breath is quiet.','Repeat once or twice.'],
 'Equal in and out. The rest between rounds belongs to the practice.',['The ribs move, the shoulders stay low','In and out are equally strong'],
 ['Do not practise this during pregnancy, or with high blood pressure, heart disease, epilepsy, panic attacks, glaucoma, a hernia, or after recent surgery.',STOP,NOHOLD],['Breathe at half the strength.','Practise Diaphragmatic Breathing instead.'],['Racing','Lifting the shoulders'],
 ['padma'],[('Sit upright, with your mouth closed.',4,'padma'),('Take one slow, full breath.',6,None)],[],['Rest. Let your breath become quiet by itself.'],br=2,
 loop=[('Breathe in and out, evenly and a little stronger',30,{'quick':3}),('Rest, and breathe naturally',25,{'breath':'easy'})],strength=1.3,ben=['Exercises the breathing muscles','Traditionally said to increase inner heat'],pr=['hp-kapalabhati','hp-nadi-shodhana'],lessons=['hatha-pradipika-2-15'],spoken='Leave this out during pregnancy, or with high blood pressure, heart disease, epilepsy, panic attacks, glaucoma or a hernia.',quiz='pranayama')
br('bhramari','Humming Breath of the Text','Bhrāmarī','भ्रामरी','BHRAA-ma-ree',P,b,5,['2.68'],
 'The breath sounds like a bee. The text says that joy arises in the mind of those who practise it.',
 '''*Bhramara* is the black bee. The verse distinguishes two sounds: the breath in is quick and sounds like the male bee, the breath out is very slow and sounds like the female bee.

Most teachers today keep the breath in quiet and hum on the breath out. It is one of the few practices in this chapter that needs no preparation, and it leads naturally to the listening of chapter four.''',
 SEATED,['Sit upright, lips closed, teeth apart.','Breathe in through the nose.','Hum softly for the whole breath out.','Feel the sound in the lips, the face and the chest.','Continue for eight breaths.','Stop, and listen to the silence.'],
 'In through the nose, out with a hum. Do not press the sound.',['The teeth do not touch','The hum is even from beginning to end'],
 [STOP,'Do not press on the ears if you have ear problems.'],['Hum quietly, or only in the mind.'],['Humming loudly','Squeezing the last bit of air out'],
 ['siddha'],[('Sit upright. Lips closed, teeth apart.',4,'siddha')],[],['Now be silent, and listen.'],br=8,
 loop=[('Breathe in',4,{**I_,'air':'both'}),('Hum as you breathe out',8,{**O_,'air':'both','hum':1})],ben=['Makes the breath out long','Holds the attention with sound'],pr=['bhramari','hp-nada'],lessons=['hatha-pradipika-2-2','hatha-pradipika-4-66'],spoken=STOP,quiz='pranayama')

# ------------------------------------------------------------ mudra and bandha
p('mahamudra','Great Seal','Mahāmudrā','महामुद्रा','ma-HAA-mu-draa',M,i,6,['3.10','3.11','3.12','3.13','3.14','3.15','3.16','3.17','3.18'],
 'One heel at the pelvic floor, one leg long, both hands on the foot, chin towards the chest.',
 '''*Mahāmudrā* is the first of the ten *mudrās*. The left heel presses the pelvic floor, the right leg is stretched out, and both hands hold the foot. The throat is closed and the breath is held above. Kuṇḍalinī, the text says, becomes straight at once, like a snake that is struck with a stick.

After the left side comes the right, for the same number of times. The verses promise that nothing eaten can harm the one who practises it. Please do not test that. Here the breath flows freely.''',
 'Seated, legs long.',
 ['Bend the left leg and set the heel near the pelvic floor.','Keep the right leg long, toes up.','Breathe in and lift the chest.','Breathe out, fold from the hips and hold the foot, the ankle or the shin with both hands.','Lift the breastbone a little and let the chin sink towards it.','Breathe quietly for five breaths. Come up on an in-breath and change sides.'],
 'Free and quiet. The hold in the verse is left out.',
 ['The back is long rather than round','The long leg is active','The chin sinks, the neck is not pressed'],
 ['Do not practise this deeply during pregnancy, or with a slipped disc, sciatica or neck problems. '+KNEE,'Do not hold the breath.'],['Bend the long leg, or hold a strap around the foot.','Leave the chin level.'],['Collapsing the chest to reach the foot','Holding the breath'],
 ['staff','maha-1','maha'],[('Sit with your legs long.',3,'staff'),('Bend your {l} leg, and bring the heel to the inside of the other thigh, near your body.',7,'maha-1'),('Breathe in, and lift your chest.',3,None),('Breathe out, and hold your foot or your shin with both hands. Let your chin sink a little.',7,'maha')],
 ['Make your back long.','Let the breath flow freely.'],['Breathe in, and come up. Stretch your legs.'],sides=True,yaw=.8,flip=True,ben=['Stretches the back of the leg and the back','Traditionally the first of the ten mudrās'],pr=['hp-paschimottanasana','hp-jalandhara-bandha','hp-mula-bandha'],lessons=['hatha-pradipika-3-1','hatha-pradipika-3-2'],spoken='Leave this out with a slipped disc, sciatica or neck problems. Keep breathing.')
p('jalandhara-bandha','Throat Lock of the Text','Jālandhara Bandha','जालन्धरबन्ध','jaa-lun-DHA-ra BUN-dha',M,i,4,['3.70','3.71','3.72','3.73'],
 'The chin sinks towards a lifted chest. In the text this closes the way for the nectar that drips from the head.',
 '''The throat is drawn together and the chin is set firmly on the chest. The text explains the name through *jāla*, a net: it catches the nectar that would otherwise fall into the fire of the belly. It also says that the left and right channels become still.

The full lock belongs to held breath, and is learned with a teacher. Here you learn only the shape, while the breath goes on.''',
 'Seated on a cushion, spine upright.',
 ['Sit tall with the hands on the knees.','Breathe in and lift the breastbone.','Breathe out, lengthen the back of the neck, and let the chin sink towards the chest.','Stop where it is comfortable. The chin does not have to touch.','Take two or three quiet breaths.','Raise the head slowly on an in-breath. Repeat three times.'],
 'Continues quietly all the time.',['The chest comes up to the chin','The back of the neck is long'],
 [NOTEACH,'Leave it out with neck problems.'],['Lower the chin only a little.','Place a rolled cloth between chin and chest.'],['Pushing the head forward','Holding the breath'],
 ['siddha','siddha-chin'],[('Sit tall, hands on your knees.',4,'siddha')],[],['Raise your head, and rest.'],br=3,
 loop=[('Breathe in, and lift your chest',4,{**I_,'pose':'siddha'}),('Breathe out, and lower your chin',5,{**O_,'pose':'siddha-chin'}),('Breathe quietly',9,{'breath':'easy','pose':'siddha-chin'}),('Breathe in, and raise your head',5,{**I_,'pose':'siddha'}),('Breathe out, and rest',5,{**O_,'pose':'siddha'})],yaw=.5,ben=['Teaches a long neck and a lifted chest'],pr=['jalandhara-bandha','hp-mula-bandha','hp-uddiyana-bandha'],lessons=['hatha-pradipika-3-2'],spoken='Leave this out with neck problems, during pregnancy, or with high blood pressure, unless your doctor agrees.',quiz='hatha')
p('mula-bandha','Root Lock of the Text','Mūla Bandha','मूलबन्ध','MOO-la BUN-dha',M,i,5,['3.61','3.62','3.63','3.64','3.65'],
 'A light lift at the pelvic floor with the breath out, and a full release with the breath in.',
 '''The heel presses the pelvic floor and the yogin draws *apāna*, the breath that moves down, upwards. When *apāna* meets *prāṇa* in the region of the fire, the text says, the inner heat grows and the sleeping Kuṇḍalinī wakes. Even an old person becomes young.

In plain words this is a gentle contraction of the pelvic floor. Letting go is half of the practice.''',
 'Seated on a cushion, or lying on the back with the knees bent.',
 ['Sit comfortably and relax the belly.','Breathe in and let the pelvic floor widen.','Breathe out and lift it lightly, at about a third of your strength.','Breathe in and let it go completely.','Repeat eight times, then rest.'],
 'Lift on the breath out, release on the breath in. Never hold the breath.',['Buttocks, thighs and jaw stay soft','The movement is small and inside'],
 ['With pelvic pain or a tense pelvic floor, practise only the release, and ask a pelvic health physiotherapist.','No strong contraction during pregnancy.'],['Lie on your back with the knees bent.','Practise only the release.'],['Gripping the buttocks','Forgetting to let go'],
 ['siddha'],[('Sit comfortably. Let your belly be soft.',5,'siddha')],[],['Let everything go, and rest.'],br=8,
 loop=[('Breathe in, and let go',5,I_),('Breathe out, and lift gently',5,O_)],strength=.8,ben=['Awareness of the pelvic floor'],pr=['mula-bandha','hp-siddhasana'],lessons=['hatha-pradipika-3-2','five-vayus'],spoken='With pelvic pain, practise only the letting go. Nothing here should be strong.',quiz='hatha')
p('uddiyana-bandha','Flying Up, gently','Uḍḍīyāna Bandha','उड्डीयानबन्ध','ood-dee-YAA-na BUN-dha',M,i,5,['3.55','3.56','3.57','3.58','3.59','3.60'],
 'The belly draws back towards the spine with the breath out. A gentle first form of the lock that the text calls the best.',
 '''*Uḍḍīyāna* means flying up. The part of the belly above and below the navel is drawn back towards the spine, and *prāṇa*, the great bird, flies up through the middle channel. The text calls this lock a lion that defeats the elephant of death, and the best of the three.

The classical form is done on empty lungs with the breath stopped. We teach only its beginning: the belly follows the breath out, and the breath in follows at once.''',
 'Standing, knees soft.',
 ['Practise on an empty stomach.','Stand with the feet apart, bend the knees a little, and place the hands on the thighs.','Breathe in and let the belly be soft.','Breathe out slowly through the nose and let the belly draw back towards the spine.','When the breath out is finished, let the belly go and breathe in at once.','Repeat six times, then stand up and rest.'],
 'The breath never stops. If the next breath in is a gasp, you waited too long.',['The hands carry the weight of the upper body','The back is softly rounded'],
 ['Do not practise this during pregnancy, or with high blood pressure, heart disease, glaucoma, an ulcer, a hernia, or after recent surgery.'],['Practise on hands and knees.','Practise lying down, with a hand on the belly.'],['Holding the breath','Practising after a meal'],
 ['udd-1','udd'],[('Stand with your feet apart.',3,'udd-1'),('Bend your knees, and place your hands on your thighs.',5,'udd')],[],['Stand up slowly, and rest.'],br=5,
 loop=[('Breathe in, belly soft',4,I_),('Breathe out, and draw your belly in',6,O_)],strength=1.2,yaw=.7,ben=['Trains the deep muscles of the belly'],pr=['uddiyana-bandha','hp-mula-bandha'],lessons=['hatha-pradipika-3-2'],spoken='Leave this out during pregnancy, or with high blood pressure, heart disease, glaucoma, an ulcer or a hernia.',quiz='hatha')
p('viparita-karani','Reversed Posture','Viparīta Karaṇī','विपरीतकरणी','vi-pa-REE-ta KA-ra-nee',M,i,5,['3.77','3.78','3.79','3.80','3.81','3.82'],
 'Head low, hips supported, legs up. The sun of the belly above, the moon of the head below.',
 '''The text pictures a moon in the head that gives nectar, and a sun at the navel that burns it. This is why the body grows old. Turn the body round, so that the navel is higher than the palate, and the two change places. Then the loss stops.

The author advises a short stay on the first day, and a little more every day. He also warns that this posture increases hunger, and that someone who eats too little will be burnt by the fire. He adds that wrinkles and grey hair vanish after six months. That promise belongs to the text.''',
 'Lying on the back.',
 ['Lie on the back, arms beside the body.','Draw the knees in and stretch the legs up.','Press the arms down and lift the hips. Support them with the hands, elbows on the floor.','Let the legs lean slightly towards the head. The weight rests on the elbows and shoulders, never on the neck.','Stay for a few quiet breaths. Do not turn the head.','Lower the back slowly, then the legs. Lie still for a minute.'],
 'Quiet, through the nose.',['The chest is not pressed to the chin, as it is in the shoulder stand','The neck is free','The legs are light'],
 ['Do not practise this with glaucoma or other eye disease, high blood pressure, heart disease, neck problems or during pregnancy.'],['Lie with the legs up against a wall. This is enough for most people.','Place a firm cushion under the hips.'],['Rolling up onto the neck','Turning the head to look around'],
 ['lie','viparita-1','viparita'],[('Lie on your back, arms beside you.',4,'lie'),('Draw your knees in, and stretch your legs up.',6,'viparita-1'),('Stay like this, or lift your hips and support them with your hands.',7,'viparita')],
 ['Keep your neck still and free.','Breathe quietly.'],['Lower your back slowly, and then your legs.','Lie still for a moment.'],br=8,yaw=1.0,ben=['Rests the legs','Traditionally said to preserve the nectar of the moon'],pr=['hp-savasana','ast-salamba-sarvangasana'],lessons=['hatha-pradipika-3-2'],spoken='Leave this out with eye disease, high blood pressure, heart disease, neck problems or during pregnancy. Do not turn your head.')
p('shambhavi','Gaze Within','Śāmbhavī Mudrā','शाम्भवीमुद्रा','SHAAM-bha-vee MU-draa',M,b,8,['4.35','4.36','4.37'],
 'The attention rests inside while the eyes seem to look outside.',
 '''Chapter four praises *śāmbhavī* above all scriptures. The attention is within, the eyes are open and do not blink, and yet nothing outside is really seen. The mind and the breath dissolve in what is attended to.

You may know a version in which the eyes are turned up strongly to the eyebrows. These verses do not ask for that, and it can strain the eyes. A soft, half-open gaze is enough.''',
 'Seated on a cushion or a chair.',
 ['Sit upright and still.','Let the eyelids sink until the eyes are half open.','Rest the gaze softly on the floor in front of you, without looking at anything.','Turn the attention inside, to the chest or to the space between the eyebrows.','Blink when you need to.','When you notice that you are looking again, soften and turn inward. Close the eyes at the end.'],
 'Leave it alone. It often becomes very small.',['The eyes are soft','The face is without expression','The back is straight'],
 ['Do not strain or roll the eyes. Close them if they hurt or burn.','If sitting in silence makes you anxious, look around the room and stop.'],['Practise with closed eyes.','Look at a plain wall.'],['Staring','Turning the eyes up with force'],
 ['siddha'],[('Sit upright and still.',4,'siddha'),('Let your eyes be half open, and very soft.',5,None),('Turn your attention inside, to your heart.',5,None)],
 ['The eyes are open, the attention is within.','Nothing needs to be seen.','Soften your eyes.','When you wander, turn inward again.'],['Close your eyes for a moment.','Move your fingers, and look around you.'],br=30,ben=['Trains quiet, inward attention'],pr=['trataka','hp-nada'],lessons=['hatha-pradipika-4-29','hatha-pradipika-4-5'])
p('nada','Listening to the Inner Sound','Nādānusandhāna','नादानुसन्धान','naa-daa-nu-sun-DHAA-na',M,b,10,['4.65','4.66','4.67','4.68','4.82','4.83','4.84','4.85','4.86','4.89','4.90'],
 'Sit, become silent, and listen. The author’s own first choice among the many ways to stillness.',
 '''Śiva taught a great number of ways to dissolution, says the author, and he values one of them most: attention to the inner sound, *nāda*. It suits even those who cannot follow learned teaching.

At first the sounds are loud, like the ocean, thunder and drums. Later they are fine, like a flute, a lute and bees. The mind follows from the coarse to the fine, drinks the sound as a bee drinks nectar, and forgets the scent. In the text the ears, eyes, nose and mouth are closed with the fingers. We do not do this. Simply listen.''',
 'Seated in a quiet place.',
 ['Sit comfortably and close the eyes.','Hum on the breath out three times.','Stop, and listen to what is left when the hum has gone.','Notice sounds far away, then near, then inside the body.','Choose the finest sound you can hear, or the silence itself.','Rest with it. When you drift, begin again with listening.'],
 'Natural. After the hum let it go.',['Seat stable, spine upright','Jaw and tongue at rest'],
 ['Do not press on the ears. If you have a constant ringing in your ears, have it checked, and choose another practice if listening to it upsets you.'],['Listen to the sounds of the room.','Listen to soft, continuous music.'],['Waiting for something special','Pressing the ears shut'],
 ['siddha'],[('Sit comfortably, and close your eyes.',5,'siddha'),('Breathe in. Hum softly as you breathe out.',9,None),('Once more. Breathe in, and hum.',10,None),('And now be silent. Listen to what remains.',6,None)],
 ['Listen to sounds far away.','Listen to sounds near you.','Listen to the quiet inside your body.','Rest with the finest sound that you can hear.','If you drift away, listen again.'],['Let your breath deepen.','Open your eyes when you are ready.'],br=30,ben=['Trains sustained, gentle attention'],pr=['hp-bhramari','hp-shambhavi','breath-awareness'],lessons=['hatha-pradipika-4-66'])
print(N[0])
