# frames.npz -> body.bin for the website: skeleton motion, learned skin corrections (compressed), shorts, face shape and hair
import numpy as np,json,gzip,sys,scipy.sparse as sp
Z=np.load('assets/rig.npz');L=np.load('assets/lod1.npz');FM=np.load(sys.argv[1]);S=np.load('shape.npz');F=L['faces'];N=18439
v=FM['v'].astype(float)/100;s=FM['s'].astype(float);nf=len(v);REF=np.load('ref.npz')['ref'];W=L['skin_weights'][:,:4].astype(float);SI=L['skin_indices'][:,:4];W/=W.sum(1,keepdims=True)
E_=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(E_)*2),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),shape=(N,N)).tocsr();A.data[:]=1;DG=np.asarray(A.sum(1)).ravel();AN=sp.diags(1/DG)@A
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def normals(p):
  n=np.zeros_like(p);k=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]])
  for i in range(3): n+=np.stack([np.bincount(F[:,i],k[:,c],N) for c in range(3)],1)
  return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def mats(s):   # skinning matrix of every bone: state times inverse bind
  def R(q): x,y,z,w=q.T;return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],1).reshape(-1,3,3)
  ib=Z['inverse_bind_pose'].astype(float);A_=R(s[:,3:7])*s[:,7,None,None];B_=R(ib[:,3:7])*ib[:,7,None,None];return np.concatenate([A_@B_,((A_@ib[:,:3,None])[...,0]+s[:,:3])[...,None]/100],2)
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])   # x left, y back, z up, as the engine has it
def eng(M): return np.concatenate([C@M[...,:3]@C.T,C@M[...,3:]],-1)
v=v@C.T;MT=np.stack([eng(mats(s[f])) for f in range(nf)])
# --- shorts: which points lie under the cloth (measured on the standing body)
st=S['v'].astype(float)/100@C.T;hd=v[0]+np.array([0,-.060,-.0052]);waist=.945+.10*(st[:,1]+.02)
arm=np.isin(SI[np.arange(N),W.argmax(1)],[i for i,n in enumerate(Z['joint_names']) if any(k in str(n) for k in('arm','wrist','index','middle','ring','pinky','thumb','clav'))])
h=waist-st[:,2];cw=sm(-.05,.0,h)*sm(.60,.66,st[:,2])*~arm;cu=sm(-.022,.010,h)*sm(.622,.660,st[:,2])*~arm;cl=sm(.0,.08,h)*sm(0,.04,st[:,2]-.65)
hair=np.load('hairv.npy')
def sculpt(q):
  X=-q[:,1];ay=np.abs(q[:,0]);Zz=q[:,2];g=lambda *a:np.exp(-sum(((p-c)/r)**2 for p,c,r in a));sg=np.sign(q[:,0]);o=np.zeros_like(q)
  j=g((X,.040,.030),(ay,.058,.022),(Zz,1.450,.020));o[:,0]+=sg*j*.0062;o[:,2]-=j*.0030
  c=g((X,.095,.022),(ay,.013,.020),(Zz,1.428,.015));o[:,1]-=c*.0052;o[:,0]+=sg*np.clip(ay/.01,0,1)*c*.0035;o[:,2]-=c*.0030
  b=g((X,.100,.025),(ay,.026,.020),(Zz,1.543,.0085));o[:,1]-=b*.0036
  k=g((ay,.05,.04),(Zz,1.385,.035))*(X<.09);o[:,0]+=sg*np.clip(ay/.02,0,1)*k*.0055
  u=g((X,.075,.03),(ay,.050,.012),(Zz,1.478,.014));o[:,0]-=sg*u*.0028
  return o
def inv(M,p): return np.linalg.solve(M[...,:3],(p-M[...,3])[...,None])[...,0]
bl=lambda f:(MT[f][SI]*W[...,None,None]).sum(1)
import os
if os.path.exists('sc.npy') and 'keys' in FM.files: sc=np.load('sc.npy')   # the face shape was made on the standing yogi
else: B0=bl(0);sc=np.linalg.solve(B0[:,:,:3],sculpt(hd)[...,None])[...,0];np.save('sc.npy',sc)
base=np.load('assets/lod1.npz')['base_shape'].astype(float);O=np.zeros((nf,N,3),'f4');k_=np.nonzero(cw>0)[0]
for f in range(nf):
  p=v[f].copy();p0=p.copy();n0=normals(p0)
  for i in range(26):   # cloth bridges the hollows of the body and keeps its size
    lam=.55 if i%2==0 else -.40;p+=(AN@p-p)*(cw*lam)[:,None]
  d_=p-p0;p=p0+n0*(d_*n0).sum(1,keepdims=True)
  n=normals(p);p+=n*(cu*.0036+cl*.0030)[:,None]
  p+=n*(hair*.0075)[:,None]*(cw==0)[:,None];M=bl(f);O[f]=inv(M,p)+sc
mean=O.mean(0);X=(O-mean).reshape(nf,-1);G=X@X.T;w,U=np.linalg.eigh(G);o=np.argsort(-w)[:int(sys.argv[2])];w=w[o];U=U[:,o];BS=(U.T@X)/np.sqrt(np.maximum(w,1e-12))[:,None];CO=U*np.sqrt(w)
err=np.sqrt((((CO@BS)-X)**2).reshape(nf,N,3).sum(2));print('compression error mm: mean',err.mean()*1000,'99.9%',np.percentile(err,99.9)*1000,'max',err.max()*1000)
q=np.abs(BS).max(1);BI=np.round(BS/q[:,None]*127).astype('i1');CO=CO*q/127
used=np.unique(SI[W>0]);re_=np.full(127,0);re_[used]=np.arange(len(used))
TC=L['texcoords'];TF=L['texcoord_faces'];key=F.astype(np.int64)*100000+TF;uq,inv_=np.unique(key.ravel(),return_inverse=True);sv=(uq//100000).astype('<u2');su=np.round(TC[uq%100000]*65535).clip(0,65535).astype('<u2')
ti=np.stack([h,st[:,2],st[:,0],st[:,1]],1)   # below the waistband, height, side, depth: for the cloth pattern
JN=[str(x) for x in Z['joint_names']];JP=(s[:,:,:3]/100)@C.T
hdj={k:int(re_[JN.index(j)]) for k,j in(('head','c_head'),('chest','c_spine3'),('pelvis','root'))}
head=dict(v=1,**({'keys':[dict(n=str(k),cushion=int(c)) for k,c in zip(FM['keys'],FM['cu'])]} if 'keys' in FM.files else {}),n=N,t=len(F),m=len(sv),b=len(used),f=nf,c=len(o),joints=hdj)
parts=[np.round(mean*16000).astype('<i2'),re_[SI].astype('u1'),np.round(W*255).astype('u1'),inv_.reshape(-1,3).astype('<u2'),sv,su,np.round(ti*20000).astype('<i2'),BI,CO.astype('<f4'),MT[:,used].astype('<f4')]
if 'keys' in FM.files:   # positions far apart: the viewer moves the joints and needs the skeleton
  from scipy.spatial.transform import Rotation as Ro
  par=Z['joint_parents'];need=set()
  for j in list(used)+[JN.index('c_jaw'),JN.index('c_head')]:
    while j>=0: need.add(int(j));j=int(par[j])
  od=sorted(need);assert all(par[j]<j for j in od);ix_={j:i for i,j in enumerate(od)}
  G=s[:,od];qg=np.stack([(Ro.from_matrix(C)*Ro.from_quat(G[f,:,3:7])*Ro.from_matrix(C.T)).as_quat() for f in range(nf)]);pg=G[...,:3]/100@C.T;sc_=G[0,:,7]
  LQ=np.zeros((nf,len(od),7))
  for f in range(nf):
    for i,j in enumerate(od):
      R=Ro.from_quat(qg[f,i])
      if par[j]<0: LQ[f,i]=np.r_[R.as_quat(),pg[f,i]]
      else: k=ix_[int(par[j])];Rp=Ro.from_quat(qg[f,k]);LQ[f,i]=np.r_[(Rp.inv()*R).as_quat(),Rp.inv().apply(pg[f,i]-pg[f,k])]
  IBM=mats(np.tile([0,0,0,0,0,0,1,1.],(127,1)));bind=eng(IBM)*1.;CJ=np.stack([bind[u]*G[0,od.index(u),7] for u in used])
  # test: skeleton gives the same matrices
  f=min(5,nf-1);R=np.stack([Ro.from_quat(qg[f,ix_[int(u)]]).as_matrix() for u in used]);t2=np.stack([pg[f,ix_[int(u)]] for u in used]);M2=np.concatenate([R@CJ[...,:3],(R@CJ[...,3:])+t2[...,None]],-1);print('skeleton check',np.abs(M2-MT[f][used]).max())
  h0=(Ro.from_matrix(C)*Ro.from_quat(S['s'][JN.index('c_head'),3:7])*Ro.from_matrix(C.T)).as_quat()
  head.update(j=len(od),par=[ix_.get(int(par[j]),-1) for j in od],ub=[ix_[int(u)] for u in used],head=ix_[JN.index('c_head')],jaw=ix_[JN.index('c_jaw')],h0=[round(float(x),5) for x in h0])
  LQ[...,:4]*=32767;LQ[...,4:]*=15000;assert np.abs(LQ).max()<32768;head.update(paths={str(p):len(FM['keys'])+i*int(FM['m']) for i,p in enumerate(FM['pairs'])},pm=int(FM['m'])) if 'pairs' in FM.files else 0;parts+=[np.round(LQ).astype('<i2'),CJ.astype('<f4')];parts[9]=np.zeros(1,'<f4')
off=0;ix=[]
buf=b''
for a in parts:
  if len(buf)%4: buf+=b'\0'*(4-len(buf)%4)
  ix.append(len(buf));buf+=a.tobytes()
head['at']=ix;hj=json.dumps(head,separators=(',',':')).encode();hj+=b' '*((4-(len(hj)%4))%4);out=len(hj).to_bytes(4,'little')+hj+buf;z=gzip.compress(out,9);open(sys.argv[3],'wb').write(z);print('bytes',len(z),'raw',len(out),'mesh',len(sv),'parts',[a.nbytes for a in parts])
