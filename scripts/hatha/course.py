"""Writes the complete Hatha Yoga Pradipika course: lessons, chapter tests, final exam and the course page. All explanations are our own words.
Run from the repository: python3 scripts/hatha/course.py"""
import yaml,re,glob,os
L_='src/content/lessons/en/';Q_='src/content/quizzes/en/';MOD={1:[],2:[],3:[],4:[],5:[]};N=[0]
REF=[dict(text='Pancham Sinh (trans.), The Hatha Yoga Pradipika. Allahabad: Panini Office, 1914. Public domain.'),dict(text='James Mallinson & Mark Singleton, Roots of Yoga. Penguin Classics, 2017.'),dict(text='Swami Muktibodhananda, Hatha Yoga Pradipika. Munger: Bihar School of Yoga. For further study.')]
link=lambda t:re.sub(r'\[(\d)\.(\d+)(?:-(\d+))?\]',lambda m:f"[{m[1]}.{m[2]}{'–'+m[1]+'.'+m[3] if m[3] else ''}](/knowledge/hatha-pradipika/chapter-{m[1]}/#v{m[2]})",t)
for f in glob.glob(L_+'hyp-*.md')+glob.glob(Q_+'hyp-*.md'): os.remove(f)
def lesson(mod,slug,title,ch,rng,mins,summary,obj,body,practical=None,example=None,practices=(),lessons=(),diagram=None,then=()):
  N[0]+=1;d=dict(title=title,subject='hatha-pradipika',type='article',order=300+N[0],level='beginner' if mod<3 else 'intermediate',minutes=mins,summary=summary,objectives=obj,practices=list(practices),lessons=list(lessons),references=REF,quiz=f'hyp-test-{mod}',draft=False)
  if ch: d['chapter']=ch
  if practical: d['practical']=practical
  if example: d['example']=example
  if diagram: d['diagram']=diagram
  if rng: body=f"*Verses for this lesson: [{ch}.{rng[0]}-{rng[1]}]. Read them in the complete text first, and then come back.*\n\n"+body.strip()
  open(L_+'hyp-'+slug+'.md','w').write('---\n'+yaml.safe_dump(d,allow_unicode=True,sort_keys=False,width=4000)+'---\n\n'+link(body.strip())+'\n')
  MOD[mod].append(dict(kind='lesson',ref='hyp-'+slug));MOD[mod]+=[dict(kind=k,ref=r) for k,r in then]
P=lambda *s:[('practice','hp-'+x) for x in s]
# ================================================================= 1 introduction
lesson(1,'the-text','What this text is',None,None,6,'A handbook in verse from the fifteenth century, in four chapters, for people who practise.',['Say what the title means','Name the four chapters in order'],'''
*Haṭha* means force or persistence. *Pradīpikā* means a small lamp, something that gives light. The title promises to light up haṭha yoga.

The work was composed in Sanskrit verse by Svātmārāma, probably in the fifteenth century. Scholars have shown that he collected many of his verses from older haṭha works and put them in order. That was a normal and respected way to write. His own achievement is the arrangement: he turned scattered teachings into one path.

## Four chapters, one path

1. **Āsana.** A place, a way of living, fifteen postures, and food.
2. **Prāṇāyāma.** Cleaning the channels, six cleansing acts, eight ways of holding the breath.
3. **Mudrā.** Ten seals that wake and guide the inner power.
4. **Samādhi.** Stillness of mind, above all through listening to the inner sound.

Each chapter prepares the next one. Posture steadies the body, breath steadies the mind, the seals gather what has become steady, and the last chapter lets it dissolve.

## What it is not

It is not a book of exercises for health, although it speaks about health. It is not a philosophy in the manner of the *Yoga Sūtras*. And it was not written for beginners who study alone. Again and again it says: as taught by the teacher.

Several numberings of the verses exist. This site follows an electronic text with 392 verses. In chapter 1 many printed books are two verses behind it from verse 17 on. If your book gives another number, look for the same content near it.
''','Look through the headings of the four chapters before you go on. Write down one thing you expect to find, and one thing you hope not to find.',lessons=['classical-texts-map'])
lesson(1,'lineage','The line of teachers',1,(1,9),6,'Śiva, Matsyendra, Gorakṣa and a long list of masters. Why does a handbook begin with names?',['Explain who Ādinātha, Matsyendra and Gorakṣa are in the tradition','Say what a list of teachers does for a text'],'''
The first verse bows to Ādinātha, the first lord, who is Śiva [1.1]. He taught the knowledge of haṭha yoga, which shines like a staircase for the one who wants to climb to the height of rāja yoga.

Then the author names himself [1.2] and gives his reason for writing. People wander in the darkness of many opinions and do not know rāja yoga. Out of compassion he holds up a lamp [1.3].

## The Nāthas

Matsyendra and Gorakṣa knew this science, and by their grace Svātmārāma knows it too [1.4]. Both are founding figures of the Nāthas, a tradition of ascetics and householders devoted to Śiva. What we know about their lives is mostly legend. One story tells that Matsyendra lay in the belly of a fish and overheard Śiva teaching yoga to the goddess. His name means lord of the fish.

A list of more than thirty masters follows [1.5-8]. They broke the rod of death, says the text, and wander through the universe [1.9].

## Why the names matter

The list says three things at once. The teaching is old. It passed from person to person. And the author does not claim to have invented it. In a tradition where a book was only half of the teaching, this was like showing your papers.

A modern reader may also notice what the list does not prove. A long line of names is not evidence that every claim in the book is true.
''','Think of your own teachers, in yoga or elsewhere. Who taught them? Say their names once before you practise today.','A family recipe works in the same way: you trust it because you know whose hands it came through, and still you taste it yourself.',['hp-matsyendrasana'])
lesson(1,'staircase','Haṭha and rāja: the staircase',2,(75,77),6,'Why the author says that haṭha without rāja is wasted work, and rāja without haṭha does not succeed.',['Explain the picture of the staircase','Describe how the two yogas need each other'],'''
In this book *rāja yoga* means the goal, a mind that has become completely still. It is one of many names for *samādhi*, as chapter 4 will show. *Haṭha yoga* is the work with body and breath that leads there.

The author repeats the relation at the beginning, in the middle and at the end. Haṭha is the staircase [1.1]. Without haṭha there is no success in rāja yoga, and without rāja yoga none in haṭha, so practise both until you arrive [2.76]. And the sharpest line stands in the last chapter: those who know only haṭha and not rāja yoga work hard and harvest nothing [4.79].

## What this means for practice

A posture, a breath or a seal is never the end in this text. It is always asked: does it make you steadier? If a practice makes you proud, restless or ill, it has stopped being a staircase.

The opposite mistake is mentioned as well. Someone who wants stillness and skips the body and the breath usually meets a restless mind and nothing to hold on to.

## A word of caution

Later writers often mix this *rāja yoga* with the eight limbs of Patañjali. The two are related, but Svātmārāma does not use eight limbs. He has four chapters, and he goes his own way.
''','At the end of your next practice sit for two minutes and do nothing. That is where the staircase leads.','Tuning an instrument is not yet music. But nobody plays well on an instrument that was never tuned.',lessons=['hatha-pradipika-4-29','yoga-sutra-1-2'])
lesson(1,'how-to-study','How to study it safely',None,None,7,'Secrecy, large promises, dangerous practices: how to read such a text with respect and with open eyes.',['Tell tradition, practice and evidence apart','Know which practices you will meet only as theory'],'''
## Three questions for every verse

1. **What does it say?** Stay with the words of the verse and the translation.
2. **What did it mean to them?** The author speaks of channels, knots, nectar and Kuṇḍalinī. These belong to a map of the body that was used in practice. They are not anatomy.
3. **What do I do with it?** This is a separate decision. You can understand a verse fully and still not practise it.

## Large promises

Many verses promise that a practice destroys all diseases, old age and even death. Praise like this has a name in Indian literature, *phalaśruti*, the telling of the fruits. It shows how much a practice was valued. It is not a medical statement, and on this site we never use it as one. If you are ill, see a doctor.

## Secrecy

The author asks that the teaching be kept hidden: hidden it is strong, revealed it loses its strength [1.11]. There was a practical reason. Several techniques are dangerous without a teacher. Today everything is printed, and so the responsibility has moved to the reader.

## What we teach, and what we only explain

You will practise gentle forms of the postures, the breath and some of the seals. **We leave out every retention of the breath.** Some practices appear only as theory, without instructions: swallowing cloth, enemas and the thread through the nose, the breath that leads to fainting, cutting the tongue, and sexual techniques.

Please leave out anything that a doctor has forbidden, and read the precautions on each practice page.
''','Take one sentence of praise from the text and write it in three ways: what it says, what it meant to them, and what you would tell a friend.',lessons=['practising-safely','classical-texts-map'],practices=['hp-savasana'],then=P('savasana'))
# ================================================================= 2 chapter 1
lesson(2,'place','A place to practise',1,(10,14),6,'A small, clean, quiet room in a peaceful country. The first practical advice of the book.',['List what the text asks of a place','Set up your own place in ten minutes'],'''
Haṭha yoga is a sheltering house for those who are burnt by the heats of life, and the tortoise that carries all who practise yoga [1.10]. In Indian stories a tortoise holds up the world. Both pictures say the same: this practice is meant to protect and to carry.

Then the author becomes very concrete. The student should live in a well-governed, lawful land where food is easy to get and nobody disturbs him. He practises in a small room, free from rocks, fire and water [1.12].

The room has a small door and no holes. It is neither too high nor too low. The floor is smooth and clean, without insects. Outside there is a pavilion, a raised seat, a well and a wall [1.13].

In such a room, free from all worries, he practises in the way his teacher has shown [1.14].

## What stays true

The cow dung on the floor was the clean surface of its time. What stays is the intention behind each detail:

- **peaceful surroundings**, so that you need not be on guard
- **small and simple**, so that nothing calls for attention
- **clean**, because you will lie on that floor
- **no hazard nearby**, because your eyes will be closed
- **no worry about the next meal**, because an anxious mind does not settle

Notice also the political remark. The author knows that a person can practise in peace only where there is peace.
''','Choose one corner at home. Take away everything that does not belong to practice, clean the floor, and put your mat and cushion there. Leave them there for a week.','You read better in a tidy room. The room does not read for you, but it stops interrupting.',lessons=['hatha-pradipika-1-15'])
lesson(2,'hinder-help','Six that hinder, six that help',1,(15,16),6,'Two verses that every student can use as a check once a week.',['Name the six hindrances and the six helps','Use them to look honestly at your own week'],'''
Yoga is lost through six things [1.15]: eating too much, exhausting yourself, talking too much, clinging to rules, mixing with too many people, and restlessness.

Yoga succeeds through six others [1.16]: enthusiasm, courage, steadiness, true knowledge, resolve, and stepping back from company.

## Two that surprise people

**Exhausting yourself.** The word *haṭha* is often translated as force, and yet over-exertion is on the list of what destroys yoga. The author asks for persistence, not for violence.

**Clinging to rules.** The Sanskrit *niyamāgraha* can be read in two ways: holding on to rules too tightly, or not holding on to the right ones. The 1914 translation explains it as rigid habits such as cold baths at dawn and strange diets. The reading “too tightly” fits the tone of the chapter well.

## Company

The advice to avoid people was given to someone who had left ordinary life. If you have a family, a job and friends, read it as a question: which company leaves you scattered, and which leaves you collected?

The second list begins with *utsāha*, enthusiasm. The author does not start with discipline. He starts with joy in the thing itself.
''','Draw six lines for the hindrances and six for the helps. Give each a number from 0 to 5 for the last seven days. Choose one to work with this week.','Someone who talks about a new habit all day often has no strength left to do it.',lessons=['hatha-pradipika-1-15','hatha-pradipika-1-16','yoga-sutra-1-14'])
lesson(2,'conduct','Ten restraints and ten observances',1,(17,18),6,'The ground of conduct on which the practice stands, and how the list differs from Patañjali’s.',['Name some of the ten restraints and ten observances','Compare them with the five and five of the Yoga Sūtras'],'''
**The ten restraints** (*yama*) are: not harming, truth, not stealing, chastity, patience, firmness, compassion, honesty, measured eating and cleanliness [1.17].

**The ten observances** (*niyama*) are: discipline, contentment, trust, giving, worship, listening to the teachings, modesty, a clear mind, repetition of mantra, and offering [1.18].

These two verses are missing in some manuscripts, and many printed books put them in brackets or number them differently. They may have been added later. That is why the numbers of the following verses differ between editions.

## Compared with Patañjali

The *Yoga Sūtras* give five and five. The first four restraints are the same in both. Here the list is longer and warmer: patience, compassion and giving are named one by one. *Measured eating* stands among the restraints, and it is so important to the author that he calls it the first of them [1.40].

## Where is the exam?

The text does not say that you must master the twenty before you begin. It places them at the door. Practice will show you where you stand with them, usually sooner than you like.
''','Pick one restraint and one observance. Keep them in mind for a week, without telling anyone.','Patience is easy on the mat. The queue at the shop is the better test.',lessons=['yama-niyama','mitahara'])
lesson(2,'fifteen-postures','Why posture, and the first eleven',1,(19,34),8,'Steadiness, health and lightness: the purpose of āsana, and the postures from Svastika to Śava.',['Give the three fruits of posture that the text names','Recognise the first eleven postures from their descriptions'],'''
Posture comes first because it is the first part of haṭha yoga. It gives steadiness, freedom from illness and lightness of the limbs [1.19]. This is a modest list compared with what follows, and you can check it for yourself.

The author will describe postures that were accepted by sages such as Vasiṣṭha and by yogins such as Matsyendra [1.20]. So he draws on two worlds, that of the Vedic householder sages and that of the haṭha ascetics.

## The first eleven

| Posture | In a few words | Verse |
|---|---|---|
| Svastikāsana | soles between thighs and calves, upright | [1.21] |
| Gomukhāsana | ankles beside the opposite hips | [1.22] |
| Vīrāsana | one foot on the opposite thigh, the other under the thigh | [1.23] |
| Kūrmāsana | seated on the heels, ankles in opposite directions | [1.24] |
| Kukkuṭāsana | lotus, hands through the legs, lifted | [1.25] |
| Uttāna Kūrmāsana | the same bond, lying on the back | [1.26] |
| Dhanurāsana | feet drawn towards the ears like a bow | [1.27] |
| Matsyendrāsana | the deep seated twist | [1.28] |
| Paścimottānāsana | legs like a stick, forehead to the knees | [1.30] |
| Mayūrāsana | balanced on the elbows like a peacock | [1.32] |
| Śavāsana | lying like a corpse | [1.34] |

## What you may notice

Most of them are seats. There are no standing postures at all. This does not mean that standing postures are wrong. It shows that the author needs posture for something particular: for sitting still while the breath is worked with.

Several names mean something else today. Vīrāsana, Kūrmāsana and Gomukhāsana are good examples. Read the verse, not only the name.
''','Practise the guided session of this chapter once slowly. After it, sit for a minute and ask: am I steadier? Lighter?',None,['hp-svastikasana','hp-gomukhasana','hp-virasana','hp-kurmasana','hp-paschimottanasana'],['hatha-pradipika-1-17'],then=P('svastikasana','gomukhasana','virasana','kurmasana','kukkutasana','uttana-kurmasana','dhanurasana','matsyendrasana','paschimottanasana','mayurasana'))
lesson(2,'four-seats','The four chief seats',1,(35,57),8,'Siddhāsana, Padmāsana, Siṃhāsana and Bhadrāsana, and why one of them is praised so highly.',['Tell the four seats apart','Explain what siddhāsana is said to make possible'],'''
Śiva taught eighty-four postures. Four of them are the essence [1.35]: Siddha, Padma, Siṃha and Bhadra. And of these the comfortable Siddhāsana should always be chosen [1.36].

## Siddhāsana

One heel presses the pelvic floor, the other is placed above it. The body is straight, the senses are held, and the gaze is steady between the eyebrows [1.37]. The author repeats a second version [1.38] and three other names for it [1.39].

Then comes a chain of praise. What measured eating is among the restraints and non-harming among the observances, Siddhāsana is among the postures [1.40]. It cleans the 72,000 channels [1.41]. When it is mastered, the three *bandhas* arise by themselves [1.44]. The section ends in a line that is easy to remember: there is no posture like Siddha, no retention like *kevala*, no seal like *khecarī*, and no dissolution like the inner sound [1.45].

That one line is a summary of the whole book, one item for each chapter.

## Padmāsana

Two forms are given. In the first the hands cross behind the back and hold the toes [1.46]. In the second the hands lie in the lap and the gaze rests at the nose tip [1.47-48]. The author says openly that it is hard for ordinary people [1.49].

## Siṃhāsana and Bhadrāsana

The lion sits on crossed ankles with spread fingers, open mouth, and eyes on the nose tip [1.52-53]. It joins the three *bandhas* [1.54]. The gracious seat brings the feet together and is held firmly with the hands [1.55]. Some call it Gorakṣāsana [1.56].

## What a chief seat is for

All four close the base of the body and set the spine upright. They are seats for long practice. If none of them suits your knees and hips, a chair with both feet on the floor does the same work.
''','Try each of the four for one minute. Then sit in the one that you forget most easily. That is your seat for now.','A good chair is one you do not notice.',['hp-siddhasana','hp-padmasana','hp-simhasana','hp-bhadrasana'],['hatha-pradipika-1-17'],then=P('siddhasana','padmasana','simhasana','bhadrasana'))
lesson(2,'food-and-effort','Food, and who can succeed',1,(58,70),7,'Three quarters full, sweet and fresh. And why neither age nor dress decides.',['Explain what measured eating means here','Say what the text names as the only cause of success'],'''
First the author gives the order of practice: posture, the various retentions, the seals, and then listening to the inner sound [1.58]. Someone who eats with measure, lets go and is devoted to yoga is said to succeed in about a year [1.59].

## Measured eating

*Mitāhāra* is pleasant, sweet food, one quarter of the stomach left empty, eaten as an offering [1.60]. This is the principle. After it come lists.

**To avoid** [1.61-62]: bitter, sour, sharp, salty and heating food, oil, alcohol, fish and meat, reheated and dry food. Garlic is on the list too.

**Good** [1.65-66]: wheat, rice, barley, milk, ghee, sugar, honey, dried ginger, some vegetables, mung beans and pure water. The food should nourish, taste good and suit the person.

These lists come from the climate, the kitchen and the medicine of their time and place. Take the principle seriously and the lists lightly. If you have diabetes, an allergy or an eating disorder, your doctor’s advice comes first.

In early practice one should also keep away from fire, from sexual contact and from long journeys [1.63], and from bad company, dawn baths and fasting [1.64]. The verse in Sanskrit speaks to a man who has left home. It speaks about women as a distraction. We name this because it belongs to the text, and we do not teach it.

## Who can succeed

Young, old, very old, sick or weak: everyone who practises without laziness succeeds [1.67]. Success comes to the one who does the work. Reading about it is not enough [1.68]. Wearing the robe and telling stories about yoga are not the cause. Doing is the only cause, *this is true, there is no doubt* [1.69].

The chapter closes: postures, retentions and seals are to be practised until the fruit, rāja yoga, has come [1.70].
''','For one week stop eating when you could still eat a little more. Observe your practice on the next morning.','The last quarter of the plate is usually eaten by habit and not by hunger.',lessons=['mitahara'],then=[('sequence','hatha-pradipika-postures')])
# ================================================================= 3 chapter 2
lesson(3,'breath-and-mind','When the breath moves, the mind moves',2,(1,6),6,'The key sentence of chapter 2, and why the channels must be clean first.',['Explain the link between breath and mind in the text','Say why breathing practice begins with cleaning'],'''
When posture has become firm, the yogin who has mastered himself, and eats what is good and measured, should practise prāṇāyāma in the way his teacher showed [2.1]. Three conditions stand before the first breath.

Then comes the most quoted verse of the book: when the breath moves, the mind moves. When the breath is still, the mind is still, and the yogin becomes steady like a post [2.2].

As long as breath is in the body there is life. Its departure is death [2.3]. In an age without instruments, breath was the visible sign of life itself.

## The problem

The breath does not enter the middle channel, because the channels are full of impurities [2.4]. When they are clean, the yogin is able to hold *prāṇa* [2.5]. So prāṇāyāma is done every day with a clear, quiet mind, *sāttvikī buddhi*, until the impurities in suṣumṇā dissolve [2.6].

You will not find these channels in an anatomy book. Read them as the map with which the practitioners worked.

## The part you can test

Try it. Think of something that upsets you and notice your breath. Then breathe out slowly six or seven times and notice your thoughts. Research on slow breathing reports calming effects for many people, though the studies are often small. The verse goes much further than this, but it begins at the same place.
''','Three times today stop and look at your breath before you change it. Note one word for the breath and one for the mind.','Before a difficult call many people take one deep breath without having been taught.',['hp-siddhasana','diaphragmatic-breathing'],['hatha-pradipika-2-2','nadis','slow-breathing-nervous-system'])
lesson(3,'alternate-breath','Cleaning the channels',2,(7,14),7,'In by the moon, out by the sun. The practice that opens prāṇāyāma, and its three stages.',['Describe one full round','Explain what the text asks for and what we leave out'],'''
The yogin sits in lotus, fills with the breath through the moon, holds as he is able, and lets it out through the sun [2.7]. Then he draws in through the sun, fills the belly slowly, holds, and lets it out through the moon [2.8]. The rule is simple: breathe in where you have just breathed out [2.9].

*Moon* is iḍā, the left nostril. *Sun* is piṅgalā, the right one. After three months of this, the text says, the channels are clean [2.10].

## The old programme

Four times a day, at dawn, midday, evening and midnight, the retentions are raised little by little to eighty [2.11]. Three stages follow: sweat at the lowest, trembling in the middle, and at the highest the breath reaches its place [2.12]. The sweat is rubbed into the body, which makes it firm and light [2.13]. In the beginning, food with milk and ghee is recommended [2.14].

This programme was for someone who did nothing else, lived beside a teacher and was watched every day. Sweat and trembling are described as stages. For you they are signs to stop.

## What remains

Without the retention you keep the essential parts: the change of sides, the slow breath out, and an attention that has to stay awake in order not to lose the order.
''','Do eight rounds a day for a week, at the same time each day. Do not lengthen anything.',None,['hp-nadi-shodhana'],['nadis','hatha-pradipika-2-15'],diagram='nostrils',then=P('nadi-shodhana'))
lesson(3,'warning','Like taming a lion',2,(15,20),6,'The clearest warning in the book: haste harms. And the signs of a good practice.',['Explain the picture of lion, elephant and tiger','List signs of good and of wrong practice'],'''
A lion, an elephant or a tiger is tamed slowly, slowly. In the same way the breath is brought under control. Otherwise it kills the one who practises [2.15].

The author means it. Practised well, prāṇāyāma ends all diseases. Practised wrongly, it brings all diseases [2.16]. Then he lists them: hiccups, asthma, cough, pains in the head, ears and eyes [2.17]. So let the breath out with skill, fill with skill, and hold with skill [2.18].

## Signs of good practice

When the channels are clean there are outer signs: the body becomes slender and bright [2.19]. The breath can be held as wished, digestion is strong, the inner sound can be heard, and one is healthy [2.20].

## In our words

Take these as signs to **stop, and to breathe normally**:

- dizziness, tingling, pressure in the head
- a gasp after a breath
- a racing heart, fear or irritation
- a headache after practice

Take these as signs that the measure is right:

- the last breath is as calm as the first
- you could continue, but you do not need to
- you are friendlier afterwards

If such complaints continue, leave breathing practice and speak with a doctor.
''','Make your breathing practice this week shorter than you want. End while it is still easy.','Weights, languages, instruments: injuries and frustration come from the jump, not from the step.',lessons=['hatha-pradipika-2-15','practising-safely'],practices=['hp-nadi-shodhana'])
lesson(3,'six-acts','The six cleansing acts',2,(21,38),8,'Dhauti, basti, neti, trāṭaka, nauli and kapālabhāti: what they are, and who the text gives them to.',['Name the six acts','Say for whom the text prescribes them and which one we teach'],'''
Who has too much fat or phlegm should first do the six acts. Others should not, because their humours are balanced [2.21]. This sentence is often forgotten. The cleansings were a treatment for some people and not a duty for all.

## The six [2.22]

- **Dhauti** [2.24-25]: a long strip of wet cloth is swallowed slowly and drawn out again.
- **Basti** [2.26-28]: water is drawn into the bowel while squatting in a river.
- **Neti** [2.29-30]: a soft thread is led through the nose and out of the mouth.
- **Trāṭaka** [2.31-32]: a steady gaze at a small mark until tears come.
- **Nauli** [2.33-34]: the belly is turned like a whirlpool with lowered shoulders.
- **Kapālabhāti** [2.35]: quick breaths in and out, like a blacksmith’s bellows.

A seventh, *gajakaraṇī*, empties the stomach at will [2.38].

## What we do with them

We explain dhauti, basti and thread neti and give no instructions. Swallowed cloth can choke or injure. Thread can hurt the nose, and unclean water in the nose has caused deadly infections. Nauli needs a teacher in the room. Forced vomiting is harmful.

What you can practise is a gentle kapālabhāti, and trāṭaka with soft eyes, without waiting for tears.

## A second opinion inside the text

The author records that some teachers did not accept the six acts at all. They held that prāṇāyāma alone dries up all impurities [2.37]. He lets this view stand beside his own. A text that quotes its critics deserves a careful reader.
''','Practise three short rounds of gentle kapālabhāti, if none of the precautions apply to you. If one does, do the soft gaze instead.',None,['hp-kapalabhati','trataka'],['practising-safely'],then=P('kapalabhati')+[('practice','trataka')])
lesson(3,'middle-path','Breath in the middle, and the three locks',2,(39,47),6,'How the text connects breath, gaze and a mind without thoughts, and where the locks belong.',['Explain manonmanī in simple words','Place the three bandhas in a classical breath'],'''
Even Brahmā and the gods practise prāṇāyāma, out of fear of death [2.39]. As long as the breath is held, the mind is calm and the gaze rests between the eyebrows, there is no reason to fear time [2.40].

When the channels have been cleaned by regular restraint of the breath, the breath breaks open the mouth of suṣumṇā and enters with ease [2.41]. When it moves in the middle, the mind becomes steady. This well-settled state is called *manonmanī* [2.42]. To reach it, those who know practise the various *kumbhakas* [2.43].

## Where the locks belong

Now the author explains how a complete breath is built [2.45-46]:

1. At the end of the breath in: **jālandhara**, the chin to the chest.
2. At the end of the hold, as the breath goes out: **uḍḍīyāna**, the belly back.
3. From below: **mūla**, the pelvic floor.

With all three, the breath goes into the middle channel. *Apāna* is raised, *prāṇa* is led down from the throat, and the yogin becomes like a sixteen-year-old [2.47].

We tell you this so that you understand the design. The three locks were made for held breath. Because we do not hold the breath, we teach them one by one, lightly, as separate exercises in module four.
''','Draw a simple outline of a seated body and mark the three places: throat, belly, pelvic floor. You will need it in module four.',lessons=['five-vayus','breathing-mechanics'])
lesson(3,'eight-kumbhakas','The eight kumbhakas',2,(48,70),9,'From piercing the sun to floating on water: eight ways to breathe and hold.',['Tell the eight kumbhakas apart','Know which six you can practise here in a gentle form'],'''
*Kumbhaka* means pot, and then the breath held in the body like water in a pot. There are eight [2.44]. The names describe how the air goes in or out.

| Name | How the air moves | Here |
|---|---|---|
| Sūryabheda [2.48-50] | in on the right, out on the left | practised |
| Ujjāyī [2.51-53] | in with a sound from throat to heart, out on the left | practised |
| Sītkārī [2.54-56] | in through the mouth with a hiss, out through the nose | practised |
| Śītalī [2.57-58] | in through the tongue, out through the nose | practised |
| Bhastrikā [2.59-67] | in and out like bellows, then one long breath | practised, slowly |
| Bhrāmarī [2.68] | in and out with the sound of a bee | practised |
| Mūrcchā [2.69] | a firm chin lock and a slow breath out until the mind faints | theory |
| Plāvinī [2.70] | the belly filled with air until the body floats | theory |

## Warm and cool

Later teachers sort them by effect. Sūryabheda, ujjāyī and bhastrikā are called warming, sītkārī and śītalī cooling. The verses themselves speak in the language of the three humours: this one removes phlegm, that one bile.

## Why two are left out

Mūrcchā means fainting. The text calls it pleasant for the mind. Losing consciousness on purpose is dangerous, and we do not teach it. Plāvinī means swallowing air until the belly is tight, which hurts and has no use that we could recommend.

## Without the pot

If you take away the hold, are they still kumbhakas? Strictly speaking, no. You practise the ways of breathing that lead up to them. That is honest, and it is enough for a long time.
''','Try one of the six each day for six days. Note which one leaves you calm and which one leaves you awake.',None,['hp-suryabheda','hp-ujjayi','hp-sitkari','hp-sitali','hp-bhastrika','hp-bhramari'],['hatha-pradipika-2-15'],then=P('suryabheda','ujjayi','sitkari','sitali','bhastrika','bhramari'))
lesson(3,'kevala','The breath that stops by itself',2,(71,78),6,'Joined and pure retention, the goal of chapter 2, and seven signs of success.',['Explain sahita and kevala kumbhaka','List the signs that close the chapter'],'''
Prāṇāyāma has three parts: breathing out, breathing in and holding. The hold is of two kinds [2.71].

- **Sahita**, joined: it depends on a breath in or out before it.
- **Kevala**, alone: the breath rests by itself, without being filled or emptied.

One practises the joined kind until the pure one appears [2.72]. When it has come, nothing in the three worlds is hard to reach [2.73-74]. It wakes Kuṇḍalinī and clears suṣumṇā [2.75].

You may know a small relative of this. In deep quiet the breath sometimes becomes so fine that you hardly notice it, with no effort and no hunger for air. Do not try to produce it. Trying is exactly what it is free from.

At the end of the hold the mind should be made free of every support. So one arrives at rāja yoga [2.77]. The breath was the staircase, and here one steps off it.

## Seven signs [2.78]

A slender body, a bright face, the inner sound clear, shining eyes, health, mastery of the vital fluid, and a strong fire of digestion with clean channels. This is how the author recognises success in haṭha yoga.

It is worth noticing what is missing. There is nothing about how long somebody can hold the breath, and nothing about a difficult posture.
''','After your breathing practice, drop every technique for three minutes. Let the breath do what it likes.','When you stop stirring, muddy water becomes clear. You cannot stir it clear.',['breath-awareness','hp-nadi-shodhana'],['hatha-pradipika-2-76'])
# ================================================================= 4 chapter 3
lesson(4,'kundalini','Kuṇḍalinī and the ten seals',3,(1,9),7,'The sleeping power on which all yoga rests, and the ten mudrās that wake it.',['Describe the picture of Kuṇḍalinī in the text','Name the ten mudrās'],'''
As the lord of snakes carries the earth with its mountains and forests, so Kuṇḍalinī carries all the teachings of yoga [3.1]. When she wakes by the grace of the teacher, all lotuses and knots open [3.2]. The empty path becomes the royal road of the breath, the mind loses its supports, and death is cheated [3.3].

The middle channel has many names, and the author gives them at once so that nobody is confused: suṣumṇā, the void path, the opening of Brahman, the great road, the burning ground, śāmbhavī, the middle way [3.4].

So the sleeping goddess at the door of Brahman should be woken with every effort, by the practice of *mudrās* [3.5].

## The ten [3.6-7]

Mahāmudrā, mahābandha, mahāvedha, khecarī, uḍḍīyāna, mūlabandha, jālandhara, viparīta karaṇī, vajrolī and śakticālana.

*Mudrā* means seal. In classes today the word is used for hand gestures. Here it means something that involves the whole body: the body is closed at certain places so that what is inside does not escape.

They were taught by Ādinātha, are loved by all adepts, and are hard to win even for the gods [3.8]. They should be guarded like a box of jewels [3.9].

## How to speak about Kuṇḍalinī

Within the tradition she is a goddess and a power. In a physiology book she does not appear. You may use the image in your practice without having to decide. Please do not chase strong experiences. If a practice frightens you or takes away your sleep, stop it, and talk to someone you trust and to a doctor.
''','Learn the ten names in their order. Mark the four that you will practise here in a gentle form: mahāmudrā, the three bandhas count as three, and viparīta karaṇī.'.replace('Mark the four that you will practise here in a gentle form: mahāmudrā, the three bandhas count as three, and viparīta karaṇī.','Mark the five that you will practise here in a gentle form: mahāmudrā, the three bandhas and viparīta karaṇī.'),lessons=['hatha-pradipika-3-1','hatha-pradipika-3-2','cakras'])
lesson(4,'three-great','The three great ones',3,(10,31),7,'Mahāmudrā, mahābandha and mahāvedha belong together. We practise the first.',['Describe how the three build on each other','Practise mahāmudrā with free breath'],'''
## Mahāmudrā, the great seal

The left heel presses the pelvic floor, the right leg is stretched out, and both hands hold the foot firmly [3.10]. The throat is closed and the breath is kept above. As a snake struck with a stick becomes straight, so Kuṇḍalinī becomes straight at once [3.11-12]. Then the breath is let out very slowly, never fast [3.13].

One practises on the left and then on the right, and stops when both sides are equal [3.15]. This rule of balance is good advice for everything that has two sides.

The praise is enormous. No food is right or wrong any more, even poison is digested [3.16]. We report this as praise.

## Mahābandha, the great lock

The left heel stays at the pelvic floor and the right foot is laid on the left thigh [3.19]. The breath is filled, the chin is placed, and the mind rests in the middle [3.20]. An interesting remark follows: some teachers prefer to press the tongue behind the front teeth instead of closing the throat [3.22].

## Mahāvedha, the great piercing

From the great lock the yogin places his palms on the ground and gently strikes the floor with his buttocks, while the breath is held [3.26-27].

The first two are fruitless without the third, says the text, like beauty without a partner [3.25]. All three are practised eight times a day, every three hours, a little at a time [3.31].

## What we practise

The second and third live from long retention, and striking the base of the spine on the floor can hurt it. We teach them as theory. Mahāmudrā with free breath is a fine posture for everyone whose back and knees allow it.
''','Practise mahāmudrā on both sides for the same number of breaths. Compare the two sides without judging them.',None,['hp-mahamudra'],['hatha-pradipika-3-2'],then=P('mahamudra'))
lesson(4,'khecari','Khecarī, the one who moves in space',3,(32,54),6,'The most praised and the most dangerous seal. Theory only.',['Explain what khecarī means in the text','Give two reasons why we do not teach it'],'''
*Khecarī* means moving in the sky. The tongue is turned back into the hollow above the palate, and the gaze rests between the eyebrows [3.32].

Four verses then describe how the tongue is made long enough by cutting the tissue below it little by little over months [3.33-36]. On this site the translation of these verses is left out. **Do not do this.** It can cause heavy bleeding, infection, and lasting trouble with speaking and swallowing.

## Why was it valued so much?

In the subtle map a moon in the head drips nectar, *amṛta*. Normally it falls into the fire of the belly and is burnt. The tongue closes the opening above, the nectar is kept, and the body does not age [3.44-46]. Who knows khecarī is free from illness, sleep, hunger and thirst [3.39].

## Hidden language

The author plays with secret words. To eat the flesh of the cow and to drink wine sounds like a scandal. Then comes the key: *go*, cow, here means the tongue, and to eat it means to turn it back [3.47-48]. The wine is the nectar of the moon [3.49]. Anyone who reads such texts word for word can go badly wrong. This is a good example to remember.

The section ends with a fourfold line: one seed of creation, one seal, khecarī; one god who needs nothing, one state, *manonmanī* [3.54].

## A harmless trace

Resting the tip of the tongue softly behind the upper front teeth, as padmāsana is described in chapter 1, is safe and quiet. You need nothing more.
''','Read 3.47 to 3.49 slowly. Then write down what a reader without the key would have believed.','Every profession has words that mean something else to outsiders.',lessons=['cakras'])
lesson(4,'three-bandhas','The three bandhas',3,(55,76),8,'Flying up, the root and the net. The best-known part of the chapter, taught here step by step.',['Explain the name and the place of each bandha','Practise each in a light form without holding the breath'],'''
*Bandha* means binding or lock.

## Uḍḍīyāna, flying up

Because of it, *prāṇa* flies up in suṣumṇā [3.55]. The belly is drawn back above and below the navel. It is a lion that defeats the elephant of death [3.57]. It is easy when a teacher has shown it [3.58], and it is the best of all the locks [3.60].

## Mūla, the root

The heel presses the pelvic floor, the muscle there is drawn together, and *apāna* is pulled upwards [3.61]. Its nature is to go down, and now it is made to go up [3.62]. *Prāṇa* and *apāna*, sound and seed become one [3.64]. When *apāna* reaches the region of fire, the flame grows long, and the sleeping Kuṇḍalinī wakes and straightens [3.66-68].

## Jālandhara, the net

The throat is drawn together and the chin is set on the chest [3.70]. It binds the net of the channels and stops the water that runs down from the head [3.71]. The nectar does not fall into the fire, and the breath is not disturbed [3.72].

Used together, the three lead the breath into the middle channel [3.74]. The breath dissolves, and there is no death, no old age and no illness [3.75].

## In plain words

You work with three places: the pelvic floor, the deep belly and the neck. The first two help to carry the trunk. The third teaches a long neck.

The classical form joins all three while the breath is held. That raises the pressure in the chest and the belly, and for some people this is a danger. We practise them one at a time, with a small effort and with the breath flowing. Letting go is as important as lifting.
''','Practise the root lock for one week before you try the others. If you can lift and fully release without moving your face, go on.','You close a door gently when you know that the lock works.',['hp-mula-bandha','hp-jalandhara-bandha','hp-uddiyana-bandha'],['hatha-pradipika-3-2','breathing-mechanics'],diagram='canister',then=P('uddiyana-bandha','mula-bandha','jalandhara-bandha'))
lesson(4,'sun-and-moon','Turning sun and moon upside down',3,(77,82),5,'A moon in the head, a fire at the navel, and a posture that changes their places.',['Explain the picture of sun and moon','Know who should not practise the reversed posture'],'''
Whatever nectar flows from the moon, the sun swallows. This is why the body grows old [3.77]. There is a wonderful means to cheat the sun. It must be learned from a teacher and not from a thousand books [3.78].

When the body is turned round, the navel lies higher than the palate, and so the sun is over the moon. This is *viparīta karaṇī*, the reversing action [3.79].

## Advice that still helps

- **Eat enough.** The posture increases the fire of digestion. Who eats too little is burnt by it [3.80].
- **Begin with a moment.** On the first day, head down and feet up for only a short time [3.81].
- **Add a little every day** [3.82].

After six months, wrinkles and grey hair are gone, says the text [3.82]. You are free to smile at this. The advice before it is good.

## Shoulder stand or not?

The verse describes only the reversal. Today *viparīta karaṇī* usually means a half shoulder stand with the hips in the hands, or simply the legs up against a wall. The chest is not pressed into the chin, and the neck stays free.

Leave it out with glaucoma and other diseases of the eye, high blood pressure, heart disease, neck problems, and during pregnancy.
''','Lie with your legs up against a wall for five minutes in the evening. Come down slowly onto your side.',None,['hp-viparita-karani'],then=P('viparita-karani'))
lesson(4,'power','Vajrolī, and moving the power',3,(83,130),7,'The last seals, what we leave out and why, and the author’s closing advice.',['Explain why vajrolī is only named here','Tell what the chapter says about Kuṇḍalinī and about the teacher'],'''
## Vajrolī and its companions

The verses from 3.83 to 3.103 describe sexual practices: keeping or drawing back the sexual fluids, and rites connected with them. The Sanskrit is complete on this site, and the translation is left out. Some techniques cause injury, and the passage sees the partner mainly as a means. It belongs to the history of tantric haṭha yoga, and scholars study it as such. We do not teach it. One idea behind it is spread through the whole book: vital power should be kept and not spent.

## Śakticālana, moving the power

Kuṇḍalinī has many names [3.104]. As one opens a door with a key, the yogin opens the door of freedom with her [3.105]. She sleeps and covers with her mouth the way to the place without pain [3.106]. For the yogin she is freedom, for the ignorant she is bondage [3.107].

She lies coiled like a snake [3.108]. Between Gaṅgā and Yamunā, which are iḍā and piṅgalā, sits a young widow, an ascetic, and she must be seized [3.109-110]. Then the text describes how: strong breath through the right side, long retention, bhastrikā, and contracting the region of the sun, morning and evening for an hour and a half [3.112], [3.115-116].

We explain this and teach nothing of it. Strong breathing with long holds can cause fainting and distress.

## How the chapter ends

Without rāja yoga the earth does not shine, the night does not shine, and the most wonderful mudrā does not shine [3.126]. The mind should be with every practice of the breath and not wander elsewhere [3.127].

And last the teacher: the one who gives the teaching of the seals as it was handed down is the true guru [3.129]. Who follows his words with attention reaches what the chapter promises [3.130].

Trust in a teacher was the safety net of this tradition. A good teacher welcomes questions, knows his limits, and never asks for silence about anything that hurts you.
''','Write down three qualities you expect from a teacher, and one behaviour that would make you leave.',lessons=['hatha-pradipika-3-1','practising-safely'])
# ================================================================= 5 chapter 4
lesson(5,'samadhi','Samādhi has many names',4,(1,9),6,'Many names for one state, and three pictures that explain it.',['Recognise several names of samādhi','Explain the picture of salt and water'],'''
The last chapter bows to the teacher, to Śiva, whose nature is sound, drop and part, *nāda, bindu, kalā* [4.1]. Now comes the way to *samādhi*, which defeats death and leads to happiness and the joy of Brahman [4.2].

Rāja yoga, samādhi, unmanī, manonmanī, immortality, dissolution, reality, void and not-void, the highest place, no-mind, non-duality, without support, without stain, free while living, the natural state, the fourth: all of these are one [4.3-4].

The list settles a quarrel before it can begin. Different schools had different words. The author says: you mean the same.

## Three explanations

1. As salt in water becomes one with it, so self and mind become one [4.5].
2. When the breath grows thin and the mind dissolves, their sameness is samādhi [4.6].
3. When the individual self and the highest self are the same and all intentions are gone, that is samādhi [4.7].

The first is a picture, the second speaks to the practitioner, the third to the philosopher.

Who can really know the greatness of rāja yoga? Knowledge, freedom and steadiness come through the word of the teacher [4.8]. Without his kindness it is hard to let go of things, hard to see reality, and hard to reach the natural state [4.9].

## Compared with Patañjali

In the *Yoga Sūtras* samādhi is the eighth limb and is described in many careful steps. Here it is one simple event: mind and breath become one and rest.
''','Dissolve a little salt in a glass of water, and look. Then sit for five minutes.',None,lessons=['hatha-pradipika-4-5','yoga-sutra-1-2'])
lesson(5,'dissolving','Breath and mind dissolve together',4,(10,34),7,'Milk and water, mercury, and the lord of the senses: how the text explains stillness.',['Explain why breath and mind are compared to milk and water','Describe laya in simple words'],'''
When the great power has woken through the postures, the retentions and the seals, the breath dissolves in the void [4.10]. For the one whose power is awake and who has let go of all doing, the natural state comes by itself [4.11].

As long as the breath lives and the mind is not quiet, how could there be knowledge [4.15]? There are 72,000 channels, but suṣumṇā is the one that matters. The rest have no use here [4.18].

## Two that are one

By whom the breath is bound, the mind is bound. By whom the mind is bound, the breath is bound [4.21]. The mind has two causes, old impressions and the breath. When one of them ends, both end [4.22].

Mind and breath are mixed like milk and water, and act together. Where there is breath the mind moves, and where there is mind the breath moves [4.24]. This gives you two doors into the same room. If you cannot quiet the mind directly, begin with the breath.

Mercury and mind are restless by nature. When both are bound, what on this earth cannot be done [4.26]? Alchemy and yoga were neighbours in those days.

## The chain

The mind is lord of the senses. The breath is lord of the mind. Dissolution is lord of the breath. And dissolution rests on the inner sound [4.29]. In one verse the author has shown the whole way: from the senses to the mind, to the breath, to stillness, and to listening.

*Laya*, dissolution: people say the word, but what is it? It is not remembering the objects, because the old impressions do not rise again [4.34].

He even leaves the name open. You may call it freedom, or, if others see it differently, do not call it so. When mind and breath dissolve, there is a joy that cannot be put into words [4.30-32].
''','Sit for ten minutes. If the mind is loud, attend to the breath. If the breath is rough, attend to a quiet place in the body. Use whichever door is open.','Children calm down when the voice of the adult becomes calm, and the adult’s voice becomes calm when the child does.',['breath-awareness','hp-siddhasana'],['hatha-pradipika-4-29'])
lesson(5,'inner-gaze','The gaze that looks within',4,(35,54),7,'Śāmbhavī and khecarī as inner attitudes: open eyes, nothing seen.',['Describe śāmbhavī according to the verse','Tell it apart from a strained upward gaze'],'''
The Vedas and the learned books are open to everyone. *Śāmbhavī* alone is guarded [4.35]. The comparison that the text uses here is disrespectful to women. We name it, and move on to the teaching.

**Attention within, eyes outward, without blinking** [4.36]. The mind and the breath rest in what is attended to, the pupils do not move, and he looks and yet does not see, outside, below or above [4.37].

You have probably had a small taste of this. Sometimes you sit and think of nothing, the eyes are open, and someone waves a hand in front of you before you notice.

## Related attitudes

- **Unmanī**: the gaze rests on the light at the tip of the nose, the eyebrows are lifted a little, and the mind is as before [4.39].
- **Khecarī** without cutting or force: when the breath that moves left and right goes in the middle, there khecarī stands firm [4.43]. Here the word means a state, not a trick of the tongue. Between sun and moon, in the space without support, lies the round of the sky [4.45].
- **Between the eyebrows** is Śiva’s place. There the mind dissolves. It is called the fourth, and time does not exist there [4.48].

Then we find the words *yoganidrā*, the sleep of yoga: practise khecarī until yoga sleep comes [4.49]. In this text it is a name for samādhi. The guided relaxation of the same name is a modern practice.

Make the mind free of support and think of nothing. Then you stand like a pot in space [4.50].

## Kind to the eyes

None of these verses asks you to roll the eyes up with force. Half-open, soft eyes are enough. Blink when you need to.
''','Practise the soft gaze for five minutes. Look at the floor in front of you and let it become unimportant.',None,['hp-shambhavi','trataka'],['hatha-pradipika-4-29'],then=P('shambhavi'))
lesson(5,'pot-in-space','The pot in space',4,(55,64),6,'Empty inside and outside, full inside and outside: two pictures for the same silence.',['Explain the two pictures of the pot','Say how the text sees the world and the mind'],'''
Place the self in the middle of space, and space in the middle of the self. Make everything into space and think of nothing [4.55].

**Empty within, empty without, like a pot in the sky. Full within, full without, like a pot in the ocean** [4.56].

These are two pictures of one experience. A pot in the air holds the same space as the air around it. A pot in the sea holds the same water as the sea. The wall of the pot seems to divide something that is not divided. Some people find silence as emptiness, others as fullness. The text accepts both.

Do not think of the outside, and do not think of the inside. Give up all thinking and think of nothing at all [4.57].

The whole world is only a construction of thought, and so is the play of the mind. Leave what is made of thought, and rest in what is without it [4.58]. As camphor in fire and salt in water, so the mind dissolves in reality [4.59].

What is known, what is to be known, and knowing are called mind. When knowing and known have gone, there is no second way [4.60]. All this, moving and unmoving, is seen by the mind. When the mind goes beyond itself, no duality is found [4.61].

## Many ways

Such are the many ways to samādhi, taught by the great ones of old from their own experience [4.63]. The author does not say that his way is the only one. He bows to suṣumṇā, to Kuṇḍalinī, to the nectar of the moon and to the great power of awareness [4.64].

If “think of nothing” makes you feel lost or unreal, open your eyes, touch the floor, name five things that you see, and stop for the day. Not every practice suits every time of life.
''','Read 4.56 aloud, close your eyes, and see which pot comes to you, the empty one or the full one.','Two people can sit in the same quiet room. One calls it empty and the other calls it full.',['breath-awareness'],['hatha-pradipika-4-5'])
lesson(5,'inner-sound','Nāda: following the sound inward',4,(65,102),9,'The author’s favourite way: from ocean and drum to flute and bee, and then to silence.',['Describe the four stages and the change of sounds','Practise listening without pressing on the ears'],'''
This way is for those who cannot grasp reality by study. Gorakṣanātha taught it [4.65]. Śiva has given one and a quarter crore ways to dissolution. We hold one to be the best: attention to the inner sound [4.66].

The yogin sits in the free seat, takes the attitude of śāmbhavī, and listens with one mind to the sound in the right ear [4.67]. In the classical form the ears, eyes, nose and mouth are closed with the fingers [4.68].

## Four stages [4.69]

1. **Beginning** [4.70-71]: the knot of Brahmā opens. In the empty space of the heart there is a sound like tinkling ornaments.
2. **Pot** [4.72-73]: the breath enters the middle, the knot of Viṣṇu opens, and there is a sound like a kettledrum.
3. **Acquaintance** [4.74-75]: a sound like a drum between the eyebrows, and a joy that arises by itself.
4. **Completion** [4.76]: the knot of Rudra opens, and there is the sound of a flute, and of a lute.

## From loud to fine

At first the sounds are many and loud, and with practice they become finer [4.84]. In the beginning they are like the ocean, thunder, kettledrum and cymbals. In the middle like drum, conch and bell. In the end like small bells, flute, lute and bees [4.85-86].

Go from the loud to the fine, or from the fine to the loud, but do not let the mind go elsewhere [4.88]. Where it first takes hold, there it becomes steady, and there it dissolves [4.89].

## Pictures for the mind

A bee that drinks honey does not care about the scent [4.90]. An elephant in the garden of the senses is guided by the hook of sound [4.91]. A snake that hears music forgets everything and does not run away [4.97]. Fire that burns in wood goes out with the wood, and the mind that is joined to sound goes out with the sound [4.98].

When sound is there, space is there. What is without sound is called the highest Brahman, the highest self [4.101].

## Listening today

Sit and listen. You do not need to close the ears with your fingers, and you should not press on them. A constant ringing is called tinnitus. It is common and usually harmless, but have it checked. If listening to it disturbs you, choose the sounds of the room or of nature.
''','Hum three times on the breath out. Then listen for five minutes to whatever is there, always choosing the finest sound.','At the end of a bell stroke you listen longer than you can hear.',['hp-nada','hp-bhramari'],['hatha-pradipika-4-66'],then=P('nada'))
lesson(5,'the-end','The end of the path',4,(103,114),6,'Seed, field and water; a life without disturbance; and a last, sharp warning against empty talk.',['Explain the picture of seed, field and water','Say how the last verse connects to the first chapter'],'''
All the ways of haṭha and laya are for success in rāja yoga. The one who has reached rāja yoga has defeated death [4.103].

**Reality is the seed, haṭha is the field, and letting go is the water.** From these three grows at once the creeper *unmanī* [4.104]. The verse gives every part of the path its place. The field alone bears nothing. Without water the seed stays dry.

Then the author describes the one who has arrived. He does not hear conch or drum [4.106]. He is free of every state and every worry [4.107]. Time does not eat him, and deeds do not bind him [4.108]. He knows neither smell, taste, form, touch or sound, neither himself nor another [4.109]. His mind neither sleeps nor wakes, neither remembers nor forgets [4.110]. Heat and cold, joy and pain, honour and insult do not reach him [4.111].

These verses describe absorption, not daily life and not a model for how to treat other people. Being without feeling towards those who need you is not samādhi.

## The last verse

As long as the moving breath does not enter the middle path, as long as the seed is not steady through the holding of the breath, and as long as reality does not arise in meditation as something natural, **whoever speaks of knowledge is only a boastful and false talker** [4.114].

So the book ends as chapter 1 ended. Not dress, not stories and not talk, but doing is the cause of success [1.69]. A book of almost four hundred verses closes with a warning against words.

## Looking back

You began with a clean room, and you end with listening. In between were posture, breath and seals. If you remember only one thing, let it be the direction: from outside to inside, from loud to fine, from effort to rest.
''','Practise the complete session of this course once. Afterwards write half a page: what has become steadier since the first lesson?',None,['hp-nada','hp-siddhasana'],['hatha-pradipika-2-76'],then=[('sequence','hatha-pradipika-breath'),('sequence','hatha-pradipika-complete')])
# ================================================================= tests
def quiz(slug,title,kind,qs):
  out=[]
  for i,(q,right,wrong,why) in enumerate(qs):
    k=(i*7+len(slug))%4;o=list(wrong);o.insert(k,right);out.append(dict(q=q,options=o,answer=k,why=why))
  open(Q_+slug+'.md','w').write('---\n'+yaml.safe_dump(dict(title=title,topic='hatha-pradipika',level='intermediate',kind=kind,draft=False,questions=out),allow_unicode=True,sort_keys=False,width=4000)+'---\n')
T='Haṭha Yoga Pradīpikā, complete course: '
quiz('hyp-test-1',T+'introduction','module',[
 ('What does pradīpikā mean?','A small lamp',['A staircase','A seal','A river'],'The author wants to give light in the darkness of many opinions (1.3).'),
 ('In which order do the four chapters come?','Āsana, prāṇāyāma, mudrā, samādhi',['Mudrā, āsana, samādhi, prāṇāyāma','Samādhi, prāṇāyāma, āsana, mudrā','Food, mantra, posture, breath'],'Each chapter prepares the next.'),
 ('Who is Ādinātha in the first verse?','Śiva, honoured as the first teacher',['The author’s father','A king','Patañjali'],'The line of teachers begins with him.'),
 ('How does the text see haṭha yoga in relation to rāja yoga?','As a staircase that leads to it',['As its enemy','As a later replacement','As something unrelated'],'See 1.1 and 2.76.'),
 ('A verse says that a posture destroys all diseases. How do you read it?','As traditional praise, not as a medical statement',['As proven fact','As a mistake in printing','As a reason to stop medicine'],'Such lines tell how highly a practice was valued.'),
 ('What do we leave out in every breathing practice of this course?','Holding the breath',['Breathing out','Sitting upright','The left nostril'],'The verses ask for retention. It needs a teacher.')])
quiz('hyp-test-2',T+'chapter 1','module',[
 ('What does the text ask of the place of practice?','Small, clean, quiet and in a peaceful land',['Large and decorated','On a mountain top','In a crowded temple'],'See 1.12 and 1.13.'),
 ('Which of these destroys yoga according to 1.15?','Exhausting yourself',['Courage','Resolve','Enthusiasm'],'Haṭha asks for persistence, not violence.'),
 ('Which three fruits of posture does 1.19 name?','Steadiness, health and lightness',['Fame, wealth and strength','Sleep, hunger and heat','Speed, height and beauty'],'It is a modest list.'),
 ('What is Vīrāsana in this text?','One foot on the opposite thigh and one foot under the thigh',['Kneeling between the heels','Standing with one knee bent','Lying on the back'],'The modern posture of that name is different (1.23).'),
 ('What does 1.34 say about Śavāsana?','It removes tiredness and rests the mind',['It is for the dead only','It must be held for an hour','It burns fat'],'It is one of the simplest verses of the book.'),
 ('Which seat does the author praise above all?','Siddhāsana',['Padmāsana','Mayūrāsana','Kukkuṭāsana'],'See 1.36 and 1.40 to 1.45.'),
 ('What does measured eating mean in 1.60?','Leaving a quarter of the stomach empty',['Eating once a week','Eating only fruit','Eating as much as possible'],'The principle matters more than the lists of foods.'),
 ('What is the only cause of success according to 1.69?','Practice',['The right dress','Birth','Telling stories about yoga'],'Doing alone is the cause, there is no doubt.')])
quiz('hyp-test-3',T+'chapter 2','module',[
 ('What happens to the mind when the breath moves?','It moves too',['It sleeps','It becomes clear','Nothing'],'This is 2.2, the key sentence of the chapter.'),
 ('How does alternate breathing go on after you breathe out on the right?','You breathe in on the right',['You breathe in on the left','You hold for a minute','You breathe through the mouth'],'You breathe in where you have just breathed out (2.9).'),
 ('Why does the text compare the breath to a lion?','It must be tamed slowly, or it harms',['It is loud','It is yellow','It lives in the forest'],'See 2.15.'),
 ('For whom are the six cleansing acts?','For people with too much fat or phlegm',['For everyone, every day','For children','For teachers only'],'Others should not do them, says 2.21.'),
 ('Which of the six acts is a steady gaze?','Trāṭaka',['Neti','Basti','Nauli'],'See 2.31.'),
 ('How does the air move in sūryabheda?','In on the right, out on the left',['In on the left, out on the right','In and out through the mouth','In through the tongue'],'Sūrya, the sun, is the right side (2.48 and 2.49).'),
 ('Which kumbhaka is named after a bee?','Bhrāmarī',['Bhastrikā','Śītalī','Plāvinī'],'See 2.68.'),
 ('Why do we not teach mūrcchā?','It aims at fainting, which is dangerous',['It is too easy','It is not in the text','It needs a river'],'Mūrcchā means fainting.'),
 ('What is kevala kumbhaka?','A rest of the breath that comes by itself',['A very fast breath','A hold with the hands on the nose','A breath through the left side'],'See 2.72 and 2.73. It cannot be forced.')])
quiz('hyp-test-4',T+'chapter 3','module',[
 ('What does mudrā mean in chapter 3?','A seal that involves the whole body',['A hand gesture only','A coin','A song'],'The ten mudrās include postures and locks.'),
 ('How many mudrās does the text list?','Ten',['Four','Eight','Eighty-four'],'See 3.6 and 3.7.'),
 ('Which rule does 3.15 give for the two sides?','Practise both sides equally',['Practise only the left','Practise the stronger side more','Change the side once a year'],'Stop when the number is the same.'),
 ('Where does jālandhara bandha work?','At the throat',['At the belly','At the pelvic floor','At the feet'],'The chin sinks towards the chest (3.70).'),
 ('What does uḍḍīyāna mean?','Flying up',['Sitting down','The net','The root'],'Prāṇa flies up like a great bird (3.55 and 3.56).'),
 ('Why is khecarī not taught here?','The text describes cutting the tissue under the tongue, which injures',['It is boring','It is a standing posture','The verse is lost'],'We explain it and give no instructions.'),
 ('What does “eating the flesh of the cow” mean in 3.47 and 3.48?','Turning the tongue back',['A meal','A sacrifice','A name for lotus'],'It is hidden language. Go also means tongue here.'),
 ('Who should leave out the reversed posture?','People with glaucoma, high blood pressure or neck problems',['People under forty','People who eat well','Nobody'],'Also with heart disease and during pregnancy.')])
quiz('hyp-test-5',T+'chapter 4','module',[
 ('Why does the text list so many names for samādhi?','To show that they mean the same state',['To make the student learn Sanskrit','Because each name is a different practice','To honour sixteen kings'],'See 4.3 and 4.4.'),
 ('Which picture does 4.5 use for samādhi?','Salt that dissolves in water',['A horse in a stable','A lamp in the wind','A tree without leaves'],'Self and mind become one.'),
 ('What is lord of the mind according to 4.29?','The breath',['The senses','The teacher','The food'],'And dissolution is lord of the breath, and rests on sound.'),
 ('What is śāmbhavī in 4.36?','Attention within while the eyes look outward',['Rolling the eyes up by force','Closing the ears','Reading aloud'],'He looks and yet does not see.'),
 ('What does the pot in space stand for?','The same emptiness inside and outside',['Hunger','A strong body','A full bank'],'And like a pot in the ocean, full inside and outside (4.56).'),
 ('How do the inner sounds change with practice?','From loud to fine',['From fine to loud','They stop at once','They become words'],'From ocean and drum to flute and bees (4.84 to 4.86).'),
 ('In 4.104, what is the water?','Letting go',['The breath','The body','The teacher'],'Reality is the seed and haṭha is the field.'),
 ('How does the book end?','With a warning against empty talk about knowledge',['With a diet','With a list of postures','With a prayer for rain'],'See 4.114.')])
quiz('hyp-final','Final exam: Haṭha Yoga Pradīpikā, complete course','final',[
 ('Which line sums up the four chapters?','No posture like Siddha, no retention like kevala, no seal like khecarī, no dissolution like sound',['Eat, sleep, practise, teach','Stand, sit, kneel, lie','Left, right, up, down'],'It is 1.45, one item for each chapter.'),
 ('What gives the breath its importance in this text?','Breath and mind move together',['It makes the voice strong','It replaces food','It counts the time'],'See 2.2 and 4.21.'),
 ('A student wants to begin with long breath retention from a book. What fits the text best?','He should go slowly and with a teacher',['He should start at once','He should fast first','He should skip posture and conduct'],'See 2.1 and 2.15.'),
 ('Which pair belongs together?','Iḍā and the moon, on the left',['Iḍā and the sun, on the right','Piṅgalā and the moon, on the left','Suṣumṇā and the right ear'],'Piṅgalā is the sun, on the right.'),
 ('What are sahita and kevala?','Two kinds of retention, joined and alone',['Two postures','Two foods','Two teachers'],'See 2.71 and 2.72.'),
 ('Which list contains only cleansing acts?','Dhauti, basti, neti, trāṭaka, nauli, kapālabhāti',['Ujjāyī, śītalī, bhrāmarī','Siddha, padma, siṃha, bhadra','Mūla, uḍḍīyāna, jālandhara'],'See 2.22.'),
 ('What does the classical order of a breath place at the end of the breath in?','Jālandhara, the throat lock',['Śavāsana','Nauli','Khecarī'],'See 2.45.'),
 ('What is the purpose of the mudrās in chapter 3?','To wake Kuṇḍalinī and open the middle channel',['To greet guests','To stretch the fingers','To cure colds'],'See 3.5.'),
 ('In mahāmudrā, where is the left heel at first?','At the pelvic floor',['On the right thigh','Behind the head','On the floor in front'],'See 3.10.'),
 ('How does the text explain ageing in 3.77?','The sun of the belly consumes the nectar of the moon',['Too much sleep','Too little salt','Reading at night'],'This is why the reversed posture turns the two around.'),
 ('Which statement about safety is right?','Dizziness means stop and breathe normally',['Dizziness is a stage to push through','Pain in the knee is progress','Trembling is the goal'],'Old descriptions of stages are not instructions for you.'),
 ('What is laya in 4.34?','Dissolution, in which old impressions do not rise again',['A posture','A song','A kind of food'],'See 4.34.'),
 ('How many ways to dissolution did Śiva teach, and which is valued most?','One and a quarter crore, and attention to the inner sound',['Four, and lotus','Ten, and vajrolī','Eighty-four, and the peacock'],'See 4.66.'),
 ('Which verse of chapter 1 has the same message as the last verse of the book?','1.69: not dress or talk, but practice is the cause',['1.13: the room has a small door','1.65: wheat and rice are good','1.22: the ankles beside the hips'],'Both warn against talk without practice.'),
 ('How should the statement “it conquers death” be used today?','As the voice of the tradition, clearly marked as such',['In advertising','As advice to patients','As a scientific result'],'Tradition, practice and evidence are kept apart.')])
for k,(t,test) in {1:('Before you begin','hyp-test-1'),2:('Chapter 1: posture, place and food','hyp-test-2'),3:('Chapter 2: breath','hyp-test-3'),4:('Chapter 3: seals and locks','hyp-test-4'),5:('Chapter 4: stillness and sound','hyp-test-5')}.items(): MOD[k]=dict(title=t,items=MOD[k]+[dict(kind='quiz',ref=test)])
open('src/content/courses/en/hatha-yoga-pradipika.md','w').write('---\n'+yaml.safe_dump(dict(title='Haṭha Yoga Pradīpikā, the complete course',category='intermediate',summary='All four chapters, all verses, and every practice that can be taught safely, with a test for each part and a final exam.',duration='12 weeks, about 2 hours a week',format='Self-paced',price=0,
 objectives=['Read the whole text in the right order, with all verses beside you','Practise its fifteen postures in a form that suits your body','Learn its breathing, mudrās and bandhas gently, without holding the breath','Tell apart what the verse says, what it meant, and what is safe today'],
 prerequisites=['No knowledge of Sanskrit is needed.','Ask a clinician first if you are pregnant, injured or ill.','For the breathing and the locks you should already be used to sitting still for ten minutes.'],
 audience=['Students who want to know the whole text and not only its postures','Teachers who want to explain where their practices come from','Everyone who wants to read a classical text slowly'],
 outcomes=['You can explain the plan of the four chapters','You can practise a complete session from the text on your own','You can say which practices you leave out, and why'],
 reflection=['Which verse has changed something in your practice?','Where do you disagree with the text, and why?','What would you teach first to a beginner, and what never?'],
 final='hyp-final',modules=[MOD[k] for k in MOD],draft=False),allow_unicode=True,sort_keys=False,width=4000)+'---\n\nThe *Haṭha Pradīpikā* is the best-known handbook of haṭha yoga. This course goes through it from the first verse to the last. Each lesson names its verses, explains them in plain English, and leads to the practices that belong to them. The 3D yogi shows each practice from the front, the side and the back.\n\nThe explanations are written for this school. The verses stand in the complete text, in Sanskrit and in a public-domain translation. Practices that can injure are explained and not taught.\n\nThe shorter course, *Body, Breath and Sound*, reads one verse from each chapter and is still here.\n')
print(N[0],'lessons',sum(len(m['items']) for m in MOD.values()),'parts')
