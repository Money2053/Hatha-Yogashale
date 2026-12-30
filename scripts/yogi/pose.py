import sys;exec(open('load.py').read());from mh import *
z=np.load('assets/rig.npz');JN=[str(x) for x in z['joint_names']];PN=[str(x) for x in z['parameter_names']][:204];S=np.load('shape.npz')
I=torch.tensor(S['I']);P0=torch.tensor(S['P']);X=torch.zeros(1,72);s0=torch.tensor(S['s'])
FR=[int(x) for x in sys.argv[1].split(',')];n=len(FR)
ia=[a for a,b in PAIR];ib=[JN.index(b) for a,b in PAIR]
def W(b):
  return .1 if 'clav' in b else .25 if b in('c_neck','c_head') else .5 if any(k in b for k in('index','middle','ring','pinky','thumb')) else 3. if any(k in b for k in('wrist','foot','ball')) else 1.
wj=torch.tensor([W(b) for a,b in PAIR])
lim=[(int(i),float(a),float(b)) for i,a,b in zip(z['limit_parameter_index'],z['limit_min'],z['limit_max']) if i<204];li=[l[0] for l in lim];lo=torch.tensor([l[1] for l in lim]);hi=torch.tensor([l[2] for l in lim])
LOOSE=dict(spine_bend0=(-.66,1.5),spine_bend1=(-.66,1.4),spine2_rz_flexible=(-.32,.35),spine3_rz_flexible=(-.32,.35),neck_bend=(-.85,.75),head_bend=(-.6,.5),clavicle_rz=(-.5,.45),clavicle_ry=(-.25,.6),clavicle_rx=(-.12,.12),uparm_rz=(-1.7,2.6),upleg_rz=(-2.75,1.1),lowarm_twist=(-2.3,1.3),foot_bend=(-1.05,1.15),ball_bend=(-1.2,.5),elbow_bend=(-.5,2.4),knee_bend=(0,2.8))
for k_,i in enumerate(li):
  for q,(a,b) in LOOSE.items():
    if PN[i]==q or PN[i][2:]==q: lo[k_]=a;hi[k_]=b
fl=[i for i,q in enumerate(PN) if 'flexible' in q and i<136 and q not in('spine2_rz_flexible','spine3_rz_flexible')];sc=[i for i,q in enumerate(PN) if q.startswith('scale') or q.endswith('_flexible') and 'length' in q or 'width_flexible' in q];mv=torch.ones(204);mv[sc]=0
def qm(a,b):
  x1,y1,z1,w1=a.unbind(-1);x2,y2,z2,w2=b.unbind(-1);return torch.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
ORI=[('head','c_head',150),('pelvis','root',200),('spine_03','c_spine3',60)]+[(a+e,e[1]+'_'+b,w) for e in('_l','_r') for a,b,w in(('hand','wrist',200),('foot','foot',200),('ball','ball',60))]
oj=[JN.index(b) for a,b,w in ORI];ow=torch.tensor([float(w) for a,b,w in ORI]);inv=s0[oj,3:7]*torch.tensor([-1.,-1,-1,1])
A=pq[FR];q=A[:,[BN.index(a) for a,b,w in ORI],:4];q=q/np.linalg.norm(q,axis=-1,keepdims=True);tq=torch.tensor(np.stack([q[...,1],q[...,3],-q[...,2],q[...,0]],-1),dtype=torch.float32);OW=ow[None].repeat(n,1);OW[[i for i,f in enumerate(FR) if f in(56,98)],:3]=torch.tensor([60.,60.,60.])
T=torch.tensor(np.stack([conv(joints(f)) for f in FR]),dtype=torch.float32);tj=T[:,ia];G_=torch.tensor([28<=f<=126 for f in FR]);HJ=[i for i,(q_,b_) in enumerate(PAIR) if any(k in b_ for k in('wrist','index','middle','ring','pinky','thumb'))]
T28=torch.tensor(conv(joints(28)),dtype=torch.float32)[ia];tj[G_]=torch.where(torch.tensor([i in HJ for i in range(len(PAIR))])[None,:,None],T28[None],tj[G_])   # the palms stay where they are
ho=[i for i,(a_,b_,w_) in enumerate(ORI) if a_.startswith('hand')];h28=pq[28][[BN.index(ORI[i][0]) for i in ho],:4];h28=h28/np.linalg.norm(h28,axis=1,keepdims=True);tq[np.ix_(np.array([28<=f<=126 for f in FR]),ho)]=torch.tensor(np.stack([h28[:,1],h28[:,3],-h28[:,2],h28[:,0]],-1),dtype=torch.float32)
WJ=wj[None].repeat(n,1);WJ[torch.tensor([f in(56,98) for f in FR])[:,None]&torch.tensor(['upleg' in b_ or 'lowleg' in b_ or 'arm' in b_ or 'neck' in b_ or 'head' in b_ or 'clav' in b_ for a_,b_ in PAIR])[None]]=.8;UA=(G_&~torch.tensor([f in(56,98) for f in FR]))[:,None]&torch.tensor([any(k in b_ for k in('uparm','lowarm','c_neck')) for a_,b_ in PAIR])[None];WJ=torch.where(UA,torch.minimum(WJ,torch.tensor(.25)),WJ);WJ[G_[:,None]&torch.tensor([i in HJ for i in range(len(PAIR))])[None]]*=2
P=P0.repeat(n,1).clone()
# root start: pelvis position and direction, several tries are avoided by growing the pose from the pelvis outwards
SYM=torch.tensor([f%14==0 and f//14 not in(3,8) or f//14 in(0,1,4,5,6,9,10) for f in FR]);LR=[(PN.index('l'+q[1:]),i) for i,q in enumerate(PN) if q.startswith('r_')]+[(PN.index(q.replace('_r_','_l_')),i) for i,q in enumerate(PN) if q.startswith('scale_r_')]
la=[a for a,b in LR];lb=[b for a,b in LR];Z0=[i for i,q in enumerate(PN) if i<30 and ('twist' in q or 'lean' in q or 'x_flex' in q or 'y_flex' in q)]+[PN.index(q) for q in('root_tx','root_ry','root_rz')]
sy=torch.ones(204);sy[Z0]=0
def tie(Q):
  a=Q.clone();h=(Q[:,la]+Q[:,lb])/2;a[:,la]=h;a[:,lb]=h;return torch.where(SYM[:,None],a*sy,Q)
def ang(f):   # direction of pelvis and head in the side plane
  o=[]
  for b in('pelvis','head'):
    a=pq[f,BN.index(b),:4];a=a/np.linalg.norm(a);w,x,y,z_=a;o.append(np.arctan2(-2*(y*z_-w*x),1-2*(x*x+y*y)) if 1 else 0)
  return o
if len(sys.argv)>4: P=torch.tensor(np.load(sys.argv[4])['Q'],dtype=torch.float32)
else:
  for i,f in enumerate(FR):
    a,b=ang(f);P[i,PN.index('root_rx')]=a;d=b-a;d=(d+np.pi)%(2*np.pi)-np.pi;P[i,PN.index('root_ty')]=(joints(f)[BN.index('pelvis')][2]-joints(0)[BN.index('pelvis')][2])*10;P[i,PN.index('root_tz')]=-(joints(f)[BN.index('pelvis')][1]-joints(0)[BN.index('pelvis')][1])*10
    for q,w in(('spine_bend0',.35),('spine_bend1',.25),('neck_bend',.2),('head_bend',.1)): P[i,PN.index(q)]=d*w
    if f//14 in(3,8) and f%14==0:
      e='l' if f//14==3 else 'r';P[i,PN.index(e+'_upleg_rz')]=-2.1;P[i,PN.index(e+'_knee_bend')]=2.2;P[i,PN.index(('r' if e=='l' else 'l')+'_upleg_rz')]=.5
    print(f/14,'pelvis',round(np.degrees(a)),'head',round(np.degrees(b)),'spine bend start',round(float(np.degrees(d))))
P.requires_grad_(True);II=I.repeat(n,1);XX=X.repeat(n,1);opt=torch.optim.Adam([P],lr=.05);best=None;N_=int(sys.argv[3]) if len(sys.argv)>3 else 700
fingers=[i for i,q in enumerate(PN) if any(k in q for k in('index','middle','ring','pinky','thumb')) and i<136]
from mhr import MHR
ct=m.character_torch;R_=torch.tensor(S['v']);CHST,CHIN,KNEE=[torch.nonzero(k)[:,0] for k in((R_[:,1]>108)&(R_[:,1]<128)&(R_[:,0].abs()<11)&(R_[:,2]>8),(R_[:,1]>136)&(R_[:,1]<142)&(R_[:,0].abs()<3)&(R_[:,2]>11),(R_[:,1]>38)&(R_[:,1]<50))]
MT=torch.tensor([1. if f in(56,98) else 0. for f in FR]);RA=torch.tensor([1. if f in(14,140) else 0. for f in FR]);sb=[PN.index(q) for q in('spine_bend0','spine_bend1','l_knee_bend','r_knee_bend')];eb=[PN.index(q) for q in('l_elbow_bend','r_elbow_bend')]
for k in range(N_):
  full=k>N_*(.6 if len(sys.argv)<=4 else 0);Q=tie(P*mv+P0*(1-mv))
  if full: v,s=m(II,Q,XX)
  else: s=ct.joint_parameters_to_skeleton_state(ct.model_parameters_to_joint_parameters(torch.cat([Q,torch.zeros(n,117)],1)))
  g=qm(s[:,oj,3:7],inv[None]);dt=(g*tq).sum(-1);lo_=((1-dt**2)*OW).sum(1).mean()
  lj=(((s[:,ib,:3]-tj)**2).sum(-1)*WJ).sum(1).mean()
  r=300*(torch.relu(lo-Q[:,li])**2+torch.relu(Q[:,li]-hi)**2).sum(1).mean()+30*(Q[:,fl]**2).sum(1).mean()+.6*(Q[:,6:68]**2).sum(1).mean()+12*((Q[:,PN.index('spine_bend0')]-Q[:,PN.index('spine_bend1')])**2).mean()+4*(Q[:,fingers]**2).sum(1).mean()
  r=r+(MT*(10*((Q[:,eb]+.38)**2).sum(1)+6*((Q[:,sb]-torch.tensor([.12,.05,0,0]))**2).sum(1))).mean()+(RA*20*((Q[:,eb]+.36)**2).sum(1)).mean()
  L=lj*.3+lo_*1.5+r
  if full:
    y=v[...,1];L=L+8*(torch.relu(-y)**2).sum(1).mean()/20
    for i_,f_ in enumerate(FR):
      if f_==70:   # eight points: chest, chin and knees rest on the floor
        for K_,w_ in((CHST,60),(CHIN,90),(KNEE,30)): L=L+w_*(y[i_,K_].topk(8,largest=False)[0].mean()-.1)**2/n*4
  opt.zero_grad();L.backward();opt.step()
  if k==int(N_*.5):
    for gp in opt.param_groups: gp['lr']=.02
  if k%100==0 or k==N_-1: print(k,'joints',round(float(lj),1),'turn',round(float(lo_),2),'rest',round(float(r),2),flush=True)
with torch.no_grad(): Q=tie(P*mv+P0*(1-mv));v,s=m(II,Q,XX)
e=((s[:,ib,:3]-tj)**2).sum(-1).sqrt()
for i,f in enumerate(FR):
  o=e[i].argsort(descending=True)[:5];print(f/14,'mean cm',round(float(e[i].mean()),2),[(PAIR[j][1],round(float(e[i,j]),1)) for j in o],'low',round(float(v[i,:,1].min()),2))
np.savez(sys.argv[2],Q=Q.numpy(),v=v.numpy(),s=s.numpy(),fr=FR)
