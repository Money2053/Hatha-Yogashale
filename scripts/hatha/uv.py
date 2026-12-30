import json,base64,gzip,numpy as np
D=json.load(open('/home/claude/builder/d.json'));N,NB,T,B=D['n'],D['nb'],D['t'],len(D['bones']);raw=gzip.decompress(base64.b64decode(D['data']))
o=21*N*6;ref=np.frombuffer(raw[o:o+N*6],'<i2').reshape(-1,3)/18000;o+=N*6+N*8+len(D['poses'])*B*14;tri=np.frombuffer(raw[o:o+T*6],'<u2').reshape(-1,3).astype(int)
vt=[];F=[];g=''
for l in open('/home/claude/av/mpfb2/src/mpfb/data/3dobjs/base.obj'):
  if l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
  elif l.startswith('g '): g=l.split()[1]
  elif l.startswith('f ') and g=='body': F.append([tuple(int(x)-1 for x in p.split('/')[:2]) for p in l.split()[1:]])
bv=sorted({v for f in F for v,_ in f});print(len(bv),NB,bv[:3],bv[-1],len(vt));ix={v:i for i,v in enumerate(bv)}
m={}
for f in F:
  d={ix[v]:t for v,t in f}
  for a in range(len(f)): m.setdefault(frozenset(list(d)[k] for k in range(len(f)) if k!=a) if len(f)==4 else frozenset(d),d)
sp={};S=[];TS=[];miss=0
def sid(v,t):
  if (v,t) not in sp: sp[v,t]=len(S);S.append((v,t))
  return sp[v,t]
for t in tri:
  d=m.get(frozenset(int(x) for x in t))
  if d is None: miss+=max(t)<NB
  TS.append([sid(int(v),d[int(v)] if d else -1) for v in t])
print('split',len(S),'missing',miss)
uv=np.array([vt[t] if t>=0 else (0,0) for _,t in S]);src=np.array([v for v,_ in S])
np.savez('uv.npz',uv=np.round(np.clip(uv,0,1)*65535).astype('<u2'),src=src.astype('<u2'),ts=np.array(TS).astype('<u2'))
