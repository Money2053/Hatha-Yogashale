# Every pose as joint positions in metres. x to the right, y away from the viewer, z up. Written for this site.
from person import *
c_,s_=lambda a:math.cos(math.radians(a)),lambda a:math.sin(math.radians(a))
N=lambda *a:V(a).normalized()
DOWN,UP=V((0,0,-1)),V((0,0,1));FLOOR_WRIST=.040
def trunk(hip,angs,front=False,turn=None):
  """angs: pelvis, spine 1-3, neck, head; direction of each part, 90 is upright. front: chest to the viewer, leaning sideways."""
  [bpy.data.objects.remove(o) for o in PROPS];PROPS.clear();reset();names=['pelvis','spine_01','spine_02','spine_03','neck_01','head']
  mid=(rj('thigh_l')+rj('thigh_r'))/2
  for n,a in zip(names,angs):
    u=V((c_(a),0,s_(a)));f=V((0,-1,0)) if front else V((s_(a),0,-c_(a)));R=two(U,F,u,f)
    if turn and n in turn: R=Q(u,math.radians(turn[n]))@R
    if n=='pelvis':
      m=R.to_matrix().to_4x4()@rest[n].to_3x3().to_4x4();m.translation=V(hip)+R@(rest[n].translation-mid);PB[n].matrix=m;bpy.context.view_layer.update()
    else: setrot(n,R)
def leg(s,ankle,pole,toe,up=(0,0,1),ball=None):
  limb('thigh_'+s,'calf_'+s,V(ankle),V(pole),V((-1,0,0)) if False else HL)
  R=two(FT[s],U,V(toe),V(up));setrot('foot_'+s,R);setrot('ball_'+s,R if ball is None else Q(R@V((1,0,0)),math.radians(ball))@R)
HL=V((1,0,0));FT={s:N(*( (rj('ball_'+s)-rj('foot_'+s))*V((1,1,0)) )) for s in 'lr'}
def arm(s,wrist,pole,fingers,palm,curl=.12,shrug=0,flat=.6):
  if shrug: # the shoulder blade follows a raised arm
    n='clavicle_'+s;R=carried('spine_03');ax=R@V((0,-1,0));setrot(n,Q(ax,math.radians(shrug)*(1 if s=='r' else -1)*-1)@carried(n))
  h=(rj('hand_'+s)-rj('lowerarm_'+s)).normalized().cross((rj('lowerarm_'+s)-rj('upperarm_'+s)).normalized()).normalized()*-1
  limb('upperarm_'+s,'lowerarm_'+s,V(wrist),V(pole),h);hand(s,V(fingers),V(palm),curl,flat if not isinstance(curl,dict) and curl<.16 else 0)
W=.085  # half the distance between feet, knees or hands
def side_legs(ax,az=.066,pole=(1,0,0),toe=(1,0,0),up=(0,0,1),w=W,dx=.0,ball=None):
  for s in 'lr': leg(s,(ax+(dx if s=='l' else 0),w*sg(s),az),pole,toe,up,ball)
def side_arms(x,z,pole,fing,palm,w=.15,curl=.12,dx=0,shrug=0):
  for s in 'lr': arm(s,(x+(dx if s=='l' else 0),w*sg(s),z),pole,fing,palm,curl,shrug)
FLAT=dict(toe=(1,0,0),up=(0,0,1))
def kneeling(hipx,hipz,angs,kneex):
  trunk((hipx,0,hipz),angs)
  for s in 'lr':
    kn=V((kneex,W*sg(s),.055));leg(s,(kneex-.392,W*sg(s),.045),(1,0,-.4),(-1,0,-.04),(0,0,-1))
X={}
PROPS=[];TAN=material('cork','#C7A878',.9);WALLM=material('wall','#9C8C70',.95);CUSH=material('cushion','#B9876A',.9,sheen=.3)
def prop(size,at,mat,bevel=.012,cyl=False):
  if cyl: bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=size[2]/2,depth=size[1],location=at,rotation=(math.pi/2,0,0))
  else: bpy.ops.mesh.primitive_cube_add(size=1,location=at)
  o=bpy.context.object
  if not cyl: o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=4;o.data.materials.append(mat)
  for q_ in o.data.polygons:q_.use_smooth=True
  PROPS.append(o)
def block(x,h,w=.12,d=.22,y=0): prop((w,d,h),(x,y,h/2),TAN)
def P_(f): X[f.__name__.strip('_').replace('_','-')]=f;return f
def stand(angs=(90,)*6,hx=0,hz=.822): trunk((hx,0,hz),angs);side_legs(-.02)
def hang(dx=.03,z=.70,x=.0):
  for s in 'lr': arm(s,(x+dx,.215*sg(s),z),(-1,.25*sg(s),0),(.12,0,-1),(0,-sg(s),0),.25)
@P_
def tadasana(): stand();hang()
@P_
def tadasana_sway(): trunk((.10,0,.812),(103,108,104,84,76,88));side_legs(-.03,pole=(1,0,0));hang(-.02,.70,.02)
def tree(foot,toe,knee,arms):
  trunk((0,0,.824),(90,)*6,True);leg('r',(-.055,0,.066),(-.25,-1,0),(-.12,-1,0));leg('l',foot,knee,toe[0],toe[1])
  if arms=='up':
    for s in 'lr': arm(s,(.022*sg(s),-.03,1.70),(sg(s),.15,0),(0,0,1),(-sg(s),0,0),.04,shrug=28,flat=1)
  else: heart()
def heart(y=-.215,z=1.16):
  o=headpos('spine_03')
  for s in 'lr': arm(s,(.020*sg(s),y,z),(sg(s)*1,.1,-.75),(0,-.18,1),(-sg(s),0,0),.03,flat=1)
@P_
def vrksasana(): tree((.030,-.03,.52),((-.25,-.1,-1),(-1,0,.15)),(1,-.25,.1),'up')
@P_
def tree_low(): tree((.050,-.03,.34),((-.25,-.15,-1),(-1,0,.15)),(1,-.3,.2),'heart')
@P_
def tree_toe(): tree((.10,-.05,.150),((-.12,-.35,-1),(-1,-.1,.2)),(1,-.45,.2),'heart')
def wide(l,r,hx,hz,lp,rp): # chest to the viewer; the person's left is on our right
  leg('l',l,lp,(1,-.06,0));leg('r',r,rp,(-.45,-1,0))
@P_
def virabhadrasana_2():
  trunk((-.10,0,.520),(90,)*6,True,dict(head=78,neck_01=30));wide((.385,0,.066),(-.70,.02,.066),0,0,(1,-.35,.3),(-.2,-1,.3))
  arm('l',(.66,-.01,1.0-.02),(0,.4,-1),(1,0,0),(0,0,-1),.03);arm('r',(-.86,-.01,.98),(0,.4,-1),(-1,0,0),(0,0,-1),.03)
@P_
def warrior_lean():
  trunk((.02,0,.52),(78,72,66,62,64,72),True,dict(head=78,neck_01=30));wide((.30,0,.066),(-.62,.02,.066),0,0,(1,-.35,.3),(-.2,-1,.3))
  arm('l',(.92,-.01,.80),(0,.4,-1),(1,0,-.2),(0,0,-1),.05);arm('r',(-.42,-.01,.82),(0,.4,-1),(-1,0,-.25),(0,0,-1),.05)
def wide_base(): wide((.40,0,.066),(-.40,.02,.066),0,0,(.3,-1,0),(-.2,-1,0))
@P_
def wide_stand():
  trunk((0,0,.725),(90,)*6,True);wide_base()
  for s in 'lr': arm(s,(.25*sg(s),-.02,.61),(.4*sg(s),1,0),(.05*sg(s),0,-1),(-sg(s),0,0),.25)
@P_
def wide_arms():
  trunk((0,0,.725),(90,)*6,True,dict(head=60,neck_01=25));wide_base()
  for s in 'lr': arm(s,(.76*sg(s),-.01,1.16),(0,.4,-1),(sg(s),0,0),(0,0,-1),.03)
def triangle(angs,hx=-.05): trunk((hx,0,.715),angs,True,dict(head=20,neck_01=10));wide_base()
def up_down(low,lowf=(0,0,-1)):
  a=headpos('upperarm_r');arm('l',low,(0,.6,.2),lowf,(0,-1,0) if lowf[2]<0 else (0,0,-1),.12);a=headpos('upperarm_r');arm('r',(a.x+.02,0,a.z+.46),(0,.6,0),(0,0,1),(0,-1,0),.05)
@P_
def trikonasana(): triangle((42,24,14,8,8,10));up_down((.44,-.045,.215))
@P_
def trikonasana_block(): triangle((46,30,22,16,14,14));up_down((.46,-.07,.395));block(.47,.23,.13,.09,-.07)
@P_
def trikonasana_drop():
  triangle((48,20,-8,-26,-30,-34));arm('l',(.40,-.05,.24),(.4,-.4,.4),(0,0,-1),(0,-1,0),.15);a=headpos('upperarm_r');arm('r',(a.x+.20,-.10,a.z+.40),(0,.6,0),(.35,0,1),(0,-1,0),.2)
def dog(hx,hz,angs,fx,ankle,hands,toe,knee=(1,0,.1),ball=0,pole=(0,1,.4)):
  trunk((hx,0,hz),angs);
  for s in 'lr': leg(s,(fx,W*sg(s),ankle),knee,toe[0],toe[1],ball)
  for s in 'lr': arm(s,(hands,.16*sg(s),FLOOR_WRIST),(-.2,sg(s),.35),(1,0,0),DOWN,.02,shrug=22)
@P_
def adho_mukha_svanasana(): dog(-.10,.745,(-46,-47,-46,-44,-50,-54),-.48,.085,.70,((1,0,-.22),(.22,0,1)),ball=-12)
@P_
def dog_low(): dog(-.14,.715,(-43,-44,-43,-41,-47,-52),-.49,.125,.70,((1,0,-.6),(.6,0,1)),ball=-31)
@P_
def dog_round(): dog(-.09,.735,(-28,-48,-70,-88,-84,-76),-.47,.085,.44,((1,0,-.22),(.22,0,1)),ball=-12)
@P_
def dog_wall():
  trunk((-.20,0,.815),(4,1,-1,-1,-3,-5));side_legs(-.235)
  for s in 'lr': arm(s,(.785,.14*sg(s),.80),(0,sg(s),.3),(.12,0,1),(1,0,0),.02,shrug=18)
  prop((.07,1.1,1.45),(.838,.1,.725),WALLM,.004)
@P_
def standing_forward():
  trunk((-.08,0,.80),(8,-25,-52,-76,-86,-84));side_legs(-.10,pole=(1,0,0))
  for s in 'lr': arm(s,(.12,.15*sg(s),.06),(-1,.5*sg(s),0),(1,0,-.10),DOWN,.06)
def lying_front(): 
  for s in 'lr': leg(s,(-.80,.075*sg(s),.048),(0,.1*sg(s),-1),(-1,0,-.06),(0,0,-1))
@P_
def prone():
  trunk((-.045,0,.108),(1,2,2,1,8,14));lying_front();side_arms(.30,FLOOR_WRIST,(-1,0,.6),(1,0,0),DOWN,.20,.03)
@P_
def bhujangasana(): trunk((-.045,0,.105),(8,20,38,54,66,78));lying_front();side_arms(.34,FLOOR_WRIST,(-1,0,.15),(1,0,0),DOWN,.18,.03)
@P_
def sphinx():
  trunk((-.045,0,.100),(5,14,28,42,58,74));lying_front()
  sh=headpos('upperarm_r')
  for s in 'lr': arm(s,(sh.x+.215,.18*sg(s),FLOOR_WRIST+.01),(-.35,0,-1),(1,0,0),DOWN,.03)
@P_
def cobra_push():
  trunk((-.06,0,.14),(24,44,66,84,106,124));lying_front();side_arms(.24,FLOOR_WRIST,(-1,0,0),(1,0,0),DOWN,.18,.03,shrug=20)
def fours(angs,hands=.30): kneeling(-.17,.418,angs,-.17);side_arms(hands,FLOOR_WRIST,(-1,.3,0),(1,0,0),DOWN,.16,.03)
@P_
def all_fours(): fours((4,2,0,2,4,0))
@P_
def marjaryasana(): fours((40,28,2,-34,-60,-78),.27)
@P_
def bitilasana(): fours((-18,-10,6,28,48,62),.30)
@P_
def balasana():
  trunk((-.20,0,.255),(12,5,-4,-12,-14,-10))
  for s in 'lr': leg(s,(-.335,.09*sg(s),.055),(1,.30*sg(s),-.12),(-1,0,-.04),(0,0,-1))
  side_arms(.68,FLOOR_WRIST,(0,.6,1),(1,0,0),DOWN,.15,.03,shrug=20)
def long_sit(angs,ankle=(.32,.075),knee=(.05,0,1),hip=(-.42,0,.105)):
  trunk(hip,angs)
  for s in 'lr': leg(s,(ankle[0],.06*sg(s),ankle[1]),knee,(.12,0,1),(-1,0,.12))
@P_
def seated_legs(): long_sit((88,90,90,90,90,90));side_arms(-.05,.23,(-1,.4,-.2),(1,0,-.12),DOWN,.12)
@P_
def paschimottanasana(): long_sit((52,34,20,10,4,-2));side_arms(.34,.17,(0,.8,-.6),(1,0,-.15),(0,0,-1),.085,.25)
@P_
def fold_round(): long_sit((88,72,46,14,-6,-24));side_arms(.27,.19,(0,.8,-.5),(1,0,-.1),(0,0,-1),.085,.25)
@P_
def fold_bent(): long_sit((68,54,40,28,20,14),(.255,.075),(0,0,1),(-.42,0,.165));side_arms(.27,.20,(0,.8,-.6),(1,0,-.15),(0,0,-1),.10,.3);prop((.34,.40,.055),(-.45,0,.028),CUSH,.026)
@P_
def kneel():
  trunk((-.24,0,.215),(90,)*6)
  for s in 'lr': leg(s,(-.27,.075*sg(s),.045),(1,.05*sg(s),0),(-1,0,-.04),(0,0,-1))
  side_arms(.03,.28,(-1,.4,-.2),(1,0,-.2),DOWN,.10)
@P_
def setu_bandha():
  trunk((.06,0,.415),(206,212,216,214,186,176));side_legs(.385,pole=(.6,0,1));side_arms(.09,FLOOR_WRIST-.004,(0,.6,.1),(1,0,0),DOWN,.21,.03)
@P_
def setu_block(): setu_bandha();block(.045,.30,.15,.24)
def supine(): trunk((-.03,0,.112),(180,180,180,180,176,176))
@P_
def supine_bent(): supine();side_legs(.31,pole=(0,0,1));side_arms(-.06,FLOOR_WRIST,(0,.6,.3),(1,0,0),DOWN,.23,.08)
def corpse_arms():
  for s in 'lr': arm(s,(-.10,.30*sg(s),FLOOR_WRIST+.005),(0,.7*sg(s),.2),(1,.25*sg(s),0),(0,-.15*sg(s),1),.38)
@P_
def savasana():
  supine()
  for s in 'lr': leg(s,(.73,.13*sg(s),.052),(0,.15*sg(s),1),(.45,.45*sg(s),1),(-1,0,.45))
  corpse_arms()
@P_
def savasana_bolster():
  supine()
  for s in 'lr': leg(s,(.655,.12*sg(s),.052),(0,.12*sg(s),1),(.45,.40*sg(s),1),(-1,0,.45))
  corpse_arms();prop((.17,.56,.17),(.33,0,.085),CUSH,.02,True)
JN=dict(index=.86,thumb=0,middle=.18,ring=.22,pinky=.26)
def lotus_seat(lean=90):
  trunk((0,.02,.125),(90,)*6,True)
  leg('r',(.115,-.165,.062),(-1,-.36,.16),(.80,.42,-.16),(.12,-.5,1));leg('l',(-.105,-.235,.056),(1,-.36,.16),(-.86,.20,-.16),(-.12,-.5,1))
@P_
def sukhasana():
  lotus_seat()
  for s in 'lr': arm(s,(.232*sg(s),-.235,.235),(.55*sg(s),.8,-.6),(.22*sg(s),-1,-.50),(-.1*sg(s),-.5,1),JN)
@P_
def anjali(): lotus_seat();heart(-.20,.46)
@P_
def dhyana():
  lotus_seat();arm('l',(.098,-.205,.190),(1,.35,-.3),(-1,-.06,-.02),(0,-.35,1),.05,flat=.9);arm('r',(-.098,-.200,.214),(-1,.35,-.3),(1,-.06,-.02),(0,-.35,1),.05,flat=.9)

@P_
def body_front():
  trunk((0,0,.822),(90,)*6,True)
  for s in 'lr': leg(s,(.115*sg(s),.02,.066),(0,-1,0),(.25*sg(s),-1,0));arm(s,(.262*sg(s),-.01,.70),(.3*sg(s),1,0),(.10*sg(s),0,-1),(-sg(s),-.2,0),.2)
@P_
def hinge():
  trunk((0,0,.80),(6,2,-2,-6,-8,-8));side_legs(-.02,pole=(1,0,0))
  for s in 'lr': arm(s,(.44,.16*sg(s),.34),(-1,.3*sg(s),0),(.1,0,-1),(0,-sg(s),0),.2)
@P_
def hinge_bent():
  trunk((-.17,0,.62),(-2,-12,-22,-30,-40,-42));side_legs(-.02,pole=(1,0,0))
  for s in 'lr': arm(s,(.27,.17*sg(s),.14),(-1,.4*sg(s),.2),(.5,0,-1),(-1,0,-.4),.15)
@P_
def nadi():
  sukhasana();setrot('head',Q(V((1,0,0)),.04)@carried('head'))
  n=headpos('head')+carried('head')@(V((0,-.128,1.443))-rj('head'))
  arm('r',(n.x-.036,n.y-.062,n.z-.098),(-1,-.2,-.5),(.30,.10,1),(.15,1,-.05),dict(index=1.25,middle=1.25,thumb=0,ring=.25,pinky=.32))
CLOSED={'nadi','sukhasana','dhyana','anjali','savasana','savasana-bolster','balasana'}
