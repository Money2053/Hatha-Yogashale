"""Surya Namaskara in ten positions, with every position in between. The hands and feet that carry weight stay where they are;
the rest of the body follows. x forward, y to the person's left, z up."""
from ashtanga import *
import json
NAMES=['pelvis','spine_01','spine_02','spine_03','neck_01','head'];XH=.045;YH=.165;BF=.026;BB=-1.04
FO=rj('ball_l')-rj('foot_l');FH=math.hypot(FO.x,FO.y);FZ=-FO.z
def foot_dirs(p): a=math.radians(p);return V((math.cos(a),0,-math.sin(a))),V((math.sin(a),0,math.cos(a)))
def foot(s,ball,p,w,pole):
  t,u=foot_dirs(p);l=sg(s);an=V((ball[0],w*l,ball[1]))-t*FH+u*FZ
  leg(s,an,pole,t+V((0,.04*l,0)),u,-p*.86 if p<=75 else -64.5*max(0,(130-p)/55))
def heart_(x=.150,z=1.150): return {s:dict(w=(x,.0245*sg(s),z),pole=(-.1,sg(s),-.75),f=(.18,-.055*sg(s),1),p=(0,-sg(s),-.055),c=.03,sh=0) for s in 'lr'}
def floor_(x=XH,z=FLOOR_WRIST,pole=(-1,.5,.2),f=(1,0,0),p=(0,0,-1),c=.03,sh=0,y=YH): return {s:dict(w=(x,y*sg(s),z),pole=(pole[0],pole[1]*sg(s),pole[2]),f=f,p=p,c=c,sh=sh) for s in 'lr'}
def K_(hip,angs,r,l,arms): return dict(hip=hip,angs=angs,r=r,l=l,arms=arms)
ST=((BF,.012),0,.05,(1,0,0));BK=lambda p=66,pole=(.5,0,-1),x=BB:((x,.012),p,.06,pole)
tips=lambda a=42:floor_(XH+.160-.160*c_(a),.034+.150*s_(a),(-1,.35,.2),(c_(a),0,-s_(a)),(-s_(a),0,-c_(a)),.03)
KEY=[
 K_((-.06,.822),(90,90,90,90,90,90),ST,ST,heart_()),
 K_((-.035,.820),(86,93,101,108,118,128),ST,ST,'raised'),
 K_((-.05,.800),(-8,-36,-66,-86,-94,-96),ST,ST,floor_()),
 K_((-.322,.218),(66,62,56,48,70,92),BK(62),((BF,.012),0,.05,(1,.55,.3)),tips()),
 K_((-.300,.392),(20,20,20,18,16,14),BK(70),BK(70),floor_(pole=(-1,.4,.1),sh=6)),
 K_((-.275,.255),(-37,-28,-17,2,24,46),BK(68,x=-.97),BK(68,x=-.97),floor_(pole=(-1,.15,1))),
 K_((-.262,.138),(8,20,38,55,70,84),((-1.133,.084),170,.065,(0,.1,-1)),((-1.133,.084),170,.065,(0,.1,-1)),floor_(pole=(-1,.1,.15))),
 K_((-.695,.675),(-40,-41,-42,-42,-47,-52),BK(14,(1,0,.1)),BK(14,(1,0,.1)),floor_(pole=(-.2,1,.35),c=.02,sh=22)),
]
KEY+=[K_(KEY[3]['hip'],KEY[3]['angs'],KEY[3]['l'],KEY[3]['r'],KEY[3]['arms']),KEY[2],KEY[0]]
def ease(t): return t*t*t*(t*(6*t-15)+10)
mix=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b))
def put_arms(a):
  for s in 'lr': k=a[s];arm(s,k['w'],k['pole'],k['f'],k['p'],k['c'],k['sh'])
ARMB=[n for n in rig if n[-2:] in('_l','_r') and any(n.startswith(k) for k in('clavicle','upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]
RA=None
SHR=40
def up_(d=(-.10,0,1)):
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
  if i==2: h=(h[0],h[1]+.03*math.sin(math.pi*e))
  if i==3: h=(h[0],h[1]+.10*math.sin(math.pi*e))
  if i in(4,5): h=(h[0],h[1]+(.02 if i==4 else .035)*math.sin(math.pi*e))
  if i in(7,8): h=(h[0],h[1]+(.10 if i==7 else .02)*math.sin(math.pi*e))
  if i==9: ang=mix(A['angs'],B['angs'],e);h=(h[0]-.05*math.sin(math.pi*e),h[1]-.004*math.sin(math.pi*e))
  if i==1: h=(h[0]-.06*math.sin(math.pi*e),h[1])
  T((h[0],0,h[1]),ang)
  for s in 'rl':
    a,b=A[s],B[s];q=e;ball=mix(a[0],b[0],q);p=a[1]+(b[1]-a[1])*q;step=abs(a[0][0]-b[0][0])>.5
    if step: ball=(ball[0],ball[1]+(.13 if i in(7,8) else .09)*math.sin(math.pi*q));p+=28*math.sin(math.pi*q)
    foot(s,ball,p,a[2]+(b[2]-a[2])*q+(0),mix(a[3],b[3],q))
  if i==0:   # palms stay together on the way up
    put=REL1
    for s in 'lr':
      a=A['arms'][s];m=1-e;w=V(a['w'])*m*m+V((.36,.0245*sg(s),1.42))*2*m*e+V(put[s]['w'])*e*e
      arm(s,w,V(a['pole'])*m+V(put[s]['pole'])*e,V(a['f'])*m+V(put[s]['f'])*e+V((.5,0,0))*math.sin(math.pi*e),V((0,-sg(s),-.055)),.03,SHR*e)
  elif i in(1,9):   # free arms swing with the chest
    c=carried('spine_03')
    for s in 'lr':
      p,q=CH[i][s],CH[i+1][s];la,lb=p['w'].length,q['w'].length;da=V(p['w']/la);d=(Q().slerp(da.rotation_difference(q['w']/lb),e)@da)*(la+(lb-la)*e+(.05*math.sin(math.pi*e) if i==9 else 0));sh=p['sh']+(q['sh']-p['sh'])*e
      qh=c@p['h'].slerp(q['h'],e);mid=(rj('middle_01_'+s)-rj('hand_'+s)).normalized();acr=(rj('index_01_'+s)-rj('pinky_01_'+s)).normalized();pr=(mid.cross(acr)*(-1 if s=='r' else 1)).normalized()
      f_,p_=qh@mid,qh@pr;po=c@(p['e'].lerp(q['e'],e))
      if sh: arm(s,headpos('upperarm_'+s)+c@d,po,f_,p_,.03,sh)
      arm(s,headpos('upperarm_'+s)+c@d,po,f_,p_,.03)
  else:
    k={}
    for s in 'lr':
      a,b=A['arms'][s],B['arms'][s];k[s]={x:(mix(a[x],b[x],e) if isinstance(a[x],tuple) else a[x]+(b[x]-a[x])*e) for x in a}
    put_arms(k)
CH={}
for i in(1,2,9,10):
  full(KEY[i]);q=carried('spine_03').inverted();CH[i]={}
  for s in 'lr':
    a,b,c=headpos('upperarm_'+s),headpos('lowerarm_'+s),headpos('hand_'+s);ax=(c-a).normalized();e=(b-a)-ax*(b-a).dot(ax);CH[i][s]=dict(w=q@(c-a),h=q@carried('hand_'+s),e=(q@e).normalized() if e.length>.01 else q@V((0,sg(s),0)),sh=SHR if i==1 else 0)
full(KEY[1]);REL1={s:dict(w=tuple(headpos('hand_'+s)),pole=(-.1,sg(s),0),f=tuple(carried('hand_'+s)@(rest['hand_'+s].to_3x3()@V((0,1,0)))) ) for s in 'lr'}
lat=carried('spine_03')@V((1,0,0))
for s in 'lr': REL1[s]['f']=tuple(V((-.10,0,1)).normalized()-lat*(.055*sg(s)))
if __name__=='__main__':
  import person;Wt=person.W;BN=[n for n in rig if Wt.get(n)];STEPS=int(os.environ.get('STEPS',14));out=[]
  for i in range(10):
    for j in range(STEPS):
      t=j/STEPS
      full(KEY[i]) if j==0 else between(i,t)
      row=[]
      for bn in BN:
        q=carried(bn);v=headpos(bn)-q@rest[bn].translation;row+=[q.w,q.x,q.y,q.z,*[x/3 for x in v]]
      out.append(row)
      if j==0: print(i,'shoulder',[round(x,3) for x in headpos('upperarm_l')],'hand',[round(x,3) for x in headpos('hand_l')],'elbow',elbow(),'knees',[round(x,3) for x in headpos('calf_l')],[round(x,3) for x in headpos('calf_r')],'ankles',[round(x,3) for x in headpos('foot_l')],[round(x,3) for x in headpos('foot_r')])
  np.save('/home/claude/surya/pq.npy',np.round(np.array(out)*32000).clip(-32767,32767).astype('<i2'));print(len(out),np.abs(np.array(out)).max())
