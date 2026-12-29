"""The postures of the Ashtanga Primary Series. Same units and helpers as poses.py. The person looks along +x; the right side is nearer to the viewer."""
from poses import *
HIP=lambda:(headpos('thigh_l')+headpos('thigh_r'))/2
def T(hip,angs,heading=0,turn=None,lean=0):
  """Like trunk(), then turned round the vertical by heading. turn: degrees round the spine for each part (minus is towards the viewer)."""
  [bpy.data.objects.remove(o) for o in PROPS];PROPS.clear();reset();mid=(rj('thigh_l')+rj('thigh_r'))/2;Z=Q(UP,math.radians(heading))
  for n,a in zip(['pelvis','spine_01','spine_02','spine_03','neck_01','head'],angs):
    u=V((c_(a),0,s_(a)));f=V((s_(a),0,-c_(a)));R=two(U,F,u,f)
    if turn and n in turn: R=Q(u,math.radians(turn[n]))@R
    if lean: R=Q(V((1,0,0)),math.radians(lean))@R
    R=Z@R
    if n=='pelvis': m=R.to_matrix().to_4x4()@rest[n].to_3x3().to_4x4();m.translation=V(hip)+R@(rest[n].translation-mid);PB[n].matrix=m;bpy.context.view_layer.update()
    else: setrot(n,R)
def tw(p,s1,s2,s3,n,h): return dict(zip(['pelvis','spine_01','spine_02','spine_03','neck_01','head'],(p,s1,s2,s3,n,h)))
# positions and directions seen from the pelvis or the chest: x to the person's left, y to the back, z along the spine
def pel(*v): return HIP()+carried('pelvis')@V(v)
def pd(*v): return carried('pelvis')@V(v)
def che(*v): return headpos('spine_03')+carried('spine_03')@V(v)
def cd_(*v): return carried('spine_03')@V(v)
def straight(s,d,toe=None,up=None,k=.998):
  """A straight leg in direction d, foot at a right angle or pointed."""
  d=V(d).normalized();h=headpos('thigh_'+s);f=carried('pelvis')@F;pole=(f-d*f.dot(d))
  leg(s,h+d*(LEG_*k),pole if pole.length>.1 else V((0,0,1)),toe if toe is not None else (f-d*f.dot(d)).normalized()+d*.12,up if up is not None else -d)
LEG_=(rj('calf_l')-rj('thigh_l')).length+(rj('foot_l')-rj('calf_l')).length
def to_floor(s,x=None,y=None,z=.066):
  """x of the ankle of a straight leg that stands on the floor in front of (+1) or behind (-1) the hip."""
  h=headpos('thigh_'+s);return math.sqrt(max(.0001,(LEG_*.997)**2-(h.z-z)**2-((h.y-y)**2 if y is not None else 0)))
def toe_of(s): return headpos('ball_'+s)+carried('ball_'+s)@V((-.030*sg(s),-.050,.012))   # the big toe
def grab(s,foot,fd,palm,pole,curl=1.15,at=None,back=.088):
  p=toe_of(foot) if at is None else V(at);fd=V(fd).normalized();palm=V(palm).normalized();arm(s,p-fd*back-palm*.022,pole,fd,palm,curl)
def sole(s,t=.5,off=0): # a point on the outer edge of the foot
  a,b=headpos('foot_'+s),headpos('ball_'+s);return a.lerp(b,t)+carried('foot_'+s)@V((.035*sg(s),0,-.03+off))
def raised(d,shrug=26,x=0,k=.985):
  """Straight arms in direction d, palms together: the standard for raised arms."""
  d=V(d).normalized();lat=carried('spine_03')@V((1,0,0));fr=carried('spine_03')@F
  for _ in (0,1):
    for s in 'lr':
      a=headpos('upperarm_'+s) if _ else headpos('upperarm_'+s)+d*.02;c=(headpos('upperarm_l')+headpos('upperarm_r'))/2;L=math.sqrt(max(.01,(ARMLEN*k)**2-((headpos('upperarm_l')-headpos('upperarm_r')).length/2-.0245)**2))
      arm(s,c+d*L+lat*(.0245*sg(s))+fr*x,lat*sg(s),d-lat*(.055*sg(s)),lat*-sg(s)-d*.055,.03,shrug=shrug)
def reach(s,d,pole,palm,shrug=0,k=.992):
  """One straight arm in direction d, fingers closed."""
  d=V(d).normalized()
  if shrug: a=headpos('upperarm_'+s);arm(s,a+d*ARMLEN*k,pole,d,palm,.03,shrug)
  a=headpos('upperarm_'+s);arm(s,a+d*ARMLEN*k,pole,d,palm,.03)
def waist(s): # hand on the waist, fingers to the front
  l=sg(s);arm(s,pel(.150*l,.045,.085),pd(l,.55,.1),pd(-.45*l,-1,-.25),pd(-l,.35,0),.2)
def reverse_prayer():
  for s in 'lr': l=sg(s);arm(s,che(.030*l,.150,-.035),cd_(l,.75,-.35),cd_(-.10*l,.10,1),cd_(-l,0,-.08),.03)
def lotus(flex=0,only=None,floor=False):
  if not floor: return lotus_(flex,only)
  for f in range(-20,96,5):   # the knees come up until they rest on the floor
    lotus_(f,only)
    if min(headpos('calf_'+x).z for x in (only or 'lr'))>=.058: return
def lotus_(flex=0,only=None):
  """Feet on the opposite hip creases, soles up, right foot first. flex: how far the knees come towards the chest, in degrees."""
  q_=Q(V((1,0,0)),math.radians(-flex));L=lambda v:HIP()+carried('pelvis')@(q_@V(v));D_=lambda v:carried('pelvis')@(q_@V(v))
  if only in(None,'r'): leg('r',L((.045,-.150,.050)),D_((-1,-.55,-.15)),D_((1,.10,.12)),D_((.1,-.45,-1)))
  if only in(None,'l'): leg('l',L((-.045,-.176,.076)) if only is None else L((-.045,-.150,.050)),D_((1,-.55,-.15)),D_((-1,.10,.12)),D_((-.1,-.45,-1)))
def flat_feet(ax,w=.05,turn=.06):
  for s in 'lr': leg(s,(ax,w*sg(s),.066),(1,.05*sg(s),0),(1,turn*sg(s),0))
# ------------------------------------------------------------ sun salutations
@P_
def urdhva_hastasana(): T((0,0,.822),(90,91,93,95,108,122));flat_feet(-.02);raised((-.03,0,1))
def fold(angs=(-8,-36,-66,-86,-94,-96),x=-.05,w=.05): T((x,0,.800),angs);flat_feet(x-.03,w)
@P_
def uttanasana():
  fold()
  for s in 'lr': arm(s,(.045,.165*sg(s),FLOOR_WRIST),(-1,.5*sg(s),.2),(1,0,0),DOWN,.03)
@P_
def ardha_uttanasana():
  T((-.07,0,.795),(-26,-24,-20,-14,14,32));flat_feet(-.08)
  for s in 'lr': arm(s,(.155,.150*sg(s),.165),(-.3,sg(s),0),(-.05,0,-1),(-1,0,0),.05)
@P_
def chaturanga():
  T((-.10,0,.205),(4,4,4,3,8,16))
  for s in 'lr': leg(s,(-.852,.055*sg(s),.128),(0,0,-1),(.28,0,-1),(1,0,.28),-62);arm(s,(.125,.185*sg(s),FLOOR_WRIST),(-1,.12*sg(s),.5),(1,0,0),DOWN,.03)
@P_
def urdhva_mukha_svanasana():
  T((-.075,0,.165),(20,40,62,80,104,124))
  for s in 'lr': leg(s,(-.825,.065*sg(s),.058),(0,0,-1),(-1,0,-.18),(-.18,0,-1))
  a=headpos('upperarm_l');side_arms(a.x-.03,FLOOR_WRIST,(-1,0,0),(1,0,0),DOWN,.17,.03)
@P_
def utkatasana(): T((-.225,0,.525),(66,68,72,76,92,110));flat_feet(0,.045);raised((.22,0,1))
def lunge(hip,front,back,angs,turn=None,w=.05,knee=(1,0,.2)):
  T(hip,angs,0,turn);leg('r',(front,-w,.066),knee,(1,-.02,0));leg('l',(back,w,.066),(.3,.5,-.4),(.72,.70,0))
@P_
def virabhadrasana_1(): lunge((-.03,0,.465),.345,-.63,(84,88,92,95,108,122));raised((-.03,0,1))
# ------------------------------------------------------------ standing
@P_
def padangusthasana():
  fold(w=.085)
  for s in 'lr': grab(s,s,(.25,-.15*sg(s),-1),(-1,0,-.2),(-.1,sg(s),.35))
@P_
def padahastasana():
  T((-.05,0,.822),(-8,-36,-66,-86,-94,-96))
  for s in 'lr': leg(s,(-.08,.085*sg(s),.088),(1,0,0),(1,.04*sg(s),0));arm(s,(.125,.088*sg(s),.026),(-.1,sg(s),.45),(-1,0,-.04),(0,0,1),.03)
@P_
def utthita_trikonasana():
  triangle((38,18,8,3,4,8));x=headpos('foot_l').x;grab('l','l',(.25,.1,-1),(-.3,.9,0),(-.2,-1,.2),at=toe_of('l')+V((-.02,-.012,.012)));reach('r',(.02,0,1),(0,.6,0),(0,-1,0))
@P_
def parivrtta_trikonasana():
  T((-.11,0,.705),(2,-2,-6,-8,-8,-6),0,tw(-12,-38,-64,-88,-98,-112));leg('r',(-.11+.36,-.055,.066),(1,0,.2),(1,-.02,0));leg('l',(-.11-.37,.075,.066),(.3,.3,0),(.72,.70,0))
  a=headpos('upperarm_l');arm('l',(.235,-.150,FLOOR_WRIST),(-.3,0,.3),(1,0,0),DOWN,.03);reach('r',(.03,0,1),(-1,0,0),(0,-1,0))
@P_
def utthita_parsvakonasana():
  trunk((-.055,0,.455),(40,30,24,21,22,24),True,dict(head=28,neck_01=14));leg('l',(.395,0,.066),(1,-.12,.3),(1,-.06,0));leg('r',(-.055-.091-.64,.02,.066),(0,-1,.2),(.12,-1,0))
  arm('l',(.375,.115,FLOOR_WRIST),(-.2,.4,.2),(1,0,0),DOWN,.03);reach('r',(1,0,.42),(0,1,.4),(.35,-.45,-.85),14)
@P_
def parivrtta_parsvakonasana():
  lunge((-.09,0,.455),.300,-.70,(30,26,22,20,20,22),tw(-14,-42,-70,-96,-108,-124));arm('l',(.300,-.160,FLOOR_WRIST),(0,-1,.2),(1,0,0),DOWN,.03);reach('r',(1,-.05,.42),(-.3,0,1),(.4,-.25,-.9),12)
def wide_fold(angs=(-52,-72,-84,-90,-92,-94)):
  T((0,.05,.722),angs,-90)
  for s in 'lr': l=sg(s);x=.091+math.sqrt((LEG_*.997)**2-(.722-.066)**2);leg(s,(x*l,.05,.066),(.1*l,-1,0),(.05*l,-1,0))
@P_
def prasarita_a():
  wide_fold()
  for s in 'lr': arm(s,(.150*sg(s),.03,FLOOR_WRIST),(.25*sg(s),1,.3),(0,-1,0),DOWN,.03)
@P_
def prasarita_b():
  wide_fold();waist('l');waist('r')
@P_
def prasarita_c():
  wide_fold((-52,-72,-84,-90,-92,-94));a=(headpos('upperarm_l')+headpos('upperarm_r'))/2
  for s in 'lr': arm(s,(a.x+.030*sg(s),a.y-.44,a.z-.12),(sg(s),0,.3),(-.5*sg(s),-.7,-.4),(-sg(s),0,0),.9)
@P_
def prasarita_d():
  wide_fold()
  for s in 'lr': grab(s,s,(.75*sg(s),-.35,-.55),(0,.6,-.6),(0,.5,1))
@P_
def parsvottanasana():
  T((-.10,0,.705),(-46,-60,-68,-72,-74,-76));leg('r',(.26,-.045,.066),(1,0,.2),(1,-.02,0));leg('l',(-.47,.055,.066),(.3,.3,0),(.72,.70,0));reverse_prayer()
@P_
def utthita_hasta_padangusthasana_a():
  T((0,0,.822),(90,86,83,82,86,88));leg('l',(-.0,.05,.066),(1,0,0),(1,.04,0));straight('r',(c_(33),-.03,s_(33)),toe=(-.35,0,1));grab('r','r',(1,.05,.1),(-.1,.2,-1),(0,-.3,-1));waist('l')
@P_
def utthita_hasta_padangusthasana_b():
  trunk((0,0,.824),(92,93,94,94,92,90),True,dict(head=-38,neck_01=-15));leg('r',(-.045,0,.066),(-.1,-1,0),(-.1,-1,0));h=headpos('thigh_l');d=N(c_(36),-.10,s_(36));leg('l',h+d*LEG_*.998,(0,-.3,1),(-.25,-.55,1),-d);grab('l','l',(1,0,.15),(-.1,.3,-1),(0,.2,-1));waist('r')
@P_
def utthita_hasta_padangusthasana_c():
  T((0,0,.822),(92,92,92,92,90,90));leg('l',(-.0,.05,.066),(1,0,0),(1,.04,0));straight('r',(c_(14),-.02,s_(14)),toe=(.55,0,1));waist('l');waist('r')
@P_
def ardha_baddha_padmottanasana():
  T((-.05,0,.800),(-8,-36,-66,-86,-94,-96));leg('l',(-.08,.03,.066),(1,0,0),(1,.04,0));lotus(0,'r');arm('l',(.050,.175,FLOOR_WRIST),(-1,.5,.2),(1,0,0),DOWN,.03);t=toe_of('r');arm('r',pel(.055,.115,.085),pd(-1,.6,.3),pd(1,-.35,-.25),pd(.2,-1,0),.7)
# ------------------------------------------------------------ seated
SX,SZ=-.42,.105
def ext(s,y=None,foot=(.10,0,1)):   # a straight leg along the floor
  leg(s,(headpos('thigh_'+s).x+LEG_*.997,(.06 if y is None else y)*sg(s),.072),(.05,0,1),foot,(-1,0,.10))
def sit(angs,turn=None,z=SZ,x=SX): T((x,0,z),angs,0,turn)
FWD=(58,36,18,8,4,0)
@P_
def dandasana():
  sit((90,90,90,90,82,74));ext('l',.045);ext('r',.045)
  for s in 'lr': arm(s,(SX+.02,.200*sg(s),FLOOR_WRIST+.004),(-1,.3*sg(s),0),(1,0,0),DOWN,.03,shrug=-8)
def both_hands(foot='l',z=None):
  t=headpos('ball_'+foot);y=headpos('foot_'+foot).y
  for s in 'lr': arm(s,(t.x-.075,y+.058*sg(s),t.z-.035),(0,sg(s),-.5),(1,-.12*sg(s),.35),(0,-sg(s),0),.5)
@P_
def paschimottanasana_a():
  sit(FWD);ext('l',.045);ext('r',.045)
  for s in 'lr': grab(s,s,(1,0,.25),(0,-.2*sg(s),-1),(0,sg(s),-.6))
@P_
def paschimottanasana_d():
  sit((44,26,12,5,2,0));ext('l',.045);ext('r',.045);t=headpos('ball_l')
  arm('r',(t.x+.035,-.060,t.z-.02),(0,-1,-.5),(.12,1,.05),(-1,0,0),.12);arm('l',(t.x+.060,.055,t.z-.02),(0,1,-.5),(.1,-1,.05),(-1,0,0),.9)
@P_
def purvottanasana():
  T((-.045,0,.375),(158,157,156,156,190,214))
  for s in 'lr': x=to_floor(s,z=.072);leg(s,(-.045+x,.045*sg(s),.072),(.3,0,1),(1,0,-.10),(.10,0,1))
  a=headpos('upperarm_l');side_arms(a.x-.01,FLOOR_WRIST,(-1,0,0),(1,0,0),DOWN,.165,.03)
def wrapped(s,to,palm=None): # the arm goes round the back to a point near the other hip
  l=sg(s);arm(s,to,cd_(l,1,-.25),cd_(-l,-.15,-.25),cd_(.1*l,-1,0),.75)
@P_
def ardha_baddha_padma_paschimottanasana():
  sit(FWD);ext('l',.03);lotus(0,'r',True);wrapped('r',pel(.105,.125,.050));t=headpos('ball_l');arm('l',(t.x-.075,.092,t.z-.035),(0,1,-.4),(1,-.12,.35),(0,-1,0),.5)
@P_
def triang_mukha_eka_pada_paschimottanasana():
  sit(FWD);ext('l',.03);leg('r',(SX-.010,-.185,.048),(1,-.10,.12),(-1,-.10,-.02),(0,0,-1));both_hands()
def knee_floor(s,ank,pole,toe,up,ball=None):
  for k in range(30):   # the knee rests on the floor, not in it
    leg(s,ank,(pole[0],pole[1],pole[2]+.06*k),toe,up,ball)
    if headpos('calf_'+s).z>=.058: return
def janu(ank,pole,toe,up,z=SZ,ball=None): sit(FWD,z=z);ext('l',.03);knee_floor('r',ank,pole,toe,up,ball);both_hands()
@P_
def janu_sirsasana_a(): janu((SX+.165,-.030,.052),(.15,-1,-.06),(1,.25,.02),(0,-1,.35))
@P_
def janu_sirsasana_b(): janu((SX+.055,-.012,.045),(.42,-1,-.10),(1,.10,0),(0,-1,.3),z=.140)
@P_
def janu_sirsasana_c(): janu((SX+.185,-.035,.115),(.45,-1,-.20),(.12,.30,-1),(-.5,-1,-.2),ball=-55)
def knee_up(s='r',x=.165,y=.105): leg(s,(SX+x,y*sg(s),.066),(.55,.05*sg(s),1),(1,.05*sg(s),0))
def bind(hold=(0,.150,-.10),wrap=False):
  """The hands meet behind the back; the right hand takes the left wrist."""
  arm('l',che(-.035,hold[1]+.012,hold[2]),cd_(1,.8,-.2),cd_(-1,-.05,-.05),cd_(0,1,0),.5);arm('r',che(.045,hold[1]+.005,hold[2]+.015),cd_(-1,0,-.55) if wrap else cd_(-1,.8,-.2),cd_(1,-.05,-.05),cd_(0,-1,0),.8)
@P_
def marichyasana_a(): sit((56,40,26,16,10,4),tw(0,0,2,3,0,0));ext('l',.03);knee_up();bind(wrap=True)
@P_
def marichyasana_b(): sit((54,38,24,14,8,2));lotus(0,'l',True);knee_up();bind(wrap=True)
TW=tw(-6,-30,-55,-78,-96,-112)
def twist_bind():
  """Left arm round the raised right knee, hands clasped behind the back."""
  M_=V((SX-.085,-.150,.215));arm('l',M_+V((.050,-.010,-.012)),(.8,-1,-.25),(-1,.12,.12),(0,1,.1),.7);arm('r',M_+V((-.050,.012,.040)),(-1,-.1,.1),(.85,-.05,-.5),(.1,1,-.1),.8)
@P_
def marichyasana_c(): sit((88,90,90,90,90,90),TW);ext('l',.03);knee_up(x=.175,y=.09);twist_bind()
@P_
def marichyasana_d(): sit((86,88,90,90,90,90),TW);lotus(0,'l',True);knee_up(x=.175,y=.09);twist_bind()
@P_
def navasana():
  T((-.10,0,.112),(128,124,120,116,104,94))
  for s in 'lr': straight(s,(c_(47),0,s_(47)),toe=(c_(80),0,s_(80)))
  for s in 'lr': a=headpos('upperarm_'+s);arm(s,(a.x+ARMLEN*.99,.150*sg(s),a.z+.02),(0,sg(s),-.4),(1,0,.02),(0,-sg(s),0),.03)
@P_
def bhujapidasana():
  T((-.17,0,.430),(20,6,-10,-20,-14,-4))
  for s in 'lr': arm(s,(.080,.150*sg(s),FLOOR_WRIST),(-1,.25*sg(s),.1),(1,0,0),DOWN,.03)
  leg('l',(.385,-.020,.190),(.1,1,.75),(1,-.45,-.1),(.1,-.2,1));leg('r',(.360,.030,.150),(.1,-1,.75),(1,.45,-.1),(.1,.2,1))
@P_
def kurmasana():
  T((-.24,0,.120),(26,10,1,-3,-2,4))
  for s in 'lr':
    l=sg(s);leg(s,(.445,.330*l,.072),(-.1,.1*l,1),(.25,.10*l,1),(-1,-.2*l,.2));a=headpos('upperarm_'+s);arm(s,(a.x-.12,a.y+.475*l,FLOOR_WRIST),(0,0,1),(-.2,l,0),DOWN,.03)
@P_
def supta_kurmasana():
  T((-.24,0,.135),(28,12,3,-3,-8,-6));leg('l',(.215,-.030,.232),(-.1,1,.42),(.9,-.6,-.3),(.2,0,1));leg('r',(.180,.030,.275),(-.1,-1,.42),(.9,.6,-.3),(.2,0,1));bind((0,.120,-.13))
@P_
def garbha_pindasana():
  T((.02,.05,.058),(116,106,92,78,72,76),-62);lotus(30)
  for s in 'lr': h=headpos('head');l=sg(s);H=carried('head');arm(s,h+H@V((.098*l,-.030,-.060)),cd_(.35*l,-1,-.8),H@V((-.12*l,.22,1)),H@V((-l,.2,0)),.12)
@P_
def kukkutasana():
  T((-.05,.02,.245),(70,62,54,50,62,72),-50);lotus(30);f=carried('pelvis')@F;f=N(f.x,f.y,0);l_=V((-f.y,f.x,0))
  for s in 'lr': a=headpos('upperarm_'+s);arm(s,V((a.x,a.y,0))+f*.0+l_*(-.02*sg(s))+V((0,0,FLOOR_WRIST)),f*-1+l_*.3*sg(s),f,DOWN,.03)
def cobbler(angs,hd=-90):
  T((0,.05 if hd==-90 else 0,.105),angs,hd);
  for s in 'lr': l=sg(s);leg(s,HIP()+Q(UP,math.radians(hd+90))@V((.034*l,-.215,-.050)),Q(UP,math.radians(hd+90))@V((l,-.25,-.10)),Q(UP,math.radians(hd+90))@V((.18*l,-1,.12)),Q(UP,math.radians(hd+90))@V((l,.15,.25)))
  for s in 'lr': l=sg(s);t=headpos('ball_'+s);q_=Q(UP,math.radians(hd+90));arm(s,t+q_@V((.055*l,.055,.035)),q_@V((l,.2,-.1)),q_@V((-.75*l,-.75,-.35)),q_@V((-.2*l,.2,-1)),.7)
@P_
def baddha_konasana(): cobbler((90,)*6)
@P_
def baddha_konasana_fold(): cobbler((42,26,14,8,6,4),-50)
def wide_sit(x=-.22,a=38):
  for s in 'lr':
    l=sg(s);h=headpos('thigh_'+s);d=N(c_(a),l*s_(a),-.045);leg(s,h+d*LEG_*.998,(0,0,1),(.10*c_(a),.1*l*s_(a),1),(-c_(a),-l*s_(a),.1))
@P_
def upavistha_konasana_a():
  T((-.24,0,.105),(34,16,6,2,2,4));wide_sit()
  for s in 'lr': l=sg(s);b=headpos('foot_'+s).lerp(headpos('ball_'+s),.55);arm(s,b+V((-.05,.045*l,-.01)),(-.2,.5*l,1),(1,.30*l,.15),(0,-l,0),.5)
@P_
def upavistha_konasana_b():
  T((-.05,0,.112),(108,106,106,106,116,124))
  for s in 'lr':
    l=sg(s);h=headpos('thigh_'+s);d=N(c_(50)*c_(34),l*s_(34)*.9,s_(50));leg(s,h+d*LEG_*.998,(-.3,0,1),(-.15,.1*l,1),-d);b=headpos('foot_'+s).lerp(headpos('ball_'+s),.5);a=headpos('upperarm_'+s);arm(s,b-(b-a).normalized()*.075+V((0,.02*l,0)),(0,.4*l,-1),(b-a),(0,-l,-.2),.5)
SHO=(286,278,262,228,180,172)
@P_
def supta_konasana():
  on_shoulders(-.03,SHO)
  for s in 'lr': l=sg(s);h=headpos('thigh_'+s);r=math.sqrt((LEG_*.996)**2-(h.z-.180)**2);leg(s,(h.x-r*c_(36),h.y+l*r*s_(36),.180),(0,0,1),(-.35,.2*l,-1),(-1,0,.35))
  for s in 'lr': l=sg(s);t=headpos('ball_'+s);grab(s,s,(-.75,.55*l,.10),(0,0,-1),(0,l,1),curl=.9)
def lie(head=(180,180,180,180,176,176),x=-.10): T((x,0,.108),head)
@P_
def supta_padangusthasana_a():
  lie((178,170,160,148,136,128));leg('l',(headpos('thigh_l').x+LEG_*.997,.045,.055),(0,0,1),(.55,0,1),(-1,0,.5));straight('r',(-.30,-.02,1),toe=(-1,0,.12));grab('r','r',(-.35,.05,1),(1,.2,0),(1,-.6,0));arm('l',pel(.115,-.085,-.20),cd_(1,.6,0),pd(0,-.02,-1),pd(0,1,0),.06)
@P_
def supta_padangusthasana_b():
  lie();T((-.10,0,.108),(180,180,180,180,176,176),0,tw(0,0,0,0,30,55));leg('l',(headpos('thigh_l').x+LEG_*.997,.045,.055),(0,0,1),(.55,0,1),(-1,0,.5));h=headpos('thigh_r');d=N(-.38,-1,-.03);leg('r',h+d*LEG_*.998,(-.5,0,1),(-1,.38,.25),-d);t=toe_of('r');a=headpos('upperarm_r');grab('r','r',t-a,(.3,0,-1),(0,-.3,1),curl=.9);arm('l',pel(.115,-.085,-.20),cd_(1,.6,0),pd(0,-.02,-1),pd(0,1,0),.06)
@P_
def ubhaya_padangusthasana():
  T((-.05,0,.112),(112,108,106,106,118,128))
  for s in 'lr': straight(s,(c_(62),0,s_(62)),toe=(-.25,0,1))
  for s in 'lr': t=toe_of(s);a=headpos('upperarm_'+s);grab(s,s,t-a,(.4,0,-1),(0,.5*sg(s),-1))
@P_
def urdhva_mukha_paschimottanasana():
  T((-.05,0,.112),(108,102,97,92,84,80))
  for s in 'lr': straight(s,(c_(75),0,s_(75)),toe=(-.35,0,1))
  for s in 'lr': l=sg(s);b=headpos('foot_'+s).lerp(headpos('ball_'+s),.45);arm(s,b+V((-.02,.055*l,-.085)),(-.2,l,-.6),(.05,-.2*l,1),(0,-l,0),.45)
@P_
def setu_bandhasana():
  T((-.02,0,.500),(200,206,210,218,246,262))
  for s in 'lr': x=to_floor(s);l=sg(s);leg(s,(-.02+x,.045*l,.066),(.3,0,1),(1,.35*l,-.02))
  arm('l',che(-.150,-.105,.105),cd_(.7,-1,-.9),cd_(-1,.45,.35),cd_(0,1,0),.15);arm('r',che(.150,-.130,.085),cd_(-.7,-1,-.9),cd_(1,.45,.35),cd_(0,1,0),.15)
# ------------------------------------------------------------ finishing
@P_
def urdhva_dhanurasana():
  T((.03,0,.672),(168,186,206,228,262,280))
  for s in 'lr': leg(s,(.375,.085*sg(s),.066),(.7,0,1),(1,.05*sg(s),0))
  a=headpos('upperarm_l')
  for s in 'lr': arm(s,(a.x-.075,.155*sg(s),FLOOR_WRIST),(-1,.4*sg(s),.2),(1,0,0),DOWN,.03,shrug=24)
SHS=(270,268,258,228,180,172)
def on_shoulders(hx,angs):
  """Lifts or lowers the figure until the shoulders rest on the floor."""
  z=.45
  for _ in range(3): T((hx,0,z),angs);z+=.112-headpos('upperarm_l').z
def back_support():
  for s in 'lr': l=sg(s);arm(s,pel(.075*l,.100,.175),(1,.18*l,-1),pd(-.20*l,-.06,-1),pd(0,-1,0),.06)
@P_
def salamba_sarvangasana():
  on_shoulders(-.01,SHS)
  for s in 'lr': straight(s,(0,0,1),toe=(-.18,0,1),up=(-1,0,-.18))
  back_support()
def floor_arms():
  for s in 'lr': arm(s,(headpos('upperarm_l').x+.46,.030*sg(s),.045),(0,sg(s),.2),(1,-.5*sg(s),0),(0,-sg(s),0),.9)
@P_
def halasana():
  on_shoulders(-.02,SHO)
  for s in 'lr': r=to_floor(s,z=.172);leg(s,(-.02-r,.045*sg(s),.172),(0,0,1),(-.45,0,-1),(-1,0,.45),20)
  floor_arms()
@P_
def karnapidasana():
  on_shoulders(-.10,(330,306,272,226,180,172))
  for s in 'lr':
    l=sg(s)
    for k in range(40):   # the knees come down beside the ears
      leg(s,(-.40-.012*k,.125*l,.050),(-.2,.5*l,-1),(-1,0,-.05),(0,0,-1))
      if headpos('calf_'+s).z>=.060: break
  floor_arms()
@P_
def urdhva_padmasana():
  on_shoulders(.03,SHS);lotus(-6)
  for s in 'lr': k=headpos('calf_'+s);l=sg(s);a=headpos('upperarm_'+s);d=(k-a).normalized();arm(s,k-d*.105+V((0,0,-.035)),(1,l,0),(d.x,d.y,d.z+.1),(0,-.25*l,1),.25)
@P_
def pindasana():
  on_shoulders(-.03,(308,292,268,228,180,172));lotus(48)
  for s in 'lr': l=sg(s);k=headpos('calf_'+s);c=(headpos('calf_l')+headpos('calf_r'))/2;arm(s,V((c.x-.105,.075*l,c.z+.10)),(-.1,l,-.3),(.05,-l,.05),(1,.1*l,-.1),.6)
@P_
def matsyasana():
  T((.10,0,.112),(166,148,146,170,222,252));lotus(-62)
  for s in 'lr': l=sg(s);f='r' if s=='l' else 'l';b=headpos('ball_'+f);arm(s,b+V((-.075,.03*l,.055)),(-.4,l,-.4),(1,-.15*l,-.35),(0,0,-1),.7)
@P_
def uttana_padasana():
  T((-.05,0,.115),(166,150,146,168,222,252))
  for s in 'lr': straight(s,(c_(42),0,s_(42)),toe=(1,0,.75))
  raised((c_(42),0,s_(42)),shrug=0)
@P_
def sirsasana():
  T((0,0,.790),(270,270,270,270,270,270))
  for s in 'lr': straight(s,(0,0,1),toe=(-.18,0,1),up=(-1,0,-.18))
  for s in 'lr': l=sg(s);arm(s,(.085,.040*l,.045),(-1,.55*l,-.6),(.75,-.65*l,.25),(-.6,-.7*l,0),.6)
@P_
def padmasana():
  trunk((0,.05,.105),(90,)*6,True);lotus(floor=True)
  for s in 'lr': k=headpos('calf_'+s);arm(s,k+V((-.085*sg(s),.070,.085)),(.55*sg(s),.8,-.6),(.35*sg(s),-1,-.35),(-.1*sg(s),-.4,1),.1);jnana_fingers(s)
def cross_bind():
  for s in 'lr': l=sg(s);arm(s,pel(-.115*l,.100+.02*(s=='l'),.075),cd_(l,.9,-.3),pd(-.75*l,-.95,-.15),pd(.6*l,-.6,-.2),.75)
@P_
def baddha_padmasana(): T((0,.05,.105),(90,)*6,-62);lotus(floor=True);cross_bind()
@P_
def yoga_mudra(): T((-.12,0,.105),(56,32,12,3,2,0),-28);lotus(floor=True);cross_bind()
@P_
def utpluti():
  T((-.05,.02,.190),(74,70,66,64,78,90),-50);lotus(16);f=carried('pelvis')@F;f=N(f.x,f.y,0);l_=V((-f.y,f.x,0));l_=V((f.y*-1,f.x,0))
  for s in 'lr': a=headpos('upperarm_'+s);arm(s,V((a.x,a.y,0))+l_*(.02*sg(s))+V((0,0,FLOOR_WRIST)),f*-1,f,DOWN,.03)
VIEWA={'kurmasana':(-32,30),'supta-kurmasana':(-32,30),'upavistha-konasana-a':(-32,30),'upavistha-konasana-b':(-28,10),'supta-konasana':(42,20),'parsvottanasana':(28,14),'supta-padangusthasana-b':(-20,34),'prasarita-c':(-52,10)}
AST=[n for n in X if X[n].__module__==__name__ and n!='paschimottanasana']

def lowest():
  """The lowest point of skin and clothes: nothing may be under the floor."""
  z=9
  for o in(body,top,legs):
    o.hide_viewport=False;dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh();c=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',c);z=min(z,c[2::3].min());o.evaluated_get(dg).to_mesh_clear();o.hide_viewport=True
  return round(float(z),3)

def _pa(): X['paschimottanasana-a']()
X['paschimottanasana']=_pa
