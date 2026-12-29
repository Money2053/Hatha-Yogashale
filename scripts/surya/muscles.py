# muscles of arms and legs: placed along the limb from the resting body
import numpy as np,json
r=np.load('/home/claude/surya/ref.npy')
sh=np.array([.154,-.021,1.253]);
import base64,gzip
D=json.load(open('/home/claude/builder/d.json'));rb=np.array(D['rb']).reshape(-1,2,3);BN=D['bones'];J={n:rb[i][0] for i,n in enumerate(BN)}
print({k:J[k].round(3).tolist() for k in('upperarm_l','lowerarm_l','hand_l','thigh_l','calf_l','foot_l')})
body=r[:D['nb']]
def surf(a,b,t,ang,side):   # the skin at part t of the bone, in the direction ang seen along it (0 front of the body, 90 outside)
  u=(b-a)/np.linalg.norm(b-a);f=np.array([0,-1,0.]);f-=u*f.dot(u);f/=np.linalg.norm(f);o=np.cross(u,f);o=o if o[0]>0 else -o
  c=a+(b-a)*t;d=body-c;al=d@u;p=d-np.outer(al,u);R=np.linalg.norm(p,axis=1);w=f*np.cos(np.radians(ang))+o*np.sin(np.radians(ang));m=(abs(al)<.02)&(R<.13)&(R>.01);cs=(p@w)/np.maximum(R,1e-6);m&=cs>.93
  q=body[m];return (q.mean(0) if len(q) else c+w*.04),u
L=[]
def add(a,b,t,ang,h,l,w,k,tilt=(0,0,0)):
  c,u=surf(J[a],J[b],t,ang,1);v=u+np.array(tilt);L.append(f"mus([{', '.join(f'{x:.3f}' for x in c)}], {h}, [{', '.join(f'{x:.2f}' for x in v)}], {l}, {w}, {k});")
U,F,H='upperarm_l','lowerarm_l','hand_l';T,C,A='thigh_l','calf_l','foot_l'
L.append('  // arms')
add(U,F,.20,90,4.5,.050,.034,1);add(U,F,.42,75,-3.2,.030,.010,1);add(U,F,.62,10,4.5,.060,.024,0);add(U,F,.60,55,-3.0,.070,.008,0);add(U,F,.60,-50,-2.6,.070,.008,0);add(U,F,.50,150,4.0,.060,.020,1);add(U,F,.55,205,3.4,.060,.018,1);add(U,F,.62,178,-2.4,.055,.008,1)
add(F,H,.25,35,3.6,.060,.018,0);add(F,H,.25,-40,3.0,.060,.018,0);add(F,H,.30,0,-2.2,.055,.008,0);add(F,H,.35,140,2.6,.060,.014,1)
L.append('  // legs')
add(T,C,.72,28,4.5,.090,.026,2);add(T,C,.84,-42,5.5,.040,.021,2);add(T,C,.62,-8,3.2,.100,.020,2);add(T,C,.76,8,-2.6,.075,.009,2);add(T,C,.70,-28,-2.4,.075,.008,2);add(T,C,.66,85,-3.0,.100,.011,2);add(T,C,.70,150,3.6,.080,.021,3);add(T,C,.70,212,3.6,.080,.021,3);add(T,C,.78,180,-3.4,.070,.010,3);add(T,C,1.0,0,3.0,.022,.022,2);add(T,C,1.08,0,-2.0,.018,.026,2)
add(C,A,.28,150,5,.060,.024,4);add(C,A,.33,215,5.5,.062,.025,4);add(C,A,.36,182,-3.4,.060,.009,4);add(C,A,.52,180,-2.6,.030,.030,4);add(C,A,.50,95,-2.4,.100,.008,4);add(C,A,.35,38,2.6,.090,.014,4);add(C,A,.40,-18,-1.8,.090,.007,4)
m=open('/home/claude/surya/mus.js').read().replace('/*LIMBS*/','  '+' '.join(L[1:L.index('  // legs')])+'\n  '+' '.join(L[L.index('  // legs')+1:])+'\n')
s=open('/home/claude/surya/body.tpl.js').read().replace('/*MUSCLES*/',m);open('/home/claude/hatha-yogashale/src/scripts/surya/body.js','w').write(s)
