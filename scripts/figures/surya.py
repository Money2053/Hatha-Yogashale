"""Surya Namaskara in twelve positions, with every position in between. The hands and feet that carry weight stay where they are;
the rest of the body follows. x forward, y to the person's left, z up."""
from ashtanga import *
import json
NAMES=['pelvis','spine_01','spine_02','spine_03','neck_01','head'];XH=.045;YH=.165;BF=.026;BB=-1.04
FO=rj('ball_l')-rj('foot_l');FH=math.hypot(FO.x,FO.y);FZ=-FO.z
def foot_dirs(p): a=math.radians(p);return V((math.cos(a),0,-math.sin(a))),V((math.sin(a),0,math.cos(a)))
def foot(s,ball,p,w,pole):
  t,u=foot_dirs(p);l=sg(s);an=V((ball[0],w*l,ball[1]))-t*FH+u*FZ
  leg(s,an,(pole[0],abs(pole[1])*l,pole[2]),t+V((0,.04*l,0)),u,-p*.86 if p<=75 else -64.5*max(0,(130-p)/55))
def heart_(x=.150,z=1.150): return {s:dict(w=(x,.0245*sg(s),z),pole=(-.1,sg(s),-.75),f=(.18,-.055*sg(s),1),p=(0,-sg(s),-.055),c=.03,sh=0) for s in 'lr'}
def floor_(x=XH,z=FLOOR_WRIST,pole=(-1,.5,.2),f=(1,0,0),p=(0,0,-1),c=.03,sh=0,y=YH): return {s:dict(w=(x,y*sg(s),z),pole=(pole[0],pole[1]*sg(s),pole[2]),f=f,p=p,c=c,sh=sh) for s in 'lr'}
def K_(hip,angs,r,l,arms): return dict(hip=hip,angs=angs,r=r,l=l,arms=arms)
ST=((BF,.012),0,.040,(1,0,0));BK=lambda p=66,pole=(.5,0,-1),x=BB:((x,.012),p,.06,pole)
tips=lambda a=42:floor_(XH+.160-.160*c_(a),.034+.150*s_(a),(-1,.35,.2),(c_(a),0,-s_(a)),(-s_(a),0,-c_(a)),.03)
LUN=dict(hip=(-.300,.150),angs=(82,73,64,66,104,142));DOGF=lambda:((BB,.012),0,.040,(1,0,.1))
LG=(rj('calf_l')-rj('thigh_l')).length+(rj('foot_l')-rj('calf_l')).length
def up_on(x,ax=BF-FH,az=.012+FZ,k=.9992): return (x,az+math.sqrt((LG*k)**2-(x-ax)**2-.0006))   # hips above straight legs
KEY=[
 K_(up_on(-.062),(90,90,90,90,90,90),ST,ST,heart_()),
 K_(up_on(.075),(101,116,136,155,170,182),ST,ST,'raised'),
 K_(up_on(-.082),(-14,-43,-71,-91,-103,-114),ST,ST,floor_(sh=18)),
 K_(LUN['hip'],LUN['angs'],BK(62),((BF,.012),0,.040,(.6,.20,1)),floor_(pole=(-1,.25,.1))),
 K_(up_on(-.722,BB-FH),(-36,-39,-42,-43,-49,-56),DOGF(),DOGF(),floor_(pole=(-.2,1,.35),c=.02,sh=36)),
 K_((-.285,.266),(-44,-34,-17,-1,-2,42),BK(68,x=-.97),BK(68,x=-.97),floor_(pole=(-1,.15,1))),
 K_((-.262,.132),(9,29,55,78,112,146),((-1.133,.084),170,.065,(0,.1,-1)),((-1.133,.084),170,.065,(0,.1,-1)),floor_(pole=(-1,.1,.15))),
]
KEY+=[KEY[4],K_(KEY[3]['hip'],KEY[3]['angs'],KEY[3]['l'],KEY[3]['r'],KEY[3]['arms']),KEY[2],KEY[1],KEY[0]]
BACK=(-.985,0,.17)
def ease(t): return t*t*t*(t*(6*t-15)+10)
mix=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b))
def put_arms(a):
  for s in 'lr': k=a[s];arm(s,k['w'],k['pole'],k['f'],k['p'],k['c'],k['sh'])
ARMB=[n for n in rig if n[-2:] in('_l','_r') and any(n.startswith(k) for k in('clavicle','upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]
RA=None
SHR=40
def up_(d=BACK):
  d=V(d).normalized()
  for s in 'lr': arm(s,headpos('upperarm_'+s)+d*.4,(-.1,sg(s),0),d,(0,-sg(s),-.055),.03,SHR)
  a,b=headpos('upperarm_l'),headpos('upperarm_r');L=math.sqrt((ARMLEN*.985)**2-((a-b).length/2-.0245)**2)
  for s in 'lr': arm(s,(a+b)/2+d*L+V((0,.0245*sg(s),0)),(-.1,sg(s),0),d-V((0,.055*sg(s),0)),(0,-sg(s),-.055),.03)
def full(k,arms=True):
  T((k['hip'][0],0,k['hip'][1]),k['angs'])
  for s in 'rl': foot(s,*k[s][:3],k[s][3])
  if arms: up_() if k['arms']=='raised' else put_arms(k['arms'])
def rel():
  q=carried('spine_03').inverted();return {n:q@carried(n) for n in ARMB}
def between(i,t):
  A,B=KEY[i],KEY[i+1];e=ease(t);h=mix(A['hip'],B['hip'],e);ang=mix(A['angs'],B['angs'],e);lift={}
  w_=math.sin(math.pi*e)
  if i==2: h=(h[0],h[1]+.05*w_)
  if i==3: h=(h[0],h[1]+.06*w_)
  if i==4: ang=tuple(x+22*w_ for x in ang[:4])+tuple(x+30*w_ for x in ang[4:])
  if i==5: h=(h[0],h[1]+.035*w_)
  if i in(7,8): h=(h[0],h[1]+(.10 if i==7 else .05)*w_)
  if i in(1,9): h=(h[0]-.06*w_,h[1])
  T((h[0],0,h[1]),ang)
  for s in 'rl':
    a,b=A[s],B[s];q=e;ball=mix(a[0],b[0],q);p=a[1]+(b[1]-a[1])*q;step=abs(a[0][0]-b[0][0])>.5
    if step: ball=(ball[0],ball[1]+(.13 if i in(7,8) else .09)*math.sin(math.pi*q));p+=28*math.sin(math.pi*q)
    foot(s,ball,p,a[2]+(b[2]-a[2])*q+(0),mix(a[3],b[3],q))
  if i in(0,1,9,10):   # free arms swing with the chest; joined palms stay joined
    c=carried('spine_03')
    for s in 'lr':
      p,q=CH[i][s],CH[i+1][s];la,lb=p['w'].length,q['w'].length;da=V(p['w']/la);d=(Q().slerp(da.rotation_difference(q['w']/lb),e)@da)*(la+(lb-la)*e);sh=p['sh']+(q['sh']-p['sh'])*e
      qh=c@p['h'].slerp(q['h'],e);mid=(rj('middle_01_'+s)-rj('hand_'+s)).normalized();acr=(rj('index_01_'+s)-rj('pinky_01_'+s)).normalized();pr=(mid.cross(acr)*(-1 if s=='r' else 1)).normalized()
      f_,p_=qh@mid,qh@pr;po=c@(p['e'].lerp(q['e'],e))
      if i in(0,10): f_=V((f_.x,-.055*sg(s),f_.z));p_=V((0,-sg(s),-.055))
      for sh_ in((sh,0) if sh else (0,)):
        t_=headpos('upperarm_'+s)+c@d
        if i in(0,10): t_.y=.0245*sg(s)
        arm(s,t_,po,f_,p_,.03,sh_)
  else:
    k={}
    for s in 'lr':
      a,b=A['arms'][s],B['arms'][s];k[s]={x:(mix(a[x],b[x],e) if isinstance(a[x],tuple) else a[x]+(b[x]-a[x])*e) for x in a}
    put_arms(k)
CH={}
for i in(0,1,2,9,10,11):
  full(KEY[i]);q=carried('spine_03').inverted();CH[i]={}
  for s in 'lr':
    a,b,c=headpos('upperarm_'+s),headpos('lowerarm_'+s),headpos('hand_'+s);ax=(c-a).normalized();e=(b-a)-ax*(b-a).dot(ax);CH[i][s]=dict(w=q@(c-a),h=q@carried('hand_'+s),e=(q@e).normalized() if e.length>.01 else q@V((0,sg(s),0)),sh=SHR if i in(1,10) else 0)
if __name__=='__main__':
  import person;Wt=person.W;BN=[n for n in rig if Wt.get(n)];STEPS=int(os.environ.get('STEPS',14));out=[]
  for i in range(11):
    for j in range(STEPS):
      t=j/STEPS
      full(KEY[i]) if j==0 else between(i,t)
      row=[]
      for bn in BN:
        q=carried(bn);v=headpos(bn)-q@rest[bn].translation;row+=[q.w,q.x,q.y,q.z,*[x/3 for x in v]]
      out.append(row)
      if j==0: print(i,'shoulder',[round(x,3) for x in headpos('upperarm_l')],'hand',[round(x,3) for x in headpos('hand_l')],'elbow',elbow(),'knees',[round(x,3) for x in headpos('calf_l')],[round(x,3) for x in headpos('calf_r')],'ankles',[round(x,3) for x in headpos('foot_l')],[round(x,3) for x in headpos('foot_r')])
  np.save('/home/claude/surya/pq.npy',np.round(np.array(out)*32000).clip(-32767,32767).astype('<i2'));print(len(out),np.abs(np.array(out)).max())
