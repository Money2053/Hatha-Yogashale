# Every pose as joint positions in metres. x to the right, y away from the viewer, z up. Written for this site.
from person import *
c_,s_=lambda a:math.cos(math.radians(a)),lambda a:math.sin(math.radians(a))
N=lambda *a:V(a).normalized()
DOWN,UP=V((0,0,-1)),V((0,0,1));FLOOR_WRIST=.034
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
for o_ in col.objects:   # while posing, only the skeleton is updated; pictures still show everything
  if o_.type=='MESH': o_.hide_viewport=True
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
def points(o,bones,least=.5):
  """Where the skin or cloth that follows these bones is now."""
  o.hide_viewport=False;dg=bpy.context.evaluated_depsgraph_get();sub_=[m for m in o.modifiers if m.type!='ARMATURE'];st=[m.show_viewport for m in sub_]
  for m in sub_: m.show_viewport=False
  dg.update();me=o.evaluated_get(dg).to_mesh();ix_={o.vertex_groups[b].index for b in bones};out=np.array([list(me.vertices[v.index].co) for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in ix_)>least]);o.evaluated_get(dg).to_mesh_clear()
  for m,x in zip(sub_,st): m.show_viewport=x
  o.hide_viewport=True;return out
def gap(foot,legp):
  """Sideways distance between the sole and the standing leg, at the same height and depth."""
  best=9
  for f_ in foot:
    m=legp[(abs(legp[:,2]-f_[2])<.022)&(abs(legp[:,1]-f_[1])<.022)]
    if len(m): best=min(best,f_[0]-m[:,0].max())
  return best
@P_
def tadasana(): stand();hang()
@P_
def tadasana_sway(): trunk((.10,0,.812),(103,108,104,84,76,88));side_legs(-.03,pole=(1,0,0));hang(-.02,.70,.02)
def tree(foot,toe,knee,arms):
  trunk((0,0,.824),(90,)*6,True);leg('r',(-.055,0,.066),(-.25,-1,0),(-.12,-1,0));x=foot[0]
  for _ in range(6):
    leg('l',(x,*foot[1:]),knee,toe[0],toe[1])
    if arms=='toe': break
    g=gap(points(body,['foot_l','ball_l']),points(legs,['thigh_r','calf_r']))
    if abs(g-.001)<.002 or g>1: break
    x-=g-.001
  print('tree',foot,'ankle x',round(x,3),'gap',round(g,4) if arms!='toe' else '-')
  if arms=='up':
    for s in 'lr': arm(s,(.0245*sg(s),-.03,1.745),(sg(s),.15,0),(-.055*sg(s),0,1),(-sg(s),0,-.055),.03,shrug=28)
  else: heart()
def heart(y=-.215,z=1.16):
  o=headpos('spine_03')
  for s in 'lr': arm(s,(.0245*sg(s),y,z),(sg(s)*1,.1,-.75),(-.055*sg(s),-.18,1),(-sg(s),0,-.055),.03)
@P_
def vrksasana(): tree((.05,-.02,.640),((-.10,-.22,-1),(1,0,-.10)),(1,-.22,-.1),'up')
@P_
def tree_low(): tree((.05,-.01,.375),((-.06,-.20,-1),(1,0,-.06)),(1,-.3,.1),'heart')
@P_
def tree_toe(): tree((.045,-.045,.165),((.05,-.55,-1),(1,-.25,.15)),(1,-.45,.2),'toe')
def wide(l,r,hx,hz,lp,rp): # chest to the viewer; the person's left is on our right
  leg('l',l,lp,(1,-.06,0));leg('r',r,rp,(.28,-1,0))
@P_
def virabhadrasana_2():
  trunk((-.10,0,.520),(90,)*6,True,dict(head=78,neck_01=30));wide((.385,0,.066),(-.70,.02,.066),0,0,(1,-.35,.3),(.05,-1,.2))
  z=headpos('upperarm_l').z-.012;arm('l',(.66,-.01,z),(0,.4,-1),(1,0,0),(0,0,-1),.03);arm('r',(-.86,-.01,z),(0,.4,-1),(-1,0,0),(0,0,-1),.03)
@P_
def warrior_lean():
  trunk((.02,0,.52),(78,72,66,62,64,72),True,dict(head=78,neck_01=30));wide((.30,0,.066),(-.62,.02,.066),0,0,(1,-.35,.3),(-.2,-1,.3))
  arm('l',(.92,-.01,.80),(0,.4,-1),(1,0,-.2),(0,0,-1),.05);arm('r',(-.42,-.01,.82),(0,.4,-1),(-1,0,-.25),(0,0,-1),.05)
def ankle_x(s,y=0,z=.066):   # where the foot stands when this leg is straight
  a=headpos('thigh_'+s);l=(rj('calf_l')-rj('thigh_l')).length+(rj('foot_l')-rj('calf_l')).length;return a.x+sg(s)*math.sqrt(max(.01,(l*.997)**2-(a.z-z)**2-(a.y-y)**2))
def wide_base(): wide((ankle_x('l'),0,.066),(ankle_x('r',.02),.02,.066),0,0,(1,-.35,0),(.1,-1,0))
@P_
def wide_stand():
  trunk((0,0,.715),(90,)*6,True);leg('l',(ankle_x('l'),0,.066),(.12,-1,0),(.06,-1,0));leg('r',(ankle_x('r'),0,.066),(-.12,-1,0),(-.06,-1,0))
  for s in 'lr': arm(s,(.25*sg(s),-.02,.61),(.4*sg(s),1,0),(.05*sg(s),0,-1),(-sg(s),0,0),.25)
@P_
def wide_arms():
  trunk((0,0,.715),(90,)*6,True,dict(head=60,neck_01=25));wide_base()
  for s in 'lr': arm(s,(.76*sg(s),-.01,headpos('upperarm_l').z-.012),(0,.4,-1),(sg(s),0,0),(0,0,-1),.03)
def triangle(angs,hx=-.05): trunk((hx,0,.705),angs,True,dict(head=20,neck_01=10));wide_base()
def up_down(low,lowf=(0,0,-1)):
  a=headpos('upperarm_r');arm('l',low,(0,.6,.2),lowf,(0,-1,0) if lowf[2]<0 else (0,0,-1),.12);a=headpos('upperarm_r');arm('r',(a.x+.02,0,a.z+.46),(0,.6,0),(0,0,1),(0,-1,0),.05)
@P_
def trikonasana(): triangle((42,24,14,8,8,10));up_down((headpos('foot_l').x+.015,-.065,.215))
@P_
def trikonasana_block(): triangle((46,30,22,16,14,14));x=headpos('foot_l').x+.05;up_down((x,-.09,.395));block(x+.01,.23,.13,.09,-.09)
@P_
def trikonasana_drop():
  triangle((48,20,-8,-26,-30,-34));arm('l',(headpos('foot_l').x-.03,-.07,.24),(.4,-.4,.4),(0,0,-1),(0,-1,0),.15);a=headpos('upperarm_r');arm('r',(a.x+.20,-.10,a.z+.40),(0,.6,0),(.35,0,1),(0,-1,0),.2)
ARMLEN=(rj('lowerarm_l')-rj('upperarm_l')).length+(rj('hand_l')-rj('lowerarm_l')).length
def elbow(s='l'): a,b,c=headpos('upperarm_'+s),headpos('lowerarm_'+s),headpos('hand_'+s);return round(math.degrees((a-b).angle(c-b)))
def dog(hx,hz,angs,fx,ankle,hands,toe,knee=(1,0,.1),ball=0,pole=(0,1,.4)):
  trunk((hx,0,hz),angs);
  for s in 'lr': leg(s,(fx,W*sg(s),ankle),knee,toe[0],toe[1],ball)
  if hands is None:   # arms in one line with the back: aim, look where the shoulders end up, and correct
    hands=.60
    for _ in range(6):
      for s in 'lr': arm(s,(hands,.16*sg(s),FLOOR_WRIST),(-.2,sg(s),.35),(1,0,0),DOWN,.02,shrug=22)
      a=headpos('upperarm_l');hands=a.x+math.sqrt(max(.01,(ARMLEN*.985)**2-(a.z-FLOOR_WRIST)**2-(.16-abs(a.y))**2));trunk((hx,0,hz),angs)
      for s in 'lr': leg(s,(fx,W*sg(s),ankle),knee,toe[0],toe[1],ball)
  for s in 'lr': arm(s,(hands,.16*sg(s),FLOOR_WRIST),(-.2,sg(s),.35),(1,0,0),DOWN,.02,shrug=22)
  print('dog hands',round(hands,3),'elbow',elbow())
@P_
def adho_mukha_svanasana(): dog(-.10,.745,(-44,-46,-46,-45,-50,-54),-.50,.075,None,((1,0,-.22),(.22,0,1)),ball=-12)
@P_
def dog_low(): dog(-.14,.715,(-42,-44,-44,-43,-48,-52),-.49,.125,None,((1,0,-.6),(.6,0,1)),ball=-31)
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
  trunk((-.045,0,.130),(1,2,2,1,8,14));lying_front();side_arms(.30,FLOOR_WRIST,(-1,0,.6),(1,0,0),DOWN,.20,.03)
@P_
def bhujangasana(): trunk((-.045,0,.120),(8,20,38,54,66,78));lying_front();side_arms(headpos('upperarm_l').x-.015,FLOOR_WRIST,(-1,0,.15),(1,0,0),DOWN,.17,.03)
@P_
def sphinx():
  trunk((-.045,0,.118),(5,14,28,42,58,74));lying_front()
  sh=headpos('upperarm_r')
  for s in 'lr': arm(s,(sh.x+.215,.18*sg(s),FLOOR_WRIST+.01),(-.35,0,-1),(1,0,0),DOWN,.03)
@P_
def cobra_push():
  trunk((-.06,0,.165),(24,44,66,84,106,124));lying_front();side_arms(.24,FLOOR_WRIST,(-1,0,0),(1,0,0),DOWN,.18,.03,shrug=20)
def fours(angs,hands=0):
  # wrists under the shoulders, arms straight: the back is tilted until the shoulders are one arm above the floor
  d=0
  for _ in range(12):
    kneeling(-.17,.418,tuple(a+d for a in angs[:4])+tuple(angs[4:]),-.17);a=headpos('upperarm_l');e=FLOOR_WRIST+ARMLEN*.992-a.z
    if abs(e)<.002: break
    d+=math.degrees(e/.42)
  a=headpos('upperarm_l');side_arms(a.x+hands,FLOOR_WRIST,(-1,.3,0),(1,0,0),DOWN,abs(a.y),.03);print('fours tilt',round(d,1),'elbow',elbow())
@P_
def all_fours(): fours((4,2,0,2,4,0))
@P_
def marjaryasana(): fours((40,28,2,-34,-58,-74))
@P_
def bitilasana(): fours((-18,-10,6,28,44,56))
@P_
def balasana():
  trunk((-.265,0,.205),(8,2,-5,-9,-10,-4))
  for s in 'lr': leg(s,(-.300,.060*sg(s),.048),(1,.62*sg(s),-.10),(-1,-.22*sg(s),-.04),(0,0,-1))
  side_arms(.665,FLOOR_WRIST,(0,.6,1),(1,0,0),DOWN,.15,.03,shrug=20)
def long_sit(angs,ankle=(.32,.075),knee=(.05,0,1),hip=(-.42,0,.105)):
  trunk(hip,angs)
  for s in 'lr': leg(s,(ankle[0],.06*sg(s),ankle[1]),knee,(.12,0,1),(-1,0,.12))
@P_
def seated_legs(): long_sit((88,90,90,90,90,90));side_arms(-.01,.225,(-1,.4,-.2),(1,0,-.12),DOWN,.12)
@P_
def paschimottanasana(): long_sit((52,34,20,10,4,-2));side_arms(.34,.17,(0,.8,-.6),(1,0,-.15),(0,0,-1),.085,.25)
@P_
def fold_round(): long_sit((88,72,46,14,-6,-24));side_arms(.335,.175,(0,.8,-.5),(1,0,-.1),(0,0,-1),.085,.25)
@P_
def fold_bent(): long_sit((68,54,40,28,20,14),(.255,.075),(0,0,1),(-.42,0,.152));side_arms(.325,.185,(0,.8,-.6),(1,0,-.15),(0,0,-1),.10,.3);prop((.36,.40,.055),(-.435,0,.028),CUSH,.026)
@P_
def kneel():
  trunk((-.24,0,.215),(90,)*6)
  for s in 'lr': leg(s,(-.27,.075*sg(s),.045),(1,.05*sg(s),0),(-1,0,-.04),(0,0,-1))
  side_arms(.03,.28,(-1,.4,-.2),(1,0,-.2),DOWN,.10)
@P_
def setu_bandha():
  trunk((.06,0,.415),(206,212,216,214,186,176));side_legs(.385,pole=(.6,0,1));side_arms(.13,FLOOR_WRIST-.004,(0,.6,.1),(1,0,0),DOWN,.21,.03)
@P_
def setu_block(): setu_bandha();block(.045,.30,.15,.24)
def supine(): trunk((-.03,0,.112),(180,180,180,180,176,176))
@P_
def supine_bent(): supine();side_legs(.31,pole=(0,0,1));side_arms(.03,FLOOR_WRIST,(0,.3,1),(1,0,0),DOWN,.21,.05)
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
from scipy.optimize import minimize
SEGS={f:[(rj(f'{f}_0{k+1}_l')-rj(f'{f}_0{k}_l')).length for k in(1,2)] for f in('index','middle','ring','pinky','thumb')}
def axes(s):
  mid=(rj('middle_01_'+s)-rj('hand_'+s)).normalized();acr=(rj('index_01_'+s)-rj('pinky_01_'+s)).normalized();pr=(mid.cross(acr)*(-1 if s=='r' else 1)).normalized();return mid,acr,pr
def pad(f,s):
  """The soft part of a fingertip."""
  b=PB[f'{f}_03_{s}'];h,t=b.head.copy(),b.tail.copy();R=carried(b.name);mid,acr,pr=axes(s);d=(t-h).normalized();n=R@pr;n=(n-d*n.dot(d)).normalized()
  return h.lerp(t,.72)+n*(.0045 if f!='thumb' else .0035)
def finger(f,s,bend,knuckle,spread=0,straight=.5):
  mid,acr,pr=axes(s);ax=acr*(1 if s=='r' else -1);H=carried('hand_'+s)
  rd=(rest[f'{f}_01_{s}'].to_3x3()@V((0,1,0))).normalized();b=rd.rotation_difference(rd.lerp(mid,straight).normalized())
  setrot(f'{f}_01_{s}',H@Q(pr,spread*(1 if s=='r' else -1))@Q(ax,bend)@b);setrot(f'{f}_02_{s}',carried(f'{f}_01_{s}')@Q(ax,knuckle));setrot(f'{f}_03_{s}',carried(f'{f}_02_{s}')@Q(ax,knuckle*.62))
def thumb(s,a,b,c,d):
  """a: across the palm, b: up or down along the palm, c: roll, d: bend of the two outer joints."""
  mid,acr,pr=axes(s);m=1 if s=='r' else -1;H=carried('hand_'+s);t=(rest[f'thumb_01_{s}'].to_3x3()@V((0,1,0))).normalized();bx=t.cross(pr).normalized()*m
  R=H@Q(mid*m,a)@Q(pr*m,b)@Q(t*m,c);setrot(f'thumb_01_{s}',R);setrot(f'thumb_02_{s}',R@Q(bx,d*.8));setrot(f'thumb_03_{s}',R@Q(bx,d*1.7))
CACHE='/home/claude/h3/hands.json';SOLVED={k:np.array(v) for k,v in json.load(open(CACHE)).items()} if os.path.exists(CACHE) else {}
def solve(name,f,x0,cost,reg=.00005):
  if name not in SOLVED:
    x0=np.array(x0,float);best=minimize(lambda x:(f(x),cost()+reg*float(((x-x0)**2).sum()))[1],x0,method='Nelder-Mead',options=dict(maxfev=5000,xatol=.002,fatol=1e-10,adaptive=True,initial_simplex=np.vstack([x0]+[x0+np.eye(len(x0))[k]*.35 for k in range(len(x0))])));SOLVED[name]=best.x;json.dump({k:list(map(float,v)) for k,v in SOLVED.items()},open(CACHE,'w'));f(best.x);print(name,'cost',round(cost()*1e6,2),[round(float(v),2) for v in best.x])
  f(SOLVED[name])
over=lambda v,lo,hi:max(0,lo-v,v-hi)**2
def jnana_fingers(s):
  """The tip of the thumb and the tip of the index finger touch; the other three are long and relaxed."""
  bend_finger('middle',s,.10,.10,.06);bend_finger('ring',s,.13,.10,.06);bend_finger('pinky',s,.16,.10,.06)
  def f(x): finger('index',s,x[0],x[1]);thumb(s,*x[2:6])
  solve('jnana_'+s,f,(.62,.72,.25,.0,.0,.25),lambda:((pad('index',s)-pad('thumb',s)).length-.0035)**2+.02*over(PB['index_01_'+s].z_axis.length,0,2))
SEAT=.165
def lotus_seat(lean=90):
  trunk((0,.05,SEAT),(90,)*6,True);prop((.44,.40,SEAT-.095),(0,.07,(SEAT-.095)/2),CUSH,.028)
  leg('r',(.085,-.200,.050),(-1,-.55,.10),(1,-.12,-.03),(0,-1,-.25));leg('l',(-.085,-.285,.050),(1,-.55,.10),(-1,-.06,-.03),(0,-1,-.25))
@P_
def sukhasana():
  lotus_seat()
  for s in 'lr': arm(s,(.222*sg(s),-.225,.245),(.55*sg(s),.8,-.6),(.22*sg(s),-1,-.50),(-.1*sg(s),-.5,1),.1);jnana_fingers(s)
@P_
def anjali(): lotus_seat();heart(-.185,.46+SEAT-.125)
def bowl(y=-.150,z=.205):
  """Right hand in the left, palms up, thumb tips touching above the palms."""
  arm('l',(.080,y,z),(1,.45,-.25),(-1,-.04,-.05),(0,-.22,1),.1,flat=1);arm('r',(-.076,y+.004,z+.021),(-1,.45,-.25),(1,-.04,-.05),(0,-.22,1),.1,flat=1)
  for s in 'lr':
    for n_ in('index','middle','ring','pinky'): bend_finger(n_,s,.10,.10,.06)
  c=(headpos('middle_01_l')+headpos('middle_01_r'))/2;T=V((0,c.y-.030,c.z+.040))
  for s in 'lr': solve('bowl_'+s,lambda x,s=s:thumb(s,*x),(-.2,.3,.0,.1),lambda s=s:(pad('thumb',s)-T-V((sg(s)*.004,0,0))).length_squared)
@P_
def dhyana(): lotus_seat();bowl()
def nostril(side):  # points on the sides of the nose, on the posed head. side 1 is the person's left
  c,n_,_,_=headtree.ray_cast(V((side*.0125,-.4,1.4375)),V((0,1,0)));return headpos('head')+carried('head')@(c+V((side*.0035,.004,0))-rj('head'))
def face_at(x,z,out=.004):
  c,n_,_,_=headtree.ray_cast(V((x,-.4,z)),V((0,1,0)));return headpos('head')+carried('head')@(c-V((0,out,0))-rj('head'))
def nadi_hand(closed):
  """Index and middle finger rest between the eyebrows; the thumb closes the right nostril or the ring finger the left."""
  R_,L_=nostril(-1),nostril(1);tb=R_+(V((0,0,0)) if closed=='r' else V((-.016,-.012,-.004)));rg=L_+(V((0,0,0)) if closed=='l' else V((.014,-.016,-.004)));b1,b2=face_at(-.007,1.494),face_at(.008,1.493)
  def f(x):
    w=(R_.x+.004+x[0]*.05,R_.y-.045+x[1]*.05,R_.z-.105+x[2]*.05);arm('r',w,(-.75,-.25,-1),(.05+x[3]*.3,.10+x[4]*.3,1),(.10+x[5]*.4,1,-.1),.1)
    finger('index','r',x[6],x[7],0,.8);finger('middle','r',x[8],x[9],0,.8);finger('ring','r',x[10],x[11],x[14],.6);finger('pinky','r',max(.05,x[10]-.25),max(.1,x[11]-.3),x[14],.4);thumb('r',x[12],x[13],0,x[15])
  solve('nadi_'+closed,f,(0,0,0,0,0,0,.25,.2,.2,.2,.7,.6,.3,.0,.05,.15),lambda:(pad('thumb','r')-tb).length_squared+(pad('ring','r')-rg).length_squared+.6*(pad('index','r')-b1).length_squared+.6*(pad('middle','r')-b2).length_squared+.0002*sum(over(v,.0,1.6) for v in (0,)),reg=.00003)
@P_
def nadi_r(): sukhasana();nadi_hand('r')
@P_
def nadi_l(): sukhasana();nadi_hand('l')
@P_
def jalandhara():
  sukhasana()
  for n_,a in(('neck_01',20),('head',42)): setrot(n_,Q(V((1,0,0)),math.radians(a))@Q())
@P_
def uddiyana():
  trunk((-.13,0,.735),(72,62,50,38,34,40));side_legs(-.02,pole=(1,0,0),w=.13)
  for s in 'lr': arm(s,(.045,.150*sg(s),.585),(-.6,.8*sg(s),.1),(.75,-.25*sg(s),-.75),(-.6,0,-.75),.14)
@P_
def supine_breath():
  supine();side_legs(.31,pole=(0,0,1));arm('r',(-.165,-.115,.262),(.3,-1,-.5),(-.18,1,-.10),(0,-.1,-1),.10);arm('l',(-.375,.110,.268),(.25,1,-.5),(-.10,-1,-.06),(0,.1,-1),.10);prop((.22,.30,.05),(-.70,0,.025),CUSH,.022)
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
CLOSED={'nadi-r','nadi-l','jalandhara','supine-breath','sukhasana','dhyana','anjali','savasana','savasana-bolster','balasana'}
