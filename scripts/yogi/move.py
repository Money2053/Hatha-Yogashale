import re
s=open('pose.py').read().split("P.requires_grad_(True)")[0].replace("FR=[int(x) for x in sys.argv[1].split(',')]","FR=list(range(154))").replace("if len(sys.argv)>4:","if 0:")
i=s.index("def ang(f)");s=s[:i];exec(s)
K=np.load('keys.npz');kq={f:torch.tensor(K['Q'][i],dtype=torch.float32) for i,f in enumerate(K['fr'])};KQ=[kq[14*i] for i in range(7)]+[kq[56],kq[112],kq[28],kq[14],kq[0]]
ct=m.character_torch;fingers=[i for i,q in enumerate(PN) if any(k in q for k in('index','middle','ring','pinky','thumb')) and i<136]
P=torch.zeros(154,204)
for f in range(154):
  i,t=divmod(f,14);t/=14;e=t*t*t*(t*(6*t-15)+10);P[f]=KQ[i]*(1-e)+KQ[i+1]*e
isk=torch.tensor([f%14==0 for f in FR]);W0=P.clone();P.requires_grad_(True);opt=torch.optim.Adam([P],lr=.02);rl=[i for i in range(6,68)];HI=[PN.index(e+q) for e in('l_','r_') for q in('upleg_rz','knee_bend')]
N_=700
z1=np.load('assets/lod1.npz');SW=torch.tensor(z1['skin_weights'][:,:4]);SI=torch.tensor(z1['skin_indices'][:,:4].astype('int64'));SW=SW/SW.sum(1,keepdim=True)
IB=torch.tensor(z['inverse_bind_pose']);sub=torch.arange(0,18439,9)
with torch.no_grad(): base=ct.blend_shape(torch.cat([I,X],1))[0][sub] if True else None
def rot(q,v): u=q[...,:3];w=q[...,3:4];t=2*torch.linalg.cross(u,v);return v+w*t+torch.linalg.cross(u,t)
IBq=IB[:,3:7];bp_=rot(IBq[SI[sub]],base[:,None]*IB[SI[sub],7:8])+IB[SI[sub],:3]      # each point in the frame of its four bones
def skin(s): S_=s[:,SI[sub]];return ((rot(S_[...,3:7],bp_[None].expand(len(s),-1,-1,-1)*S_[...,7:8])+S_[...,:3])*SW[sub][None,...,None]).sum(2)
with torch.no_grad(): v_,s_=m(I,P0*1.,X);print('skin check cm',float((skin(s_)-v_[:,sub]).abs().max()))
hj=[ib.index(JN.index(e+'_'+q)) for e in 'lr' for q in('wrist','middle1','index1','pinky1')];HW=(torch.tensor(np.stack([conv(joints(f)) for f in FR]),dtype=torch.float32)[:,ia][:,hj][...,1]<9).float()*4
for k in range(N_):
  Q=tie(P*mv+P0*(1-mv));Q=torch.where(isk[:,None],W0,Q)
  s=ct.joint_parameters_to_skeleton_state(ct.model_parameters_to_joint_parameters(torch.cat([Q,torch.zeros(n,117)],1)))
  g=qm(s[:,oj,3:7],inv[None]);dt=(g*tq).sum(-1);lo_=((1-dt**2)*OW).sum(1).mean();lj=(((s[:,ib,:3]-tj)**2).sum(-1)*WJ).sum(1).mean()
  r=300*(torch.relu(lo-Q[:,li])**2+torch.relu(Q[:,li]-hi)**2).sum(1).mean()+30*(Q[:,fl]**2).sum(1).mean()+4*(Q[:,fingers]**2).sum(1).mean()
  C=torch.cat([Q[:,3:136],Q[:1,3:136]]);A2=C[2:]-2*C[1:-1]+C[:-2];kk=torch.ones(153);kk[13::14]=.15;sm=(A2**2).sum(1).mul(kk).mean()*250
  R2=((Q[:,6:68]-W0[:,6:68])**2).sum(1).mean()*1.2
  y=skin(s)[...,1];fl_=(torch.relu(.15-y)**2).sum(1).mean()*1.2;pin=(((s[:,ib,:3]-tj)[:,hj]**2).sum(-1)*HW).sum(1).mean()
  L=lj*.3+lo_*1.5+r+sm+R2+fl_+pin;opt.zero_grad();L.backward();opt.step()
  if k==450:
    for gp in opt.param_groups: gp['lr']=.008
  if k%150==0 or k==N_-1: print(k,'joints',round(float(lj),1),'turn',round(float(lo_),2),'floor',round(float(fl_),2),'smooth',round(float(sm),2),'rest',round(float(r),2),flush=True)
Q=Q.detach()
with torch.no_grad():
  vv=[];ss=[]
  for f in range(0,154,11):
    v,s=m(I.repeat(len(Q[f:f+11]),1),Q[f:f+11],X.repeat(len(Q[f:f+11]),1));vv.append(v);ss.append(s)
v=torch.cat(vv);s=torch.cat(ss);low=v[...,1].min(1)[0];print('lowest',[(f,round(float(x),1)) for f,x in enumerate(low) if x<-1.5 or x>1.2])
wr=[JN.index(e+'_wrist') for e in 'lr'];print('wrists rms per frame move',((s[1:,wr,:3]-s[:-1,wr,:3])**2).sum(-1).sqrt()[28:126].max(1)[0].numpy().round(1))
np.savez('frames.npz',Q=Q.numpy(),v=v.numpy(),s=s.numpy())
