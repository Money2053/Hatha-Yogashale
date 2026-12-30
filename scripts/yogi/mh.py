import json,numpy as np
SK=json.load(open('/tmp/skeys.json'));BN=json.load(open('/tmp/r3.json'));RJ=np.array([SK['rest'][b] for b in BN])
MHREF=np.load('/tmp/r1.npy');MHR_=np.load('/tmp/r2.npy');NB=13380
def conv(p): p=np.asarray(p);return np.stack([p[...,0],p[...,2],-p[...,1]],-1)*100   # to MHR axes, cm
pq=np.load('/tmp/spq.npy').astype(float).reshape(-1,52,7)
def joints(f):
  a=pq[f];q=a[:,:4]/np.linalg.norm(a[:,:4],axis=1,keepdims=True);w=q[:,:1];u=q[:,1:];r=RJ;t=2*np.cross(u,r);return r+w*t+np.cross(u,t)+a[:,4:]*3/32000
MAP={'thigh':'upleg','calf':'lowleg','foot':'foot','ball':'ball','clavicle':'clavicle','upperarm':'uparm','lowerarm':'lowarm','hand':'wrist'}
for f in('index','middle','ring','pinky'):
  for i in(1,2,3): MAP[f'{f}_0{i}']=f'{f}{i}'
for i in(1,2,3): MAP[f'thumb_0{i}']=f'thumb{i}'
PAIR=[]
for i,b in enumerate(BN):
  if b[-2:] in('_l','_r') and b[:-2] in MAP: PAIR.append((i,b[-1]+'_'+MAP[b[:-2]]))
  elif b=='neck_01': PAIR.append((i,'c_neck'))
  elif b=='head': PAIR.append((i,'c_head'))
