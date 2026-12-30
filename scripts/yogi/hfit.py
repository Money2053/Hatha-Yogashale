import sys,subprocess,gzip,json;exec(open('load.py').read());import mh;from mh import *
from scipy.spatial.transform import Rotation as Ro
z=np.load('assets/rig.npz');JN=[str(x) for x in z['joint_names']];PN=[str(x) for x in z['parameter_names']][:204];S=np.load('shape.npz');I=torch.tensor(S['I']);P0=torch.tensor(S['P']);X=torch.zeros(1,72);s0=torch.tensor(S['s']);ct=m.character_torch
b=gzip.decompress(subprocess.check_output(['git','-C','/home/claude/hatha-yogashale','show','three-lessons:public/hatha/body.bin']));n_=int.from_bytes(b[:4],'little');D=json.loads(b[4:4+n_]);o=4+n_+D['n']*20+D['t']*6;A=np.frombuffer(b[o:o+D['f']*52*14],'<i2').reshape(-1,52,7).astype(float)/32000;assert D['bones']==BN
mh.pq=A;pq=A;KEYS=[k['n'] for k in D['keys']];CU=[k['cushion'] for k in D['keys']]
sel=[KEYS.index(k) for k in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2]!='all' else list(range(len(KEYS)));out=sys.argv[1];n=len(sel);NS=int(sys.argv[3]) if len(sys.argv)>3 else 6
def jt(f): a=A[f];q=a[:,:4]/np.linalg.norm(a[:,:4],axis=1,keepdims=True);w=q[:,:1];u=q[:,1:];r=RJ;t=2*np.cross(u,r);return r+w*t+np.cross(u,t)+a[:,4:]*3
ia=[a for a,b in PAIR];ib=[JN.index(b) for a,b in PAIR];T=torch.tensor(np.stack([conv(jt(f)) for f in sel])[:,ia],dtype=torch.float32)
W=lambda b:.15 if 'clav' in b else .3 if b in('c_neck','c_head') else .4 if any(k in b for k in('index','middle','ring','pinky','thumb')) else 2. if any(k in b for k in('wrist','foot','ball')) else 1.
wj=torch.tensor([W(b) for a,b in PAIR])
ORI=[('head','c_head',120),('pelvis','root',150),('spine_03','c_spine3',60)]+[(a+e,e[1]+'_'+b,w) for e in('_l','_r') for a,b,w in(('hand','wrist',120),('foot','foot',100),('ball','ball',30),('thigh','upleg',60),('calf','lowleg',60),('upperarm','uparm',40),('lowerarm','lowarm',30))]
oj=[JN.index(b) for a,b,w in ORI];ow=torch.tensor([float(w) for a,b,w in ORI]);inv=s0[oj,3:7]*torch.tensor([-1.,-1,-1,1])
q=A[sel][:,[BN.index(a) for a,b,w in ORI],:4];q=q/np.linalg.norm(q,axis=-1,keepdims=True);tq=torch.tensor(np.stack([q[...,1],q[...,3],-q[...,2],q[...,0]],-1),dtype=torch.float32)
def qm(a,b):
  x1,y1,z1,w1=a.unbind(-1);x2,y2,z2,w2=b.unbind(-1);return torch.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
lim=[(int(i),float(a),float(b)) for i,a,b in zip(z['limit_parameter_index'],z['limit_min'],z['limit_max']) if i<204];li=[l[0] for l in lim];lo=torch.tensor([l[1] for l in lim]);hi=torch.tensor([l[2] for l in lim])
LOOSE=dict(spine_bend0=(-.66,1.6),spine_bend1=(-.66,1.5),spine2_rz_flexible=(-.32,.35),spine3_rz_flexible=(-.32,.35),neck_bend=(-.85,.9),head_bend=(-.6,.6),clavicle_rz=(-.5,.45),clavicle_ry=(-.35,.65),clavicle_rx=(-.2,.2),uparm_rz=(-1.9,2.7),uparm_ry=(-1.4,1.5),uparm_twist=(-1.9,2.1),upleg_rz=(-2.8,1.1),upleg_ry=(-1.8,.9),upleg_twist=(-1.8,1.4),lowleg_twist=(-1.1,1.3),lowarm_twist=(-2.4,1.4),foot_bend=(-1.1,1.2),foot_lean0=(-1.1,.8),ball_bend=(-1.2,.6),elbow_bend=(-.5,2.5),knee_bend=(-.05,2.95))
for k_,i in enumerate(li):
  for a_,(x_,y_) in LOOSE.items():
    if PN[i]==a_ or PN[i][2:]==a_: lo[k_]=x_;hi[k_]=y_
fl=[i for i,a_ in enumerate(PN) if 'flexible' in a_ and i<136 and a_ not in('spine2_rz_flexible','spine3_rz_flexible')];mv=torch.ones(204);mv[[i for i,a_ in enumerate(PN) if a_.startswith('scale') or a_.endswith('_flexible') and 'length' in a_ or 'width_flexible' in a_]]=0
fing=[i for i,a_ in enumerate(PN) if any(k in a_ for k in('index','middle','ring','pinky','thumb')) and i<136]
rt=[PN.index('root_'+c) for c in('tx','ty','tz','rx','ry','rz')];p_i=BN.index('pelvis');jp=np.stack([conv(jt(f))[p_i] for f in sel])
P=P0.repeat(n*NS,1).clone();rng=torch.Generator().manual_seed(1)
for i in range(n):
  e=Ro.from_quat(tq[i,1].numpy()).as_euler('xyz')
  for r in range(NS):
    P[i*NS+r,rt[3:]]=torch.tensor(e,dtype=torch.float32)
    P[i*NS+r,rt[:3]]=torch.tensor((jp[i]-conv(RJ[p_i]))/10,dtype=torch.float32)
    if r: P[i*NS+r,6:68]+=torch.randn(62,generator=rng)*.35*mv[6:68]
rep=lambda t:t.repeat_interleave(NS,0)
def loss(Q,s,tj,tqq):
  g=qm(s[:,oj,3:7],inv[None]);dt=(g*tqq).sum(-1);return (((s[:,ib,:3]-tj)**2).sum(-1)*wj).sum(1)*.3+((1-dt**2)*ow).sum(1)*1.5+300*(torch.relu(lo-Q[:,li])**2+torch.relu(Q[:,li]-hi)**2).sum(1)+30*(Q[:,fl]**2).sum(1)+.5*(Q[:,6:68]**2).sum(1)+3*(Q[:,fing]**2).sum(1)
def sk(Q): return ct.joint_parameters_to_skeleton_state(ct.model_parameters_to_joint_parameters(torch.cat([Q,torch.zeros(len(Q),117)],1)))
def fit(P,tj,tqq,N,lr):
  P=P.clone().requires_grad_(True);opt=torch.optim.Adam([P],lr=lr)
  for k in range(N):
    Q=P*mv+P0*(1-mv);L=loss(Q,sk(Q),tj,tqq);opt.zero_grad();L.sum().backward();opt.step()
    if k==int(N*.65): opt.param_groups[0]['lr']=lr*.3
  return P.detach(),L.detach()
P,L=fit(P,rep(T),rep(tq),700,.05);L=L.reshape(n,NS);bi=L.argmin(1);P=P.reshape(n,NS,-1)[torch.arange(n),bi]
for rnd in range(3):   # a wrong turn of a leg: start again from every posture that worked
  bad=[i for i in range(n) if L[i,bi[i]] >420] if rnd==0 else [i for i in range(n) if LB[i]>420]
  if rnd==0: LB=L[torch.arange(n),bi].clone()
  good=[i for i in range(n) if LB[i]<300];print('round',rnd,'to repair',[KEYS[sel[i]] for i in bad])
  if not bad: break
  for i in bad:
    st=P[good].clone();st[:,rt]=P[i,rt];st=torch.cat([st,st]);k_=len(good)
    for a_ in range(6,68):   # the second half: left and right exchanged
      q_=PN[a_];o_=('r'+q_[1:]) if q_.startswith('l_') else ('l'+q_[1:]) if q_.startswith('r_') else None
      if o_: st[k_:,a_]=P[good][:,PN.index(o_)]
    e_=Ro.from_quat(tq[i,1].numpy()).as_euler('xyz');st[:,rt[3:]]=torch.tensor(e_,dtype=torch.float32)
    pp,l_=fit(st,T[i:i+1].repeat(len(st),1,1),tq[i:i+1].repeat(len(st),1,1),450,.05);j_=int(l_.argmin())
    if l_[j_]<LB[i]: P[i]=pp[j_];LB[i]=l_[j_]
    print('  ',KEYS[sel[i]],round(float(LB[i])),flush=True)
# the skin of the body: floor, cushion
z1=np.load('assets/lod1.npz');SW=torch.tensor(z1['skin_weights'][:,:4]);SI=torch.tensor(z1['skin_indices'][:,:4].astype('int64'));SW=SW/SW.sum(1,keepdim=True);IB=torch.tensor(z['inverse_bind_pose']);sub=torch.arange(0,18439,7)
def rot(q,v): u=q[...,:3];w=q[...,3:4];t=2*torch.linalg.cross(u,v);return v+w*t+torch.linalg.cross(u,t)
with torch.no_grad(): base=ct.blend_shape(torch.cat([I,X],1))[0][sub]
bp_=rot(IB[SI[sub]][...,3:7],base[:,None]*IB[SI[sub],7:8])+IB[SI[sub],:3]
def skin(s): S_=s[:,SI[sub]];return ((rot(S_[...,3:7],bp_[None].expand(len(s),-1,-1,-1)*S_[...,7:8])+S_[...,:3])*SW[sub][None,...,None]).sum(2)
CUt=torch.tensor([float(CU[i]) for i in sel])[:,None]
def ground(s):
  v=skin(s);r=((v[...,0]/20)**2).clamp(max=4)**2+(((v[...,2]+2.2)/13.5)**2).clamp(max=4)**2;h=CUt*6.0*torch.sqrt((1-r).clamp(min=1e-4))*(r<1);return (torch.relu(.15+h-v[...,1])**2).sum(1)*.35
_l=loss;loss=lambda Q,s,a,b_:_l(Q,s,a,b_)+(ground(s) if len(Q)==n else 0)
P,L=fit(P,T,tq,500,.02);Q=P*mv+P0*(1-mv)
with torch.no_grad():
  V=[];SS=[]
  for i in range(n): v,s=m(I,Q[i:i+1],X);V.append(v[0]);SS.append(s[0])
v=torch.stack(V);s=torch.stack(SS);e=((s[:,ib,:3]-T)**2).sum(-1).sqrt()
for i in range(n):
  o_=e[i].argsort(descending=True)[:4];print(i,KEYS[sel[i]].ljust(13),'loss',round(float(L[i])),'mean cm',round(float(e[i].mean()),2),[(PAIR[j][1],round(float(e[i,j]),1)) for j in o_],'low',round(float(v[i,:,1].min()),1))
np.savez(out,Q=Q.numpy(),v=v.numpy(),s=s.numpy(),keys=[KEYS[i] for i in sel],cu=[CU[i] for i in sel])
