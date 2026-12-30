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
def lk(s,ankle,knee,toe,up=(0,-1,-.25),ball=None):
  """A leg by its ankle and by the place where the knee should be."""
  a=V(ankle);leg(s,a,V(knee)-(headpos('thigh_'+s)+a)/2,toe,up,ball)
def on_knee(s,palm,q,up,back,inw=.0):
  """Where the wrist lies when the hand rests on the knee; the hand points forward and a little outward."""
  h,k=headpos('thigh_'+s),headpos('calf_'+s);d=V((k.x-h.x,k.y-h.y,0)).normalized();f=(d*.75+V((0,-.62,0))).normalized();f=(f+V((0,0,-q))).normalized()
  w=V((k.x,k.y,0))-V((d.x,d.y,0))*back-V((sg(s)*inw,0,0));w.z=k.z+up;return w,f
ELB=lambda s:(sg(s)*-.42,1,0)   # seen from the front, shoulder, elbow and wrist make one line; the elbow points back, never outward
def mudra_hand(s,q=.42,up=.086,back=.058,lift=0):
  """Thumb and index finger make a ring, the other three lie straight and together; the hand rests on the knee, a little down."""
  w,f=on_knee(s,1,q,up+lift,back);u=V((0,0,1));pl=(u-f*u.dot(f)).normalized();arm(s,w,ELB(s),f,pl,.05);ring_hand(s)
def ring_hand(s):
  for n in('middle','ring','pinky'): bend_finger(n,s,.06,.05,.03)
  def ring(x,s=s): finger('index',s,x[0],x[1]);thumb(s,*x[2:6])
  solve('ring_'+s,ring,(.62,.80,.10,.0,.0,.25),lambda s=s:((pad('index',s)-pad('thumb',s)).length-.0035)**2+.02*over(PB['index_01_'+s].z_axis.length,0,2))
def mudras(**k):
  for s in 'lr': mudra_hand(s,**k)
def palms_on_knees(spread=0,z=.073,back=.066,shrug=0):
  for s in 'lr':
    w,f=on_knee(s,-1,.38,z,back);arm(s,w,ELB(s),f,(0,0,-1),.05,shrug)
    if spread:
      mid,acr,pr=hand_axes(s);H=carried('hand_'+s)
      for n,a in(('index',.20),('middle',.02),('ring',-.17),('pinky',-.38)):
        dv=(mid+acr*a).normalized()
        for j in(1,2,3): setrot(f'{n}_0{j}_{s}',H@(rest[f'{n}_0{j}_{s}'].to_3x3()@V((0,1,0))).normalized().rotation_difference(dv))
      close_thumb(s,0,.75)
def on_seat(z=.112,angs=(90,90,90,90,90,90)): T((0,.05,z),angs,-90)
def dn(v): return V(v)
# ---------- seats (looking to the viewer: x is his left)
def cross(r,l,pr=(-1,-.55,.10),pl=(1,-.55,.10)):
  leg('r',r,pr,(1,-.12,-.03),(0,-1,-.25));leg('l',l,pl,(-1,-.06,-.03),(0,-1,-.25))
@K('staff',90)
def _(): dandasana()
@K('seat',0,1)
def _():
  on_seat(.118);lk('r',(.075,-.205,.052),(-.36,-.20,.058),(1,-.10,-.03));lk('l',(-.075,-.285,.052),(.36,-.20,.058),(-1,-.06,-.03));mudras()
@K('svastika-1',0,1)
def _():
  on_seat(.118);lk('l',(.10,-.690,.060),(.10,-.32,.13),(.1,-.2,1),(0,1,.2));lk('r',(.080,-.190,.050),(-.36,-.18,.058),(1,-.20,-.03));palms_on_knees()
@K('svastika',0,1)
def _():
  on_seat(.118);lk('r',(.095,-.190,.052),(-.35,-.22,.058),(1,-.02,-.02));lk('l',(-.095,-.235,.082),(.35,-.22,.058),(-1,.06,-.10));mudras()
@K('gomukha-1',0,0)
def _():
  on_seat(.108);lk('l',(-.235,.060,.058),(.02,-.33,.058),(-.40,.9,-.02),(-.60,-.35,.35));lk('r',(-.10,-.690,.060),(-.10,-.32,.13),(-.1,-.2,1),(0,1,.2));palms_on_knees()
@K('gomukha',0,0)
def _():
  on_seat(.108)
  lk('l',(-.240,.065,.058),(.015,-.33,.055),(-.40,.9,-.02),(-.60,-.35,.35));lk('r',(.245,.040,.062),(-.015,-.325,.190),(.45,.88,-.05),(.55,-.30,.40))
  k=headpos('calf_r')
  arm('r',(k.x-.075,k.y+.045,k.z+.066),(-1,.7,-.3),(.75,-.72,-.22),(0,0,-1),.14);arm('l',(k.x+.090,k.y+.055,k.z+.088),(1,.7,-.3),(-.80,-.62,-.18),(0,0,-1),.14)
@K('vira-1',0,0)
def _():
  on_seat(.112);lk('l',(.235,.120,.056),(.335,-.225,.058),(.35,.95,-.02),(.25,-.25,-1));lk('r',(-.10,-.690,.060),(-.10,-.32,.13),(-.1,-.2,1),(0,1,.2));palms_on_knees()
@K('vira',0,0)
def _():
  on_seat(.112);lk('l',(.235,.120,.056),(.335,-.225,.058),(.35,.95,-.02),(.25,-.25,-1));lk('r',(.060,-.150,.150),(-.355,-.20,.060),(1,.10,.12),(.1,-.45,-1));mudras()
def toes_back(rows,z,angs=(90,)*6):   # kneeling: the knees rest on the floor
  T((0,.05,z),angs,-90)
  for n,a,p,t,u in rows:
    best=None
    for px in np.arange(-1.6,1.7,.2):
      for pz in np.arange(-1.6,1.7,.2):
        leg(n,a,(px,-1,pz),t,u);k=headpos('calf_'+n);e=abs(k.z-.066)*1.5+abs(k.x-.25*sg(n))
        if best is None or e<best[0]: best=(e,px,pz)
    leg(n,a,(best[1],-1,best[2]),t,u)
CROSS=[('r',(.025,.080,.056),(-1.25,-1,-.42),(.75,.62,-.16),(.25,-.25,-1)),('l',(-.025,.050,.112),(1.25,-1,-.42),(-.75,.62,-.16),(-.25,-.25,-1))]
@K('kneel-text')
def _():
  on_seat(.205)
  for s in 'lr': l=sg(s);lk(s,(.055*l,.120,.056),(.080*l,-.285,.060),(-.05*l,1,-.12),(0,-.2,-1))
  palms_on_knees(back=.10)
@K('kurma-text')
def _():
  on_seat(.188)
  for s in 'lr': l=sg(s);lk(s,(.085*l,.110,.038),(.075*l,-.285,.050),(l,.12,-.04),(.1*l,.9,-.45))
  palms_on_knees(back=.10)
@K('simha')
def _():
  on_seat(.150,(88,87,86,88,96,102));lk('r',(.015,-.080,.052),(-.36,-.17,.058),(1,-.10,-.04));lk('l',(-.015,-.135,.074),(.36,-.17,.058),(-1,-.06,-.10));palms_on_knees(1,back=.040)
@K('lotus-1',0,0)
def _():
  on_seat(.108);lk('l',(.10,-.690,.060),(.10,-.32,.13),(.1,-.2,1),(0,1,.2));lk('r',(.050,-.140,.150),(-.35,-.18,.080),(1,.10,.12),(.1,-.45,-1));palms_on_knees()
@K('padma',0,0)
def _():
  on_seat(.105);lk('r',(.050,-.120,.140),(-.35,-.20,.060),(1,.10,.12),(.1,-.45,-1));lk('l',(-.050,-.160,.172),(.35,-.22,.060),(-1,.10,.12),(-.1,-.45,-1));mudras()
@K('kukkuta',0,0)
def _():
  T((0,.125,.150),(76,73,71,71,82,88),-90);q_=Q(V((1,0,0)),math.radians(-34));L=lambda v:HIP()+q_@V(v);D_=lambda v:q_@V(v)
  lotus_up(.085,.10,.33,-.22)
  for s in 'lr': l=sg(s);arm(s,(.135*l,-.080,FLOOR_WRIST),(l,.35,.1),(-.05*l,-1,0),DOWN,.03,shrug=-14)
def lotus_up(z=.10,kz=.20,kx=.27,ky=-.20,y=0):
  """Lotus lifted towards the chest, in the frame of the pelvis: feet in front of the belly, knees up."""
  P_=carried('pelvis');L=lambda *v:HIP()+P_@V(v);D_=lambda *v:P_@V(v)
  lk('r',L(.055,-.160+y,z),L(-kx,ky,kz),D_(1,.02,.18),D_(.15,-1,-.2));lk('l',L(-.055,-.205+y,z+.035),L(kx,ky-.03,kz),D_(-1,.02,.18),D_(-.15,-1,-.2))
def on_back(angs,h=.105):
  T((0,0,.30),angs);z=min(headpos(n).z for n in('pelvis','spine_01','spine_02','spine_03'));T((0,0,.30-z+h),angs)
@K('uttana-1',90,0)
def _():
  on_back((192,188,183,178,176,176),.088);lotus_up(.09,.12,.31,-.24)
  for s in 'lr': l=sg(s);a=headpos('upperarm_'+s);arm(s,V((a.x+.480,a.y+.09*l,.040)),(-.1,l,.1),(1,.05*l,-.02),(0,0,-1),.08)
@K('uttana-kurma',90,0)
def _():
  on_back((198,188,172,150,120,98),.035);lotus_up(.15,.235,.275,-.265,-.045)
  for s in 'lr': l=sg(s);arm(s,headpos('neck_01')+carried('neck_01')@V((.080*l,.040,.060)),cd_(.75*l,-1,-1.2),carried('neck_01')@V((-1*l,.55,.10)),carried('neck_01')@V((-.35*l,-1,0)),.35)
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
  T((0,0,.110),(16,32,48,63,78,92))
  for s in 'lr': leg(s,(-.165,.105*sg(s),.633),(-1,.25*sg(s),.25),(.42,0,.92),(-.90,0,.42))
  bow()
def bow():
  for s in 'lr': l=sg(s);t=headpos('foot_'+s)+V((.0,.045*l,.015));a=headpos('upperarm_'+s);d=(t-a).normalized();arm(s,t-d*.060,(0,l,-.4),d,(0,-l,.15),.75)
def twist_legs():
  """Left leg folded on the floor, right foot outside the left knee, right knee up and clear of the chest."""
  knee_floor('l',(SX+.045,-.165,.052),(1,.24,-.1),(-.9,-.42,-.05),(-.1,.45,-.9))
  lk('r',(SX+.350,.125,.066),(SX+.262,-.050,.40),(1,.16,0),(0,0,1))
@K('matsyendra-1',45)
def _():
  sit((92,93,93,92,90,90));twist_legs();k=headpos('calf_r')
  arm('r',(SX-.17,-.215,FLOOR_WRIST),(-1,-.6,0),(-.6,-1,0),DOWN,.03);arm('l',(k.x+.055,k.y+.062,k.z-.040),(.2,1,-.35),(-.25,-1,-.05),(-1,0,-.2),.55)
MT=tw(-4,-18,-34,-50,-70,-86)
@K('matsyendra',45)
def _():
  sit((92,94,94,93,90,90),MT);twist_legs();t=headpos('foot_r')
  arm('l',(t.x-.022,t.y+.052,t.z+.072),(1,-.10,.35),(.86,-.16,-.42),(-.15,-.85,-.55),.42)
  C_=carried('spine_02');w=lambda *v:C_@V(v);arm('r',headpos('spine_02')+w(-.045,.150,.030),w(-1,.55,-.5),w(1,.02,-.22),w(.05,1,.1),.18)
@K('fold-text',90)
def _():
  sit((63,42,20,0,-16,-30));ext('l',.045);ext('r',.045)
  for s in 'lr': l=sg(s);t=headpos('ball_'+s);f=headpos('foot_'+s);arm(s,(f.x+.030,.125*l,.120),(-.25,.55*l,-1),(.75,-.55*l,.42),(-.5,-.8*l,.2),.75)
@K('mayura-1',90,0)
def _():
  T((-.10,0,.392),(-7,-8,-9,-9,4,18))
  for s in 'lr': leg(s,(-.10-.735,.050*sg(s),.120),(.2,0,1),(.30,0,-1),(1,0,.30),-60)
  pea()
@K('mayura',90,0)
def _():
  T((-.10,0,.392),(-4,-5,-6,-5,8,22))
  for s in 'lr': leg(s,headpos('thigh_'+s)+V((-1,-.055*sg(s),.36)).normalized()*LEG_*.997,(0,0,-1),(-1,0,.32),(-.32,0,-1))
  pea()
def pea(dx=-.262):
  """Palms under the belly, fingers to the feet, elbows close together at the navel."""
  for s in 'lr': l=sg(s);a=headpos('upperarm_'+s);arm(s,(a.x+dx,.050*l,FLOOR_WRIST),(-1,-.10*l,-.10),(-1,.12*l,0),DOWN,.03,shrug=0)
@K('sava',90,0)
def _():
  T((0,0,.106),(180,180,180,180,177,177))
  for s in 'lr': l=sg(s);leg(s,(headpos('thigh_l').x+LEG_*.985,.150*l,.058),(.05,.25*l,1),(.42,.55*l,1),(-1,0,.4));a=headpos('upperarm_'+s);arm(s,V((a.x+.440,a.y+.225*l,.036)),(-.1,l,.12),(1,.32*l,-.02),(0,.10*l,1),.32)
@K('siddha-1',0,1)
def _():
  on_seat(.118);lk('r',(-.10,-.690,.060),(-.10,-.32,.13),(-.1,-.2,1),(0,1,.2));lk('l',(.005,-.165,.050),(.36,-.17,.056),(-1,-.18,-.05));palms_on_knees()
@K('siddha',0,1)
def _():
  on_seat(.118);lk('l',(.008,-.165,.050),(.36,-.18,.056),(-1,-.16,-.05));lk('r',(-.008,-.215,.096),(-.36,-.20,.066),(1,-.06,-.03),(0,-1,-.30));mudras()
@K('siddha-chin',0,1)
def _():
  on_seat(.118,(86,84,84,82,48,22));lk('l',(.008,-.165,.050),(.36,-.18,.056),(-1,-.16,-.05));lk('r',(-.008,-.215,.096),(-.36,-.20,.066),(1,-.06,-.03),(0,-1,-.30));palms_on_knees(back=.03,shrug=12)
@K('bhadra',0,0)
def _():
  on_seat(.108)
  for s in 'lr': l=sg(s);lk(s,(.030*l,-.245,.056),(.36*l,-.09,.075),(.16*l,-1,.10),(l,.12,.22))
  for s in 'lr': l=sg(s);t=headpos('ball_'+s);arm(s,t+V((.060*l,.060,.055)),(l*.05,1,0),(-.70*l,-.75,-.45),(-.2*l,.25,-1),.75)
@K('nadi-right',0,1)
def _():
  X['nadi-r']();lk('r',(.075,-.205,.052),(-.36,-.20,.058),(1,-.10,-.03));lk('l',(-.075,-.285,.052),(.36,-.20,.058),(-1,-.06,-.03));mudra_hand('l')
@K('nadi-left',0,1)
def _():
  X['nadi-l']();lk('r',(.075,-.205,.052),(-.36,-.20,.058),(1,-.10,-.03));lk('l',(-.075,-.285,.052),(.36,-.20,.058),(-1,-.06,-.03));mudra_hand('l')
@K('maha-1',90)
def _(): sit((88,90,90,90,90,90));ext('l',.03);knee_floor('r',(SX+.150,-.020,.052),(.15,-1,-.06),(1,.25,.02),(0,-1,.35));[arm(s,(SX+.20,.15*sg(s)+.0,.19),(-1,sg(s),-.2),(1,0,-.3),DOWN,.1) for s in 'lr']
@K('maha',90)
def _():
  sit((64,54,47,43,60,80));ext('r',.03) if 0 else ext('l',.03);knee_floor('r',(SX+.150,-.020,.052),(.15,-1,-.06),(1,.25,.02),(0,-1,.35))
  t=headpos('ball_l')
  for s in 'lr': l=sg(s);arm(s,(t.x-.085,t.y+.035*l,t.z+.075),(-.1,.2*l,-1),(1,-.10*l,-.12),(0,-.75*l,-.65),.62,shrug=6)
@K('udd-1')
def _(): X['body-front']();
@K('udd',90)
def _(): X['uddiyana']()
@K('lie',90,0)
def _():
  T((0,0,.106),(180,180,180,180,177,177))
  for s in 'lr': l=sg(s);leg(s,(headpos('thigh_l').x+LEG_*.99,.055*l,.058),(.05,.1*l,1),(.40,.10*l,1),(-1,0,.4));a=headpos('upperarm_'+s);arm(s,V((a.x+.490,a.y+.070*l,.040)),(-.1,l,.1),(1,.05*l,-.02),(0,0,-1),.08)
@K('viparita-1',90)
def _():
  lie();[straight(s,(.15,0,1),toe=(-.1,0,1),up=(-1,0,.1)) for s in 'lr'];[arm(s,pel(.200*sg(s),.06,-.20),cd_(sg(s),.6,0),pd(0,0,-1),pd(0,1,0),.06) for s in 'lr']
@K('viparita',90)
def _():
  on_shoulders(0,(238,232,222,204,180,174))
  for s in 'lr': leg(s,headpos('thigh_'+s)+V((.10,-.042*sg(s),1)).normalized()*LEG_*.997,(-1,0,0),(-.08,0,1),(-1,0,-.05))
  for s in 'lr': l=sg(s);arm(s,pel(.100*l,.102,.118),(1,.20*l,-1),pd(-.22*l,.02,-1),pd(0,-1,0),.16)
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
