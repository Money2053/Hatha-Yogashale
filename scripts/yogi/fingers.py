import sys;sys.argv=['x','/tmp/_h.npz','staff','1']
src=open('hfit.py').read().split("p_i=BN.index('pelvis')")[0].split("rt=[PN.index")[0];sys.argv[2]='all';exec(src)
K=dict(np.load('hk.npz'));Q0=torch.tensor(K['Q']);n=len(Q0)
def sk(Q): return ct.joint_parameters_to_skeleton_state(ct.model_parameters_to_joint_parameters(torch.cat([Q,torch.zeros(len(Q),117)],1)))
def rot(q,v): u=q[...,:3];w=q[...,3:4];t=2*torch.linalg.cross(u,v);return v+w*t+torch.linalg.cross(u,t)
cj=lambda q:q*torch.tensor([-1.,-1,-1,1])
def rel_m(s,e,names):   # finger points of the new hand, seen from the hand
  w=JN.index(e+'_wrist');r=qm(s[:,w,3:7],(s0[w,3:7]*torch.tensor([-1.,-1,-1,1]))[None].expand(len(s),-1));p=s[:,[JN.index(e+'_'+x) for x in names],:3]-s[:,w:w+1,:3];return rot(cj(r)[:,None],p)
Fg=['index','middle','ring','pinky'];TG={}
for e in 'lr':
  h=BN.index('hand_'+e);q_=A[:,h,:4];q_=q_/np.linalg.norm(q_,axis=1,keepdims=True);qh=torch.tensor(np.stack([q_[:,1],q_[:,3],-q_[:,2],q_[:,0]],-1),dtype=torch.float32)
  J=torch.tensor(np.stack([conv(jt(f)) for f in range(n)]),dtype=torch.float32);pt=[]
  for f in ['thumb']+Fg:
    j=[J[:,BN.index(f'{f}_0{i}_{e}')] for i in(1,2,3)];tip=j[2]+(j[2]-j[1])*(.95 if f!='thumb' else .85);pt+=j+[tip]
  TG[e]=rot(cj(qh)[:,None],torch.stack(pt,1)-J[:,h:h+1])
NM=[f'{f}{x}' for f in['thumb']+Fg for x in('1','2','3','_null')]
with torch.no_grad(): r0={e:rel_m(s0[None],e,NM)[0] for e in 'lr'}
ring={e:(TG[e][:,3]-TG[e][:,7]).norm(dim=1) for e in 'lr'}
fp=torch.zeros(204);fp[fing]=1;P=Q0.clone().requires_grad_(True);opt=torch.optim.Adam([P],lr=.03);wt=torch.tensor([1,1,1.5,2.]*5)
MU={e:ring[e]<2.6 for e in 'lr'};print('mudra',{e:[KEYS[i] for i in range(n) if MU[e][i]] for e in 'lr'})
for k in range(900):
  Q=P*fp+Q0*(1-fp);s=sk(Q);L=0
  for e in 'lr':
    p=rel_m(s,e,NM);d=((p-TG[e])**2).sum(-1)*wt;m_=MU[e].float()
    L=L+d.sum(1)*(1-m_*.6)
    gap=(p[:,3]-p[:,7]).norm(dim=1);L=L+m_*60*(gap-1.15)**2
    st=[PN.index(f'{e}_{f}{i}_rz') for f in('middle','ring','pinky') for i in(2,3)];L=L+m_*8*((Q[:,st]-.05)**2).sum(1)
    for a_,b_ in((11,15),(15,19)): L=L+m_*6*torch.relu((p[:,a_]-p[:,b_]).norm(dim=1)-2.1)**2
  L=L+60*(torch.relu(lo-Q[:,li])**2+torch.relu(Q[:,li]-hi)**2).sum(1)+.6*(Q[:,fing]**2).sum(1)
  opt.zero_grad();L.sum().backward();opt.step()
  if k==600: opt.param_groups[0]['lr']=.008
Q=(P*fp+Q0*(1-fp)).detach();s=sk(Q)
for e in 'lr':
  p=rel_m(s,e,NM);print(e,'finger error cm',((p-TG[e])**2).sum(-1).sqrt().mean().item(),'gap in mudra',[(KEYS[i],round(float((p[i,3]-p[i,7]).norm()),1)) for i in range(n) if MU[e][i]][:6])
with torch.no_grad():
  o=[m(I,Q[i:i+1],X) for i in range(n)]
K['Q']=Q.numpy();K['v']=torch.cat([a for a,b in o]).numpy();K['s']=torch.cat([b for a,b in o]).numpy();np.savez('hk2.npz',**K)
