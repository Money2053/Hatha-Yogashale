"""The practices of the Hatha Pradipika as key positions. Every position is turned so that the yogi looks to the viewer (-y) and the hips
stand over the origin. The website moves from one key position to the next."""
import sys;sys.path.insert(0,'/home/claude/av')
from ashtanga import *
import person,json
KEYS={}
def K(name,head=0,cushion=0,view=0):
  def d(f): KEYS[name]=(f,head,cushion,view);return f
  return d
# ---------- hands
def mudra_hand(s,q=.25,up=.106,back=.040,lift=0):
  """Thumb and index finger make a ring, the other three lie straight and together; the hand rests on the knee, a little down."""
  h,k=headpos('thigh_'+s),headpos('calf_'+s);d=V((k.x-h.x,k.y-h.y,0)).normalized();f=(d+V((0,0,-q))).normalized();w=V((k.x,k.y,0))+d*back-V((f.x,f.y,0))*.170;w.z=k.z+up+lift
  u=V((0,0,1));pl=(u-f*u.dot(f)).normalized();o=carried('pelvis')@V((sg(s)*1,.75,-.35));arm(s,w,o,f,pl,.05);ring_hand(s)
def ring_hand(s):
  for n in('middle','ring','pinky'): bend_finger(n,s,.06,.05,.03)
  def ring(x,s=s): finger('index',s,x[0],x[1]);thumb(s,*x[2:6])
  solve('ring_'+s,ring,(.62,.80,.10,.0,.0,.25),lambda s=s:((pad('index',s)-pad('thumb',s)).length-.0035)**2+.02*over(PB['index_01_'+s].z_axis.length,0,2))
def mudras(**k):
  for s in 'lr': mudra_hand(s,**k)
def palms_on_knees(spread=0,z=.080):
  for s in 'lr':
    h,k=headpos('thigh_'+s),headpos('calf_'+s);d=V((k.x-h.x,k.y-h.y,0)).normalized();f=(d+V((0,0,-.28))).normalized();w=V((k.x,k.y,k.z+z))-d*.095
    arm(s,w,carried('pelvis')@V((sg(s)*1,.75,-.35)),f,(0,0,-1),.05)
    if spread:
      mid,acr,pr=hand_axes(s);H=carried('hand_'+s)
      for n,a in(('index',.20),('middle',.02),('ring',-.17),('pinky',-.38)):
        dv=(mid+acr*a).normalized()
        for j in(1,2,3): setrot(f'{n}_0{j}_{s}',H@(rest[f'{n}_0{j}_{s}'].to_3x3()@V((0,1,0))).normalized().rotation_difference(dv))
      close_thumb(s,0,.75)
def on_seat(z=SEAT,angs=(90,)*6): trunk((0,.05,z),angs,True)
def dn(v): return V(v)
# ---------- seats (looking to the viewer: x is his left)
def cross(r,l,pr=(-1,-.55,.10),pl=(1,-.55,.10)):
  leg('r',r,pr,(1,-.12,-.03),(0,-1,-.25));leg('l',l,pl,(-1,-.06,-.03),(0,-1,-.25))
@K('staff',90)
def _(): dandasana()
@K('seat',0,1)
def _(): X['sukhasana']();mudras()
@K('svastika-1',0,1)
def _(): on_seat();leg('l',(.10,-.700,.060),(.2,.1,1),(.1,-.2,1),(0,1,.2));leg('r',(.105,-.190,.050),(-1,-.55,.05),(1,-.25,-.03),(0,-1,-.25));palms_on_knees()
@K('svastika',0,1)
def _(): on_seat();cross((.125,-.165,.066),(-.120,-.215,.052));mudras()
@K('gomukha-1')
def _(): on_seat(.112);leg('l',(-.205,.030,.066),(.10,-1,-.05),(-.45,.85,-.05),(-.55,-.45,.35));leg('r',(-.10,-.690,.060),(-.1,.1,1),(-.1,-.2,1),(0,1,.2));palms_on_knees()
@K('gomukha')
def _():
  on_seat(.118);leg('l',(-.215,.045,.066),(.12,-1,-.06),(-.45,.85,-.05),(-.55,-.45,.35));leg('r',(.220,.030,.075),(-.12,-1,.42),(.45,.85,-.12),(.55,-.45,.35));k=headpos('calf_r')
  arm('r',(k.x-.055,k.y+.085,k.z+.062),(-1,.6,-.3),(.50,-1,-.18),(0,0,-1),.12);arm('l',(k.x+.060,k.y+.080,k.z+.086),(1,.6,-.3),(-.55,-1,-.18),(0,0,-1),.12)
@K('vira-1',0,0)
def _(): on_seat(.112);leg('r',(-.10,-.690,.060),(-.1,.1,1),(-.1,-.2,1),(0,1,.2));leg('l',(-.120,-.190,.050),(1,-.50,.02),(-1,-.10,-.03),(0,-1,-.25));palms_on_knees()
@K('vira',0,0)
def _(): on_seat(.112);leg('l',(-.120,-.180,.046),(1,-.50,-.02),(-1,-.10,-.03),(0,-1,-.25));leg('r',(.075,-.175,.150),(-1,-.60,-.10),(1,.02,.08),(.1,-.55,-1));mudras()
def toes_back(rows,z,angs=(90,)*6):   # kneeling: the knees rest on the floor
  T((0,.05,z),angs,-90)
  for n,a,p,t,u in rows:
    best=None
    for px in np.arange(-1.6,1.7,.2):
      for pz in np.arange(-1.6,1.7,.2):
        leg(n,a,(px,-1,pz),t,u);k=headpos('calf_'+n);e=abs(k.z-.066)*1.5+abs(k.x-.21*sg(n))
        if best is None or e<best[0]: best=(e,px,pz)
    leg(n,a,(best[1],-1,best[2]),t,u)
CROSS=[('r',(.025,.080,.056),(-1.25,-1,-.42),(.75,.62,-.16),(.25,-.25,-1)),('l',(-.025,.050,.112),(1.25,-1,-.42),(-.75,.62,-.16),(-.25,-.25,-1))]
@K('kneel-text')
def _(): toes_back([(s,(.075*sg(s),.130,.060),(.30*sg(s),-1,-.40),(-.10*sg(s),1,-.18),(0,-.2,-1)) for s in 'lr'],.195);palms_on_knees()
@K('kurma-text')
def _(): toes_back(CROSS,.240);palms_on_knees()
@K('simha')
def _(): toes_back(CROSS,.240,(82,84,86,90,100,106));palms_on_knees(1)
@K('lotus-1')
def _(): on_seat(.108);leg('l',(.10,-.700,.060),(.2,.1,1),(.1,-.2,1),(0,1,.2));leg('r',(.045+.02,-.150,.155),(-1,-.60,-.10),(1,.02,.08),(.1,-.55,-1));palms_on_knees()
@K('padma')
def _(): on_seat(.105);lotus(floor=True);mudras(up=.110)
@K('kukkuta',50)
def _():
  T((-.05,.02,.190),(70,62,54,50,62,72),-50);lotus(30);f=carried('pelvis')@F;f=N(f.x,f.y,0);l_=V((-f.y,f.x,0))
  for s in 'lr': a=headpos('upperarm_'+s);arm(s,V((a.x,a.y,0))+l_*(-.02*sg(s))+V((0,0,FLOOR_WRIST)),f*-1+l_*.3*sg(s),f,DOWN,.03)
@K('uttana-1',90)
def _(): T((0,0,.115),(178,176,174,172,172,172));lotus_(58);[arm(s,pel(.215*sg(s),.02,-.16),cd_(sg(s),.6,0),pd(0,0,-1),pd(0,1,0),.06) for s in 'lr']
@K('uttana-kurma',90)
def _():
  T((0,0,.128),(172,168,160,148,128,116));lotus_(60)
  for s in 'lr': l=sg(s);arm(s,headpos('neck_01')+carried('neck_01')@V((.075*l,.030,.045)),cd_(.42*l,-1,-.65),carried('neck_01')@V((-1*l,.55,.25)),carried('neck_01')@V((-.35*l,-1,0)),.35)
@K('prone-text',90)
def _():
  T((0,0,.150),(1,1,1,3,10,16))
  for s in 'lr': leg(s,(-.755,.070*sg(s),.058),(0,0,-1),(-1,0,-.18),(-.18,0,-1));arm(s,(-.02,.225*sg(s),.045),(.2,sg(s),.3),(-1,0,0),(0,0,1),.12)
@K('dhanur-1',90)
def _():
  T((0,0,.146),(3,6,10,16,26,36))
  for s in 'lr': leg(s,(-.215,.105*sg(s),.420),(-1,.25*sg(s),-.6),(.35,0,.95),(-.95,0,.35))
  bow()
@K('dhanur',90)
def _():
  T((0,0,.135),(12,26,42,58,72,84))
  for s in 'lr': leg(s,(-.150,.110*sg(s),.585),(-1,.30*sg(s),-.35),(.55,0,.85),(-.80,0,.55))
  bow()
def bow():
  for s in 'lr': l=sg(s);t=headpos('foot_'+s)+V((.0,.045*l,.015));a=headpos('upperarm_'+s);d=(t-a).normalized();arm(s,t-d*.060,(0,l,-.4),d,(0,-l,.15),.75)
@K('matsyendra-1',90)
def _():
  sit((88,90,90,90,90,90));knee_floor('l',(SX+.035,-.150,.052),(1,.30,-.1),(-.9,-.42,-.05),(-.1,.45,-.9));leg('r',(SX+.300,.110,.066),(.25,-.10,1),(1,.10,0));a='r';arm('r',(SX-.13,-.215,FLOOR_WRIST),(-1,-.6,0),(-.6,-1,0),DOWN,.03);k=headpos('calf_r');arm('l',(k.x+.045,k.y-.02,k.z-.045),(.2,1,-.3),(-.2,-1,-.1),(-1,0,-.2),.4)
MT=tw(-4,-22,-42,-62,-78,-92)
@K('matsyendra',90)
def _():
  sit((86,89,90,90,90,90),MT);knee_floor('l',(SX+.035,-.150,.052),(1,.30,-.1),(-.9,-.42,-.05),(-.1,.45,-.9));leg('r',(SX+.300,.110,.066),(.25,-.10,1),(1,.10,0));k=headpos('calf_r');t=headpos('foot_r')
  arm('l',(t.x+.012,t.y-.080,t.z+.080),(-.10,-1,.35),(.55,.35,-.8),(-.1,1,.1),.55);arm('r',(SX-.205,-.055,FLOOR_WRIST),(-.6,-1,.1),(-1,.12,0),DOWN,.03)
@K('fold-text',90)
def _(): paschimottanasana_a()
@K('mayura-1',90)
def _():
  T((-.10,0,.340),(-14,-16,-16,-12,2,16))
  for s in 'lr': leg(s,(-.66,.050*sg(s),.120),(.4,.1*sg(s),-1),(.30,0,-1),(1,0,.30),-60)
  pea()
@K('mayura',90)
def _():
  T((-.10,0,.372),(1,1,2,6,18,30))
  for s in 'lr': straight(s,(-1,.0,.045),toe=(-1,0,.02),up=(-.02,0,-1))
  for s in 'lr': leg(s,headpos('thigh_'+s)+V((-1,-.055*sg(s),.045)).normalized()*LEG_*.997,(0,0,-1),(-1,0,-.05),(-.05,0,-1))
  pea()
def pea():
  for s in 'lr': arm(s,(.045,.052*sg(s),FLOOR_WRIST),(-1,.12*sg(s),-.35),(-1,.10*sg(s),0),DOWN,.03)
@K('sava',90)
def _(): X['savasana']()
@K('siddha-1',0,1)
def _(): on_seat();leg('r',(-.10,-.700,.060),(-.2,.1,1),(-.1,-.2,1),(0,1,.2));leg('l',(.010,-.150,.055),(1,-.62,.02),(-1,-.18,-.05),(0,-1,-.25));palms_on_knees()
@K('siddha',0,1)
def _(): on_seat();leg('l',(.012,-.150,.052),(1,-.62,.02),(-1,-.18,-.05),(0,-1,-.25));leg('r',(-.012,-.205,.098),(-1,-.62,.02),(1,-.10,-.02),(0,-1,-.30));mudras()
@K('siddha-chin',0,1)
def _(): T((0,.05,SEAT),(90,90,91,92,62,38),-90);leg('l',(.012,-.150,.052),(1,-.62,.02),(-1,-.18,-.05),(0,-1,-.25));leg('r',(-.012,-.205,.098),(-1,-.62,.02),(1,-.10,-.02),(0,-1,-.30));mudras()
@K('bhadra')
def _(): baddha_konasana()
@K('nadi-right',0,1)
def _(): X['nadi-r']();mudra_hand('l')
@K('nadi-left',0,1)
def _(): X['nadi-l']();mudra_hand('l')
@K('maha-1',90)
def _(): sit((88,90,90,90,90,90));ext('l',.03);knee_floor('r',(SX+.150,-.020,.052),(.15,-1,-.06),(1,.25,.02),(0,-1,.35));[arm(s,(SX+.20,.15*sg(s)+.0,.19),(-1,sg(s),-.2),(1,0,-.3),DOWN,.1) for s in 'lr']
@K('maha',90)
def _(): sit((62,54,44,34,6,-22));ext('l',.03);knee_floor('r',(SX+.150,-.020,.052),(.15,-1,-.06),(1,.25,.02),(0,-1,.35));both_hands()
@K('udd-1')
def _(): X['body-front']();
@K('udd',90)
def _(): X['uddiyana']()
@K('lie',90)
def _():
  lie();[leg(s,(headpos('thigh_l').x+LEG_*.997,.050*sg(s),.060),(0,0,1),(.55,0,1),(-1,0,.5)) for s in 'lr'];[arm(s,pel(.200*sg(s),-.02,-.20),cd_(sg(s),.6,0),pd(0,0,-1),pd(0,1,0),.06) for s in 'lr']
@K('viparita-1',90)
def _():
  lie();[straight(s,(.15,0,1),toe=(-.1,0,1),up=(-1,0,.1)) for s in 'lr'];[arm(s,pel(.200*sg(s),.06,-.20),cd_(sg(s),.6,0),pd(0,0,-1),pd(0,1,0),.06) for s in 'lr']
@K('viparita',90)
def _():
  on_shoulders(0,(238,232,222,204,180,174))
  for s in 'lr': straight(s,(.10,0,1),toe=(-.08,0,1),up=(-1,0,-.05))
  for s in 'lr': l=sg(s);arm(s,pel(.095*l,.085,.085),(1,.20*l,-1),pd(-.25*l,-.10,-1),pd(0,-1,0),.10)
if __name__=='__main__':
  sel=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else list(KEYS)
  BN=[n for n in rig if person.W.get(n)];O={'bones':BN,'rest':{n:[round(x,5) for x in rj(n)] for n in BN},'par':{},'keys':[]}
  for n in BN:
    p=PB[n].parent
    while p and p.name not in BN: p=p.parent
    O['par'][n]=p.name if p else ''
  R=[]
  for n in KEYS:
    f,hd,cu,vw=KEYS[n];f();Z=Q(UP,math.radians(-hd));h=HIP();h=V((h.x,h.y,0));r=[]
    if cu or abs(h.y-.05)<.02 and hd==0: h=V((0,.05,0))
    for bn in BN: q=Z@carried(bn);v=Z@(headpos(bn)-h)-q@rest[bn].translation;r+=[q.w,q.x,q.y,q.z,*[x/3 for x in v]]
    R.append(r);O['keys'].append(dict(n=n,cushion=cu))
    if n in sel and len(sel)<12: print(n,'elbow',elbow(),'elbows z',[round(headpos('lowerarm_'+s).z,3) for s in 'lr'],'knees',[[round(v,3) for v in headpos('calf_'+s)] for s in 'lr'],'hands',[[round(v,3) for v in headpos('hand_'+s)] for s in 'lr'])
  A=np.array(R);print(len(R),abs(A).max());np.save('/home/claude/hyp/pq.npy',np.round(A*32000).clip(-32767,32767).astype('<i2'));json.dump(O,open('/home/claude/hyp/keys.json','w'))
