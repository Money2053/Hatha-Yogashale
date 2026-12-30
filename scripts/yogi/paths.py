import sys,re,glob;src=open('hfit.py').read();a=src.index("rt=[PN.index");b=src.index("# the skin of the body");c=src.index("P,L=fit(P,T,tq,500,.02);")
sys.argv=['x','/tmp/_','all','1'];exec(src[:a].replace("P=P0.repeat(n*NS,1)","P=P0.repeat(1,1)"));exec(src[a:src.index("jp=np.stack")].rstrip(";p_i=BN.index('pelvis');") if 0 else "rt=[PN.index('root_'+c) for c in('tx','ty','tz','rx','ry','rz')]")
K=np.load('hk2.npz');Q0=torch.tensor(K['Q']);ks=[str(k) for k in K['keys']]
FAM={'prone-text':'p','dhanur-1':'p','dhanur':'p','kneel-text':'k','kurma-text':'k','simha':'k','mayura-1':'m','mayura':'m','lie':'s','sava':'s','uttana-1':'s','uttana-kurma':'s','viparita-1':'s','viparita':'s','udd-1':'u','udd':'u'}
for i in range(1,5): FAM[f'sirsa-{i}']='h'
FAM['sirsa']='h';fam=lambda k:FAM.get(k,'f');PA=set()
for f in glob.glob('/home/claude/hatha-yogashale/src/content/practices/en/hp-*.md'):
  t=open(f).read();y=re.search(r"yogi:\n  keys:\n((?:  - \S+\n)+)",t);k=re.findall(r"- (\S+)",y.group(1)) if y else [];p=[x for x in re.findall(r"pose: ?'?([a-z0-9-]+)",t) if x in ks]
  for L in(k,p+k[-1:],k[-1:]+p[:1]):
    for a_,b_ in zip(L,L[1:]):
      if a_!=b_ and a_ in ks and b_ in ks and fam(a_)==fam(b_): PA.add(tuple(sorted((a_,b_),key=ks.index)))
for x in('gomukha gomukha-arm','gomukha-arm gomukha-bind','gomukha gomukha-lift','sirsa-1 sirsa-2','sirsa-2 sirsa-3','sirsa-3 sirsa-4','sirsa-4 sirsa','staff gomukha-1','staff seat','seat siddha','staff bhadra','staff padma','staff gomukha','staff vira','staff matsyendra','staff svastika','siddha padma'):
  a_,b_=x.split();PA.add(tuple(sorted((a_,b_),key=ks.index)))
PA=sorted(PA);print(len(PA),PA)
z1=np.load('assets/lod1.npz');SW=torch.tensor(z1['skin_weights'][:,:4]);SI=torch.tensor(z1['skin_indices'][:,:4].astype('int64'));SW=SW/SW.sum(1,keepdim=True);IB=torch.tensor(z['inverse_bind_pose']);sub=torch.arange(0,18439,13)
def rot(q,v): u=q[...,:3];w=q[...,3:4];t=2*torch.linalg.cross(u,v);return v+w*t+torch.linalg.cross(u,t)
with torch.no_grad(): base=ct.blend_shape(torch.cat([I,X],1))[0][sub]
bp_=rot(IB[SI[sub]][...,3:7],base[:,None]*IB[SI[sub],7:8])+IB[SI[sub],:3]
def skin(s): S_=s[:,SI[sub]];return ((rot(S_[...,3:7],bp_[None].expand(len(s),-1,-1,-1)*S_[...,7:8])+S_[...,:3])*SW[sub][None,...,None]).sum(2)
def sk(Q): return ct.joint_parameters_to_skeleton_state(ct.model_parameters_to_joint_parameters(torch.cat([Q,torch.zeros(len(Q),117)],1)))
M_=5;ia_=torch.tensor([ks.index(a_) for a_,b_ in PA]);ib_=torch.tensor([ks.index(b_) for a_,b_ in PA]);QA,QB=Q0[ia_],Q0[ib_].clone()
for e in rt[3:]: d=QB[:,e]-QA[:,e];QB[:,e]=QB[:,e]-2*np.pi*torch.round(d/(2*np.pi))
tt=torch.arange(1,M_+1)/(M_+1);W0=(QA[:,None]*(1-tt[None,:,None])+QB[:,None]*tt[None,:,None]);np_=len(PA)
rtj=JN.index('root');hd=JN.index('c_head')
with torch.no_grad(): sa,sb=sk(QA),sk(QB);RT=sa[:,None,[rtj,hd],:3]*(1-tt[None,:,None,None])+sb[:,None,[rtj,hd],:3]*tt[None,:,None,None];low=torch.minimum(skin(sa)[...,1].min(1)[0],skin(sb)[...,1].min(1)[0]).clamp(max=0)
P=W0.clone().requires_grad_(True);opt=torch.optim.Adam([P],lr=.03)
for k in range(500):
  Q=P*mv+P0*(1-mv);s=sk(Q.reshape(-1,204));y=skin(s)[...,1];g=(torch.relu(.1-y)**2).sum(1)*.5
  r=((s[:,[rtj,hd],:3].reshape(np_,M_,2,3)-RT)**2).sum(-1)*torch.tensor([3.,.25]);F_=torch.cat([QA[:,None],Q,QB[:,None]],1);sm=((F_[:,2:]-2*F_[:,1:-1]+F_[:,:-2])[...,3:136]**2).sum((1,2))*25
  q_=Q.reshape(-1,204);L=g.sum()+r.sum()+sm.sum()+1.2*((Q-W0)[...,6:136]**2).sum()+300*(torch.relu(lo-q_[:,li])**2+torch.relu(q_[:,li]-hi)**2).sum()
  opt.zero_grad();L.backward();opt.step()
  if k%100==0 or k==499: print(k,'floor',round(float(g.mean()),2),'root',round(float(r.mean()),2),'smooth',round(float(sm.mean()),2),flush=True)
Q=(P*mv+P0*(1-mv)).detach().reshape(-1,204)
with torch.no_grad(): o=[m(I,Q[i:i+1],X) for i in range(len(Q))]
v=torch.cat([a for a,b in o]);s=torch.cat([b for a,b in o]);lw=v[...,1].min(1)[0].reshape(np_,M_);print('low',[(PA[i],lw[i].numpy().round(1).tolist()) for i in range(np_) if lw[i].min()<-2.5 or lw[i].min()>2.5])
np.savez('hpaths.npz',Q=Q.numpy(),v=v.numpy(),s=s.numpy(),pairs=[f'{a}|{b}' for a,b in PA],m=M_)
